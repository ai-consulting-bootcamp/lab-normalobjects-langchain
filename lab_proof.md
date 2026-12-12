# Lab proof: NormalObjects Creative Complaint Handler (LangChain)

Lab 1 of the NormalObjects project. A LangChain agent ("Becma's Chaos Mode") answers complaints about the Normal Objects universe by choosing freely among four themed tools.

**Lab goal:** build a freeform tool-calling agent with LangChain and observe how it chooses and combines tools, to compare with the structured LangGraph version in Lab 2.

**Artifact changed:** [normalobjects_langchain.py](normalobjects_langchain.py) (new file, built from the lab templates with the changes listed below).

## Files

| File | What it is |
|---|---|
| [normalobjects_langchain.py](normalobjects_langchain.py) | Full code: setup, 4 tools, agent with two prompt versions, complaint handler, tool usage tracker |
| [run_output.txt](run_output.txt) | First documented run: prompt v1, complaints 1 and 2, earlier tracker version (flat `A -> B` sequences) |
| [run_output_v1_all4.txt](run_output_v1_all4.txt) | Extra test: prompt v1, all 4 complaints, tracker with tool rounds |
| [run_output_v2_all4.txt](run_output_v2_all4.txt) | Extra test: prompt v2, all 4 complaints, tracker with tool rounds |

**Why three run files.** The work happened in order: (1) a first run on complaints 1 and 2, as in the lab template, which is the "one run" evidence below; (2) reading that log showed three issues (spell tool skipped, no real chaining, only 2 complaints tested); (3) I reran the original prompt (v1) on all 4 complaints as a baseline, then a revised prompt (v2) on the same 4 complaints, to test whether the changes addressed the issues. `run_output_v1_all4.txt` and `run_output_v2_all4.txt` are that before/after pair; the comparison is in "Extra test" below.

## How to run

```
pip install langchain langchain-openai python-dotenv
python normalobjects_langchain.py v1
python normalobjects_langchain.py v2
```

`v1` is the original prompt, `v2` the prompt written to address the issues found with v1 (see "Extra test"). Without an argument the script uses `v2`. Requires a `.env` file with `OPENAI_API_KEY`; `.env` is excluded via `.gitignore`.

Environment of all runs: langchain 1.6.0, model gpt-4o-mini, temperature 0.7, 2026-12-12.

## Changes from the lab template, and why

| Change | Reason |
|---|---|
| `create_agent` instead of `AgentExecutor` + `create_openai_tools_agent` | In LangChain v1, `AgentExecutor` can no longer be imported from `langchain.agents`; it moved to the separate `langchain-classic` package. `create_agent` is the current recommended API ([LangChain v1 migration guide](https://docs.langchain.com/oss/python/migrate/langchain-v1)). |
| `config={"recursion_limit": 12}` instead of `max_iterations` | Same purpose (stop runaway loops). About 2 steps per tool round, so roughly 5 tool rounds maximum per complaint. |
| Tool list printed with `for t in tools` instead of `for tool in tools` | The template's loop variable overwrites the imported `@tool` decorator, so any tool defined after that loop would fail. |
| `levels.get(creativity_level.lower(), 2)` in `cast_interdimensional_spell` | The template's `dict[key]` lookup raises a `KeyError` if the model passes any value other than low/medium/high. Tested with "extreme": returns 2 spells instead of crashing. |
| Tool docstrings for records and party list their four topic words | The agent reads docstrings to choose queries; listing the keywords raises the chance of a match. |
| Tracker fed from the agent's real tool calls, grouped in rounds | The template tracker was never connected to the agent (it would report 0 calls) and stored all tool names in one flat list. Tools requested in the same model reply run in parallel, so the report shows them as `[A + B]`; `->` marks a later round. |
| Prompt version chosen on the command line (`v1` / `v2`) | Lets the same code produce the before/after comparison in the extra test. |

## One run: input, evidence, output

From [run_output.txt](run_output.txt), prompt v1.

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

Both facts in the answer (no clear pattern; emotional events and electromagnetic disturbances) trace back to the two tool results above. The "Portal Prediction Party" does not: see the failure below.

## Failure / limitation

**With prompt v1, the agent skipped the spell tool and invented its own fix.** Across 6 complaint runs with v1 (2 in `run_output.txt`, 4 in `run_output_v1_all4.txt`), `cast_interdimensional_spell` was called 0 times. Every answer still offered a "creative fix" (for example "Portal Prediction Party", "Psychic Energy Booster potion", "Temporal Power Lines") written by the model without any tool. Read on its own, the answer gives no sign of this; only the tool-call log shows it.

Cause: the v1 prompt asks the agent to "investigate" with tools and to "end with one creative fix", but never says the fix must come from a tool. With free tool choice, nothing forces a specific tool to run.

## Extra test: addressing the issues (prompt v1 vs v2, all 4 complaints)

After the first run I identified three issues: (1) the spell tool was skipped, (2) no real chaining (both tools were requested in one reply, so neither used the other's result), (3) the evidence came from only 2 complaints. Prompt v2 requires two rounds: round 1 investigates with records and party; round 2 calls the spell tool, whose `problem` argument must name the cause found in round 1, and the fix must come from the spell tool. Both versions were run on all 4 complaints, one run each.

| Measure | v1 | v2 |
|---|---|---|
| Spell tool used | 0 of 4 complaints | 4 of 4 |
| Fix written by the model without the spell tool | 4 of 4 | 0 of 4 |
| Complaints with more than one tool round | 1 of 4 | 4 of 4 |
| Spell `problem` names a cause found in round 1 | not applicable | 2 of 4 |
| Records queries that missed (no topic keyword) | 1 of 5 | 0 of 4 |
| Party queries that got the "huddle" fallback | 1 of 3 | 2 of 4 |
| Total tool calls | 10 | 14 |

Tool rounds, v2 ([run_output_v2_all4.txt](run_output_v2_all4.txt)):

```
Complaint 1: [check_hawkins_records + gather_party_wisdom + consult_demogorgon] -> [cast_interdimensional_spell]
Complaint 2: [check_hawkins_records + gather_party_wisdom] -> [cast_interdimensional_spell]
Complaint 3: [check_hawkins_records + gather_party_wisdom] -> [cast_interdimensional_spell]
Complaint 4: [check_hawkins_records + gather_party_wisdom] -> [consult_demogorgon] -> [cast_interdimensional_spell]
```

**What the extra test shows:**

1. **Issue 1 addressed in this run.** The spell tool ran in all 4 complaints, always in a later round than the investigation. The spells in each answer match the number the tool returns for the chosen level (medium 2, high 3). I cannot fully confirm from the log that no spell text was invented, because tool results are printed cut at 120 characters.
2. **Issue 2 only half addressed.** The order was followed in 4 of 4 complaints, but the spell input used a round 1 finding in only 2 of 4. Complaint 4 passed "connection between the Upside Down and electromagnetic fields", taken from the records result; complaint 3 passed "psychic abilities vary greatly...", also from the records. Complaints 1 and 2 passed a restatement of the complaint ("demogorgons' inconsistent eating habits", "unpredictable portal opening schedule"), despite the instruction.
3. **Issue 3: more data corrected two of my earlier claims.** After the first 3 complaint runs I had written that the agent always used exactly two tools in parallel, and that the keyword line in the prompt always worked. With all 4 complaints, v1 complaint 4 used 4 tool calls over 3 rounds, and v1 complaint 1 queried the records with "demogorgon feeding behavior", got "not found", and said in its answer that the records had no clear answer.
4. **The keyword instruction is followed for one tool, not the other.** In v2, all records queries used a topic word, but the party received the full complaint text in all 4 complaints; 2 of those had no topic word and got the fallback.
5. **One run per version proves little about reliability.** At temperature 0.7 a second v2 run could skip a step. The prompt changes raised compliance in this run; they cannot guarantee it.

## Pitfalls to compare with Lab 2

1. **Required steps are requests, not guarantees.** v1 never used the spell tool; v2 used it 4 of 4 times in one run, with no way to enforce it.
2. **Order is not dependency.** v2 put the spell step after the investigation every time, but only half the spell inputs used what the investigation found.
3. **Tool count and rounds vary per complaint.** v1 used 2, 2, 2 and 4 tool calls on the 4 complaints.
4. **The final answer hides what ran.** Fixes invented by the model read the same as fixes from a tool; only the tool-call log tells them apart.
5. **Keyword tools depend on how the model phrases queries,** which the prompt influences inconsistently (records followed the keyword rule in v2, the party did not).
6. **Evidence needs more than one or two runs.** Two of my conclusions from 3 complaint runs were wrong.
7. **`create_agent` already runs on LangGraph** ([LangGraph v1 release notes](https://docs.langchain.com/oss/python/releases/langgraph-v1)). What Lab 2 changes is who decides the order of steps (the model here, the developer in Lab 2), not the underlying library.

## When this approach fits

Free tool choice suits open-ended tasks where any combination of sources gives an acceptable answer and a skipped step costs little, such as brainstorming or first-pass triage. It does not suit tasks where a specific step must always run, or must use a previous step's result, because the prompt can only ask for that and the final answer can hide when it did not happen.

## Reusable rule for the next lab

Judge an agent by its tool-call log, not by its final answer, and test on all inputs before generalising. In this lab the answer described fixes that no tool produced, and two conclusions drawn from 3 complaint runs did not hold on 4. In Lab 2, print every node's full input and output and check that each required step ran and used the previous step's result.
