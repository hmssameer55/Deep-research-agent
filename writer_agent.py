from agents import Agent
from model import deepseek_model

# Step 3 agent: turns the search summaries into one markdown report. No tools.
# It only knows what main.py passes in - agents don't share memory.
writer_agent = Agent(
    name="Writer Agent",
    instructions=(
        "You are a senior researcher writing a report. "
        "You will be given the original question and summaries from several web searches. "
        "First plan an outline, then write a detailed report in markdown. "
        "Aim for 100-3000 words. Only use facts from the summaries."
    ),
    model=deepseek_model,
)