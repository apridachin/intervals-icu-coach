from datetime import datetime
import json
from typing import Any
from uuid import UUID
from enum import StrEnum

from pydantic import BaseModel, Field



### Tools ###
class GetAthleteSummaryParams(BaseModel):
    oldest: str
    newest: str


### Chat Models ###
class Role(StrEnum):
    USER = "user"
    SYSTEM = "system"
    ASSISTANT = "assistant"
    TOOL = "tool"


class RunStatus(StrEnum):
    RUNNING = "running"
    OK = "ok"
    ERROR = "error"
    CANCELED = "canceled"
    CAP_REACHED = "cap_reached"


class Chat(BaseModel):
    id: UUID
    user_id: int
    board_id: UUID | None = None
    created_at: datetime


class Text(BaseModel):
    text: str = Field(max_length=20_000)


class ToolCall(BaseModel):
    name: str
    call_id: str
    arguments: dict[str, Any]


class ToolResponse(BaseModel):
    call_id: str
    output: Any


MessageContent = Text | ToolCall | ToolResponse


class Message(BaseModel):
    id: UUID
    chat_id: UUID
    role: Role
    content: MessageContent
    created_at: datetime


class ChatRun(BaseModel):
    id: UUID
    chat_id: UUID
    created_at: datetime
    model: str
    status: RunStatus
    responses: list[dict[str, Any]] = Field(default_factory=list)  # Raw LLM responses


### API Models ###
class ChatsResponse(BaseModel):
    chats: list[Chat]


class ChatCreateRequest(BaseModel):
    board_id: UUID | None = None


class ChatUpdateRequest(BaseModel):
    board_id: UUID


class ChatCreateResponse(BaseModel):
    chat_id: UUID


class MessagesResponse(BaseModel):
    messages: list[Message]
    total: int


### SSE Models ###
class EventType(StrEnum):
    TOKEN = "token"
    FINAL = "final"
    ERROR = "error"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"


class StreamEvent(BaseModel):
    event: EventType


class TokenEvent(StreamEvent):
    event: EventType = EventType.TOKEN
    delta: str


class FinalEvent(StreamEvent):
    event: EventType = EventType.FINAL
    message: str


class ErrorCodes(StrEnum):
    CANCELED_RUN = "canceled_run"
    STEP_CAP_REACHED = "step_cap_reached"
    UNEXPECTED_ERROR = "unexpected_error"


class ErrorEvent(StreamEvent):
    event: EventType = EventType.ERROR
    code: ErrorCodes
    message: str


class ToolCallEvent(StreamEvent):
    event: EventType = EventType.TOOL_CALL
    tool_call: ToolCall


class ToolResultEvent(StreamEvent):
    event: EventType = EventType.TOOL_RESULT
    tool_response: ToolResponse


ResponseEvent = TokenEvent | FinalEvent | ErrorEvent | ToolCallEvent | ToolResultEvent


def _format_sse_event(event: StreamEvent) -> str:
    """
    Format an event for Server-Sent Events (SSE) streaming.
    SSE Format:
    - Each event consists of one or more field lines followed by a blank line
    - Field format: "fieldname: value\\n"
    - Standard fields: event (event type), data (event data), id (event ID), retry (reconnection time)
    - The data field can span multiple lines, each prefixed with "data: "
    """
    event_type = event.event.value
    data = event.model_dump(exclude={"event"}, exclude_none=True, mode="json")
    return f"event: {event_type}\ndata: {json.dumps(data)}\n\n"
