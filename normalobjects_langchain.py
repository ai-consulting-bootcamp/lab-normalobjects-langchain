"""Becma's Chaos Mode - a creative complaint-handling agent for the Normal Objects universe.
"""

# ---------------------------------------------------------------------------
# %% STEP 1: Setup: imports and LLM initialization
# --------------------------------------------------------------------------- 
import os
import random
from typing import Dict, List

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

# Load OPENAI_API_KEY from .env, which git ignores.
load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise RuntimeError("OPENAI_API_KEY")

# Initialize the LLM. temperature=0.7 keeps answers creative without making them random.
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

if __name__ == "__main__":
    print("Setup OK: imports loaded and LLM initialized ->", llm.model_name)


# ---------------------------------------------------------------------------
# %% STEP 2: Creative tools. The agent picks them freely, based only on their docstrings.
# ---------------------------------------------------------------------------

@tool
def consult_demogorgon(complaint: str) -> str:
    """Get the Demogorgon's perspective on a complaint about the Upside Down.

    The Demogorgon is a creature from the Upside Down. It might have insights
    about interdimensional inconsistencies, but its perspective is... unique.

    Args:
        complaint: The complaint about the Upside Down

    Returns:
        The Demogorgon's perspective (creative and possibly chaotic)
    """
    # Simulated response: random.choice adds chaos (a real version could call an LLM).
    responses = [
        f"The Demogorgon tilts its head. It seems confused by '{complaint}'. Perhaps the issue is that you're thinking in three dimensions?",
        f"The Demogorgon makes a sound that might be agreement. It suggests that the problem might be temporal - things work differently in the Upside Down's time.",
        f"The Demogorgon appears to be eating something. It doesn't seem to understand the concept of '{complaint}' - maybe consistency isn't a priority there?",
    ]
    return random.choice(responses)


@tool
def check_hawkins_records(query: str) -> str:
    """Search Hawkins historical records for information.

    Hawkins, Indiana has a long history of strange occurrences. These records
    might contain clues about patterns or explanations.

    Args:
        query: What to search for in the records

    Returns:
        Information from Hawkins historical records
    """
    # Simulated database: keys are topics, matched case-insensitively against the query.
    records: Dict[str, str] = {
        "portal": "Records show portals have opened on various dates with no clear pattern. Weather, electromagnetic activity, and unknown factors seem involved.",
        "monsters": "Historical records indicate creatures from the Upside Down behave differently based on environmental factors, time of day, and proximity to certain individuals.",
        "psychics": "Records show that psychic abilities vary greatly. Some individuals can move objects but not see the future, others can see visions but not move things.",
        "electricity": "Hawkins has a history of electrical anomalies. Records suggest a connection between the Upside Down and electromagnetic fields.",
    }

    # Return the first record whose topic appears in the query.
    for key, value in records.items():
        if key in query.lower():
            return value

    return f"Records don't contain specific information about '{query}', but they note that many unexplained events have occurred in Hawkins over the years."


@tool
def cast_interdimensional_spell(problem: str, creativity_level: str = "medium") -> str:
    """Suggest a creative interdimensional spell to fix a problem.

    Sometimes the best solution is a creative one that doesn't follow normal rules.
    This tool suggests imaginative fixes for Upside Down problems.

    Args:
        problem: The problem to solve
        creativity_level: How creative to be (low, medium, high)

    Returns:
        A creative spell or solution suggestion
    """
    # Creativity level decides how many spells to return (1, 2 or 3); unknown values fall back to medium.
    creativity_multiplier = {"low": 1, "medium": 2, "high": 3}.get(creativity_level.strip().lower(), 2)

    spells: List[str] = [
        f"Try chanting 'Becma Becma Becma' three times while holding a Walkman. This might recalibrate the interdimensional frequencies related to: {problem}",
        f"Create a salt circle and place a compass in the center. The magnetic anomalies might help stabilize: {problem}",
        f"Play 'Running Up That Hill' backwards at the exact location of the issue. The temporal resonance could fix: {problem}",
        f"Gather three items: a lighter, a compass, and something personal. Arrange them in a triangle while thinking about: {problem}. The emotional connection might help.",
    ]

    # random.sample picks distinct spells, capped at the list length.
    selected = random.sample(spells, min(creativity_multiplier, len(spells)))
    return "\n".join(selected)


@tool
def gather_party_wisdom(question: str) -> str:
    """Ask the D&D party (Mike, Dustin, Lucas, Will) for their collective wisdom.

    The party has solved many mysteries together. Their combined knowledge
    and different perspectives can provide insights.

    Args:
        question: The question or problem to ask the party about

    Returns:
        The party's collective wisdom and suggestions
    """
    # Same keyword-matching pattern as check_hawkins_records, voiced by the party.
    party_responses: Dict[str, str] = {
        "portal": "Mike: 'Portals are unpredictable, but they usually open near strong emotional events or electromagnetic disturbances.' Dustin: 'Also, they seem to follow some kind of pattern related to the Mind Flayer's activity.'",
        "monsters": "Lucas: 'Demogorgons are territorial but also opportunistic.' Will: 'They can sense fear and strong emotions. Maybe that's why they act differently sometimes.'",
        "psychics": "Mike: 'El's powers seem connected to her emotional state.' Dustin: 'And they're limited by her physical and mental energy. That's probably why she can't do everything.'",
        "electricity": "Lucas: 'The Upside Down seems to interfere with electrical systems.' Dustin: 'But it also creates strange connections. It's like a feedback loop.'",
    }

    for key, response in party_responses.items():
        if key in question.lower():
            return response

    # Fallback nudges the agent to try other tools, which encourages chaining.
    return "The party huddles together. Mike: 'This is a tough one.' Dustin: 'We need more information.' Lucas: 'Let's think about what we know.' Will: 'Maybe we should consult other sources?'"


# The list of tools handed to the agent in Step 3.
tools = [
    consult_demogorgon,
    check_hawkins_records,
    cast_interdimensional_spell,
    gather_party_wisdom,
]
# ---------------------------------------------------------------------------
# %% STEP 2 (test): Call each tool directly, without the agent, to confirm it works.
# ---------------------------------------------------------------------------

def show(title: str, result: str) -> None:
    """Print a tool result under a short header."""
    print(f"\n--- {title} ---\n{result}")

if __name__ == "__main__":
    # 1. consult_demogorgon: random, so run it 3 times to see the variation
    for i in range(3):
        show(f"Demogorgon #{i+1}", consult_demogorgon.invoke({"complaint": "Why does the portal close?"}))

    # 2. check_hawkins_records: a match, case-insensitivity, and the fallback
    show("Records: match", check_hawkins_records.invoke({"query": "portal"}))
    show("Records: case-insensitive", check_hawkins_records.invoke({"query": "Strange ELECTRICITY in town"}))
    show("Records: no match (fallback)", check_hawkins_records.invoke({"query": "demogorgons"}))

    # 3. cast_interdimensional_spell: every level, plus an invalid value
    for level in ["low", "medium", "high", " HIGH ", "extreme"]:
        result = cast_interdimensional_spell.invoke({"problem": "the portal opens randomly", "creativity_level": level})
        show(f"Spell: level={level!r} -> {len(result.splitlines())} spell(s)", result)

    # Default value (no creativity_level passed)
    show("Spell: default", cast_interdimensional_spell.invoke({"problem": "flickering lights"}))

    # 4. gather_party_wisdom: a match and the fallback
    show("Party: match", gather_party_wisdom.invoke({"question": "Why do monsters act differently?"}))
    show("Party: no match (fallback)", gather_party_wisdom.invoke({"question": "Why is the sky red?"}))

    # 5. What the agent will see: name + description only, never the code
    print("\n=== What the agent sees ===")
    for t in tools:
        print(f"- {t.name}: {t.description.splitlines()[0]}")
        print(f"  args: {t.args}")

# ---------------------------------------------------------------------------
# %% STEP 3: Agent with tools
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are Becma, the chaotic but well-meaning clerk of the \
Downside-Up Complaint Bureau. Citizens of the Normal Objects universe bring you \
complaints about things in the Upside Down that make no sense.

How to work:
- Investigate before answering: call at least 2 different tools per complaint.
  Combine them in whatever order seems most fun and useful.
- check_hawkins_records and gather_party_wisdom match on keywords. Pass them
  short topics such as "portal", "monsters", "psychics" or "electricity"
  (a demogorgon counts as "monsters", power lines count as "electricity").
- cast_interdimensional_spell only accepts creativity_level "low", "medium"
  or "high".
- If a tool returns nothing useful, try another tool or another keyword.
- Always get the Official fix from cast_interdimensional_spell. Do not invent
  your own spell.

How to answer:
1. Findings: what each source said, in one or two lines each.
2. Becma's verdict: a creative explanation that ties the findings together.
3. Official fix: one spell or action the citizen can try.
Keep it playful and under 200 words."""

# 2. Agent: the LLM + the tools + the prompt.
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
)

# 3. Loop limit. Each model call and each tool run is one step of the agent's
#    graph, so 12 steps allows about 5 rounds of tool calls. This stops
#    endless loops, as max_iterations did with AgentExecutor.
AGENT_CONFIG = {"recursion_limit": 12}

if __name__ == "__main__":
    print(f"\nAgent created with {len(tools)} tools, recursion_limit={AGENT_CONFIG['recursion_limit']}")


# ---------------------------------------------------------------------------
# %% Step 4: Sample complaints
# ---------------------------------------------------------------------------
from langgraph.errors import GraphRecursionError

complaints = [
    "Why do demogorgons sometimes eat people and sometimes don't?",
    "The portal opens on different days—is there a schedule?",
    "Why can some psychics see the Downside Up and others can't?",
    "Why do creatures and power lines react so strangely together?",
]

# Every tool call of every complaint, in order. Step 5 analyses this list.
run_log: List[Dict] = []


def handle_complaint(complaint: str) -> str:
    """Send one complaint to the agent, print the tools it used, return its answer."""
    print(f"\n{'=' * 60}")
    print(f"COMPLAINT: {complaint}")
    print(f"{'=' * 60}")

    # v1 agents take a list of chat messages instead of {"input": ...}.
    try:
        result = agent.invoke(
            {"messages": [{"role": "user", "content": complaint}]},
            config=AGENT_CONFIG,
        )
    except GraphRecursionError:
        # The agent kept calling tools until it hit recursion_limit. The
        # exception discards the conversation, so these tool calls are lost
        # from run_log.
        return "Becma got lost in the Upside Down (recursion limit reached)."

    # The result holds the whole conversation. The AI messages carry the tool
    # calls the agent decided to make: this is the evidence of its chaining.
    calls = [tc for msg in result["messages"] for tc in (getattr(msg, "tool_calls", None) or [])]
    for i, tc in enumerate(calls, 1):
        print(f"  {i}. {tc['name']}({tc['args']})")
        run_log.append({"complaint": complaint, "tool": tc["name"], "args": tc["args"]})
    if not calls:
        print("  (no tools used)")

    # The last message is the agent's final answer.
    return result["messages"][-1].content


# The guard keeps the API calls from running when another file imports this
# one. In the Interactive window __name__ is "__main__", so the cell runs.
if __name__ == "__main__":
    run_log.clear()  # avoid double-counting when the cell is rerun
    print("Testing agent with sample complaints...")
    for complaint in complaints:
        response = handle_complaint(complaint)
        print(f"\nRESPONSE:\n{response}\n")


# ---------------------------------------------------------------------------
# %% Step 5: Tool usage analysis 
# ---------------------------------------------------------------------------


if __name__ == "__main__":
    print("Setup OK: imports loaded and LLM initialized ->", llm.model_name)

    # Step 2 check: list the tools. Loop variable is `t`, not `tool`, so it
    # doesn't overwrite the @tool decorator imported above.
    print(f"Created {len(tools)} creative tools:")
    for t in tools:
        print(f"  - {t.name}: {t.description[:60]}...")

    # Step 3 check: the agent was built with the 4 tools.
    print(f"Agent created with {len(tools)} tools, recursion_limit={AGENT_CONFIG['recursion_limit']}")
