# LAB - NormalObjects Creative Complaint Handler (LangChain)
delivered by Carolina Uchoa, December 2026

## 1. Overview
We built "Becma's Chaos Mode", a creative AI agent that handles complaints about inconsistencies in the Normal Objects universe. This agent uses LangChain's flexible tool-calling to explore creative solutions without strict rules.

**Lab goal:** build a free-form tool-calling agent, test it on 4 sample complaints, analyse how it chains its tools, and note what to compare with the structured LangGraph version in Lab 2.

**Artifact changed:** [`normalobjects_langchain.py`](normalobjects_langchain.py)

## 2. Files
| File | Description |
|---|---|
| [`normalobjects_langchain.py`](normalobjects_langchain.py) | Full code (setup, tools, agent, tests, tracker) |
| [`run_output.txt`](run_output.txt) | Full console output of Run 2 (examples and text analysis below) |
| [`run3_output.txt`](run3_output.txt) | Full console output of Run 3 (source of the chart) |
| [`step5_analysis.png`](step5_analysis.png) | Step 5 charts: calls per tool, tool order, tool → next tool (Run 3) |
| [`requirements.txt`](requirements.txt) | Pinned package versions |
| [`.env.example`](.env.example) | Template for the API key, never the real key |

## 3. Setup
```bash
pip install -r requirements.txt
cp .env.example .env   # then paste your OpenAI key into .env
python normalobjects_langchain.py > run_output.txt
```
The last cell also saves `step5_analysis.png` (needs `matplotlib`, included in `requirements.txt`).
- Model: `gpt-4o-mini`, temperature `0.7`
- LangChain version: `1.6.0` (langchain-core `1.9.4`, langchain-openai `1.8.9`, langgraph `1.3.3`)
- Agent style: v1 `create_agent` (not the classic `AgentExecutor` + `create_openai_tools_agent`)

The file is split into `# %%` cells (Step 1 to Step 5), so it can run as a script or cell by cell in the VS Code Interactive window. The API calls sit behind `if __name__ == "__main__":`, so importing the file doesn't trigger them.

## 4. Architecture

### Step 2: Tools
The agent has 4 tools, which are its only way to learn anything about the Normal Objects universe. Each one is a Python function exposed to the LLM through the `@tool` decorator.

The agent never sees the code, only each tool's name, docstring and arguments, so the docstrings decide which tool it calls and what it passes in.

| Tool | Role | Behaviour |
|---|---|---|
| `consult_demogorgon` | Chaotic witness | Returns 1 of 3 random answers |
| `check_hawkins_records` | Official records | Keyword lookup (portal, monsters, psychics, electricity) |
| `cast_interdimensional_spell` | Solution generator | 1–3 random spells (low/medium/high) |
| `gather_party_wisdom` | Expert opinions | Keyword lookup, with a "huddle" fallback |

No order is set: the agent chains the tools however it decides.

Each tool is tested directly (without the agent) in the "STEP 2 (test)" cell: a match, case-insensitivity, the fallback, and every creativity level.

**Limitations found while testing:**
- The keyword matching is fragile: "demogorgons" doesn't match "monsters".
- The template's `{"low": 1, ...}[creativity_level]` raised a `KeyError` on an invalid level such as `"extreme"`. **Fixed:** the level is normalised (`strip().lower()`) and unknown values fall back to medium with `.get(..., 2)`.
- Results change on every run because of `random` and `temperature=0.7`.

### Step 3: Agent and prompt
Step 3 connects the tools to the LLM so it can reason, decide which tool to call, read the result, and repeat until it has an answer. With the v1 API it takes two parts:

- `Prompt`: the agent's instructions (personality, rules, answer format).
- `Agent` (`create_agent`): the LLM, the tools and the prompt. It is a LangGraph graph under the hood, which also runs the loop: it calls the tools the model picks, sends the results back, and stops when the model gives a final answer or the recursion limit is reached. In the classic API this loop was a separate `AgentExecutor`.

Think of it like this: the model says "call the records with 'portal'", the graph runs the tool and returns the answer, the model thinks again, and so on.

**System prompt summary:**
- Persona: Becma, the chaotic but well-meaning clerk of the Complaint Bureau.
- Call at least 2 different tools per complaint, in any order.
- Keyword hints for the lookup tools ("a demogorgon counts as monsters", "power lines count as electricity").
- Only `low` / `medium` / `high` for `creativity_level`.
- Take the Official fix from `cast_interdimensional_spell`; don't invent one. *(Added after Run 1, see section 6.)*
- Fixed answer format: Findings, Becma's verdict, Official fix. Under 200 words.

**Settings:** `recursion_limit=12` (passed in the invoke config). Each model call and each tool run is one graph step, so this allows about 5 rounds of tool calls. It does the same job as `max_iterations` in `AgentExecutor`.

### Step 4: Testing with Sample Complaints
Sent the 4 sample complaints to the agent, one at a time, and logged every tool call with its arguments in `run_log`, which Step 5 analyses.

- With the v1 API, each complaint is sent as a chat message instead of `{"input": ...}`.
- Tool calls are read from the AI messages' `tool_calls` and printed with their arguments.
- `recursion_limit=12` prevents endless loops (not reached in any of the 3 runs).

#### Example run (Run 2)

**Input**
```
Why do creatures and power lines react so strangely together?
```

**Evidence (tool calls)**
```
1. check_hawkins_records({'query': 'electricity'})
2. gather_party_wisdom({'question': 'creatures and electricity'})
3. consult_demogorgon({'complaint': 'creatures and power lines react strangely together'})
4. cast_interdimensional_spell({'problem': 'creatures and power lines react strangely together', 'creativity_level': 'medium'})
```

**Final output (shortened)**
```
**Findings:**
1. Hawkins records reveal a history of electrical anomalies, indicating a
   connection between the Upside Down and electromagnetic fields.
2. The D&D party suggests the Upside Down interferes with electrical systems,
   creating strange feedback loops.
3. The Demogorgon hints at a temporal aspect: time works differently in the
   Upside Down.

**Becma's verdict:** The strange reactions stem from a chaotic relationship
with electricity and time in the Upside Down, like a dance out of sync with
the music of our world.

**Official fix:** Gather a lighter, a compass, and something personal.
Arrange them in a triangle while focusing on the situation. Chant "Becma
Becma Becma" three times while holding a Walkman.
```
Both parts of the fix are spells returned by `cast_interdimensional_spell` (medium = 2 spells), not invented by the LLM. The agent also used the keyword hint straight away (`electricity`, not "power lines").

Full output of all 4 complaints: [`run_output.txt`](run_output.txt)

### Step 5: Analyse agent behaviour
`ToolUsageTracker` is filled from Step 4's `run_log` instead of calling the agent again, so the analysis describes exactly the run above and costs no extra API calls. Besides the template's statistics, it reports unused tools, the sequence per complaint, and whether every complaint used the same order.

**Result (Run 2):**
```
Total tool calls: 15
Average calls per complaint: 3.8
Most used tool: check_hawkins_records
Unused tools: none

Calls per tool:
  consult_demogorgon          ██ 2
  check_hawkins_records       █████ 5
  cast_interdimensional_spell ████ 4
  gather_party_wisdom         ████ 4

Tool sequence per complaint:
  1. records -> party -> records -> demogorgon -> spell
  2. records -> party -> spell
  3. records -> party -> spell
  4. records -> party -> demogorgon -> spell

Every complaint used the same order: False
```

**Chaining patterns observed:**
- **Gather, then solve.** Every complaint starts with `check_hawkins_records`, then `gather_party_wisdom`, and ends with `cast_interdimensional_spell`. The agent built a "research first, fix last" process on its own.
- **The Demogorgon is optional.** It was only consulted when the records gave little (complaint 1) or the topic was about creatures (complaint 4).
- **Retry on failure.** In complaint 1 the records returned the fallback, so the agent searched again with a different query.
- **Effort varies:** 3 to 5 calls per complaint, depending on how useful the first answers were.
- **Before vs after the prompt fix:** in Run 1 the spell tool was never called and the order varied more. One prompt line made the spell tool the final step every time, so the sequences moved closer to a fixed workflow.

#### Visual analysis (Run 3)
A last cell turns the same `run_log` into three charts and saves them as [`step5_analysis.png`](step5_analysis.png). It needs no extra API calls. It shows the same three things Step 5 asks for: which tools were used, how they were chained, and how far the order is from a fixed workflow. The charts come from a new run (Run 3), so the numbers differ from Run 2 above. Full output: [`run3_output.txt`](run3_output.txt).

![Step 5 analysis: calls per tool, tool order per complaint, tool → next tool (Run 3)](step5_analysis.png)

| Chart | What it shows (Run 3) |
|---|---|
| **Calls per tool** | 17 calls in total (4.2 per complaint): records 7, party wisdom 6, demogorgon 2, spell 2. |
| **Tool order per complaint** | Every complaint starts with records → party wisdom, then the paths split: from 2 steps (C2) to 7 (C1). **C2 and C3 have no spell cell**: the agent answered without calling the spell tool. |
| **Tool → next tool** | Records → party wisdom 6 times is the agent's habit. Party wisdom → records 3 times shows retries when a lookup failed. In a fixed workflow each row would have a single 1. |

How to read the comparison with a structured approach: a fixed workflow would give 4 identical rows in the order chart, and every row of the transition chart would point to exactly one next tool. The uneven rows and scattered transitions show the agent picking its own path each time.

## 5. Final output
**Example input, evidence and final output:** see [Example run (Run 2)](#example-run-run-2) in section 4.

- Run 2: all 4 answers used the required format (Findings, Becma's verdict, Official fix). Every fix came from the spell tool.
- Run 3: the format held, but 2 of the 4 fixes were invented (see section 6.1).
- No run hit the recursion limit.

Full outputs: [`run_output.txt`](run_output.txt) (Run 2) and [`run3_output.txt`](run3_output.txt) (Run 3).

## 6. Failures & Limitations

### 1. The spell tool was never used in Run 1 (main failure, fixed)
In Run 1, `cast_interdimensional_spell` was called **0 times in 4 complaints**. Yet every answer had an "Official fix" with a named spell: "Sniff Out Snacks", "Emotional Echo", "Vision Clarity", "Dimensional Flux Stabilizer". None of these came from the tool. **The LLM invented them.** Two answers even cited a "(creativity level: medium)" that no tool ever returned.

**Why it matters:** the answers *looked* complete. But one step was silently skipped. Only the tool-call log showed it.

**Fix applied:** I added one line to the system prompt: *"Always get the Official fix from cast_interdimensional_spell. Do not invent your own spell."* In Run 2 the tool was called in **4 of 4** complaints.

**Remaining risk, confirmed in Run 3:** the prompt line is a request, not a guarantee. Run 3 used the same prompt and code. The agent skipped `cast_interdimensional_spell` in **2 of 4** complaints (C2 and C3) and invented the fix again:
- C2 (portal): *"Emotionally Charged Portal Dance"*, after only 2 calls (records → party wisdom).
- C3 (psychics): *"Energy Amplify!"*, again with a made-up "(creativity level: medium)".

The chart shows it: those two rows have no green spell cell. The spell tool had 2 calls in Run 3, against 4 in Run 2.

**Why it happens:** this is the trade-off of a free-form agent.
- At every turn, the LLM decides whether to call another tool or to answer.
- Nothing in the code requires the spell step before the answer. The prompt only makes it more likely.
- `temperature=0.7` and a small model (`gpt-4o-mini`) add variation between runs. But the root cause is that the step isn't enforced.
- A LangGraph node would make the step mandatory. So would a code check that rejects an answer with no spell call.

### 2. Fragile keyword matching, and the agent ignoring hints
The lookup tools only match exact words. The prompt says "a demogorgon counts as monsters". Yet in complaint 1 of **all 3** runs, the agent searched "demogorgon behavior" or "demogorgon feeding patterns". It never tried `monsters`. Every lookup returned the fallback. So the Findings for that complaint are empty, and the verdict is pure invention. In complaint 4 the hint worked (`electricity`). In Run 3 it worked only after a failed first search for "creatures and power lines".

### 3. Evidence ignored in the answers (Run 1)
Some tool results never reached the final answer. In complaint 3, the Demogorgon was consulted but isn't in the Findings. In complaint 1, the party was asked twice but is never mentioned.

### 4. Non-deterministic results
`temperature=0.7` and the random tools change the results on every run. The same complaint can get a different tool sequence and a different answer. The 3 runs show it: different sequences, different spells. The spell step was followed 4/4 times in Run 2, but only 2/4 in Run 3.

### 5. Lost evidence on recursion errors
If `recursion_limit` is reached, `GraphRecursionError` is caught before the calls are logged. That complaint would then show "(no tools used)". This didn't happen in any of the 3 runs. But it's a gap in the logging.

## 7. Free-form vs structured: when to use which

**Free-form (this lab) fits when:**
- The task is open-ended, with no single right path (brainstorming, research, creative answers).
- The agent should adapt: retry a failed lookup, or skip a source that adds nothing.
- A skipped or extra step now and then is acceptable.

**Structured (LangGraph, Lab 2) fits when:**
- Some steps are required. Example: every complaint gets its official fix from the spell tool.
- Results must be repeatable, auditable, or costed in advance.
- Failures need explicit handling. Example: if the records return nothing, retry with a mapped keyword.

### LangGraph comparison - Notes for Lab 2
| Aspect | This lab (free-form LangChain) | Expected with LangGraph |
|---|---|---|
| Tool order | Chosen by the agent (always started with records, then varied) | Fixed by the graph |
| Required steps | Can be skipped. Spell tool: 0/4 in Run 1, 4/4 in Run 2 (prompt fix), 2/4 in Run 3 | Guaranteed: each step is a node |
| Effort per request | 2 to 7 calls across the 3 runs, unpredictable | Known path, predictable cost |
| Keyword mapping | Left to the LLM, which ignored the hint for "demogorgon" | Can be a deterministic node (map "demogorgon" to "monsters") |
| Creativity | High: inventive answers | Lower, more controlled |
| Debugging | Only visible through the tool-call log | Clear path, node by node |
| Best for | Open-ended, exploratory tasks | Processes that need consistency or auditing |

**Pitfalls to compare in Lab 2:**
- silently skipped steps
- invented evidence
- hints the LLM ignores
- an unpredictable number of calls
- variation between runs

**Main lesson:** freedom made the agent creative. It could also recover on its own (complaint 4). But it let the agent skip a required step without anyone noticing. A prompt rule fixed it in Run 2. Run 3 skipped it again in 2 of 4 complaints. Only a structured workflow can guarantee the step. For a real complaints process, that's a reason to prefer LangGraph.

## 8. Reusable rule for the next lab
**Check the tool-call log, not just the final answer.** A well-formatted answer can hide a skipped step or invented evidence. Log every tool call. Compare the log with what the answer claims before you trust the result.
