from pathlib import Path

WIKI_DIR = (
    Path(__file__).resolve().parents[2] / "knowledge-base" / "vault"
)

def read_knowledge_base(page_name: str = "index") -> str:
    """
    Reads a Markdown page from the company knowledge base.

    Start with the 'index' page to discover available topics.
    Pages contain links to other pages using [[page_name]] syntax.
    Follow relevant links by calling this tool again.

    Args:
        page_name: Name of the Markdown page to read.
                   Examples: 'index', 'Products', 'Vyzno'.

    Returns:
        The Markdown content of the requested page.
    """

    if not page_name.endswith(".md"):
        page_name += ".md"

    file_path = (WIKI_DIR / page_name).resolve()

    if not file_path.is_relative_to(WIKI_DIR.resolve()):
        return "Error: Invalid page path."

    if not file_path.is_file():
        return f"Error: Page '{page_name}' not found."

    print(f"[KNOWLEDGE] Reading: {page_name}")

    return file_path.read_text(encoding="utf-8")