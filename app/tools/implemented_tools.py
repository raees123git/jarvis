import re
from collections.abc import Callable
from typing import Any


_IMPLEMENTED_TOOLS: dict[str, Callable[..., Any]] = {}
_TOOL_NAME_PATTERN = re.compile(r"[a-z][a-z0-9_]*")


def register_implemented_tool(
    function: Callable[..., Any],
) -> Callable[..., Any]:
    """Register a hand-written Python tool implementation for approval."""
    name = function.__name__
    if not _TOOL_NAME_PATTERN.fullmatch(name):
        raise ValueError(f"Invalid implemented tool name: {name}")
    if name in _IMPLEMENTED_TOOLS:
        raise ValueError(f"Tool implementation already registered: {name}")

    _IMPLEMENTED_TOOLS[name] = function
    print(f"[TOOLS] Registered implementation: {name}")
    return function


def get_implemented_tools() -> dict[str, Callable[..., Any]]:
    return dict(_IMPLEMENTED_TOOLS)
