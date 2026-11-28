from tools import web_search
from agents import Agent
from model import deepseek_model

# Step 2 agent: searches the web for one term and summarises what it found.
# The only agent with a tool - it needs fresh facts the LLM doesn't know.
search_agent = Agent(
        name="Search Agent",
    instructions=(
        "You are a research assistant. Use the web_search tool for the given term, "
        "then write a concise 2-3 paragraph summary (under 300 words) of the results. "
        "Capture the main points only, no fluff."
    ),
    #     instructions=(
    #     "You are a research assistant who answers quetsions in 1 line"
    # ),
    model=deepseek_model,
    tools=[web_search]
)