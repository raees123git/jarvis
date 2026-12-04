from app.tools.agent_saver import agent_saver
from app.tools.list_agents import list_agents
from app.tools.agent_content import agent_content
from app.tools.knowledge import read_knowledge_base
from app.tools.implemented_tools import get_implemented_tools
from app.tools.request_tool import request_tool
from app.tools.skills import load_skill
from app.tools.web_search import web_search
from app.services.tool_request_registry import approved_tool_names


core_tools = [
    list_agents,
    agent_saver,
    agent_content,
    read_knowledge_base,
    web_search,
    load_skill,
    request_tool,
]


def get_tools_list():
    implementations = get_implemented_tools()
    approved_names = approved_tool_names()
    core_names = {tool.__name__ for tool in core_tools}
    collisions = core_names.intersection(implementations)
    if collisions:
        names = ", ".join(sorted(collisions))
        raise ValueError(f"Implemented tools conflict with core tools: {names}")

    return core_tools + [
        implementations[name]
        for name in sorted(approved_names)
        if name in implementations
    ]


tools_list = core_tools