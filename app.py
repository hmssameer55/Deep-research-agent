import os
import asyncio
import gradio as gr
from agents import Runner, trace
from planner_agent import planner_agent, WebSearchPlan
from search_agent import search_agent
from writer_agent import writer_agent


# The same pipeline as main.py (plan -> search -> write), but for the web page.
# Each `yield` sends an update to the page and replaces what's on screen,
# so the visitor sees progress. The last yield is the finished report.
async def research(question):
    with trace("Deep Research - web"):

        # 1. Plan: ask the planner which searches to run
        yield "⏳ Planning searches..."
        plan_result = await Runner.run(planner_agent, question)
        final_plan = WebSearchPlan.model_validate_json(plan_result.final_output)

        # Show the planned searches while they run
        status = "⏳ Searching the web for:\n"
        for item in final_plan.searches:
            status = status + f"\n- {item.query}"
        yield status

        # 2. Prepare one search run for each planned query (nothing runs yet)
        tasks = []
        for item in final_plan.searches:
            task = Runner.run(search_agent, item.query)
            tasks.append(task)

        # 3. Run all the searches at the same time and wait for them all
        results = await asyncio.gather(*tasks)

        # 4. Put the question and all summaries into one message for the writer
        writer_input = f"Question: {question}\n\nSearch summaries:\n"
        for result in results:
            writer_input = writer_input + "\n" + result.final_output + "\n"

        # 5. Ask the writer to turn the summaries into a report
        yield status + "\n\n⏳ Writing the report..."
        report_result = await Runner.run(writer_agent, writer_input)

    # 6. Show the finished report on the page
    yield report_result.final_output


# The page: a question box, a button, and an area where the report appears.
with gr.Blocks(title="Deep Research") as demo:
    gr.Markdown("# Deep Research\nAsk a question. Agents plan web searches, run them, and write a report (takes ~1 minute).")
    question_box = gr.Textbox(label="What should I research?", placeholder="e.g. Why was Microsoft down for 12 hours this week?")
    run_button = gr.Button("Research", variant="primary")
    report = gr.Markdown()

    # Clicking the button (or pressing Enter) runs research() and shows its updates in `report`
    run_button.click(research, inputs=question_box, outputs=report)
    question_box.submit(research, inputs=question_box, outputs=report)


# Render sets PORT and sends traffic in from outside, so listen on 0.0.0.0 there.
# Locally PORT is unset, so Gradio uses its default http://127.0.0.1:7860.
if __name__ == "__main__":
    port = os.getenv("PORT")
    demo.launch(
        server_name="0.0.0.0" if port else None,
        server_port=int(port) if port else None,
    )
