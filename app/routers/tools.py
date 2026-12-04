from fastapi import APIRouter, HTTPException

from app.schemas.tool_requests import (
    ToolRequestItem,
    ToolRequestListResponse,
    ToolRequestStatusUpdate,
)
from app.services.tool_request_registry import (
    approve_tool_request,
    get_tool_request,
    list_tool_requests,
)
from app.tools.implemented_tools import get_implemented_tools


router = APIRouter(prefix="/v1/tools", tags=["tools"])


def _response_item(record: dict[str, object]) -> ToolRequestItem:
    implementations = get_implemented_tools()
    tool_name = str(record["tool_name"])
    return ToolRequestItem(
        **record,
        implementation_available=tool_name in implementations,
    )


@router.get("", response_model=ToolRequestListResponse)
def get_tools() -> ToolRequestListResponse:
    return ToolRequestListResponse(
        items=[_response_item(record) for record in list_tool_requests()]
    )


@router.patch("/{tool_request_id}", response_model=ToolRequestItem)
def mark_tool_implemented(
    tool_request_id: str,
    request: ToolRequestStatusUpdate,
) -> ToolRequestItem:
    record = get_tool_request(tool_request_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Tool request not found.")

    tool_name = str(record["tool_name"])
    if tool_name not in get_implemented_tools():
        raise HTTPException(
            status_code=409,
            detail=(
                f"No Python implementation named '{tool_name}' is registered. "
                "Implement and register it in Jarvis before approving."
            ),
        )

    approved_record = approve_tool_request(tool_request_id)
    if approved_record is None:
        raise HTTPException(status_code=404, detail="Tool request not found.")

    return _response_item(approved_record)
