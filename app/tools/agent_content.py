from app.core.config import AGENTS_DIR


def agent_content(agent_filename: str) -> str:
    """Read the Markdown instructions of an existing agent."""

    agents_dir = AGENTS_DIR.resolve()

    filepath = (agents_dir / agent_filename).resolve()

    if not filepath.is_relative_to(agents_dir):
        return "Error: Invalid agent path."

    if filepath.suffix != ".md":
        return "Error: Agent must be a Markdown file."

    if not filepath.is_file():
        return f"Error: Agent '{agent_filename}' not found."

    print(f"[AGENT] Reading: {agent_filename}")

    content = filepath.read_text(encoding="utf-8")

    # print(f"[AGENT] Loaded agent content: {content}")

    return content