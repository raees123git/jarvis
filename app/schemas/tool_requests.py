from typing import Any, Literal

from pydantic import BaseModel, Field


class ToolRequestSubmission(BaseModel):
    tool_name: str = Field(
        min_length=1,
        max_length=64,
        pattern=r"^[a-z][a-z0-9_]*$",
    )
    summary: str = Field(min_length=1, max_length=160)
    purpose: str = Field(min_length=1, max_length=1000)
    description: str = Field(min_length=1, max_length=4000)
    input_schema_json: str = Field(min_length=2, max_length=12000)
    output_schema_json: str = Field(min_length=2, max_length=12000)
    side_effects: str = Field(default="None declared", max_length=2000)


class ToolRequestItem(BaseModel):
    id: str
    tool_name: str
    summary: str
    purpose: str
    description: str
    input_schema: dict[str, Any]
    output_schema: dict[str, Any]
    side_effects: str
    status: Literal["pending", "approved"]
    created_at: str
    updated_at: str
    implementation_available: bool


class ToolRequestListResponse(BaseModel):
    items: list[ToolRequestItem]


class ToolRequestStatusUpdate(BaseModel):
    status: Literal["approved"]
