import json
import traceback
from dataclasses import dataclass

from prompt_toolkit import PromptSession
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.patch_stdout import patch_stdout

from app.agent.agent import prepend_system_prompt, run_agent
from app.agent.conversations import add_conversation, get_user_conversations, remove_conversation
from app.config import load_config
from app.integrations import openai


@dataclass
class ChatContext:
    user_id: int
    conversation_id: str | None
    model: openai.SupportedModels
    prompt_session: PromptSession


def create_context() -> ChatContext:
    config = load_config()
    kb = KeyBindings()

    @kb.add('enter')
    def _(event):
        # Shift+Enter inserts a newline, Enter submits
        if getattr(event.key_processor, 'shift_pressed', False):
            event.app.current_buffer.insert_text('\n')
        else:
            event.app.current_buffer.validate_and_handle()

    return ChatContext(
        user_id=config["intervals_athlete_id"],
        conversation_id=None,
        model=openai.SupportedModels.GPT_4_1_MINI,
        prompt_session=PromptSession(multiline=True, key_bindings=kb),
    )


async def start_new_chat(ctx: ChatContext) -> None:
    ctx.conversation_id = await openai.create_conversation()
    await prepend_system_prompt(ctx.conversation_id)
    add_conversation(ctx.conversation_id, ctx.user_id)
    print(f"\n🆕 Started new chat")
    print("-" * 50)


async def list_chats(ctx: ChatContext) -> list[dict] | None:
    conversations = get_user_conversations(ctx.user_id)
    if not conversations:
        print("\n📭 No existing conversations found.")
        return None

    print("\n📚 Your Conversations:")
    print("-" * 50)
    for i, conv in enumerate(conversations[:10], 1):
        print(f"{i}. {conv['title']} (ID: {conv['id'][:8]}...)")

    return conversations


async def select_or_create_chat(ctx: ChatContext) -> None:
    while True:
        conversations = await list_chats(ctx)
        if not conversations:
            await start_new_chat(ctx)
            return

        print("\n0. Start new conversation")
        print("-" * 50)

        choice = input("\n📝 Select conversation (0 for new): ").strip()

        try:
            choice_num = int(choice)
        except ValueError:
            print("Invalid input. Enter a number")
            continue

        if choice_num == 0:
            await start_new_chat(ctx)
            return
        if 1 <= choice_num <= len(conversations):
            ctx.conversation_id = conversations[choice_num - 1]["id"]
            print(f"\n✅ Resumed conversation: {conversations[choice_num - 1]['title']}")
            print("-" * 50)
            await print_conversation_history(ctx)
            return

        print("Invalid choice. Try again.")


async def send_message(ctx: ChatContext, user_input: str) -> str:
    if not ctx.conversation_id:
        await start_new_chat(ctx)

    full_response = ""
    tool_info: list[str] = []

    async for event_data in run_agent(
        user_id=ctx.user_id,
        conversation_id=ctx.conversation_id,
        user_message=user_input,
        model=ctx.model,
    ):
        if "event: token" in event_data:
            lines = event_data.strip().split('\n')
            for line in lines:
                if line.startswith("data: "):
                    data = json.loads(line[6:])
                    if 'delta' in data:
                        print(data['delta'], end='', flush=True)
                        full_response += data['delta']

        elif "event: tool_call" in event_data:
            lines = event_data.strip().split('\n')
            for line in lines:
                if line.startswith("data: "):
                    data = json.loads(line[6:])
                    if 'tool_call' in data:
                        tool = data['tool_call']
                        tool_info.append(f"🔧 Calling {tool['name']}")
                        print(f"🔧 Calling {tool['name']}")

        elif "event: tool_result" in event_data:
            lines = event_data.strip().split('\n')
            for line in lines:
                if line.startswith("data: "):
                    data = json.loads(line[6:])
                    if 'tool_result' in data:
                        tool_result = data['tool_result']
                        tool_info.append("✓")
                        print(f"🔧 Tool result received: {tool_result}")

        elif "event: final" in event_data:
            lines = event_data.strip().split('\n')
            for line in lines:
                if line.startswith("data: "):
                    data = json.loads(line[6:])
                    if 'message' in data and not full_response:
                        full_response = data['message']
                        print(full_response, end='', flush=True)

        elif "event: error" in event_data:
            lines = event_data.strip().split('\n')
            for line in lines:
                if line.startswith("data: "):
                    data = json.loads(line[6:])
                    error_msg = data.get('message', 'An error occurred')
                    print(f"\n❌ Error: {error_msg}")
                    return f"Error: {error_msg}"

    if tool_info:
        print("\n" + " ".join(tool_info))

    return full_response


async def print_conversation_history(ctx: ChatContext, limit: int = 20) -> None:
    try:
        items = await openai.get_messages(ctx.conversation_id)
    except Exception as e:
        print(f"(Couldn't load history: {e})")
        return

    if not items:
        print("(No history)")
        return

    to_show = list(reversed(items[-limit:]))

    def extract_text(content) -> str:
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts: list[str] = []
            for part in content:
                if isinstance(part, dict):
                    t = part.get("type")
                    if t in ("input_text", "output_text"):
                        parts.append(part.get("text", ""))
            return "".join(parts).strip()
        return ""

    print("\n🕑 History:")
    for item in to_show:
        data = item.to_dict() if hasattr(item, "to_dict") else item
        t = data.get("type")
        if t == "message":
            role = data.get("role", "assistant").capitalize()
            text = extract_text(data.get("content"))
            if text:
                print(f"{role}: {text}")
        elif t == "function_call":
            name = data.get("name", "tool")
            print(f"Tool call → {name}")
        elif t == "function_call_output":
            print("Tool result ✓")


async def clear_chat(ctx: ChatContext) -> None:
    await openai.delete_conversation(ctx.conversation_id)
    remove_conversation(ctx.conversation_id)
    ctx.conversation_id = None
    await select_or_create_chat(ctx)


async def get_multiline_input(prompt_session: PromptSession) -> str | None:
    try:
        with patch_stdout():
            result = await prompt_session.prompt_async(
                "\n👤 You: ",
                multiline=True
            )
            return result
    except (EOFError, KeyboardInterrupt):
        return None


async def run_interactive() -> None:
    ctx = create_context()
    await select_or_create_chat(ctx)

    try:
        while True:
            try:
                user_input = await get_multiline_input(ctx.prompt_session)
                if user_input is None:
                    print("\n👋 Goodbye!")
                    break

                if user_input.lower() in ['exit', 'quit']:
                    print("\n👋 Goodbye!")
                    break

                if user_input.lower() == 'clear':
                    await clear_chat(ctx)
                    continue

                if user_input.lower() == 'list':
                    await select_or_create_chat(ctx)
                    continue

                if not user_input.strip():
                    continue

                print("\n🤖 Assistant: ", end="", flush=True)
                await send_message(ctx, user_input)

            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
                traceback.print_exc()

    finally:
        if ctx.conversation_id:
            print(f"\nConversation ended")
