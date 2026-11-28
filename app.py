import os
import json
import gradio as gr
from agents import Runner, trace
from clarify_agent import clarify_agent, ClarifyingQuestions
from manager_agent import web_manager_agent

# The page has room for this many clarifying questions (one answer box each)
MAX_QUESTIONS = 3

# Ready-made questions the visitor can click instead of typing
EXAMPLES = [
    "Will AI replace office jobs by 2030?",
    "What caused the most recent major cloud outage?",
    "Which AI agent frameworks are most popular right now?",
    "Is it a good time to buy an electric car?",
    "How are central banks responding to inflation this year?",
]

# Look and feel: a built-in Gradio theme (colors, font, rounded corners, light/dark)
# plus a little CSS to keep the page a readable width in the middle of the screen.
THEME = gr.themes.Soft(
    primary_hue="teal",
    neutral_hue="slate",
    font=[gr.themes.GoogleFont("Inter"), "sans-serif"],
)

CSS = """
.gradio-container { max-width: 860px !important; margin: 0 auto !important; }
#header h1 { margin-bottom: 0.2em; }
#header p { opacity: 0.75; margin-top: 0; }
#report { padding: 4px 2px 24px; }
"""


# STEP 1 ("Next" button): ask the clarifier for questions and show one answer box per question.
# In the terminal the manager asked with input(). A web page can't pause a run to wait for
# typing, so we split it into two button clicks: questions first, research second.
async def get_questions(question):
    result = await Runner.run(clarify_agent, question)
    clarify = ClarifyingQuestions.model_validate_json(result.final_output)
    questions = clarify.questions[:MAX_QUESTIONS]

    # Show a box for each question (the question becomes the box's label), hide the rest
    boxes = []
    for i in range(MAX_QUESTIONS):
        if i < len(questions):
            boxes.append(gr.Textbox(label=questions[i], value="", visible=True))
        else:
            boxes.append(gr.Textbox(value="", visible=False))

    # Reveal the "quick questions" section and clear any old report
    questions_section = gr.Column(visible=True)
    return [questions, questions_section, ""] + boxes


# STEP 2 ("Research" button): give the manager the question + answers and stream its progress.
# Each `yield` replaces what's shown on the page; the last one is the finished report.
async def research(question, questions, answer1, answer2, answer3):
    # 1. Pair each question with the user's answer
    answers = [answer1, answer2, answer3]
    clarifications = []
    for i in range(len(questions)):
        answer = answers[i] if answers[i] else "(no answer)"
        clarifications.append({"question": questions[i], "answer": answer})

    manager_input = f"Question: {question}\n\nClarifications:\n{json.dumps(clarifications)}"

    with trace("Deep Research - web manager"):
        # 2. Start the manager in streaming mode, so we hear about each step as it happens
        result = Runner.run_streamed(web_manager_agent, manager_input)

        status = "⏳ The manager is working...\n"
        yield status

        # 3. Turn the manager's tool calls and handoff into progress lines
        async for event in result.stream_events():
            if event.type != "run_item_stream_event":
                continue

            if event.name == "tool_called":
                tool_name = event.item.raw_item.name
                if tool_name == "plan_searches":
                    status = status + "\n- Planning searches"
                elif tool_name == "search_web":
                    arguments = json.loads(event.item.raw_item.arguments)
                    status = status + f"\n- Searching: {arguments.get('input', '')}"
                yield status

            elif event.name == "handoff_occured":
                status = status + "\n- Handed off to the writer, writing the report..."
                yield status

    # 4. Show the finished report (the writer's answer, because of the handoff)
    yield result.final_output


# The page: question -> Next -> answer boxes -> Research -> report
with gr.Blocks(title="Deep Research") as demo:
    gr.Markdown(
        "# 🔎 Deep Research\n"
        "Ask a question, answer a few quick follow-ups, and a team of AI agents "
        "searches the web and writes you a short report (about 30–60 seconds).",
        elem_id="header",
    )

    # Step 1: the question (typed, or picked from the examples below it)
    gr.Markdown("### 1 · What should I research?")
    with gr.Group():
        question_box = gr.Textbox(
            show_label=False,
            placeholder="Type a question, or pick one below...",
        )
        next_button = gr.Button("Next →", variant="primary")
    gr.Examples(examples=EXAMPLES, inputs=question_box, label="Or pick one")

    # Step 2: the clarifying questions - hidden until the clarifier has run
    with gr.Column(visible=False) as questions_section:
        gr.Markdown("### 2 · A few quick questions\nAnswer what you can. Blank is fine.")
        answer_boxes = []
        for i in range(MAX_QUESTIONS):
            answer_boxes.append(gr.Textbox(visible=False))
        research_button = gr.Button("🔎 Research", variant="primary")

    # Step 3: progress while the agents work, then the report
    report = gr.Markdown(elem_id="report")

    # Remembers the clarifying questions between the two clicks (like useState in React)
    questions_state = gr.State([])

    next_button.click(
        get_questions,
        inputs=question_box,
        outputs=[questions_state, questions_section, report] + answer_boxes,
    )
    question_box.submit(
        get_questions,
        inputs=question_box,
        outputs=[questions_state, questions_section, report] + answer_boxes,
    )
    research_button.click(
        research,
        inputs=[question_box, questions_state] + answer_boxes,
        outputs=report,
    )


# Render sets PORT and sends traffic in from outside, so listen on 0.0.0.0 there.
# Locally PORT is unset, so Gradio uses its default http://127.0.0.1:7860.
if __name__ == "__main__":
    port = os.getenv("PORT")
    demo.launch(
        theme=THEME,
        css=CSS,
        server_name="0.0.0.0" if port else None,
        server_port=int(port) if port else None,
    )
