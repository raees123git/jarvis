import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from app.schemas.tool_requests import ToolRequestSubmission


TOOL_REQUESTS_DB = (
    Path(__file__).resolve().parents[2] / ".state" / "tool_requests.sqlite3"
)


@contextmanager
def _database() -> Iterator[sqlite3.Connection]:
    TOOL_REQUESTS_DB.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(TOOL_REQUESTS_DB, timeout=10)
    connection.row_factory = sqlite3.Row

    try:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tool_requests (
                    id TEXT PRIMARY KEY,
                    tool_name TEXT NOT NULL UNIQUE,
                    summary TEXT NOT NULL,
                    purpose TEXT NOT NULL,
                    description TEXT NOT NULL,
                    input_schema_json TEXT NOT NULL,
                    output_schema_json TEXT NOT NULL,
                    side_effects TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending'
                        CHECK (status IN ('pending', 'approved')),
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            yield connection
    finally:
        connection.close()


def _record(row: sqlite3.Row) -> dict[str, object]:
    return {
        "id": row["id"],
        "tool_name": row["tool_name"],
        "summary": row["summary"],
        "purpose": row["purpose"],
        "description": row["description"],
        "input_schema": json.loads(row["input_schema_json"]),
        "output_schema": json.loads(row["output_schema_json"]),
        "side_effects": row["side_effects"],
        "status": row["status"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def create_tool_request(
    request: ToolRequestSubmission,
) -> tuple[dict[str, object], bool]:
    now = datetime.now(timezone.utc).isoformat()
    request_id = str(uuid.uuid4())

    with _database() as connection:
        cursor = connection.execute(
            """
            INSERT OR IGNORE INTO tool_requests (
                id, tool_name, summary, purpose, description,
                input_schema_json, output_schema_json, side_effects,
                status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
            """,
            (
                request_id,
                request.tool_name,
                request.summary,
                request.purpose,
                request.description,
                request.input_schema_json,
                request.output_schema_json,
                request.side_effects,
                now,
                now,
            ),
        )
        row = connection.execute(
            "SELECT * FROM tool_requests WHERE tool_name = ?",
            (request.tool_name,),
        ).fetchone()
        if row is None:
            raise RuntimeError("Tool request was not persisted.")

        return _record(row), cursor.rowcount == 1


def list_tool_requests() -> list[dict[str, object]]:
    with _database() as connection:
        rows = connection.execute(
            """
            SELECT * FROM tool_requests
            ORDER BY
                CASE status WHEN 'pending' THEN 0 ELSE 1 END,
                created_at DESC
            """
        ).fetchall()
        return [_record(row) for row in rows]


def get_tool_request(tool_request_id: str) -> dict[str, object] | None:
    with _database() as connection:
        row = connection.execute(
            "SELECT * FROM tool_requests WHERE id = ?",
            (tool_request_id,),
        ).fetchone()
        return _record(row) if row is not None else None


def approve_tool_request(tool_request_id: str) -> dict[str, object] | None:
    now = datetime.now(timezone.utc).isoformat()
    with _database() as connection:
        connection.execute(
            """
            UPDATE tool_requests
            SET status = 'approved', updated_at = ?
            WHERE id = ?
            """,
            (now, tool_request_id),
        )
        row = connection.execute(
            "SELECT * FROM tool_requests WHERE id = ?",
            (tool_request_id,),
        ).fetchone()
        return _record(row) if row is not None else None


def approved_tool_names() -> set[str]:
    with _database() as connection:
        rows = connection.execute(
            "SELECT tool_name FROM tool_requests WHERE status = 'approved'"
        ).fetchall()
        return {row["tool_name"] for row in rows}
