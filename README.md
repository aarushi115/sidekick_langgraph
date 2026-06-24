# 🧠 Sidekick — Autonomous Worker-Evaluator Agent

An agentic AI system built with **LangGraph** that doesn't just answer your questions — it checks its own work, fixes its own mistakes, and only comes back to you when it's actually done.

Give it a task and a success criteria. A **Worker agent** does the job (searching the live web if it needs to), then an **Evaluator agent** grades the result against your bar. If it falls short, the graph loops the feedback straight back to the Worker for a fix — fully autonomous, no manual retries.

---

## ✨ Why this is different from a normal chatbot

Most chat apps are one-shot: you ask, the model answers, done. Sidekick adds a self-correction loop on top of that:

```
You → Worker drafts an answer → Evaluator grades it
                ↑                        |
                |__ feedback if it fails__|
                                          |
                                   passes → back to you
```

| Capability | What it means |
|---|---|
| 🔁 **Self-correcting loop** | Failed drafts get sent back with specific feedback, automatically, until they pass or hit a safety limit |
| 🌐 **Live web search** | The Worker can search DuckDuckGo mid-task to ground answers in current data — no paid search API needed |
| 🧾 **Structured grading** | The Evaluator returns a strict, parseable verdict (pass/fail + reasoning), not a vague opinion |
| 💾 **Conversation memory** | Powered by LangGraph's checkpointer, so context persists across turns in the same session |
| 🎛️ **Two modes** | Leave success criteria blank for a normal helpful assistant, or fill it in to turn on strict, auditable quality control |

---

## 🏗️ How it works

The whole thing is a graph of nodes, not a single function call:

```
                         ┌────────────┐
                  ┌─────▶│   Worker   │◀─────┐
                  │      └─────┬──────┘      │
                  │            │             │
        (needs to search)      │      (loop back with
                  │      (final answer)        feedback)
                  ▼            ▼             │
           ┌────────────┐ ┌────────────┐     │
           │   Tools    │ │ Evaluator  │─────┘
           │ (DuckDuckGo)│ │  (grader)  │
           └─────┬──────┘ └─────┬──────┘
                  │              │
                  └──────────────┘
                                 │
                    pass / needs user input
                                 ▼
                               END
```

1. **Worker** reads the task + your success criteria and drafts a response — or decides it needs to search the web first.
2. **Tools node** runs the search if requested, then hands control straight back to the Worker.
3. **Evaluator** compares the final draft against your criteria and returns structured feedback.
4. **Router** checks the verdict: if it passed, or the agent genuinely needs your clarification, the loop ends. Otherwise, it retries with the critique attached.

---

## 🛠️ Tech Stack

| Layer | Tool |
|---|---|
| Agent orchestration | [LangGraph](https://github.com/langchain-ai/langgraph) (`StateGraph`, `ToolNode`, `tools_condition`) |
| LLM runtime | [LangChain Groq](https://python.langchain.com/docs/integrations/chat/groq/) (`ChatGroq`) |
| Model | `llama-3.3-70b-versatile` |
| Schema validation | Pydantic v2 |
| Web search | `langchain-community` + `ddgs` (DuckDuckGo) |
| UI | Gradio 6 (async Blocks API) |

---

## 📦 Setup

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

### 2. Create a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install langchain-core langchain-groq langgraph gradio pydantic python-dotenv langchain-community ddgs
```

### 4. Add your API key

Create a `.env` file in the project root:

```env
GROQ_API_KEY=gsk_your_actual_groq_api_key_here
```

### 5. Run it

```bash
python app.py
```

Open the local URL printed in your terminal (usually `http://127.0.0.1:7860`).

---

## 🧪 Try these test prompts

**1. Live web search**
> **Task:** What is the current stock price of Apple (AAPL), and what was yesterday's major news about it?
> **Success criteria:** Must mention the exact current price and at least two news points.

**2. Negative constraints**
> **Task:** Write a catchy 3-sentence promo description for a new espresso maker.
> **Success criteria:** Exactly 3 sentences. Must NOT contain "premium", "luxury", or "perfect".

**3. Structural formatting**
> **Task:** Write a LinkedIn post announcing I finished an AI agent development course.
> **Success criteria:** Exactly 3 bullet points, exactly 2 emojis, ends with #LangGraph and no other hashtags.

Leave the success criteria box empty for any of these and the agent just answers normally — no grading loop.

---

## 📂 Project Structure

```
.
├── app.py          # Gradio UI — wires user input to the agent graph
├── sidekick.py     # LangGraph agent: Worker, Evaluator, Tools, routing
├── .env            # Your Groq API key (gitignored)
└── README.md
```

---

## 📄 License

MIT — use it, fork it, build on it.
