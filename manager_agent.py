from agents import Agent
from clarify_agent import clarify_agent
from model import deepseek_model
from planner_agent import planner_agent
from search_agent import search_agent
from tools import ask_user
from writer_agent import writer_agent


planner_tool = planner_agent.as_tool(
    tool_name="plan_searches",
    tool_description ="Plans web searches. Pass the research question and the user's clarifications. "
"Returns a JSON plan with a list of search queries.",
)

search_tool = search_agent.as_tool(
    tool_name="search_web",
    tool_description ="Searches the web for ONE query and returns a short summary of the results.",
)

clarifier_tool = clarify_agent.as_tool(
    tool_name = "clarifying_questions",
    tool_description = "Writes 3 clarifying questions for a research question. "
    "Returns JSON with a list of questions. Does NOT ask the user - use ask_user for that."
)


manager_agent = Agent(
    name="manager agent",
    instructions=(
    "You are a research manager. You coordinate a team; you don't search or write yourself.\n"
    "You will be given the user's research question.\n"
    "Follow these steps in order:\n"
    "1. Call clarifying_questions with the question. It returns JSON with a list of questions.\n"
    "2. Call ask_user once for EACH of those questions, one at a time, to get the user's answers.\n"
    "3. Call the plan_searches tool with the question and the user's answers. "
    "It returns a JSON plan with a list of searches.\n"
    "4. Call the search_web tool once for EVERY search in the plan, passing that search's query. "
    "Call them all together in one turn if you can.\n"
    "5. When all searches are done, hand off to the Writer Agent to write the final report.\n"
    "Never write the report yourself. Always hand off to the Writer Agent at the end."
),
    model=deepseek_model,
    tools=[planner_tool, search_tool, ask_user, clarifier_tool],
    handoffs=[writer_agent]
)

# Web version of the manager. A web run can't pause for input() like the terminal can,
# so the web page asks the clarifying questions FIRST and passes the answers in.
# This copy (clone) skips the clarify + ask_user steps and has only the plan/search tools.
web_manager_agent = manager_agent.clone(
    name="web manager agent",
    instructions=(
        "You are a research manager. You coordinate a team; you don't search or write yourself.\n"
        "You will be given the user's research question and their answers to clarifying questions.\n"
        "Follow these steps in order:\n"
        "1. Call the plan_searches tool with the question and the user's answers. "
        "It returns a JSON plan with a list of searches.\n"
        "2. Call the search_web tool once for EVERY search in the plan, passing that search's query. "
        "Call them all together in one turn if you can.\n"
        "3. When all searches are done, hand off to the Writer Agent to write the final report.\n"
        "Never write the report yourself. Always hand off to the Writer Agent at the end."
    ),
    tools=[planner_tool, search_tool],
)
