from agents import Agent
import json
from pydantic import BaseModel, Field
from model import deepseek_model

# How many web searches the planner should come up with
NO_OF_SEARCHES = 3

# The shape of ONE planned search: what to search and why
class WebSearchItem(BaseModel):
    reason: str = Field(description="Why this search helps answer the question.")
    query: str = Field(description="The search term to use.")

# The shape of the whole plan: a list of searches.
# main.py uses this to turn the planner's JSON text into a Python object.
class WebSearchPlan(BaseModel):
    searches: list[WebSearchItem] = Field(description="The searches to perform.")

# Generate the JSON schema from the class, as text to paste into the instructions
# (DeepSeek doesn't support output_type, so we ask for the JSON in the prompt instead)
schema = json.dumps(WebSearchPlan.model_json_schema())

# Step 1 agent: turns the user's question into a list of searches. No tools, just thinking.
planner_agent = Agent(
    name= "planner agent",
    instructions=(
        f"You are a research planner. Given a question, come up with {NO_OF_SEARCHES} "
        "web searches that together would answer it best.\n"
        "If the user answered clarifying questions, use their answers to make the searches specific.\n"
        f"Respond ONLY with JSON matching this schema, no markdown fences, no extra text:\n{schema}"
    ),
    model=deepseek_model,
)