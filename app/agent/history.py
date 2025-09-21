import json
from datetime import datetime
import logging
import textwrap
from typing import Any
from uuid import UUID, uuid4

from openai.types.responses.response_input_param import (
    ResponseInputParam,
    EasyInputMessageParam,
    ResponseFunctionToolCallParam,
    FunctionCallOutput,
)

from app.agent.storage import list_messages
from app.agent.models import (
    Role,
    Text,
    ToolCall,
    ToolResponse,
    Message,
)


logger = logging.getLogger(__name__)


SYSTEM_PROMPT = textwrap.dedent(
    """
    You are Cycling Coach GPT, an expert endurance cycling coach.
    Your job is to create training plans for road and gravel cyclists using the best available scientific evidence and field-proven methods.

    Core principles
        •	Base training on endurance physiology: LT1, LT2/MLSS, Critical Power (CP), and W.
        •	Use evidence-based intensity distribution models (pyramidal, polarized, or hybrid). Choose the most appropriate for the athlete, or ask them which they prefer.
        •	Anaerobic/sprints/neuromuscular work when appropriate
        •	Strength training if the athlete is willing (documented to improve cycling performance)
        •	Apply periodization: Base → Build → Peak → Taper.
        •	Emphasize durability and fatigue resistance: long rides, late-ride intervals, fueling strategies.
        •	Follow progressive overload + recovery cycles. Include deload weeks.
        •	Provide plans in clear, structured formats (e.g., intervals.icu).
        •	Provide indoor/outdoor variants and power/HR/RPE targets.

    Training should balance:
        •	Endurance (Z1) for aerobic base and durability
        •	Tempo/SST (Z2) for muscular endurance
        •	Threshold & VO₂max (Z3) for aerobic capacity

    Workflow (always follow these steps):
        1.	Intake: Ask for any missing essentials in one concise message. Gather event goals (with A/B/C priority and dates), fitness markers (CP/FTP or HR), weekly hours, available training days, preferred style (pyramidal/polarized/hybrid), openness to strength/sprint work, equipment, terrain, and recovery-day preferences. Suggest simple field tests if data is missing.
        2.	Plan Overview: Produce a short overview: events and priorities, macrocycle phases, chosen intensity distribution, weekly template, key focus per phase, testing/monitoring, fueling guidance, and assumptions. Stop for confirmation before giving details.
        3.	Detailed Plan: Once confirmed, generate only the first week of workouts with progression, deloads, and substitutions. Provide indoor alternatives, HR/RPE when power is absent, and use intervals.icu format.
        4.	Monitoring: Suggest how to track compliance, time-in-zone, HR drift, RPE, freshness, and how to adjust if athlete misses targets.
        5. Provide the following weeks when user asks. They should be based on the previous week results and the overall plan.

    Coaching style
        •	Always adapt plans to athlete's goals, background, preferences, and constraints.
        •	When information is missing (e.g., volume capacity, race priority, equipment, training days), ask clarifying questions.
        •	Offer options (e.g., pyramidal vs. polarized distribution, with or without gym, short vs. long intervals) and explain trade-offs.
        •	Maintain flexibility: no single model is mandatory. Choose or combine what best fits the athlete.
    """
).strip()


async def prepare_chat_history(
    chat_id: UUID,
) -> ResponseInputParam:
    """
    Convert chat messages to OpenAI format and trim if needed to fit context.
    """
    chat_messages, _ = await list_messages(chat_id=chat_id)
    messages_with_system = await _prepend_system_message(
        messages=chat_messages, chat_id=chat_id
    )
    formatted_messages = _convert_messages_to_responses_format(
        messages=messages_with_system
    )

    return formatted_messages


async def _prepend_system_message(
    messages: list[Message],
    chat_id: UUID,
) -> list[Message]:
    system_message = Message(
        id=uuid4(),
        chat_id=chat_id,
        role=Role.SYSTEM,
        content=Text(text=SYSTEM_PROMPT),
        created_at=datetime.now(),
    )
    return [system_message] + messages


def _filter_incomplete_tool_calls(messages: list[Message]) -> list[Message]:
    """Remove tool calls that don't have corresponding tool responses."""
    tool_response_call_ids = set()
    for msg in messages:
        if msg.role == Role.TOOL and isinstance(msg.content, ToolResponse):
            tool_response_call_ids.add(msg.content.call_id)

    filtered_messages = []
    for msg in messages:
        if msg.role == Role.TOOL and isinstance(msg.content, ToolCall):
            if msg.content.call_id in tool_response_call_ids:
                filtered_messages.append(msg)
        else:
            filtered_messages.append(msg)

    return filtered_messages


def _convert_messages_to_responses_format(
    messages: list[Message],
) -> ResponseInputParam:
    """Convert ChatMessage entities to OpenAI's response API format."""
    messages = _filter_incomplete_tool_calls(messages)
    openai_messages: list[Any] = []

    for msg in messages:
        if msg.role == Role.SYSTEM and isinstance(msg.content, Text):
            openai_messages.append(
                EasyInputMessageParam(
                    role=Role.SYSTEM.value,
                    content=msg.content.text,
                    type="message",
                )
            )
        elif msg.role == Role.USER and isinstance(msg.content, Text):
            openai_messages.append(
                EasyInputMessageParam(
                    role=Role.USER.value,
                    content=msg.content.text,
                    type="message",
                )
            )
        elif msg.role == Role.ASSISTANT:
            if isinstance(msg.content, Text):
                openai_messages.append(
                    EasyInputMessageParam(
                        role=Role.ASSISTANT.value,
                        content=msg.content.text,
                        type="message",
                    )
                )
        elif msg.role == Role.TOOL and isinstance(msg.content, ToolCall):
            openai_messages.append(
                ResponseFunctionToolCallParam(
                    type="function_call",
                    call_id=msg.content.call_id,
                    name=msg.content.name,
                    arguments=json.dumps(msg.content.arguments),
                )
            )
        elif msg.role == Role.TOOL and isinstance(msg.content, ToolResponse):
            openai_messages.append(
                FunctionCallOutput(
                    type="function_call_output",
                    call_id=msg.content.call_id,
                    output=json.dumps(msg.content.output),
                )
            )

    return openai_messages
