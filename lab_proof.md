# Lab Proof — Downside-Up Complaint Bureau

## 1. Lab goal and artifact

**Goal:** Build a creative complaint-handling AI agent using LangChain tool-calling.

**Main artifact:** `normalobjects_langchain.py`

The application uses four custom tools:
- `consult_demogorgon`
- `check_hawkins_records`
- `cast_interdimensional_spell`
- `gather_party_wisdom`

The agent uses `gpt-4o-mini` and can select and combine tools without a fixed sequence.

## 2. Live run and input

**Test input:**

"Demogorgons keep eating the neighbours. Check Hawkins monster records, ask the party for advice, and propose a creative solution."

**Execution:** One live OpenAI API request using `gpt-4o-mini`.

**Actual tools called:**
1. `check_hawkins_records`
2. `gather_party_wisdom`
3. `cast_interdimensional_spell`

This live run was performed before the keyword-matching improvement.

## 3. Evidence and final output

The agent successfully called three tools and combined their results into a humorous response.

The proposed solutions included:
- Interdimensional Negotiation using three waffles.
- A Quantum Bubble to isolate the problem.
- A Temporal Reset to reverse the situation.

The final response addressed the complaint and provided a creative conclusion.

## 4. Failure, improvement and remaining limitation

The initial keyword-based tools did not recognise "Demogorgons" as a match for "monsters", or "psychic abilities" as a match for "psychics".

Consequently, the initial live run produced:
- A no-match response from Hawkins Records.
- A generic party huddle response.

**Improvement implemented:**

The matching logic in `check_hawkins_records` and `gather_party_wisdom` was updated to recognise multiple related keywords for each topic.

Examples include:
- Monsters: `monster`, `demogorgon`, `creature`.
- Psychics: `psychic`, `psychics`, `psychic abilities`, `mental abilities`, `telekinesis`.

The improved matching was verified through offline tests.

**Remaining limitation:** Matching still depends on predefined keywords. Unrecognised wording can still produce a fallback response.

## 5. Reusable rule

A flexible AI agent can choose and combine tools dynamically, but the quality of its results also depends on the reliability of the tools it uses.

Tool matching should account for common variations in how users describe the same topic. Test both expected matches and fallback cases.

## 6. Offline test evidence

**Eight original offline tests passed:**
- Demogorgon response.
- Hawkins record match and no-match.
- Spell generation at low, medium and high creativity levels.
- Party wisdom match and fallback.

**Four additional matching tests passed after the improvement:**
- "Demogorgons" returned the Monster Registry.
- "Psychic abilities" returned the Psychic Research File.
- "Creatures" returned the Monster Registry.
- "Psychic abilities" returned Lucas's party advice.

**Total: 12 successful offline test cases.**

No OpenAI API requests were needed for these offline tests.

## 7. Agent behaviour analysis

### Observed live tool sequence

| Order | Tool | Result |
|---|---|---|
| 1 | `check_hawkins_records` | No matching record |
| 2 | `gather_party_wisdom` | Generic party huddle |
| 3 | `cast_interdimensional_spell` | Three creative solutions |

### Analysis

The agent selected three tools in response to one complaint. It did not require a predefined sequence.

The tools were used for different purposes:
- Records provided background information.
- Party Wisdom was intended to provide advice.
- Interdimensional Spells generated possible solutions.

The agent successfully combined the results into one final response.

### Comparison with a structured workflow

A LangChain creative agent decides which tools to call and in what order. This provides flexibility for open-ended complaints, but its behaviour can be less predictable.

A structured LangGraph workflow can define specific steps and transitions. This provides greater control over execution order, but less freedom to explore alternative tool combinations.

A direct comparison will be made in the next NormalObjects lab.

## 8. Additional sample complaint tests

Three additional complaint topics were tested offline before the matching improvement:

| Complaint | Initial Hawkins records | Initial party wisdom |
|---|---|---|
| Portal opening schedule | Match | Match |
| Psychic ability differences | No match | No match |
| Creatures and electricity | Match | Match |

The matching improvement was subsequently tested with four additional queries:

| Test input | Hawkins records | Party wisdom |
|---|---|---|
| Demogorgons | Monster Registry | Not tested |
| Psychic abilities | Psychic Research File | Lucas's response |
| Creatures | Monster Registry | Not tested |

The four tests confirmed that the previously identified wording limitations were addressed for these examples.

## 9. Current completion status

- Four custom tools implemented.
- LangChain agent configured with `gpt-4o-mini`.
- Eight original offline tests passed.
- Four additional matching tests passed.
- One live agent run demonstrated flexible chaining of three tools.
- Keyword-matching improvement implemented and tested offline.
- Agent behaviour and limitations documented.

**Remaining work:** Final source-code review, submission checks, and GitHub verification.

**Live testing qualification:** The live agent run predates the keyword-matching improvement. The improved matching has been tested offline, not through a second live agent run.