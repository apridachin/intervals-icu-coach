import json
import logging

from app.db.connect import get_cursor
from app.agent.models import (
    Role,
    Chat,
    ChatRun,
    RunStatus,
    Message,
    MessageContent,
    Text,
    ToolCall,
    ToolResponse,
)

logger = logging.getLogger(__name__)


async def insert_chat(user_id: int, board_id: int | None = None) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO chats (user_id, board_id)
            VALUES (?, ?)
            """,
            (user_id, board_id),
        )
        return cursor.lastrowid


async def get_chat(user_id: int, chat_id: int) -> Chat | None:
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT id, user_id, board_id, created_at
            FROM chats
            WHERE id = ?
            AND user_id = ?
            """,
            (chat_id, user_id),
        )
        row = cursor.fetchone()
        return Chat(**row) if row else None


async def update_chat(
    user_id: int, chat_id: int, board_id: int | None = None
) -> bool:
    with get_cursor() as cursor:
        cursor.execute(
            """
            UPDATE chats
            SET board_id = ?
            WHERE id = ? AND user_id = ?
            """,
            (board_id, chat_id, user_id),
        )
        return cursor.rowcount > 0


async def delete_chat(user_id: int, chat_id: int) -> bool:
    with get_cursor() as cursor:
        cursor.execute(
            """
            DELETE FROM chats
            WHERE id = ? AND user_id = ?
            """,
            (chat_id, user_id),
        )
        return cursor.rowcount > 0


async def select_chats(
    *, user_id: int, chat_id: int | None = None, board_id: int | None = None
) -> list[Chat]:
    filters: list[str] = ["user_id = ?"]
    params: list[object] = [user_id]
    if chat_id is not None:
        filters.append("id = ?")
        params.append(chat_id)
    if board_id is not None:
        filters.append("board_id = ?")
        params.append(board_id)

    where_clause = ("WHERE " + " AND ".join(filters)) if filters else ""

    with get_cursor() as cursor:
        cursor.execute(
            f"""
            SELECT id, user_id, board_id, created_at
            FROM chats
            {where_clause}
            ORDER BY created_at DESC
            """,
            tuple(params),
        )
        rows = cursor.fetchall()
        return [Chat(**r) for r in rows]


async def insert_message(
    chat_id: int,
    role: Role,
    content: MessageContent,
) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO chat_messages (chat_id, role, content)
            VALUES (?, ?, ?)
            """,
            (chat_id, role, json.dumps(content.model_dump(mode="json"))),
        )
        return cursor.lastrowid


async def insert_tool_call(
    chat_id: int,
    tool_call: ToolCall,
    tool_response: ToolResponse,
) -> tuple[int, int]:
    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO chat_messages (chat_id, role, content)
            VALUES (?, ?, ?)
            """,
            (chat_id, Role.TOOL, json.dumps(tool_call.model_dump(mode="json"))),
        )
        call_msg_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO chat_messages (chat_id, role, content)
            VALUES (?, ?, ?)
            """,
            (chat_id, Role.TOOL, json.dumps(tool_response.model_dump(mode="json"))),
        )
        response_msg_id = cursor.lastrowid

        return call_msg_id, response_msg_id


async def update_message(
    message_id: int,
    content: MessageContent,
) -> bool:
    with get_cursor() as cursor:
        cursor.execute(
            """
            UPDATE chat_messages
            SET content = ?
            WHERE id = ?
            """,
            (json.dumps(content.model_dump(mode="json")), message_id),
        )
        return cursor.rowcount > 0


async def get_message(message_id: int) -> Message | None:
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT id, chat_id, role, content, created_at
            FROM chat_messages
            WHERE id = ?
            """,
            (message_id,),
        )
        row = cursor.fetchone()
        if row:
            parsed_content = _parse_message_content(row["role"], json.loads(row["content"]))
            return Message(
                id=row["id"],
                chat_id=row["chat_id"],
                role=row["role"],
                content=parsed_content,
                created_at=row["created_at"],
            )
        return None


async def list_messages(
    chat_id: int,
    *,
    limit: int | None = None,
    before: int | None = None,
    roles: list[Role] | None = None,
) -> tuple[list[Message], int]:
    with get_cursor() as cursor:
        roles = roles or list(Role)
        role_placeholders = ",".join(["?"] * len(roles))
        where_clause = f"WHERE chat_id = ? AND role IN ({role_placeholders})"
        params: list = [chat_id] + [role.value for role in roles]

        cursor.execute(
            f"""
            SELECT COUNT(*) as total
            FROM chat_messages
            {where_clause}
            """,
            tuple(params),
        )
        total_count = cursor.fetchone()["total"]

        if before:
            where_clause += (
                " AND created_at < (SELECT created_at FROM chat_messages WHERE id = ?)"
            )
            params.append(before)

        if limit:
            # Need subquery for proper ordering when limiting
            params.append(limit)

            query = f"""
                SELECT * FROM (
                    SELECT id, chat_id, role, content, created_at
                    FROM chat_messages
                    {where_clause}
                    ORDER BY created_at DESC
                    LIMIT ?
                ) sub ORDER BY created_at ASC
                """
        else:
            # Simple query when getting all messages
            query = f"""
                SELECT id, chat_id, role, content, created_at
                FROM chat_messages
                {where_clause}
                ORDER BY created_at ASC
                """

        cursor.execute(query, tuple(params))

        rows = cursor.fetchall()
        messages = []
        for row in rows:
            parsed_content = _parse_message_content(row["role"], json.loads(row["content"]))
            messages.append(
                Message(
                    id=row["id"],
                    chat_id=row["chat_id"],
                    role=row["role"],
                    content=parsed_content,
                    created_at=row["created_at"],
                )
            )

        return messages, total_count


def _parse_message_content(role: Role, content: dict) -> MessageContent:
    parsed_content: MessageContent
    if role == Role.USER or role == Role.ASSISTANT:
        parsed_content = Text(**content)
    elif role == Role.TOOL and "arguments" in content:
        parsed_content = ToolCall(**content)
    elif role == Role.TOOL and "output" in content:
        parsed_content = ToolResponse(**content)
    else:
        raise ValueError(f"Unknown content type: {content}")

    return parsed_content


async def get_active_run(chat_id: int) -> ChatRun | None:
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT id, chat_id, started_at AS created_at, model, status
            FROM chat_runs
            WHERE chat_id = ? AND status = 'running'
            ORDER BY started_at DESC
            LIMIT 1
            """,
            (chat_id,),
        )
        row = cursor.fetchone()
        if row:
            return ChatRun(**row)
        return None


async def insert_run(chat_id: int, *, model: str | None = None) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO chat_runs (chat_id, model)
            VALUES (?, ?)
            """,
            (chat_id, model),
        )
        return cursor.lastrowid


async def request_cancel_run(run_id: int) -> None:
    with get_cursor() as cursor:
        cursor.execute(
            """
            UPDATE chat_runs SET status = 'canceled' WHERE id = ?
            """,
            (run_id,),
        )


async def is_cancel_requested(run_id: int) -> bool:
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT status FROM chat_runs WHERE id = ?
            """,
            (run_id,),
        )
        row = cursor.fetchone()
        return bool(row and row["status"] == "canceled")


async def finish_run(
    run_id: int,
    *,
    status: RunStatus,
    step_count: int,
    responses: list[dict],
) -> None:
    with get_cursor() as cursor:
        cursor.execute(
            """
            UPDATE chat_runs
            SET status = ?,
                step_count = ?,
                responses = ?,
                finished_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (status, step_count, json.dumps(responses), run_id),
        )
