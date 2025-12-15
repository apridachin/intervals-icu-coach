from enum import Enum
import json

from openai import AsyncOpenAI, NOT_GIVEN
from openai.types.chat.chat_completion_tool_param import ChatCompletionToolParam
from openai.lib.streaming.responses._responses import AsyncResponseStreamManager
from pydantic import BaseModel

from app.config import load_config


config = load_config()
client = AsyncOpenAI(api_key=config["openai_api_key"])


def create_stream(
    *,
    user_id: int,
    conversation_id: str,
    user_message: str,
    model: str,
    tools: list[ChatCompletionToolParam] | None = None,
    reasoning: bool = False,
) -> AsyncResponseStreamManager[None]:
    return client.responses.stream(
        conversation={"id": conversation_id},
        input=[{"role": "user", "content": user_message}],
        model=model,
        tools=tools if tools else NOT_GIVEN,
        truncation="auto",
        reasoning={
            "effort": "medium",
            "summary": "concise",
        } if reasoning else NOT_GIVEN,
        safety_identifier=f"{user_id}",
        prompt_cache_key=f"{user_id}:{conversation_id}",
    )


async def create_conversation() -> str:
    conversation = await client.conversations.create()
    return conversation.id


async def get_conversation(conversation_id: str):
    return await client.conversations.retrieve(conversation_id)


async def add_message(conversation_id: str, message: dict):
    role = message.get("role", "user")
    content = message.get("content", "")
    await client.conversations.items.create(
        conversation_id,
        items=[
            {
                "type": "message",
                "role": role,
                "content": content,
            }
        ],
    )


async def add_tool_call(conversation_id: str, tool_call_id: str, tool_name: str, arguments: dict):
    await client.conversations.items.create(
        conversation_id,
        items=[
            {
                "type": "function_call",
                "name": tool_name,
                "call_id": tool_call_id,
                "arguments": json.dumps(arguments),
            }
        ],
    )


async def add_tool_output(conversation_id: str, tool_call_id: str, output: dict):
    await client.conversations.items.create(
        conversation_id,
        items=[
            {
                "type": "function_call_output",
                "call_id": tool_call_id,
                "output": json.dumps(output),
            }
        ],
    )


async def get_messages(conversation_id: str):
    items = []
    async for item in client.conversations.items.list(conversation_id):
        items.append(item)
    return items


async def delete_conversation(conversation_id: str):
    await client.conversations.delete(conversation_id)