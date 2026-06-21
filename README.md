# Agentic AI Sidekick: Worker-Evaluator Loop with Live Web Search

A production-ready, autonomous multi-agent system built on **LangGraph** that implements the advanced **Worker-Evaluator Design Pattern**. The application features an autonomous loop where a Worker Agent drafts responses, a structured Inspector Agent critiques the work against user-defined success criteria, and a live Tool Node provides real-time web browsing capabilities via DuckDuckGo without requiring a paid search API key.

The system features a slick, asynchronous user interface powered by **Gradio 6** and maintains transactional memory across multiple conversation turns.

---

## 🎯 Key Architecture & Features

* **Autonomous Self-Correction Loop:** The Worker Agent and Inspector Agent collaborate dynamically. If a draft fails the Inspector's strict criteria, the graph automatically loops back to the Worker with a localized critique for automated revision.
* **Robust Schema Parsing (Groq Cloud Safe):** Engineered to bypass cloud-level strict validation bottlenecks common with open-source models (Llama 3.3 on Groq) by handling schema flags natively as string streams and resolving types through a local translation layer.
* **Live Tool-Calling Integration:** Utilizes LangGraph's native `ToolNode` and `tools_condition` to allow the Worker to break out of standard generation constraints, scrape the internet, and ground its answers in real-time context.
* **State Persistence (Memory):** Implements LangGraph's `MemorySaver` as a transactional checkpointer, allowing full conversational memory across multi-turn user queries.
* **Dual Processing Modes:**

  * *Casual Mode:* Works instantly like a standard assistant if success criteria are left empty.
  * *Autonomous Mode:* Wakes up the invisible quality auditor if strict formatting or data metrics are provided.

---

## 🛠️ Tech Stack

* **Orchestration Framework:** LangGraph (`StateGraph`, `ToolNode`, `tools_condition`)
* **LLM Infrastructure:** LangChain Core & LangChain Groq (`ChatGroq`)
* **Primary Model:** `llama-3.3-70b-versatile`
* **Data Validation Layer:** Pydantic v2 (`BaseModel`, `Field`)
* **Web Search Integration:** `langchain-community` + `ddgs` (DuckDuckGo Search)
* **UI Framework:** Gradio 6 (Asynchronous Blocks API)

---

## 📦 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

### 2. Set Up a Virtual Environment

```bash
# Create a virtual environment
python -m venv .venv

# Activate it (Windows)
.venv\Scripts\activate

# Activate it (Mac/Linux)
source .venv/bin/activate
```

### 3. Install Required Dependencies

```bash
pip install langchain-core langchain-groq langgraph gradio pydantic python-dotenv langchain-community ddgs
```

### 4. Configure Environment Variables

Create a file named `.env` in the root of your project directory and insert your Groq API key:

```env
GROQ_API_KEY=gsk_your_actual_groq_api_key_here
```

---

## 🚀 Running the Application

To launch your Gradio interface locally, run the main entry file:

```bash
python app.py
```

Open your terminal output's local URL (typically `http://127.0.0.1:7860`) in your web browser to interact with your agent.

---

## 🧪 Recommended Test Scenarios

### Test 1: Web Search and Fact-Verification (Live Data)

**Task:**
What is the stock price of Apple (AAPL) right now, and what was yesterday's major news about it?

**Success Criteria:**
The output must mention the exact current stock price and list at least two news sources or bullet points.

### Test 2: Banned Words / Negative Constraints

**Task:**
Write a short, catchy 3-sentence promotional product description for a brand new espresso maker.

**Success Criteria:**
The output must be exactly 3 sentences long. It must NOT contain the word "premium", "luxury", or "perfect".

### Test 3: Structural Extraction

**Task:**
Write a professional LinkedIn post announcing that I just completed an intensive backend AI agent development course.

**Success Criteria:**
The post must contain exactly 3 bullet points, include exactly 2 emojis, and end with the hashtag #LangGraph. No other hashtags are allowed.

---

## 📂 Project Structure

```plaintext
├── .env                  # Environment files (Git ignored)
├── app.py                # Gradio UI Frontend (Async Supersteps handling)
├── sidekick.py           # Core LangGraph Multi-Agent Architecture & Tools
├── README.md             # Project documentation
└── .gitignore            # Protects credentials and virtual environments
```

---

## 🔄 Workflow Architecture

```plaintext
                  +---------------+
                  |     START     |
                  +-------+-------+
                          |
                          v
                  +---------------+
                  |               |
         +------->+  Worker Node  +<---------+
         |        |               |          |
         |        +-------+-------+          |
         |                |                  |
         |                | (tools_condition)|
         |      (Has Tool |                  | (No Tool
         |         Calls) |                  |   Calls)
         |                v                  |
         |        +---------------+          |
         |        |               |          |
         +--------+  Tools Node   |          |
                  |  (Search)     |          |
                  +---------------+          |
                                             |
                                             v
                                     +-------+-------+
                                     |               |
                                     |Evaluator Node |
                                     |               |
                                     +-------+-------+
                                             |
                                             | (route_evaluation)
                                             v
                                     +-------+-------+
                                     |  Met / Stuck? |
                                     +---+-------+---+
                                         |       |
                                  (False)|       | (True)
                                         v       v
                                      [Loop]   [END]
```

---

## 🚀 Deployment: Steps to Push to GitHub

### Option A: Directly via GitHub Website (No Command Line)

1. Go to your repository page on GitHub.com.
2. Click the **Add file** dropdown near the top-right corner of your repository file explorer and select **Create new file**.
3. In the filename input field, type exactly:

```text
README.md
```

4. Copy this entire markdown text block and paste it directly into the file text editor space.
5. Click **Commit changes...** in the upper right, type a short message (e.g., `docs: add comprehensive readme file`), and click save.

### Option B: Local Repository Terminal Push

1. Inside your local workspace directory, create a new empty file named `README.md`.
2. Paste this entire document content inside that file and save it.
3. Open your terminal inside that specific folder and run these three commands sequentially:

```bash
git add README.md
git commit -m "docs: add comprehensive readme file"
git push origin main
```
