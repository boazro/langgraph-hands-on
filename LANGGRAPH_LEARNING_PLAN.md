# LangGraph Hands-On Intro (3–4 hours)

> **Who this is for:** an experienced engineer whose main language is JavaScript/TypeScript and who wants to be ready for interviews on LangChain and LangGraph.
> **Resources:** free only (official docs, the free LangChain Academy video course, and the free Hugging Face Agents Course).
> **What you end up with:**
> 1. A new GitHub repo, `langgraph-hands-on`, holding your exercises and a README that sums up the subject.
> 2. A small working LangGraph agent that runs **locally**, uses **Claude** as its model, and can also switch to a local model through Ollama.

---

## 0. Schedule

| Block | Topic | Time |
|---|---|---|
| 0 | Setup: Python, repo, API key | 15 min |
| 1 | Python for JS developers, crash course | 50 min |
| 2 | LangChain basics: models, messages, tools | 30 min |
| 3 | LangGraph core: State, Nodes, Edges, Reducers | 45 min |
| 4 | Agents, memory, human-in-the-loop, streaming | 35 min |
| 5 | Capstone: a small agent on your machine using Claude | 45 min |
| 6 | README summary, interview review, push to GitHub | 20 min |
| | **Total** | **≈ 4 h** (≈ 3 h if you skip the optional parts) |

---

## Block 0: Setup (15 min)

**Install:**
- Python 3.11 or newer (`python3 --version`)
- [`uv`](https://docs.astral.sh/uv/), a fast package and project manager. Think of it as `npm`, `nvm` and `npx` in one tool. Plain `pip` and `venv` also work.
- Optional: [Ollama](https://ollama.com) if you want to run a model fully offline (`ollama pull llama3.2`)
- An Anthropic API key from https://console.anthropic.com. API calls are paid per use, but the whole course should cost a few cents. Everything else here is free.

**Create the repo:**
```bash
mkdir langgraph-hands-on && cd langgraph-hands-on
git init
uv init                      # creates pyproject.toml (the package.json equivalent)
uv add langgraph langchain langchain-anthropic langchain-ollama python-dotenv   # LangGraph 1.x / LangChain 1.x
uv add --dev ipykernel "langgraph-cli[inmem]"
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env
printf ".env\n.venv/\n__pycache__/\n" > .gitignore
```

**Target repo layout.** You'll fill this in as you go:
```
langgraph-hands-on/
├── README.md                 # your summary of the subject (Block 6)
├── pyproject.toml
├── 01_python_basics/         # Block 1 exercises
├── 02_langchain_basics/      # Block 2
├── 03_langgraph_core/        # Block 3
├── 04_agents_memory/         # Block 4
└── 05_capstone/              # Block 5 project
    ├── agent.py
    └── langgraph.json
```

---

## Block 1: Python for JS developers (50 min)

### Free resources
- 📖 [Learn X in Y Minutes: Python](https://learnxinyminutes.com/docs/python/). Read it in about 15 minutes. It's the fastest way in for someone who already codes.
- 📖 [Official Python tutorial](https://docs.python.org/3/tutorial/). Use it as a reference; just skim chapters 3–5 and 9.
- 📖 [Python typing cheat sheet (mypy)](https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html). You'll need this because LangGraph state is defined with type hints.

### Mental map: JS → Python

| JavaScript / TS | Python | Note |
|---|---|---|
| `npm` / `package.json` | `uv` or `pip` / `pyproject.toml` | |
| `node_modules` | `.venv/` (virtual env) | Activate it with `source .venv/bin/activate`, or use `uv run file.py` |
| `const x = 1` | `x = 1` | No `let`/`const`. Constants are written in `UPPER_CASE` by convention only. |
| `{ a: 1 }` object | `{"a": 1}` dict | Read with `d["a"]` or `d.get("a")`, not `d.a` |
| `[1,2,3]` array | `[1,2,3]` list | Plus `tuple (1,2)`, which is immutable |
| `arr.map(x => x*2)` | `[x*2 for x in arr]` | List comprehensions are everywhere |
| `arr.filter(...)` | `[x for x in arr if x > 1]` | |
| `{...a, ...b}` | `{**a, **b}` | |
| `[...a, ...b]` | `[*a, *b]` or `a + b` | |
| `function f(a, b=2)` | `def f(a, b=2):` | Indentation is the syntax |
| `(a) => a+1` | `lambda a: a + 1` | Single expression only |
| `f({ name })` destructuring | `def f(*, name)` keyword args | `*args` / `**kwargs` are like rest params |
| template string `` `${x}` `` | f-string `f"{x}"` | |
| `null` / `undefined` | `None` | |
| `===` | `==` (value) / `is` (identity) | Use `is None` |
| `try/catch` | `try/except` | |
| `class A extends B` | `class A(B):` | `self` is explicit in methods |
| TS `interface` | `TypedDict` / `pydantic.BaseModel` | **This is the key one for LangGraph** |
| TS union `"a" \| "b"` | `Literal["a", "b"]` | |
| `async/await` | `async def` / `await` | Run it with `asyncio.run(main())` |
| `export` / `import` | Every file is a module; `from x import y` | |
| `if (require.main === module)` | `if __name__ == "__main__":` | |

### Hands-on (`01_python_basics/`)
Write **one file per item** and run each with `uv run file.py`:
1. **`basics.py`**: a function that takes a list of dicts like `{"name": str, "score": int}` and returns the names with score > 50, sorted. Use a comprehension and `sorted(..., key=lambda ...)`.
2. **`typing_demo.py`**: define `class User(TypedDict): name: str; tags: list[str]`, plus a function annotated `-> User`. Then do the same with `pydantic.BaseModel` and notice that only pydantic **validates** at runtime.
3. **`annotated_demo.py`**: learn `Annotated[list, operator.add]`. It attaches metadata to a type, and LangGraph uses exactly this pattern for **reducers**:
   ```python
   from typing import Annotated
   import operator
   Messages = Annotated[list[str], operator.add]  # "when updating, append instead of overwrite"
   ```
4. **`async_demo.py`**: two `async def` functions run with `asyncio.gather`. It's the same idea as `Promise.all`.
5. **`decorators.py`**: write a `@timer` decorator. LangChain's `@tool` is a decorator too.

✅ **Checkpoint:** you can read `TypedDict`, `Annotated`, decorators, comprehensions and `async` without stopping. Commit: `git commit -m "python basics"`.

---

## Block 2: LangChain basics (30 min)

LangGraph sits on top of LangChain's building blocks. Interviewers expect you to know both and how they differ.

### Free resources
- 📖 [LangChain docs: ChatAnthropic integration](https://docs.langchain.com/oss/python/integrations/chat/anthropic)
- 📖 [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview). Read this first, about 10 minutes.

### Concepts
| Concept | What it is | Interview one-liner |
|---|---|---|
| **Chat model** | A common interface over LLM providers (`ChatAnthropic`, `ChatOllama`, `ChatOpenAI`) | "Provider-agnostic; swap the model with one line." |
| **Messages** | `SystemMessage`, `HumanMessage`, `AIMessage`, `ToolMessage` | "The conversation is a list of typed messages." |
| **Runnable / LCEL** | Everything has `.invoke`, `.stream`, `.batch`, `.ainvoke`; you compose with `\|` | "Unix pipes for LLM steps." |
| **Tools** | Python functions marked with `@tool`; the docstring and type hints become a JSON schema | "The model *chooses* to call tools; your code *executes* them." |
| **`bind_tools`** | Tells the model which tools exist | |
| **Structured output** | `model.with_structured_output(PydanticModel)` | "Typed JSON out of the LLM." |

### Hands-on (`02_langchain_basics/`)
1. **`hello_claude.py`**: create `ChatAnthropic(model="claude-sonnet-4-5")` (or whatever model the docs currently list), call `.invoke("Explain LangGraph in one sentence")`, then print `.content` and `.usage_metadata`.
2. **`stream.py`**: same call, but `for chunk in model.stream(...)`.
3. **`tools.py`**: define `@tool def multiply(a: int, b: int) -> int`, then `model.bind_tools([multiply]).invoke("what is 7*6?")`. Inspect `.tool_calls`. The model **does not run** the tool; that part is your job, and it's exactly the gap LangGraph fills.
4. **`structured.py`**: extract a pydantic `Person(name, age)` from a free-text sentence.

✅ **Checkpoint:** you can explain why "LLM + tools" needs a **loop** (call model → run tool → feed the result back → repeat). Commit.

---

## Block 3: LangGraph core (45 min)

### Free resources (video + notebooks)
- 🎥 **[LangChain Academy: Introduction to LangGraph](https://academy.langchain.com/courses/intro-to-langgraph)**. A free video course from the LangGraph team. **Watch Module 1** (about 30–40 minutes total; play it at 1.25–1.5×). Free signup.
  - Companion notebooks: [github.com/langchain-ai/langchain-academy](https://github.com/langchain-ai/langchain-academy)
- 🎥 Shorter alternative: [LangChain Academy: LangGraph Essentials (Python)](https://academy.langchain.com/courses/langgraph-essentials-python)
- 📖 [LangGraph Quickstart](https://docs.langchain.com/oss/python/langgraph/quickstart)
- 📖 [Workflows and agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents). Important for real-world patterns.

### Core concepts (memorize these)
| Concept | Meaning | JS analogy |
|---|---|---|
| **State** | A `TypedDict` or pydantic model shared by all nodes | A Redux store |
| **Node** | A plain function `(state) -> partial state update` | A reducer step or middleware |
| **Edge** | A fixed transition between nodes | |
| **Conditional edge** | A function that looks at the state and returns the name of the next node | A router or `switch` |
| **Reducer** | How an update merges into state (default: overwrite; `operator.add` / `add_messages`: append) | Redux reducer |
| **`START` / `END`** | Special entry and exit nodes | |
| **`compile()`** | Validates the graph and returns a Runnable (`.invoke`, `.stream`) | |
| **`MessagesState`** | A ready-made state of `messages` with the `add_messages` reducer | |
| **Cycles** | Graphs may loop. This is the big difference from LangChain's chains, which are DAGs. | |

### Hands-on (`03_langgraph_core/`)
1. **`graph_no_llm.py`**: build a 3-node graph **without any LLM**. A `greet` node, then a conditional edge that randomly goes to `happy` or `sad`, then `END`. This teaches the mechanics on their own. Print `graph.get_graph().draw_mermaid()` and paste it into https://mermaid.live.
2. **`reducers.py`**: make a state with `log: Annotated[list[str], operator.add]` and have each node return `{"log": ["node X ran"]}`. Watch the entries accumulate rather than overwrite.
3. **`router.py`**: one LLM node classifies a question as `"math"` or `"general"` using structured output. A conditional edge then sends it to the matching handler node.

✅ **Checkpoint:** you can draw State → Node → Edge on a whiteboard and explain reducers. Commit.

---

## Block 4: Agents, memory, human-in-the-loop, streaming (35 min)

### Free resources
- 🎥 LangChain Academy Intro course, **Modules 2–3** (state, memory, human-in-the-loop). Watch the parts you need, about 20 minutes.
- 📖 [Hugging Face Agents Course: LangGraph unit](https://huggingface.co/learn/agents-course/en/unit2/langgraph/introduction). Free; a good second explanation.

### Concepts
| Concept | What it is | Why it matters in production |
|---|---|---|
| **ReAct agent loop** | `agent` node → `tools_condition` → `ToolNode` → back to `agent` | The standard tool-using agent |
| **Prebuilt** | `langchain.agents.create_agent` gives you the loop in one line (`langgraph.prebuilt.create_react_agent` is deprecated in 1.x) | Know both the prebuilt version and the hand-built one |
| **Checkpointer** | `InMemorySaver` from `langgraph.checkpoint.memory` (dev), SQLite or Postgres savers (prod). Saves state after every step. | Memory across turns, resume after a crash, "time travel" |
| **`thread_id`** | `config={"configurable": {"thread_id": "abc"}}` | One conversation per thread, like a session ID |
| **Human-in-the-loop** | `interrupt()` inside a node, resumed with `Command(resume=...)` | Approval before risky actions (sending email, paying, deleting) |
| **Streaming modes** | `stream_mode="values" \| "updates" \| "messages"` | Token streaming to a UI |
| **Long-term memory** | `Store` (cross-thread key-value memory) | User preferences across sessions |
| **Subgraphs / multi-agent** | A compiled graph used as a node; supervisor and swarm patterns | Splitting a complex system into specialist agents |

### Hands-on (`04_agents_memory/`)
1. **`react_manual.py`**: build the ReAct loop **by hand** with `MessagesState`, a `ToolNode`, `tools_condition` and two tools (`multiply`, `get_weather` returning fake data).
2. **`react_prebuilt.py`**: build the same thing with `create_agent` in about 5 lines, and compare the two.
3. **`memory.py`**: add `InMemorySaver()`. Say "My name is Boaz" on `thread_id=1`, then ask "What's my name?" on thread 1 (it remembers) and on thread 2 (it doesn't).
4. **`hitl.py`**: put an `interrupt()` before the tool runs. Print the pending tool call, ask `input("approve? y/n")`, and resume with `Command(resume=...)`.

✅ **Checkpoint:** you can explain checkpointers, threads and interrupts. Commit.

---

## Block 5: Capstone, a small agent running locally with Claude (45 min)

### The project: **"Repo Study Buddy"**
A CLI agent that helps you study. It can:
1. **Answer questions** about LangGraph by reading your own repo's `.md` and `.py` files, using a `search_notes` tool (a plain keyword or grep search; no vector DB needed).
2. **Quiz you**, with a `quiz` node that generates a question and then **interrupts** to wait for your answer, followed by a `grade` node.
3. **Remember** the session through a checkpointer. Use SQLite if you have time; `InMemorySaver` otherwise.
4. **Switch models** with an environment variable: `MODEL=claude` uses `ChatAnthropic`, and `MODEL=ollama` uses `ChatOllama`, which is fully local (optional).

### Graph design
```
START → router ──(question)──► agent ⇄ tools(search_notes) ──► END
           └────(quiz)───────► make_quiz → [interrupt: user answers] → grade → END
```

### Build steps
1. `05_capstone/agent.py`: state = `MessagesState` + `mode: Literal["question","quiz"]`.
2. The `router` node uses structured output to pick the mode.
3. The `agent` + `ToolNode` loop, reusing your Block 4 code.
4. `make_quiz` → `interrupt()` → `grade`.
5. A small `main()` REPL loop with `input()`, a fixed `thread_id`, and `stream_mode="updates"` so you can see each node fire.
6. **Run it locally in LangGraph Studio (visual debugger, free):**
   - Create `05_capstone/langgraph.json`:
     ```json
     { "dependencies": ["."], "graphs": { "buddy": "./agent.py:graph" }, "env": "../.env" }
     ```
   - Run `uv run langgraph dev`, which opens Studio in your browser. You can watch the graph, step through nodes and inspect state.
7. **Use Claude to help build it.** Ask Claude (or Claude Code) to review your graph, write tests, or explain errors. Then write in the README what you built yourself and what Claude helped with; interviewers like hearing this.

### Definition of done
- [ ] `uv run 05_capstone/agent.py` answers a question by citing a file from your repo
- [ ] Quiz mode pauses for your answer and grades it
- [ ] Restarting with the same `thread_id` keeps memory (SQLite saver)
- [ ] The graph shows up correctly in LangGraph Studio
- [ ] Optional: works with `MODEL=ollama` and no internet

---

## Block 6: README, interview prep and push (20 min)

### README.md template for your repo
```markdown
# LangGraph Hands-On

## What is LangGraph?
<2–3 sentences in your own words: a low-level orchestration framework for stateful,
cyclic LLM workflows / agents, built by the LangChain team.>

## LangChain vs LangGraph
| | LangChain | LangGraph |
|---|---|---|
| Purpose | Building blocks (models, tools, prompts) | Orchestration / control flow |
| Shape | Linear chains (DAG) | Graphs with cycles |
| State | Mostly stateless | Explicit, persisted state |
| Use when | Simple pipelines, RAG | Agents, loops, HITL, multi-agent |

## Core concepts
State · Nodes · Edges · Conditional edges · Reducers · Checkpointers · Threads · Interrupts · Streaming

## Diagram
<paste the mermaid diagram of your capstone>

## What I built
- 01–04: exercises (one line each)
- 05: Repo Study Buddy — features, how to run

## How to run
uv sync && cp .env.example .env && uv run 05_capstone/agent.py

## What I learned / gotchas
- Nodes return *partial* updates, not the whole state
- Without a reducer, lists get overwritten
- ...
```

### Interview questions to practice (answer each out loud in about 60 seconds)
1. What problem does LangGraph solve that LangChain chains don't? *(cycles, explicit state, control, persistence)*
2. Explain State, Node, Edge and Reducer. What happens to a list field with no reducer?
3. How does a ReAct agent loop work in LangGraph? Which node decides when to stop?
4. What is a checkpointer? Compare `InMemorySaver` with Postgres. What is a `thread_id`?
5. How do you implement human approval before a tool runs?
6. Short-term memory (thread state) vs long-term memory (Store): what's the difference?
7. How would you stream tokens to a React front end? *(stream modes, LangGraph Platform/Server, or SSE from FastAPI)*
8. Multi-agent: supervisor vs swarm vs subgraphs. When would you split into multiple agents?
9. How do you debug and observe an agent? *(LangGraph Studio, LangSmith tracing)*
10. How do you prevent infinite loops? *(`recursion_limit`, max-iterations counter in state)*
11. How would you deploy this? *(LangGraph Platform, or self-host with FastAPI + Postgres checkpointer)*
12. LangGraph vs alternatives (CrewAI, AutoGen, the OpenAI Agents SDK, the Claude Agent SDK): what are the trade-offs?
13. JS angle: LangGraph also exists as **LangGraph.js** (`@langchain/langgraph`) with the same concepts. That's a plus for you.

### Push
```bash
gh repo create langgraph-hands-on --public --source=. --push
# or create it on github.com, then: git remote add origin ... && git push -u origin main
```

---

## Real-world usage cheat sheet

| Use case | Pattern |
|---|---|
| Customer support bot | Router → specialist subgraphs, HITL for refunds |
| Coding / research agents | ReAct loop + tools + recursion limit |
| RAG with self-correction | Retrieve → grade docs → rewrite query (cycle) → generate |
| Document processing pipelines | Map-reduce with `Send` API (parallel fan-out) |
| Approval workflows | `interrupt()` + persistent checkpointer, resume days later |
| Multi-agent systems | Supervisor agent delegating to worker subgraphs |

**Production checklist:** a persistent checkpointer (Postgres) · LangSmith tracing · recursion limits · retries on tool errors · structured outputs · evals · streaming to the UI · secrets in env vars.

---

## Free resource index
- LangChain Academy, Introduction to LangGraph (videos): https://academy.langchain.com/courses/intro-to-langgraph
- LangChain Academy, LangGraph Essentials (Python): https://academy.langchain.com/courses/langgraph-essentials-python
- Academy notebooks: https://github.com/langchain-ai/langchain-academy
- LangGraph overview: https://docs.langchain.com/oss/python/langgraph/overview
- LangGraph quickstart: https://docs.langchain.com/oss/python/langgraph/quickstart
- Workflows & agents: https://docs.langchain.com/oss/python/langgraph/workflows-agents
- ChatAnthropic integration: https://docs.langchain.com/oss/python/integrations/chat/anthropic
- Hugging Face Agents Course, LangGraph unit: https://huggingface.co/learn/agents-course/en/unit2/langgraph/introduction
- Learn X in Y Minutes, Python: https://learnxinyminutes.com/docs/python/
- Official Python tutorial: https://docs.python.org/3/tutorial/
