# Lab proof — NormalObjects Creative Complaint Handler

**Result.** One real LangChain tool call retrieved the fictional Hawkins record HK-P01. The final answer quoted the exact tool result. The offline demo scripts the tool choice and assembles its answer from the runtime `ToolMessage`. OpenAI's tool selection and answer generation remain untested.

## 1. Run the workflow

Keep [normalobjects_langchain.py](normalobjects_langchain.py) and [requirements.txt](requirements.txt) beside this file. In a Python 3.11+ environment, run:

```bash
python -m pip install -r requirements.txt
python normalobjects_langchain.py
```

Verified with Python 3.12.14. The default run needs no API key and makes no provider request.

`Complaint → model emits tool name and arguments → LangChain runs the Python tool → ToolMessage → model produces the answer`

The mounted tools consult Hawkins records, gather party advice, sample a Demogorgon response, and generate one to three fictional spells. The first two use keyword lookups. The latter two use random selection. The record tool reads a hardcoded dictionary in the Python file.

## 2. Inspect the evidence

Captured from `python normalobjects_langchain.py`:

```text
MODE offline scripted model
QUERY My hallway has a portal. What does the Hawkins record recommend?
TOOL CALL {"name": "check_hawkins_records", "args": {"query": "My hallway has a portal. What does the Hawkins record recommend?"}, "id": "records-1", "type": "tool_call"}
TOOL RESULT [records-1] check_hawkins_records: Record HK-P01: Mark both sides of the doorway with chalk and log the time it appeared.
FINAL According to check_hawkins_records, "Record HK-P01: Mark both sides of the doorway with chalk and log the time it appeared."
```

The tool request and result share the ID `records-1`. The result contains HK-P01 and both actions cited in the final answer: mark both sides of the doorway and log when it appeared. The tool result supplies no portal cause or resolution status.

## 3. Reproduce a retrieval failure

```bash
python normalobjects_langchain.py "A rift opened in my hallway. What does the record recommend?"
```

```text
QUERY A rift opened in my hallway. What does the record recommend?
TOOL CALL {"name": "check_hawkins_records", "args": {"query": "A rift opened in my hallway. What does the record recommend?"}, "id": "records-1", "type": "tool_call"}
TOOL RESULT [records-1] check_hawkins_records: No Hawkins record matched the search terms.
FINAL The Hawkins records provide insufficient evidence to answer this complaint.
```

The source contains a record for `portal`. A literal substring search misses the synonym `rift`. A live model could receive this miss and still write a plausible invented case number or resolution. The prompt asks it to report uncertainty. A production workflow could enforce a response that requests clarification or routes to human review when no relevant record is found.

## 4. Evaluate the design

- The three offline inputs exercised a portal hit, a synonym miss, and a case-insensitive lookup for `ELECTRICITY` that returned HK-E04. Direct checks exercised all four tools, including the three spell counts and the party fallback.
- The proof observed one tool per complaint. With the live model, multiple tool calls can appear in the trace and the model chooses their order. When a complaint policy requires an exact sequence, a lookup followed by a fixed decision rule makes that order explicit.
- For a procurement workflow, the same trace would connect an RFQ decision to the exact specification excerpt or catalog record. A run log shows what the model received. Reviewing the claim against the excerpt shows whether the decision is supported.

## 5. Optional live run

Supply `OPENAI_API_KEY` as a local environment variable and keep it out of the submission. `--live` sends billable OpenAI requests. This lab verified model and graph initialization locally.

```bash
python normalobjects_langchain.py --live "A portal opened near the stairs. Check the Hawkins records, then ask Dustin for an idea."
```

Inspect the tool names, call IDs, and results. Check that the final answer cites the record and labels Dustin's advice as a suggestion.

[LangChain agents documentation](https://docs.langchain.com/oss/python/langchain/agents)
