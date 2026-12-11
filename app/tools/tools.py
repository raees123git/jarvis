from app.tools.agent_saver import agent_saver
from app.tools.list_agents import list_agents
from app.tools.agent_content import agent_content
from app.tools.knowledge import read_knowledge_base
from app.tools.load_skill import load_skill
from app.tools.web_search import web_search


tools_list = [
    list_agents,
    agent_saver,
    agent_content,
    read_knowledge_base,
    web_search,
    load_skill,
]