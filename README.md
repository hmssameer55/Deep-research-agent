# Deep Research

A small practice project from Week 2 of the Agentic AI course (OpenAI Agents SDK).
You ask one question, three agents research it on the web, and you get back a written report.
Built step by step to learn how runs, tools and orchestration work.

**Live:** https://deep-research-agent-y6ob.onrender.com (free tier: the first load after
15 idle minutes takes 30-60 seconds to wake up)

The course's reference version is in
`agentic-ai-course-notes/agents/2_openai/deep_research`. Look there if you get stuck.

---

## Run it

```bash
uv run main.py
```

- Keys live in `.env` (git-ignored): `DEEPSEEK_API_KEY` for the model and `OPENAI_API_KEY` for traces only.
- **Web version:** `uv run app.py`, then open http://127.0.0.1:7860. Two clicks: **Next**
  shows clarifying questions, **Research** runs the manager agent with your answers.
- `main.py` is the terminal version of the manager: it asks its questions with `input()`.
- The sections below describe the **first version** (code-driven pipeline). The
  **challenge version** (manager agent) is described in "Challenge" further down.
- To see what happened, open **platform.openai.com/traces** and find the run by its trace name, e.g. "Deep Research - step 4".

---

## The flow, using one example

Question: *"Why was Microsoft down for 12 hours this week?"*

```
  question
     │
     ▼
┌──────────────┐   "which 3 things should I search for?"
│ Planner      │──────────────────────────────────────────► JSON plan
│ (no tools)   │                                             3 search terms
└──────────────┘
     │  one search agent per term, all at the SAME time (asyncio.gather)
     ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ Search #1    │ │ Search #2    │ │ Search #3    │   each one calls web_search
│ + web_search │ │ + web_search │ │ + web_search │   then summarises the results
└──────────────┘ └──────────────┘ └──────────────┘
     │  3 short summaries, joined into one message by main.py
     ▼
┌──────────────┐
│ Writer       │──────────────────────────────────────────► markdown report
│ (no tools)   │                                             saved to report.md
└──────────────┘
```

### Step 1: Plan (`planner_agent.py`)
- **Input:** the question.
- **What happens:** the LLM picks 3 search terms and gives a reason for each one. It does no searching itself.
- **Output:** a JSON string, which `main.py` turns into a `WebSearchPlan` object:
  - `"Microsoft outage this week 12 hours cause"`: to find news coverage
  - `"Microsoft Azure outage status incident report"`: to find the official explanation
  - `"Microsoft 12-hour outage affected services"`: to see which services were hit

### Step 2: Search, in parallel (`search_agent.py` + `tools.py`)
- **Input:** one search term per agent run.
- **What happens inside each run** (this is the tool-calling loop):
  1. The LLM reads the term and decides to call `web_search(query=...)`.
  2. The SDK runs our Python function, which queries DuckDuckGo and returns the top 5 results as text.
  3. That text goes back to the LLM in a second call, and the LLM writes a short summary.
- **Why in parallel:** the 3 runs don't depend on each other, so `asyncio.gather` starts them together (like `Promise.all`). The total time is about the slowest single search, not the sum of all three.
- **Output:** 3 summaries.

### Step 3: Write (`writer_agent.py`)
- **Input:** the question plus all 3 summaries, glued into one message by `main.py`.
- **What happens:** the LLM plans an outline, then writes a markdown report using only those facts.
- **Output:** `report.md`.

---

## Files

| File | What it holds |
|---|---|
| `model.py` | The DeepSeek model setup (shared by every agent) and the tracing key |
| `tools.py` | `web_search`, a plain Python function turned into an LLM tool with `@function_tool` |
| `planner_agent.py` | Planner agent and the `WebSearchPlan` / `WebSearchItem` shapes (Pydantic) |
| `search_agent.py` | Search agent, the only agent with a tool |
| `writer_agent.py` | Writer agent |
| `main.py` | The orchestrator: runs the steps in order and passes data between them |
| `app.py` | Gradio web page: clarify questions (click 1), then the web manager streaming its progress (click 2) |
| `clarify_agent.py` | Writes 3 clarifying questions for the research question (JSON) |
| `manager_agent.py` | Manager agent (terminal) + `web_manager_agent` (web copy without the asking tools) |
| `requirements.txt` | Pinned packages for Render (`uv export --no-hashes --format requirements-txt > requirements.txt`) |

---

## Ideas learned while building this

- **Calling an agent:** `await Runner.run(agent, "input")`, then read `result.final_output`. You don't create a `Runner` object. Wrap the call in `asyncio.run(main())` at the bottom of the file, or nothing runs.
- **Why a search tool if the LLM can already answer?** Without the tool, it answers from training data, which is old and has no sources. I tested this: it couldn't answer a question about something recent. The LLM gives the reasoning and writing; the tool gives fresh facts.
- **The tool's docstring and type hints matter.** They become the description and input schema the LLM sees.
- **Structured output on DeepSeek:** `output_type=...` fails on DeepSeek ("response_format unavailable"). Workaround: put the JSON schema in the instructions, then call `WebSearchPlan.model_validate_json(result.final_output)`.
- **Agents don't share memory.** The writer knows nothing about the searches unless `main.py` passes the summaries in.
- **Who is the orchestrator?** Here it's **my Python code**, which fixes the order plan → search → write. That's predictable and easy to debug.
- `Runner.run(...)` without `await` only *prepares* the run. It starts when you `await` it, or when `gather` awaits them all.

---

## Deploy on Render (same setup as the Digital Twin)

1. Push this folder to a GitHub repo owned by **hmssameer55**.
2. Render → New → **Web Service** → pick the repo.
3. Language **Python 3**, build `pip install -r requirements.txt`, start `python app.py`,
   instance type **Free**. (`.python-version` pins Python 3.12.)
4. Environment variables: `DEEPSEEK_API_KEY` (required) and `OPENAI_API_KEY` (traces only).
5. Every `git push` to `main` redeploys.

- `app.py` listens on `0.0.0.0:$PORT` when Render sets `PORT`. Otherwise Render times out
  with "no open ports detected" (Digital Twin lesson).
- **Public link = anyone can spend my DeepSeek credit.** Each research costs ~5 LLM calls.
  Set a spend limit at DeepSeek before sharing the link.
- If you add a package: `uv add <pkg>`, then re-run the `uv export` command above.

---

## Challenge: clarifying questions + the manager as an agent

Ed's end-of-Day-4 challenge: (1) ask 3 clarifying questions, (2) tune the searches with
the answers, (3) make the manager an agent with agents-as-tools and a handoff.

```
question ─► Manager agent (the LLM decides the order)
              ├─ tool  clarifying_questions  ─► 3 questions        (terminal only)
              ├─ tool  ask_user × 3          ─► my typed answers   (terminal only)
              ├─ tool  plan_searches         ─► JSON plan, tuned by the answers
              ├─ tool  search_web × 3        ─► 3 summaries (one turn = run together)
              └─ handoff ─► Writer Agent     ─► report = final_output
```

- **Tool vs handoff:** a tool's answer comes back to the manager. A handoff gives control
  to the writer, and the writer receives the **whole conversation** (plan + all summaries),
  so nobody builds `writer_input` by hand anymore.
- **A tool can be a human:** `ask_user` is a `@function_tool` that calls `input()`. The
  run pauses until I type, and my answer goes back to the manager as the tool result.
- **Instructions and tool descriptions are the only steering.** The first version
  ignored the clarify tools because the instructions still said "you will be given the
  answers". The model only uses a tool when told about it.
- **Why the web version is two clicks:** a web run can't pause for `input()`. So
  `app.py` runs the clarifier on click 1, shows the questions as answer boxes, and on
  click 2 runs `web_manager_agent` (a `clone` without the asking tools) with the answers.
  `Runner.run_streamed` turns its tool calls and handoff into live progress lines.

---

## Where I left off (Nov 2026)

- [x] Step 1: hello agent on DeepSeek
- [x] Step 2: search agent with `web_search` tool
- [x] Step 3: planner agent with JSON plan
- [x] Step 4: parallel searches with `asyncio.gather`
- [x] Step 5: writer agent turns the summaries into `report.md` (full pipeline works)
- [x] Gradio UI (`app.py`) + Render setup
- [x] Challenge: clarifying questions + manager agent (tools + handoff), terminal and web
- [x] Streaming: the web page streams the manager's progress (`Runner.run_streamed`)
- [ ] Experiment: swap the model (Groq / OpenAI) and see what breaks
