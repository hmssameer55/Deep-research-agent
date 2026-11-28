from agents import function_tool
from ddgs import DDGS

# A plain Python function turned into a tool the LLM can call.
# The docstring becomes the tool's description; `query: str` becomes its input schema.
@function_tool
def web_search(query: str) -> str:
    """Search the web and return the top results for a query."""
    # Ask DuckDuckGo for the top 5 results (each has a title, link and snippet)
    results = DDGS().text(query, max_results=5)
    # Turn the results into one text block - this is what the LLM gets back
    return "\n\n".join(f"{r['title']}\n{r['href']}\n{r['body']}" for r in results)


@function_tool
def ask_user(question: str) -> str:
    """Ask the human user a clarifying question and return their answer."""
    print(question)
    return input("> ")    