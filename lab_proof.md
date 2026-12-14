# Lab Proof – NormalObjects: Creative Complaint Handler (LangChain)

**Student:** Moritz Glas · **Lab:** Week 8, Lab 1 of the NormalObjects project

## 1. Goal and artifacts

**Goal:** Build "Becma's Chaos Mode", a freeform LangChain agent that answers complaints about the Normal Objects universe. The agent chains four themed tools in whatever order it finds useful. It is the freeform counterpart to Lab 2, which rebuilds the same idea as a structured LangGraph workflow.

| File | Purpose |
|---|---|
| [`normalobjects_langchain.py`](./normalobjects_langchain.py) | Main script: setup (Step 1), 4 tools (Step 2), agent + executor (Step 3), complaint runner + run logging (Step 4), `ToolUsageTracker` (Step 5) |
| [`analyze_tool_usage.py`](./analyze_tool_usage.py) | Re-analyses the saved runs without new API calls and writes the comparison report |
| [`runs/agent_runs_v1_before_fix.md`](./runs/agent_runs_v1_before_fix.md) | Evidence: first run, original prompt |
| [`runs/agent_runs_v2_hallucinated_tools.md`](./runs/agent_runs_v2_hallucinated_tools.md) | Evidence: failed first fix (agent invented tool usage) |
| [`runs/agent_runs_v3_final.md`](./runs/agent_runs_v3_final.md) | Evidence: final version, all 4 complaints |
| [`runs/tool_usage_analysis.md`](./runs/tool_usage_analysis.md) | Analysis document: tool usage statistics for v1–v3 |
| [`requirements.txt`](./requirements.txt), [`.env.example`](./.env.example) | Setup (the real `.env` is git-ignored) |

**How to run**

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # add your OPENAI_API_KEY
python normalobjects_langchain.py # runs all 4 complaints (real API calls)
python analyze_tool_usage.py      # analysis only, no API calls
```

**Stack:** `gpt-4o-mini` (temperature 0.7), LangChain 1.x with the classic `AgentExecutor` + `create_openai_tools_agent` from `langchain-classic`. I chose the classic executor because it offers `max_iterations` (loop protection) and `return_intermediate_steps` (needed for the tool tracking).

## 2. What I built

- **Four tools** (`@tool`): `consult_demogorgon` (random chaotic answer), `check_hawkins_records` and `gather_party_wisdom` (keyword lookup for portal, monsters, psychics, electricity), `cast_interdimensional_spell` (1–3 random spells depending on `creativity_level`).
- **Changes vs. the template:** `creativity_level` falls back to "medium" instead of raising a `KeyError` on unexpected values; the docstrings list the supported keywords, because the docstring is the only thing the LLM sees; typos in the records text were corrected.
- **Agent:** a system prompt defining the role, the answer format and the tool rules; `AgentExecutor` with `max_iterations=6`, `handle_parsing_errors=True` and `return_intermediate_steps=True`.
- **Run logging:** every run is saved as JSON + Markdown (complaint → tool calls with inputs/outputs → final answer).
- **`ToolUsageTracker`:** stores one tool sequence **per complaint**. The template's flat list mixed tools from different complaints into the same "sequence". The tracker also counts runs without tools, guardrail retries, never-used tools and unique tool orders.

## 3. One run: input, evidence, final output

**Input** (v3, run 2): `The portal opens on different days—is there a schedule?`

**Evidence: tool calls made by the agent** (from [`runs/agent_runs_v3_final.md`](./runs/agent_runs_v3_final.md))

| # | Tool | Input chosen by the agent | Tool output (shortened) |
|---|---|---|---|
| 1 | `check_hawkins_records` | `query: "portal schedule"` | Portals opened on various dates with no clear pattern; weather and electromagnetic activity seem involved. |
| 2 | `gather_party_wisdom` | `question: "Is there a schedule for when the portals open?"` | Mike: portals open near strong emotional events… Dustin: pattern related to the Mind Flayer. |
| 3 | `consult_demogorgon` | `complaint: "portal schedule"` | The problem might be temporal – time works differently in the Upside Down. |
| 4 | `cast_interdimensional_spell` | `problem: "unpredictable portal openings", creativity_level: "medium"` | Salt circle + compass; play "Running Up That Hill" backwards. |

**Final output**

> I understand your frustration with the unpredictable portal openings—it's certainly perplexing!
>
> After checking Hawkins records, it appears there's no clear schedule for the portals. They open based on various factors, including emotional events and electromagnetic activity. The party confirmed this, noting the influence of the Mind Flayer. The Demogorgon hinted that time behaves differently in the Upside Down, adding to the chaos.
>
> As a creative solution, I suggest you create a salt circle and place a compass in the center to stabilize the magnetic anomalies. Then, play "Running Up That Hill" backwards at the exact location of the issue. The temporal resonance from the song could help to regulate those unpredictable portal openings. Good luck!

Every source mentioned in the answer matches a real tool call in the evidence table.

## 4. Failures and limitations

### Failure A (v1): tool calls written as text instead of executed
With the original prompt, the model often requested several tools at once (parallel tool calls) and mixed them with chat text. In run 1 it **wrote the tool calls as a JSON block into its answer** (`"tool_uses": [{"recipient_name": "functions.check_hawkins_records", ...}]`) instead of executing them. In run 4 it ended with *"I'll consult the Demogorgon… Executing the consultation now."* but never called the tool. `AgentExecutor` treats any message without a real tool call as the final answer, so both were returned to the user as-is. → [`agent_runs_v1_before_fix.md`](./runs/agent_runs_v1_before_fix.md)

### Failure B (v2): my first fix made it worse, and the agent invented sources
Fix 1: `parallel_tool_calls=False` plus the prompt rule *"Only write text once you are completely done."* Result: 3 of 4 runs finished in about 3 seconds with **zero tool calls**, yet the answers claimed *"I first checked Hawkins historical records… Next, I consulted the Demogorgon… Finally, I gathered wisdom from the party."* None of these calls happened. This is the most dangerous failure, because the answer looks perfectly fine. → [`agent_runs_v2_hallucinated_tools.md`](./runs/agent_runs_v2_hallucinated_tools.md)

### Fix 2 (v3): prompt rules + a guardrail in code
- Prompt: "You MUST call at least one tool before you answer", "NEVER claim you consulted a source unless you received its result", "Always finish with `cast_interdimensional_spell`".
- Code guardrail in `handle_complaint()`: if `intermediate_steps` is empty, retry once with a reminder and log `guardrail_retry: true`.
- Result: 4/4 runs used real tools; the guardrail was not needed in this run but stays as a safety net.

### Remaining limitations (v3)
- **Keyword matching is brittle.** For the Demogorgon complaint the agent searched the records twice ("Demogorgon eating behavior", "Demogorgon behavior patterns") and only got the fallback, because the key is `monsters`. In run 4 it searched "electricity monsters", but the tool returns only the **first** match, so the electricity record was lost.
- **`creativity_level` was never changed**: always "medium" in all runs.
- **Randomness**: `random.choice`/`random.sample` plus temperature 0.7 means the same complaint gives different answers, so runs are hard to reproduce and test.

## 5. Analysis: tool usage (Step 5)

From [`runs/tool_usage_analysis.md`](./runs/tool_usage_analysis.md):

| Version | Tool calls | Avg tools / complaint | Runs without tools | Never used | Unique tool orders |
|---|---|---|---|---|---|
| v1 original | 6 | 1.5 | 1 | demogorgon, spell | 2 of 4 |
| v2 strict prompt | 4 | 1.0 | **3** | – | 2 of 4 |
| v3 final | 17 | 4.25 | 0 | – | 2 of 4 |

**Tool chaining patterns**
- v1: always `records → party` (often in parallel); the agent ignored the "good habit" in the prompt and invented its own spells instead of using the spell tool.
- v3: 3 of 4 runs used exactly `records → party → demogorgon → spell`. Only the Demogorgon complaint differed: it started with the Demogorgon and searched the records a second time after a miss. That shows the flexibility: the agent can react to a bad result by rephrasing.

**Key insight:** to make the freeform agent reliable, I ended up prompting it into a fixed workflow and adding a code check, which is a structured workflow without any guarantee. The prompt is a request, not a rule.

## 6. Freeform agent vs. structured workflow (LangGraph)

| | Freeform (this lab) | Structured (LangGraph, Lab 2) |
|---|---|---|
| Tool order | decided by the LLM, can adapt (e.g. retry a search) | defined as graph edges, always the same |
| Guarantees | none: tools may be skipped, faked or announced | every node runs; the order is enforced |
| Checking the answer | only via extra code around the executor | can be its own node (e.g. "validate → loop back") |
| Setup effort | low: tools + prompt | higher: state, nodes, edges |
| Debugging | read verbose logs, behavior varies per run | each node's input/output is inspectable |

**When freeform fits:** open-ended, creative or exploratory tasks where a missed step is cheap (brainstorming, entertainment, research drafts).
**When structured fits:** anything where a skipped or faked step matters, such as customer complaints with required steps, compliance, or data pipelines.

**Pitfalls to compare in Lab 2**
1. Skipped tools / answers without any tool call (v2)
2. Tool calls written as text, or "announced" instead of executed (v1)
3. Claimed sources that were never consulted (v2)
4. Same complaint gives a different tool order and answer each run
5. The prompt "workflow" is followed only sometimes (v1 vs. v3)
6. Brittle keyword tools: the agent can rephrase, but cannot know the hidden keys

## 7. Reusable rule for the next lab

**Never trust what an agent says it did; check the trace.** Log `intermediate_steps` from the first run, compare the sources named in the answer with the tools actually called, and enforce critical steps in code (or in the graph), not only in the prompt.
