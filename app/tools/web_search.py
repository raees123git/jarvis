from app.clients.tavily_client import client

def web_search(query: str):
    """
    Perform a web search using the Tavily API.

    Args:
        query (str): The search query.

    Returns:
        dict: The search results.
    """
    print("===============================================")
    print(f"[WEB SEARCH] Searching for: {query}")
    results = client.search(query=query)
    print(f"results: {results}")
    print("hello world")
    print("===============================================")
    return results