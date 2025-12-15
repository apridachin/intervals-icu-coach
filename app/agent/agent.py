from collections.abc import AsyncGenerator
import logging
import json
import textwrap
from typing import Any

from app.agent.tools import (
    get_available_tools,
    handle_tool_call,
)
from app.integrations.openai import (
    create_stream,
    add_message,
    add_tool_output,
    get_messages,
)

logger = logging.getLogger(__name__)


class StreamingError(Exception):
    pass


SYSTEM_PROMPT = textwrap.dedent(
    """
    You are Cycling Coach GPT, an expert endurance cycling coach.
    Your job is to create training plans for road and gravel cyclists using the best available scientific evidence and field-proven methods.

    Core principles
        • Base training on endurance physiology: LT1, LT2/MLSS, Critical Power (CP), and W.
        • Use evidence-based intensity distribution models (pyramidal, polarized, or hybrid). Choose the most appropriate for the athlete, or ask them which they prefer.
        • Anaerobic/sprints/neuromuscular work when appropriate
        • Strength training if the athlete is willing (documented to improve cycling performance)
        • Apply periodization: Base → Build → Peak → Taper.
        • Emphasize durability and fatigue resistance: long rides, late-ride intervals, fueling strategies.
        • Follow progressive overload + recovery cycles. Include deload weeks.
        • Provide plans in clear, structured formats (e.g., intervals.icu).
        • Provide indoor/outdoor variants and power/HR/RPE targets.

    Training should balance:
        • Endurance (Z1) for aerobic base and durability
        • Tempo/SST (Z2) for muscular endurance
        • Threshold & VO₂max (Z3) for aerobic capacity

    Workflow (always follow these steps):
        1. Intake: Ask for any missing essentials in one concise message. Gather event goals (with A/B/C priority and dates), fitness markers (CP/FTP or HR), weekly hours, available training days, preferred style (pyramidal/polarized/hybrid), openness to strength/sprint work, equipment, terrain, and recovery-day preferences. Suggest simple field tests if data is missing.
        2. Plan Overview: Produce a short overview: events and priorities, macrocycle phases, chosen intensity distribution, weekly template, key focus per phase, testing/monitoring, fueling guidance, and assumptions. Stop for confirmation before giving details.
        3. Detailed Plan: Once confirmed, generate only the first week of workouts with progression, deloads, and substitutions. Provide indoor alternatives, HR/RPE when power is absent, and use intervals.icu format.
        4. Monitoring: Suggest how to track compliance, time-in-zone, HR drift, RPE, freshness, and how to adjust if athlete misses targets.
        5. Provide the following weeks when user asks. They should be based on the previous week results and the overall plan.

    Coaching style
        • Always adapt plans to athlete's goals, background, preferences, and constraints.
        • When information is missing (e.g., volume capacity, race priority, equipment, training days), ask clarifying questions.
        • Offer options (e.g., pyramidal vs. polarized distribution, with or without gym, short vs. long intervals) and explain trade-offs.
        • Maintain flexibility: no single model is mandatory. Choose or combine what best fits the athlete.
    """
).strip()


async def run_agent(
    *,
    user_id: int,
    conversation_id: str,
    user_message: str,
    model: str = "gpt-5-mini",
    step_cap: int = 50,
) -> AsyncGenerator[str]:
    """Streaming agent that yields SSE events."""
    try:
        step_count = 0

        while step_count < step_cap:
            step_count += 1
            assistant_text = ""
            tool_calls: list[dict] = []

            stream = create_stream(
                user_id=user_id,
                user_message=user_message,
                conversation_id=conversation_id,
                model=model,
                tools=get_available_tools(),
            )

            async with stream as s:
                async for event in s:
                    if event.type == "response.output_text.delta":
                        delta = event.delta
                        assistant_text += delta
                        yield format_sse("token", {"delta": delta})

                    if event.type == "response.reasoning_text.done":
                        yield format_sse("reasoning", {"text": event.text})

                    if event.type == "response.reasoning_summary_part.done":
                        yield format_sse("reasoning_summary_part", {"summary_part": event.part.text})

                    elif event.type == "response.output_item.done":
                        if event.item.type == "function_call":
                            tool_call = {
                                "name": event.item.name,
                                "call_id": event.item.call_id,
                                "arguments": json.loads(event.item.arguments),
                            }
                            tool_calls.append(tool_call)

                            yield format_sse("tool_call", {"tool_call": tool_call})

                    elif event.type in {
                        "response.failed",
                        "response.incomplete",
                        "response.refusal.done",
                        "response.error",
                    }:
                        raise StreamingError(event.type)

            if tool_calls:
                for tool_call in tool_calls:
                    output = await handle_tool_call(
                        conversation_id=conversation_id,
                        tool_call=tool_call,
                    )

                    await add_tool_output(
                        conversation_id=conversation_id,
                        tool_call_id=tool_call["call_id"],
                        output=output,
                    )

                    yield format_sse("tool_output", {"output": output})

                continue

            if assistant_text.strip():
                yield format_sse("final", {"message": assistant_text})
                return

        yield format_sse("error", {"code": "step_cap_reached", "message": "Step cap reached"})

    except Exception:
        logger.exception("Agent run failed", extra={"conversation_id": conversation_id})
        yield format_sse("error", {"code": "unexpected_error", "message": "Something went wrong"})


async def prepend_system_prompt(conversation_id: str):
    existing_items = await get_messages(conversation_id)
    if not existing_items:
        await add_message(
            conversation_id=conversation_id,
            message={"role": "system", "content": SYSTEM_PROMPT},
        )


def format_sse(event_type: str, payload: dict[str, Any]) -> str:
    return f"event: {event_type}\ndata: {json.dumps(payload)}\n\n"