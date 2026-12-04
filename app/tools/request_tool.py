import json
from json import JSONDecodeError

from pydantic import ValidationError

from app.schemas.tool_requests import ToolRequestSubmission
from app.services.tool_request_registry import create_tool_request


def _parse_schema(schema_json: str, field_name: str) -> dict[str, object]:
    try:
        schema = json.loads(schema_json)
    except JSONDecodeError as error:
        raise ValueError(
            f"{field_name} must contain valid JSON: {error.msg}"
        ) from error

    if not isinstance(schema, dict):
        raise ValueError(f"{field_name} must be a JSON Schema object.")
    return schema


def request_tool(
    tool_name: str,
    summary: str,
    purpose: str,
    description: str,
    input_schema_json: str,
    output_schema_json: str,
    side_effects: str = "None declared",
) -> str:
    """Create a pending request for a capability that no available tool provides.

    This records a specification for human implementation; it does not create,
    approve, or execute code.

    Args:
        tool_name: A unique snake_case name that the Python implementation will use.
        summary: A short label for the tools list.
        purpose: Why the tool is needed for the user's task.
        description: What it must do, including important behavior and errors.
        input_schema_json: JSON Schema object describing the tool arguments.
        output_schema_json: JSON Schema object describing the expected result.
        side_effects: External actions, permissions, and confirmation needs.
    """
    input_schema = _parse_schema(input_schema_json, "input_schema_json")
    if input_schema.get("type") != "object":
        return "Error: input_schema_json must describe an object."
    _parse_schema(output_schema_json, "output_schema_json")

    try:
        request = ToolRequestSubmission(
            tool_name=tool_name,
            summary=summary,
            purpose=purpose,
            description=description,
            input_schema_json=input_schema_json,
            output_schema_json=output_schema_json,
            side_effects=side_effects,
        )
    except ValidationError as error:
        return f"Error: Invalid tool request: {error}"

    record, created = create_tool_request(request)
    status = str(record["status"])
    if created:
        print(f"[TOOL REQUEST] Added pending request: {tool_name}")
        return (
            f"Tool request '{tool_name}' was added as pending "
            f"(id: {record['id']}). It is not implemented or available yet."
        )

    print(f"[TOOL REQUEST] Existing request found: {tool_name} ({status})")
    return (
        f"A request for '{tool_name}' already exists with status '{status}' "
        f"(id: {record['id']}). Do not create a duplicate."
    )
