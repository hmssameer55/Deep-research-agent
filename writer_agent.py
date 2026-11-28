from agents import Agent
from model import deepseek_model

# Final agent: the manager hands off to it. A handoff passes the whole conversation
# (question, plan, all search summaries), so it sees everything without main.py's help.
writer_agent = Agent(
    name="Writer Agent",
    instructions=(
        "You are a senior researcher writing a report. "
        "You will be given the original question and summaries from several web searches. "
        "First plan an outline, then write a detailed report in markdown. "
        "Aim for 50-300 words. Only use facts from the summaries."
    ),
    model=deepseek_model,
    handoff_description="Writes the final markdown report once all searches are done.",
)