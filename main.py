import asyncio
from agents import Runner, trace
from planner_agent import planner_agent, WebSearchPlan
from search_agent import search_agent
from writer_agent import writer_agent


# The orchestrator: runs plan -> search -> write in order
# and passes each step's output into the next one.
async def main():
    # The research question we want answered
    question = "Why was Microsoft down for 12 hours this week?"

    # Group every agent run below into one trace on platform.openai.com/traces
    with trace("Deep Research - step 5"):

        # 1. Plan: ask the planner which searches to run
        print("Planning searches...")
        plan_result = await Runner.run(planner_agent, question)
        final_plan = WebSearchPlan.model_validate_json(plan_result.final_output)

        # 2. Prepare one search run for each planned query (nothing runs yet)
        tasks = []
        for item in final_plan.searches:
            task = Runner.run(search_agent, item.query)
            tasks.append(task)

        # 3. Run all the searches at the same time and wait for them all
        print("Searching...")
        results = await asyncio.gather(*tasks)

        # for result in results:
        #     print(result.final_output)

        # 4. Put the question and all summaries into one message for the writer
        writer_input = f"Question: {question}\n\nSearch summaries:\n"
        for result in results:
            writer_input = writer_input + "\n" + result.final_output + "\n"

        # 5. Ask the writer to turn the summaries into a report
        print("Writing report...")
        report_result = await Runner.run(writer_agent, writer_input)

    # 6. Save the report to a file ("w" = write, overwrites any old report.md)
    with open("report.md", "w") as file:
        file.write(report_result.final_output)

    print("Done! Report saved to report.md")


# Start the async main() when you run `uv run main.py`
if __name__ == "__main__":
    asyncio.run(main())