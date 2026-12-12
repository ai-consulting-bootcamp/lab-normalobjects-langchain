# Step 1: Environment Setup, Project Structure & Solving the LangChain Version Trap

import os
import random
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain.agents import create_agent

# Load OPENAI_API_KEY from .env into environment variables
load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY not found. Check your .env file.")

# Initialize LLM
# temperature=0.7 balances creativity (needed for this lab) with reliable tool-calling
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)


# Step 2: Create Creative Tools or Building Custom Tools (The Agent's Hands)
@tool
def consult_demogorgon(complaint: str) -> str:
    """Get the Demogorgon's perspective on a complaint about the Upside Down.

    The Demogorgon is a creature from the Upside Down. Use this tool when you want
    a chaotic, alien, or non-human perspective on interdimensional inconsistencies.

    Args:
        complaint: The complaint about the Upside Down.
    """
    responses = [
        f"The Demogorgon tilts its head. It seems confused by '{complaint}'. Perhaps the issue is that you're thinking in three dimensions?",
        "The Demogorgon makes a sound that might be agreement. It suggests that the problem might be temporal - things work differently in the Upside Down's time.",
        f"The Demogorgon appears to be eating something. It doesn't seem to understand the concept of '{complaint}' - maybe consistency isn't a priority there?",
    ]
    return random.choice(responses)


@tool
def check_hawkins_records(query: str) -> str:
    """Search Hawkins historical records for factual patterns and past anomalies.

    Use this tool to look up documented clues about portals, monsters, psychics,
    or electricity/electromagnetic anomalies.

    Args:
        query: Keyword or topic to search for (e.g., 'portal', 'monsters', 'psychics', 'electricity').
    """
    records = {
        "portal": "Records show portals have opened on various dates with no clear pattern. Weather, electromagnetic activity, and unknown factors seem involved.",
        "monsters": "Historical records indicate creatures from the Upside Down behave differently based on environmental factors, time of day, and proximity to certain individuals.",
        "psychics": "Records show that psychic abilities vary greatly. Some individuals can move objects but not see the future, others can see visions but not move things.",
        "electricity": "Hawkins has a history of electrical anomalies. Records suggest a connection between the Downside Up and electromagnetic fields.",
    }

    query_lower = query.lower()
    for key, value in records.items():
        if key in query_lower:
            return value

    return f"Records don't contain specific information about '{query}', but they note that many unexplained events have occurred in Hawkins over the years."


@tool
def cast_interdimensional_spell(problem: str, creativity_level: str = "medium") -> str:
    """Suggest creative interdimensional spells or unconventional fixes for a problem.

    Use this tool when proposing imaginative, playful solutions to Upside Down complaints.

    Args:
        problem: The specific problem or complaint to solve.
        creativity_level: How creative to be. Must be 'low', 'medium', or 'high'.
    """
    # Defensive lookup: prevents KeyError if the LLM invents a capitalization or word
    creativity_map = {"low": 1, "medium": 2, "high": 3}
    multiplier = creativity_map.get(creativity_level.strip().lower(), 2)

    spells = [
        f"Try chanting 'Becma Becma Becma' three times while holding a Walkman. This might recalibrate the interdimensional frequencies related to: {problem}",
        f"Create a salt circle and place a compass in the center. The magnetic anomalies might help stabilize: {problem}",
        f"Play 'Running Up That Hill' backwards at the exact location of the issue. The temporal resonance could fix: {problem}",
        f"Gather three items: a lighter, a compass, and something personal. Arrange them in a triangle while thinking about: {problem}. The emotional connection might help.",
    ]

    selected = random.sample(spells, min(multiplier, len(spells)))
    return "\n".join(selected)


@tool
def gather_party_wisdom(question: str) -> str:
    """Ask the D&D party (Mike, Dustin, Lucas, Will) for their collective wisdom and theories.

    Use this tool to get human insights, emotional theories, and collaborative ideas
    about portals, monsters, psychics, or electricity.

    Args:
        question: The question or complaint topic to ask the party about.
    """
    party_responses = {
        "portal": "Mike: 'Portals are unpredictable, but they usually open near strong emotional events or electromagnetic disturbances.' Dustin: 'Also, they seem to follow some kind of pattern related to the Mind Flayer's activity.'",
        "monsters": "Lucas: 'Demogorgons are territorial but also opportunistic.' Will: 'They can sense fear and strong emotions. Maybe that's why they act differently sometimes.'",
        "psychics": "Mike: 'El's powers seem connected to her emotional state.' Dustin: 'And they're limited by her physical and mental energy. That's probably why she can't do everything.'",
        "electricity": "Lucas: 'The Upside Down seems to interfere with electrical systems.' Dustin: 'But it also creates strange connections. It's like a feedback loop.'",
    }

    question_lower = question.lower()
    for key, response in party_responses.items():
        if key in question_lower:
            return response

    return "The party huddles together. Mike: 'This is a tough one.' Dustin: 'We need more information.' Lucas: 'Let's think about what we know.' Will: 'Maybe we should consult other sources?'"


tools = [
    consult_demogorgon,
    check_hawkins_records,
    cast_interdimensional_spell,
    gather_party_wisdom,
]


# Step 3: Create Agent (The Reasoning Loop) with Tools
system_prompt = """You are Becma in 'Chaos Mode', the chief creative agent at the Downside-Up Complaint Bureau.
Your job is to handle bizarre complaints about inconsistencies in the Normal Objects universe with wit, imagination, and thoroughness.

Guidelines:
- Always investigate complaints using your available tools rather than guessing on your own.
- You are free to combine tools in ANY order that feels most insightful or entertaining.
- Try consulting at least 2 to 3 different sources (historical records, the D&D party, the Demogorgon, or interdimensional spells) to synthesize a rich, creative resolution.
- Clearly weave the clues and perspectives you gather into a fun, structured final response for the complainant.
"""

# LangChain v1 agent (runs on LangGraph's execution runtime under the hood)
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt,
)


# Step 4 and 5 : Test with sample complaints and  Analyze Agent Behavior /Wiring Real Observability (ToolUsageTracker)

class ToolUsageTracker:
    """Track tool usage and per-complaint chaining patterns for analysis."""

    def __init__(self, available_tools):
        self.usage_count = {t.name: 0 for t in available_tools}
        self.all_tool_calls = []
        self.complaint_sequences = []  # Stores the exact chain per complaint

    def record_complaint_run(self, complaint: str, tool_sequence: list[str]):
        """Record all tools called during a single complaint resolution."""
        self.complaint_sequences.append(
            {"complaint": complaint, "sequence": tool_sequence}
        )
        for tool_name in tool_sequence:
            if tool_name in self.usage_count:
                self.usage_count[tool_name] += 1
                self.all_tool_calls.append(tool_name)

    def get_statistics(self) -> dict:
        total = sum(self.usage_count.values())
        most_used = (
            max(self.usage_count.items(), key=lambda x: x[1])[0]
            if total > 0
            else None
        )
        return {
            "total_tool_calls": total,
            "tool_counts": self.usage_count,
            "most_used": most_used,
            "complaint_sequences": self.complaint_sequences,
        }


tracker = ToolUsageTracker(tools)


def handle_complaint(complaint: str) -> str:
    """Run the agent on a single complaint, log tool trace, and return final output."""
    print(f"\n{'=' * 70}")
    print(f"COMPLAINT: {complaint}")
    print(f"{'=' * 70}")

    # recursion_limit prevents runaway agent loops (modern equivalent of max_iterations)
    result = agent.invoke(
        {"messages": [{"role": "user", "content": complaint}]},
        config={"recursion_limit": 15},
    )

    # Extract actual tool calls from the agent's message history
    tool_sequence = []
    print("\n--- Execution Trace (Tools Called) ---")
    for msg in result["messages"]:
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                tool_name = tc["name"]
                tool_args = tc["args"]
                tool_sequence.append(tool_name)
                print(f"  -> Tool: {tool_name} | Args: {tool_args}")

    if not tool_sequence:
        print("  (No tools called)")

    tracker.record_complaint_run(complaint, tool_sequence)

    # The final AIMessage holds the agent's synthesized answer
    final_response = result["messages"][-1].content
    print(f"\n--- Final Response ---\n{final_response}\n")
    return final_response


if __name__ == "__main__":
    print(f"Initialized {len(tools)} creative tools:")
    for t in tools:
        print(f"  - {t.name}: {t.description[:70]}...")

    complaints = [
        "Why do demogorgons sometimes eat people and sometimes don't?",
        "The portal opens on different days—is there a schedule?",
        "Why can some psychics see the Downside Up and others can't?",
        "Why do creatures and power lines react so strangely together?",
    ]

    print("\nTesting agent with all 4 sample complaints...")
    for complaint in complaints:
        handle_complaint(complaint)

    # Print Tool Usage Analysis
    print("\n" + "=" * 70)
    print("=== TOOL USAGE ANALYSIS ===")
    print("=" * 70)
    stats = tracker.get_statistics()
    print(f"Total tool calls: {stats['total_tool_calls']}")
    print(f"Tool usage counts: {stats['tool_counts']}")
    print(f"Most used tool: {stats['most_used']}")
    print("\nTool chaining patterns by complaint:")
    for i, item in enumerate(stats["complaint_sequences"], start=1):
        chain = " -> ".join(item["sequence"]) if item["sequence"] else "None"
        print(f"  {i}. [{item['complaint'][:45]}...] => {chain}")