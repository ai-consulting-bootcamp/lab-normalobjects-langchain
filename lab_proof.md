# Lab proof: NormalObjects Creative Complaint Handler (LangChain)

Lab 1 of the NormalObjects project. A LangChain agent ("Becma's Chaos Mode") answers complaints about the Normal Objects universe by choosing freely among four themed tools.

## Files

| File | What it is |
|---|---|
| [normalobjects_langchain.py](normalobjects_langchain.py) | Full code: setup, 4 tools, agent, complaint handler, tool usage tracker |
| [run_output.txt](run_output.txt) | Complete terminal output of the run documented below |

## How to run

```
pip install langchain langchain-openai python-dotenv
python normalobjects_langchain.py
```

Requires a `.env` file with `OPENAI_API_KEY`. The `.env` file is excluded via `.gitignore`.

Environment of the documented run: Python with langchain 1.6.0, model gpt-4o-mini, temperature 0.7, run on 2026-12-12.

## Changes from the lab template, and why

| Change | Reason |
|---|---|
| `create_agent` instead of `AgentExecutor` + `create_openai_tools_agent` | In LangChain v1, `AgentExecutor` can no longer be imported from `langchain.agents`; it moved to the separate `langchain-classic` package. `create_agent` is the current recommended API ([LangChain v1 migration guide](https://docs.langchain.com/oss/python/migrate/langchain-v1)). |
| `config={"recursion_limit": 12}` instead of `max_iterations` | Same purpose (stop runaway loops). About 2 steps per tool round, so roughly 5 tool calls maximum per complaint. |
| Tool list printed with `for t in tools` instead of `for tool in tools` | The template's loop variable overwrites the imported `@tool` decorator, so any tool defined after that loop would fail. |
| `levels.get(creativity_level.lower(), 2)` in `cast_interdimensional_spell` | The template's `dict[key]` lookup raises a `KeyError` if the model passes any value other than low/medium/high. Tested with "extreme": returns 2 spells instead of crashing. |
| Tool docstrings for records and party list their four topic words | The agent reads docstrings to choose queries; listing the keywords raises the chance of a match. |
| `ToolUsageTracker.track_run()` takes the full list of tools per complaint, fed from the agent's messages | The template tracker was never connected to the agent (it would report 0 calls) and stored all tool names in one flat list, so sequences mixed complaints. |

## One run: input, evidence, output

**Input:** `The portal opens on different days. Is there a schedule?` (sample complaint 2)

**Evidence (tool calls and results, results cut at 120 characters):**

```
TOOL CALL: check_hawkins_records({'query': 'portal'})
TOOL CALL: gather_party_wisdom({'question': 'Is there a schedule for the portal openings?'})
TOOL RESULT (check_hawkins_records): Records show portals have opened on various dates with no clear pattern. Weather, electromagnetic activity, and unknown ...
TOOL RESULT (gather_party_wisdom): Mike: 'Portals are unpredictable, but they usually open near strong emotional events or electromagnetic disturbances.' D...
```

**Final output:**

> It appears that the portals in Hawkins do not follow a strict schedule. Historical records indicate they open on various dates influenced by weather, electromagnetic activity, and other mysterious factors. According to Mike and Dustin, these portals often activate around strong emotional events or disturbances caused by the Mind Flayer.
>
> So, if you're hoping for a calendar, you might want to invest in a good crystal ball instead! As a creative fix, I suggest throwing a "Portal Prediction Party" where everyone brings their emotional baggage. Who knows? Maybe the combined angst will summon a portal on schedule!

Both facts in the answer (no clear pattern; emotional events and electromagnetic disturbances) trace back to the two tool results above.

**Tool usage across both test complaints:**

```
Total tool calls: 4
Tool usage counts: {'consult_demogorgon': 1, 'check_hawkins_records': 2, 'cast_interdimensional_spell': 0, 'gather_party_wisdom': 1}
```

## Failure / limitation

**The agent skipped the spell tool and invented its own fix.** The system prompt asks for "one creative fix" at the end of each answer. In both complaints of the documented run, and in an earlier single-complaint run, `cast_interdimensional_spell` was called 0 times. The answers still present a fix ("Snack-o-Meter", "Portal Prediction Party", and in the earlier run "how about casting a spell"), written by the model without any tool. Read on its own, the final answer gives no sign of this; only the tool-call log shows it.

Cause: with free tool choice, nothing forces a specific tool to run. The prompt describes the outcome (a fix), not the tool to produce it.

Possible fixes: name the tool in the prompt ("use cast_interdimensional_spell for the fix"), which is still not guaranteed; or make the spell step a fixed node in a workflow, which is the Lab 2 approach.

## Other observations (pitfalls to compare with Lab 2)

1. **No real chaining.** In every run, the model requested both tools in a single step and they ran in parallel; neither tool received the other's output. The tracker's `A -> B` notation therefore suggests an order that did not exist. In two runs of complaint 1 the same two tools appeared in opposite orders.
2. **The prompt's minimum became the maximum.** The prompt says "combine at least two different sources"; every complaint used exactly two.
3. **Keyword tools depend on the prompt.** `check_hawkins_records` matches exact words. Called directly with "demogorgons eating people", it returns "not found". The agent only reached the monsters record because the prompt lists the topic words. Without that line, complaint 1 would likely miss (not tested).
4. **Non-repeatable output.** Tools 1 and 3 are random and the model runs at temperature 0.7, so the same command gives different tool choices and answers. Any evaluation needs several runs, not one.
5. **`create_agent` already runs on LangGraph.** LangChain v1's `create_agent` is built on LangGraph ([LangGraph v1 release notes](https://docs.langchain.com/oss/python/releases/langgraph-v1)). The difference in Lab 2 is therefore who decides the order of steps (the model here, the developer in Lab 2), not the underlying library.

## When this approach fits

Free tool choice suits open-ended tasks where any combination of sources gives an acceptable answer and a skipped tool costs little, such as brainstorming or first-pass triage. It does not suit tasks where a specific step must always run or must be auditable, because the only proof of what ran is the message log, and point 1 above shows the final answer can hide a skipped step.
