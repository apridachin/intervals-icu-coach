from collections.abc import AsyncGenerator
import json
import logging
from typing import Any
from uuid import UUID


from app.integrations.openai import (
    SupportedModels,
    create_stream,
)
from app.agent.history import (
    prepare_chat_history,
)
from app.agent.models import (
    RunStatus,
    Role,
    Text,
    ToolCall,
    TokenEvent,
    FinalEvent,
    ErrorEvent,
    ErrorCodes,
    ToolCallEvent,
    ToolResultEvent,
    _format_sse_event,
)
from app.agent.storage import (
    insert_message,
    insert_run,
    get_active_run,
    finish_run,
    is_cancel_requested,
)
from app.agent.tools import (
    get_available_tools,
    handle_tool_call,
)

logger = logging.getLogger(__name__)


class StreamingError(Exception):
    pass


class StepCapReachedError(Exception):
    pass



async def run_agent_async(  # pylint: disable=too-complex
    *,
    user_id: int,
    chat_id: UUID,
    user_message: Text,
    model: SupportedModels = SupportedModels.GPT_4_1_MINI,
    max_output_tokens: int = 10_000,
    temperature: float = 0.2,
    step_cap: int = 50,
) -> AsyncGenerator[str]:
    """Streaming version that yields SSE events."""
    try:
        step_count = 0
        llm_responses: list[dict[str, Any]] = []
        run_id, _ = await _initialize_agent_run(
            chat_id=chat_id, user_message=user_message, model=model
        )

        while step_count < step_cap:
            if await _handle_cancel_request(
                run_id=run_id, step_count=step_count, llm_responses=llm_responses
            ):
                yield _format_sse_event(
                    ErrorEvent(code=ErrorCodes.CANCELED_RUN, message="Canceled run")
                )
                return

            # Prepare for the next step
            step_count += 1
            assistant_text = ""
            tool_calls: list[ToolCall] = []
            messages = await prepare_chat_history(chat_id=chat_id)

            stream = create_stream(
                user_id=user_id,
                chat_id=chat_id,
                messages=messages,
                model=model,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
                tools=get_available_tools(),
            )

            # Handle LLM streaming response
            async with stream as s:
                async for event in s:
                    if event.type == "response.output_text.delta":
                        delta = event.delta
                        assistant_text += delta
                        yield _format_sse_event(TokenEvent(delta=delta))

                    elif event.type == "response.output_item.done":
                        if event.item.type == "function_call":
                            tool_call = ToolCall(
                                name=event.item.name,
                                call_id=event.item.call_id,
                                arguments=json.loads(event.item.arguments),
                            )
                            llm_responses.append(event.item.model_dump(mode="json"))
                            tool_calls.append(tool_call)

                            yield _format_sse_event(
                                ToolCallEvent(
                                    tool_call=tool_call,
                                )
                            )

                    elif event.type == "response.completed":
                        llm_responses.append(event.response.model_dump(mode="json"))

                    elif event.type in {
                        "response.failed",
                        "response.incomplete",
                        "response.refusal.done",
                        "response.error",
                    }:
                        llm_responses.append(event.response.model_dump(mode="json"))
                        raise StreamingError(event.type)

            # Handle tool calls
            if tool_calls:
                for tool_call in tool_calls:
                    result = await handle_tool_call(
                        user_id=user_id, chat_id=chat_id, tool_call=tool_call
                    )

                    yield _format_sse_event(
                        ToolResultEvent(
                            tool_response=result,
                        )
                    )

                continue

            # Handle assistant response
            if assistant_text.strip():
                await _complete_assistant_response(
                    chat_id=chat_id,
                    assistant_text=assistant_text,
                    run_id=run_id,
                    step_count=step_count,
                    llm_responses=llm_responses,
                )
                yield _format_sse_event(
                    FinalEvent(
                        message=assistant_text
                    )
                )
                return

        # Step cap reached
        await finish_run(
            run_id=run_id,
            status=RunStatus.CAP_REACHED,
            step_count=step_count,
            responses=llm_responses,
        )
        yield _format_sse_event(
            ErrorEvent(code=ErrorCodes.STEP_CAP_REACHED, message="Step cap reached")
        )
    except Exception:
        logger.exception("run failed", extra={"run_id": run_id, "chat_id": chat_id})
        await finish_run(
            run_id=run_id,
            status=RunStatus.ERROR,
            step_count=step_count,
            responses=llm_responses,
        )
        yield _format_sse_event(
            ErrorEvent(
                code=ErrorCodes.UNEXPECTED_ERROR,
                message="Something went wrong",
            )
        )


async def _initialize_agent_run(
    chat_id: UUID,
    user_message: Text,
    model: SupportedModels,
) -> tuple[UUID, UUID]:
    """Initialize a new agent run with user message."""
    existing_run = await get_active_run(chat_id)
    if existing_run:
        raise ValueError("A run is already active")

    run_id = await insert_run(chat_id=chat_id, model=model.value)

    user_message_id = await insert_message(
        chat_id=chat_id,
        role=Role.USER,
        content=user_message,
    )
    return run_id, user_message_id


async def _handle_cancel_request(
    run_id: UUID,
    step_count: int,
    llm_responses: list[dict[str, Any]],
) -> bool:
    """Handle cancel request. Returns True if run was canceled."""
    if await is_cancel_requested(run_id=run_id):
        await finish_run(
            run_id=run_id,
            status=RunStatus.CANCELED,
            step_count=step_count,
            responses=llm_responses,
        )
        return True
    return False


async def _complete_assistant_response(
    chat_id: UUID,
    assistant_text: str,
    run_id: UUID,
    step_count: int,
    llm_responses: list[dict[str, Any]],
) -> None:
    """Complete assistant response by saving message."""
    await insert_message(
        chat_id=chat_id,
        role=Role.ASSISTANT,
        content=Text(
            text=assistant_text,
        ),
    )

    await finish_run(
        run_id=run_id,
        status=RunStatus.OK,
        step_count=step_count,
        responses=llm_responses,
    )
