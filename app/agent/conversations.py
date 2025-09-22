"""Local conversation storage management."""
import json
import os
from pathlib import Path
from typing import Any


CONVERSATIONS_FILE = Path.home() / ".icu-coach" / "conversations.json"


def _ensure_dir():
    CONVERSATIONS_FILE.parent.mkdir(exist_ok=True)


def load_conversations() -> dict[str, Any]:
    if not CONVERSATIONS_FILE.exists():
        return {}

    try:
        with open(CONVERSATIONS_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def save_conversations(conversations: dict[str, Any]):
    _ensure_dir()

    try:
        with open(CONVERSATIONS_FILE, 'w') as f:
            json.dump(conversations, f, indent=2)
    except IOError:
        pass


def add_conversation(conversation_id: str, user_id: int, title: str = "New Chat"):
    conversations = load_conversations()
    conversations[conversation_id] = {
        "user_id": user_id,
        "title": title
    }
    save_conversations(conversations)


def get_user_conversations(user_id: int) -> list[dict]:
    conversations = load_conversations()
    user_convs = []

    for conv_id, data in conversations.items():
        if data.get("user_id") == user_id:
            user_convs.append({
                "id": conv_id,
                "title": data.get("title", "New Chat")
            })

    return user_convs


def remove_conversation(conversation_id: str):
    conversations = load_conversations()
    if conversation_id in conversations:
        del conversations[conversation_id]
        save_conversations(conversations)