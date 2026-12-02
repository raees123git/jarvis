from app.core.config import AGENTS_DIR


def list_agents() -> list[str]:
    """List all currently available agents saved in the agents folder. This agents perform funcitons for you"""
    print("Listing all available agents...")

    agents = sorted(path.name for path in AGENTS_DIR.glob("*.md"))

    if agents:
        print("Following agents are found:")
        for agent in agents:
            print(f"- {agent}")
    else:
        print("No agent found.")

    return agents
