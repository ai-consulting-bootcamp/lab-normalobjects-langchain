"""Becma's Chaos Mode: a freeform LangChain agent that handles complaints
about the Normal Objects universe by choosing freely among four themed tools.

Run: python normalobjects_langchain.py v1   (original prompt)
     python normalobjects_langchain.py v2   (fixed prompt, the default)
Needs OPENAI_API_KEY in .env.
Built with LangChain v1 create_agent (AgentExecutor moved to langchain-classic in v1).
"""

import random
import os
import sys
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.tools import tool

# Step 1: load the API key from .env and set up the model.
# Fail early with a clear message instead of a long OpenAI error later.
load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise SystemExit("No OPENAI_API_KEY found. Check your .env file.")

# temperature 0.7 = varied, creative answers (0 would make them near-identical).
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
print("Setup OK, model:", llm.model_name)


# Step 2: four themed tools. The @tool decorator exposes each function to the agent;
# the docstring is what the agent reads to decide when to call it.


# Returns one of three canned replies at random.
@tool
def consult_demogorgon(complaint: str) -> str:
    """Get the Demogorgon's perspective on a complaint about the Upside Down.

    The Demogorgon is a creature from the Upside Down. Its perspective is
    chaotic and humorous, useful for unconventional angles on a complaint.

    Args:
        complaint: The complaint about the Upside Down
    """
    responses = [
        f"The Demogorgon tilts its head. It seems confused by '{complaint}'. Perhaps the issue is that you're thinking in three dimensions?",
        "The Demogorgon makes a sound that might be agreement. It suggests the problem might be temporal: time works differently in the Upside Down.",
        f"The Demogorgon appears to be eating something. It doesn't understand '{complaint}'. Maybe consistency isn't a priority there?",
    ]
    return random.choice(responses)


# Keyword lookup: returns the first record whose key appears in the query.
# Limitation: exact word match only, so 'demogorgons' does not find 'monsters'.
@tool
def check_hawkins_records(query: str) -> str:
    """Search Hawkins historical records for information.

    Hawkins has a long history of strange occurrences. The records cover
    four topics: portal, monsters, psychics, electricity.

    Args:
        query: What to search for in the records
    """
    records = {
        "portal": "Records show portals have opened on various dates with no clear pattern. Weather, electromagnetic activity, and unknown factors seem involved.",
        "monsters": "Records indicate creatures from the Upside Down behave differently based on environmental factors, time of day, and proximity to certain individuals.",
        "psychics": "Records show psychic abilities vary greatly. Some individuals can move objects but not see the future; others see visions but cannot move things.",
        "electricity": "Hawkins has a history of electrical anomalies. Records suggest a connection between the Upside Down and electromagnetic fields.",
    }

    for key, value in records.items():
        if key in query.lower():
            return value

    return f"Records don't contain specific information about '{query}', but note that many unexplained events have occurred in Hawkins over the years."


@tool
def cast_interdimensional_spell(problem: str, creativity_level: str = "medium") -> str:
    """Suggest creative interdimensional spells to fix a problem.

    Use this for imaginative fixes that don't follow normal rules.

    Args:
        problem: The problem to solve
        creativity_level: How many spells to return: low (1), medium (2) or high (3)
    """
    # .get() with a fallback of 2: an unknown level (e.g. 'extreme') returns 2 spells
    # instead of raising KeyError like the template's levels[creativity_level].
    levels = {"low": 1, "medium": 2, "high": 3}
    creativity_multiplier = levels.get(creativity_level.lower(), 2)

    spells = [
        f"Chant 'Becma Becma Becma' three times while holding a Walkman. This might recalibrate the interdimensional frequencies related to: {problem}",
        f"Create a salt circle and place a compass in the center. The magnetic anomalies might help stabilize: {problem}",
        f"Play 'Running Up That Hill' backwards at the exact location of the issue. The temporal resonance could fix: {problem}",
        f"Gather three items: a lighter, a compass, and something personal. Arrange them in a triangle while thinking about: {problem}. The emotional connection might help.",
    ]

    # sample() picks N different spells; min() caps N at the number of spells available.
    selected = random.sample(spells, min(creativity_multiplier, len(spells)))
    return "\n".join(selected)


# Same keyword-lookup pattern as check_hawkins_records, with a 'huddle' fallback.
@tool
def gather_party_wisdom(question: str) -> str:
    """Ask the D&D party (Mike, Dustin, Lucas, Will) for their collective wisdom.

    The party has solved many mysteries together. They know most about four
    topics: portal, monsters, psychics, electricity.

    Args:
        question: The question or problem to ask the party about
    """
    party_responses = {
        "portal": "Mike: 'Portals are unpredictable, but they usually open near strong emotional events or electromagnetic disturbances.' Dustin: 'They also seem to follow a pattern linked to the Mind Flayer's activity.'",
        "monsters": "Lucas: 'Demogorgons are territorial but also opportunistic.' Will: 'They can sense fear and strong emotions. Maybe that's why they act differently sometimes.'",
        "psychics": "Mike: 'El's powers seem connected to her emotional state.' Dustin: 'And they're limited by her physical and mental energy. That's probably why she can't do everything.'",
        "electricity": "Lucas: 'The Upside Down seems to interfere with electrical systems.' Dustin: 'But it also creates strange connections. It's like a feedback loop.'",
    }

    for key, response in party_responses.items():
        if key in question.lower():
            return response

    return "The party huddles together. Mike: 'This is a tough one.' Dustin: 'We need more information.' Lucas: 'Let's think about what we know.' Will: 'Maybe we should consult other sources?'"


tools = [
    consult_demogorgon,
    check_hawkins_records,
    cast_interdimensional_spell,
    gather_party_wisdom,
]

# Loop variable is 't', not 'tool': 'for tool in tools' would overwrite the @tool decorator.
print(f"Created {len(tools)} creative tools:")
for t in tools:
    print(f"  - {t.name}: {t.description[:60]}...")


# Step 3: the agent. The system prompt pushes tool use and multi-source answers,
# and lists the topic keywords so the agent queries the keyword tools with words they match.
# v1 is the original prompt (documented in run_output.txt).
PROMPT_V1 = """You are Becma's Chaos Mode, the creative complaint handler of the Downside-Up Complaint Bureau.
Residents send complaints about inconsistencies in the Normal Objects universe.

How to work:
- Use your tools to investigate before answering. Combine at least two different sources.
- Use the tools in any order you think fits the complaint.
- The records and the party know four topics: portal, monsters, psychics, electricity. Use those words in your queries.
- End with a short, entertaining answer to the resident: what you found, and one creative fix."""

# v2 addresses the three issues found with v1:
# (1) the spell tool was never used: the fix must now come from cast_interdimensional_spell;
# (2) no real chaining: the spell step must use what round 1 found, so it can only run afterwards;
# (3) "at least two" was read as "exactly two": the required steps are now named.
PROMPT_V2 = """You are Becma's Chaos Mode, the creative complaint handler of the Downside-Up Complaint Bureau.
Residents send complaints about inconsistencies in the Normal Objects universe.

How to work, in two rounds:
- Round 1, investigate: call check_hawkins_records and gather_party_wisdom. You may also consult the Demogorgon.
- The records and the party know four topics: portal, monsters, psychics, electricity. Use those words in your queries.
- Round 2, fix: after reading the round 1 results, call cast_interdimensional_spell. Its problem argument must name the specific cause you found in round 1, not just repeat the complaint.
- Your creative fix must come from cast_interdimensional_spell. Do not invent your own spell or fix.
- End with a short, entertaining answer to the resident: what you found, and the spell's fix."""

# Choose the prompt from the command line: "python normalobjects_langchain.py v1" or "... v2".
PROMPT_VERSION = sys.argv[1] if len(sys.argv) > 1 else "v2"
PROMPTS = {"v1": PROMPT_V1, "v2": PROMPT_V2}
if PROMPT_VERSION not in PROMPTS:
    raise SystemExit("Prompt version must be v1 or v2.")
print(f"Prompt version: {PROMPT_VERSION}")

agent = create_agent(model=llm, tools=tools, system_prompt=PROMPTS[PROMPT_VERSION])


complaints = [
    "Why do demogorgons sometimes eat people and sometimes don't?",
    "The portal opens on different days. Is there a schedule?",
    "Why can some psychics see the Downside Up and others can't?",
    "Why do creatures and power lines react so strangely together?",
]


# Step 5: counts tool calls per tool and keeps one tool sequence per complaint.
# Unlike the template, it is fed from the agent's real tool calls (see handle_complaint).
# Each sequence is a list of rounds; tools requested in the same round ran in parallel,
# so the report shows them as [A + B] instead of a misleading A -> B.
class ToolUsageTracker:
    def __init__(self):
        self.usage_count = {t.name: 0 for t in tools}
        self.tool_sequences = []

    def track_run(self, rounds: list):
        for round_tools in rounds:
            for name in round_tools:
                if name in self.usage_count:
                    self.usage_count[name] += 1
        self.tool_sequences.append(rounds)

    def get_statistics(self):
        return {
            "total_tool_calls": sum(self.usage_count.values()),
            "tool_counts": self.usage_count,
            "most_used": max(self.usage_count.items(), key=lambda x: x[1])[0],
            "tool_sequences": self.tool_sequences,
        }


tracker = ToolUsageTracker()


# Step 4: send one complaint, print every tool call and result as evidence,
# record the tools used, and return the agent's final answer.
def handle_complaint(complaint: str) -> str:
    print(f"\n{'=' * 60}")
    print(f"COMPLAINT: {complaint}")
    print(f"{'=' * 60}\n")

    result = agent.invoke(
        {"messages": [{"role": "user", "content": complaint}]},
        # Safety stop against loops (replaces AgentExecutor's max_iterations):
        # about 2 steps per tool round, so roughly 5 tool calls at most.
        config={"recursion_limit": 12},
    )

    rounds = []
    for msg in result["messages"]:
        if msg.type == "ai" and msg.tool_calls:
            print(f"--- Tool round {len(rounds) + 1} ---")
            this_round = []
            for call in msg.tool_calls:
                print(f"TOOL CALL: {call['name']}({call['args']})")
                this_round.append(call["name"])
            rounds.append(this_round)
        elif msg.type == "tool":
            print(f"TOOL RESULT ({msg.name}): {msg.content[:120]}...")

    tracker.track_run(rounds)
    # The last message in the conversation is the agent's final answer.
    return result["messages"][-1].content


print("Testing agent with sample complaints...")
for complaint in complaints:
    response = handle_complaint(complaint)
    print(f"\nRESPONSE: {response}\n")


print("\n=== Tool Usage Analysis ===")
stats = tracker.get_statistics()
print(f"Total tool calls: {stats['total_tool_calls']}")
print(f"Tool usage counts: {stats['tool_counts']}")
print(f"Most used tool: {stats['most_used']}")
print("\nTool rounds per complaint ([A + B] = requested together, -> = next round):")
for number, rounds in enumerate(stats["tool_sequences"], start=1):
    shown = " -> ".join("[" + " + ".join(r) + "]" for r in rounds)
    print(f"  Complaint {number}: {shown}")
