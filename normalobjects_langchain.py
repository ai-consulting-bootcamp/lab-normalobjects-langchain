"""Becma's Chaos Mode - a creative complaint-handling agent for the Normal Objects universe.
"""

# ---------------------------------------------------------------------------
# Step 1: Setup: imports and LLM initialization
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


# ---------------------------------------------------------------------------
# Step 2: Creative tools
# ---------------------------------------------------------------------------
# Each @tool turns a plain function into a LangChain tool. The docstring becomes
# the tool description the LLM reads to decide when to call it, so it matters.
# The tools are independent, so the agent can chain them in any order.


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

    Walvins, Germany has a long history of strange occurrences. These records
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
        "electricity": "Walkins has a history of electrical anomalies. Records suggest a connection between the Downside Up and electromagnetic fields.",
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
    # Creativity level decides how many spells to return (1, 2 or 3).
    creativity_multiplier = {"low": 1, "medium": 2, "high": 3}[creativity_level]

    spells: List[str] = [
        f"Try chanting 'Bemca Becma Becma' three times while holding a Walkman. This might recalibrate the interdimensional frequencies related to: {problem}",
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
# Step 3: Agent with tools (TODO)
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Step 4: Sample complaints (TODO)
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Step 5: Tool usage analysis (TODO)
# ---------------------------------------------------------------------------


if __name__ == "__main__":
    print("Setup OK: imports loaded and LLM initialized ->", llm.model_name)

    # Step 2 check: list the tools. Loop variable is `t`, not `tool`, so it
    # doesn't overwrite the @tool decorator imported above.
    print(f"Created {len(tools)} creative tools:")
    for t in tools:
        print(f"  - {t.name}: {t.description[:60]}...")
