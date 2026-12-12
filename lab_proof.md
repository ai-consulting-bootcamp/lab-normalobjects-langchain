# NormalObjects LangChain Lab Proof

## Project overview

NormalObjects is a themed AI complaint bureau for the Upside Down. A user submits a complaint, a LangChain agent chooses relevant fictional investigation tools, and the application returns an imaginative explanation or resolution.

The project includes both a command-line implementation and a Streamlit interface. The extended implementation adds conversation memory, performance tracking, extra tools, and a browser-based UI.

## Project files

| File | Purpose |
|---|---|
| `normalobjects_langchain.py` | Original LangChain agent, four tools, callback tracking, sample complaints, and CLI entry point. |
| `normalobjects_extended.py` | Extended agent with six tools, LangGraph checkpoint memory, per-run tracking, and follow-up conversation support. |
| `app_streamlit.py` | Streamlit complaint-bureau interface backed by the extended agent. |
| `.streamlit/config.toml` | Dark themed Streamlit configuration. |
| `.vscode/settings.json` | Configures VS Code to use the `AC_PT_OCT` Python environment. |
| `output/01_complaint_run.png` | Screenshot of a successful complaint investigation. |
| `output/02_memory_followup.png` | Screenshot showing a memory-aware follow-up complaint. |
| `output/complaint_handler_mind_map_v2.png` | Mind map of the complaint handler's architecture and project structure. |
| `requirements.txt` | Project dependency list for the `AC_PT_OCT` environment. |
| `.gitignore` | Excludes local environment files such as `.env`. |

## Requirements and configuration

The application runs in the `AC_PT_OCT` Conda environment and uses these Python packages:

- `streamlit`
- `python-dotenv`
- `langchain`
- `langchain-core`
- `langchain-openai`
- `langgraph`
- `pydantic`

Install them in the active project environment with:

```bash
python -m pip install streamlit python-dotenv langchain langchain-openai langgraph pydantic
```

The application expects an OpenAI API key in the `OPENAI_API_KEY` environment variable. A local `.env` file can provide the key because `load_dotenv()` is called at startup. The `.env` file is ignored by Git and must not be committed.

The configured model is `gpt-4o-mini` with a temperature of `0.7`. The government-files helper uses a second instance of the same model with a temperature of `0.3`.

## Architecture and execution flow

1. The application loads environment variables and validates `OPENAI_API_KEY`.
2. Two `ChatOpenAI` instances are created for the main agent and the government-files helper.
3. The agent is built with LangChain's `create_agent` function.
4. The agent receives a complaint as a `HumanMessage`.
5. The model selects and calls relevant tools in a flexible order.
6. Tool results are combined into a creative final response.
7. The extended implementation stores conversation state with LangGraph's `InMemorySaver`.
8. A thread ID allows follow-up complaints to reference earlier complaints.
9. `ToolUsageTracker` records tool calls, sequences, elapsed time, and cumulative statistics.

## Freeform agent versus structured workflow

This lab uses a freeform LangChain agent. The model decides which tools are relevant, how many tools to call, and what order to use. That flexibility is appropriate for open-ended fictional complaints where there may be several useful interpretations or creative solutions.

A structured LangGraph workflow would define explicit nodes, transitions, and conditions. For example, every complaint could be routed through records, then party advice, then a final resolution step. This would make the process more predictable and easier to validate, but less exploratory.

The extended project uses LangGraph's `InMemorySaver` for conversation persistence, but the complaint investigation itself remains freeform. This demonstrates the difference between using LangGraph for state management and using LangGraph to enforce a strict workflow.

| Approach | Strength | Trade-off |
|---|---|---|
| Freeform LangChain agent | Flexible tool selection and creative chaining | Tool order and exact responses can vary |
| Structured LangGraph workflow | Predictable steps, branching, and validation | Less flexible for unexpected or imaginative requests |

For this lab's creative complaint domain, the freeform approach is the better fit. A structured workflow would be preferable for repeatable business processes, safety-sensitive decisions, or tasks requiring a guaranteed sequence.

The overall architecture and project structure are summarized in the [complaint-handler mind map](output/complaint_handler_mind_map_v2.png).

## Available tools

### `consult_demogorgon(complaint)`

Returns a randomly selected Demogorgon perspective. The response is fictional and intentionally humorous.

### `check_hawkins_records(query)`

Searches an in-memory set of Hawkins records covering portals, monsters, psychics, and electricity.

### `cast_interdimensional_spell(problem, creativity_level)`

Uses the Pydantic `SpellInput` schema. `low`, `medium`, and `high` select one, two, or three fictional spells respectively.

### `gather_party_wisdom(question)`

Returns advice from Mike, Dustin, Lucas, and Will using a small in-memory knowledge base.

### `consult_eleven(topic)`

Provides fictional guidance about psychic strain, dimensional rifts, and emotional or sensory links.

### `check_government_files(inquiry)`

Uses the helper LLM and a prompt template to produce a concise semantic summary of redacted government files. It accepts synonyms and variations that simple keyword matching may miss.

## Memory and follow-up conversations

The extended agent uses:

```python
checkpointer = InMemorySaver()
```

Each request passes a configurable `thread_id`. Requests with the same thread ID share the conversation history, allowing follow-up complaints such as asking how a new issue connects to an earlier one.

The Streamlit interface exposes the thread ID as the `Session ID` field. The interface also keeps displayed responses in `st.session_state`.

## Tool usage tracking

`ToolUsageTracker` extends LangChain's `BaseCallbackHandler` and records:

- total tool calls;
- per-tool call counts;
- the most-used tool;
- chronological tool sequences;
- per-complaint elapsed time;
- per-complaint tool sequences.

The Streamlit sidebar displays these statistics and includes a button to clear the visible history and reset the tracker.

## Running the project

Activate the project environment:

```bash
conda activate AC_PT_OCT
```

Run the Streamlit application:

```bash
streamlit run app_streamlit.py
```

Alternatively, run the original command-line implementation:

```bash
python normalobjects_langchain.py
```

The CLI processes two sample complaints by default. The extended module processes three sample complaints when run directly, including a memory-related follow-up.

## Evidence of successful execution

### Reproducible evidence block

**Input complaint**

```text
A demogorgon knocked over my garden wall and left glowing slime near the alley—what do Hawkins records say about it?
```

**Observed tool sequence**

```text
check_hawkins_records
```

**Final output**

```text
It seems our Hawkins historical records are a bit vague on the specifics of your glowing slime incident. They do mention, however, that the area has seen its fair share of unexplained events, likely due to the occasional demogorgon escapade.

Given this context, it sounds like your garden wall was simply in the wrong place at the wrong time. Would you like me to consult the Demogorgon for its perspective on this wall-crashing event?
```

**Evidence**

The complete interaction, response, tool count, and timing are captured in [`output/01_complaint_run.png`](output/01_complaint_run.png).

### Observed failure and limitation

During testing, a complaint containing the word `demogorgons` did not match the `monsters` record in `check_hawkins_records`. The tool uses simple case-insensitive substring checks, so related words and synonyms are not automatically recognized.

The observed effect was a generic fallback response instead of the more specific monster record. The application continued normally and the agent could call other tools, so this was a graceful limitation rather than a crash.

A future improvement would be to normalize terms such as `demogorgon`, `demogorgons`, and `monsters`, or replace the keyword lookup with semantic retrieval.

### Reusable rule for the next lab

> When evaluating an agent, record the exact input, tool sequence, final output, and one limitation so the behavior can be reproduced and explained.

### Streamlit complaint run

[`output/01_complaint_run.png`](output/01_complaint_run.png) shows:

- the NormalObjects Complaint Bureau interface with Session ID `streamlit-session-1`;
- the initial complaint about a knocked-over garden wall and glowing slime;
- a response from Hawkins records offering to consult the Demogorgon;
- `1` tool call (`check_hawkins_records`) with `Total Tool Calls: 1` and `Total Time: 4.55s` in the sidebar.

### Memory-aware follow-up

[`output/02_memory_followup.png`](output/02_memory_followup.png) shows:

- a follow-up request in the same session to cast the Wall Restoration and Slime Purification spell on the knocked-over wall and glowing slime;
- a response referencing the knocked-over wall and glowing slime from the earlier complaint;
- two tools executed on the follow-up turn (`consult_demogorgon -> cast_interdimensional_spell` in `5.77s`);
- updated sidebar metrics showing `Total Tool Calls: 3`, `Total Time: 10.32s`, and `Most used tool: consult_demogorgon` (`1` call each for `consult_demogorgon`, `check_hawkins_records`, and `cast_interdimensional_spell`).

### Local validation

The following checks were completed:

- `normalobjects_langchain.py`, `normalobjects_extended.py`, and `app_streamlit.py` pass Python compilation.
- `streamlit`, `python-dotenv`, `langchain`, `langchain-core`, `langchain-openai`, `langgraph`, and `pydantic` are installed in `AC_PT_OCT`.
- The Streamlit application starts successfully and produces responses through the extended agent.

## Requirements checklist

| Requirement | Evidence | Status |
|---|---|---|
| LangChain agent | `create_agent` in both Python implementations | Complete |
| OpenAI chat model | `ChatOpenAI` configured with `gpt-4o-mini` | Complete |
| Custom tools | Six tools in `normalobjects_extended.py` | Complete |
| Structured tool input | Pydantic `SpellInput` schema | Complete |
| Tool tracking | `ToolUsageTracker` callback handler | Complete |
| Conversation memory | LangGraph `InMemorySaver` and thread IDs | Complete |
| User interface | `app_streamlit.py` | Complete |
| Session history | Streamlit session state and thread ID input | Complete |
| Visual proof | Two screenshots in `output/` | Complete |
| Secret protection | `.env` excluded by `.gitignore` | Complete |

## Limitations

- The fictional records are hard-coded rather than loaded from a real database or retrieval system.
- Random tool responses mean that exact output can differ between runs.
- `InMemorySaver` stores memory only while the application process is running.
- The application requires a live OpenAI API key.
- There is no automated test suite yet.
- Dependency names are listed in `requirements.txt`; versions are not pinned yet.
- The **Clear History & Reset Stats** button clears displayed history and tracker statistics, but not the agent's `InMemorySaver` memory, so follow-ups with the same session ID can still reference earlier complaints.

## Possible future improvements

1. Pin dependency versions in `requirements.txt` or add a `pyproject.toml`.
2. Add tests for tool behavior, schema validation, fallback responses, and usage statistics.
3. Replace in-memory records with a persistent retrieval source.
4. Add a persistent checkpointer for memory across application restarts.
5. Move agent construction behind a factory function to simplify testing.
