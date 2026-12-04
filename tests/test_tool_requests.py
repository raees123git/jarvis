import tempfile
import unittest
import uuid
from pathlib import Path

from fastapi import HTTPException

import app.services.tool_request_registry as registry
from app.routers.tools import mark_tool_implemented
from app.schemas.tool_requests import ToolRequestStatusUpdate, ToolRequestSubmission
from app.services.tool_request_registry import create_tool_request, list_tool_requests
from app.tools.implemented_tools import register_implemented_tool
from app.tools.tools import get_tools_list


class ToolRequestTests(unittest.TestCase):
    def setUp(self) -> None:
        self._original_database = registry.TOOL_REQUESTS_DB
        self._temporary_directory = tempfile.TemporaryDirectory()
        registry.TOOL_REQUESTS_DB = (
            Path(self._temporary_directory.name) / "tool_requests.sqlite3"
        )

    def tearDown(self) -> None:
        registry.TOOL_REQUESTS_DB = self._original_database
        self._temporary_directory.cleanup()

    def _create_request(self, tool_name: str):
        return create_tool_request(
            ToolRequestSubmission(
                tool_name=tool_name,
                summary="Test capability",
                purpose="Test the tool request lifecycle.",
                description="Return the provided value.",
                input_schema_json=(
                    '{"type":"object","properties":{"value":{"type":"string"}},'
                    '"required":["value"]}'
                ),
                output_schema_json=(
                    '{"type":"object","properties":{"result":{"type":"string"}}}'
                ),
            )
        )

    def test_duplicate_tool_requests_are_not_created(self) -> None:
        name = f"test_tool_{uuid.uuid4().hex}"
        first_record, first_created = self._create_request(name)
        duplicate_record, duplicate_created = self._create_request(name)

        self.assertTrue(first_created)
        self.assertFalse(duplicate_created)
        self.assertEqual(first_record["id"], duplicate_record["id"])
        self.assertEqual(len(list_tool_requests()), 1)

    def test_request_cannot_be_approved_without_implementation(self) -> None:
        name = f"test_tool_{uuid.uuid4().hex}"
        record, _ = self._create_request(name)

        with self.assertRaises(HTTPException) as raised:
            mark_tool_implemented(
                str(record["id"]),
                ToolRequestStatusUpdate(status="approved"),
            )

        self.assertEqual(raised.exception.status_code, 409)
        self.assertEqual(list_tool_requests()[0]["status"], "pending")

    def test_approved_implementation_is_added_to_chat_tools(self) -> None:
        name = f"test_tool_{uuid.uuid4().hex}"
        record, _ = self._create_request(name)

        def implementation(value: str) -> dict[str, str]:
            return {"result": value}

        implementation.__name__ = name
        register_implemented_tool(implementation)

        self.assertFalse(
            any(tool.__name__ == name for tool in get_tools_list())
        )

        approved = mark_tool_implemented(
            str(record["id"]),
            ToolRequestStatusUpdate(status="approved"),
        )

        self.assertEqual(approved.status, "approved")
        self.assertTrue(approved.implementation_available)
        self.assertTrue(any(tool.__name__ == name for tool in get_tools_list()))


if __name__ == "__main__":
    unittest.main()
