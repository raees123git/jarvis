from config import AGENTS_DIR
from pathlib import Path
import re




def agent_saver(name: str, content: str) -> str:
    """
    This takes name and instructions and save the agent as a markdown file in the AGENTS_DIR. The name should be a clean kebab-case filename ending in .md (e.g., "calculator-tool.md"). The instructions should be a detailed description of the agent's purpose, capabilities, accepted arguments, expected output, and usage examples.
    """

    if not name.endswith(".md"):
        name += ".md"

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*\.md", name):
        return "Error: Invalid agent filename."

    if not content.strip():
        return "Error: Agent instructions cannot be empty."

    agents_dir = Path(AGENTS_DIR)
    agents_dir.mkdir(parents=True, exist_ok=True)

    filepath = agents_dir / name

    try:
        with filepath.open("x", encoding="utf-8") as file:
            file.write(content)
    except FileExistsError:
        return f"Error: Agent '{name}' already exists."

    print(f"[SAVED] {filepath}")

    return f"Agent '{name}' successfully saved."