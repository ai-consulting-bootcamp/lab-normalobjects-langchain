import os
import random
from datetime import datetime
from typing import Any, Dict, List

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError(
        "OPENAI_API_KEY not found in environment variables. "
        "Please create a .env file with your API key."
    )

# The higher temperature supports the playful, exploratory responses expected
# from the creative complaint handler.
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)


@tool
def consult_demogorgon(complaint: str) -> str:
    """Get the Demogorgon's perspective on a complaint about the Upside Down.

    Args:
        complaint: The complaint about the Upside Down
    """
    responses = [
        f"The Demogorgon tilts its head. It seems confused by '{complaint}'. Perhaps the issue is that you're thinking in three dimensions?",
        "The Demogorgon makes a sound that might be agreement. It suggests that the problem might be temporal - things work differently in the Upside Down's time.",
        f"The Demogorgon appears to be eating something. It doesn't seem to understand the concept of '{complaint}' - maybe consistency isn't a priority there?",
    ]
    return random.choice(responses)


@tool
def check_hawkins_records(query: str) -> str:
    """Search Hawkins historical records for information about strange occurrences.

    Args:
        query: What to search for in the records
    """
    records = {
        "portal": "Records show portals have opened on various dates with no clear pattern. Weather, electromagnetic activity, and unknown factors seem involved.",
        "monsters": "Historical records indicate creatures from the Upside Down behave differently based on environmental factors, time of day, and proximity to certain individuals.",
        "psychics": "Records show that psychic abilities vary greatly. Some individuals can move objects but not see the future, others can see visions but not move things.",
        "electricity": "Records show a history of electrical anomalies and suggest a connection between the Downside Up and electromagnetic fields.",
    }
    for key, value in records.items():
        if key in query.lower():
            return value
    return (
        f"Records don't contain specific information about '{query}', "
        "but they note that many unexplained events have occurred in the area over the years."
    )


class SpellInput(BaseModel):
    problem: str = Field(description="The problem or inconsistency to solve")
    creativity_level: str = Field(
        default="medium",
        description="How creative to be: low, medium, or high",
    )


@tool(args_schema=SpellInput)
def cast_interdimensional_spell(problem: str, creativity_level: str = "medium") -> str:
    """Suggest a creative interdimensional spell to fix a problem.

    Args:
        problem: The problem to solve
        creativity_level: How creative to be (low, medium, or high)
    """
    multiplier_map = {"low": 1, "medium": 2, "high": 3}
    multiplier = multiplier_map.get(creativity_level.lower(), 2)

    spells = [
        f"Try chanting 'Bemca Becma Becma' three times while holding a Walkman. This might recalibrate the interdimensional frequencies related to: {problem}",
        f"Create a salt circle and place a compass in the center. The magnetic anomalies might help stabilize: {problem}",
        f"Play 'Running Up That Hill' backwards at the exact location of the issue. The temporal resonance could fix: {problem}",
        f"Gather three items: a lighter, a compass, and something personal. Arrange them in a triangle while thinking about: {problem}. The emotional connection might help.",
    ]
    selected = random.sample(spells, min(multiplier, len(spells)))
    return "\n".join(selected)


@tool
def gather_party_wisdom(question: str) -> str:
    """Ask the party (Mike, Dustin, Lucas, Will) for their collective wisdom.

    Args:
        question: The question or problem to ask the party about
    """
    party_responses = {
        "portal": "Mike: 'Portals are unpredictable, but they usually open near strong emotional events or electromagnetic disturbances.' Dustin: 'Also, they seem to follow some kind of pattern related to activity in the Upside Down.'",
        "monsters": "Lucas: 'Creatures are territorial but also opportunistic.' Will: 'They can sense fear and strong emotions. Maybe that's why they act differently sometimes.'",
        "psychics": "Mike: 'Powers seem connected to emotional state.' Dustin: 'And they're limited by physical and mental energy. That's probably why someone can't do everything.'",
        "electricity": "Lucas: 'The Upside Down seems to interfere with electrical systems.' Dustin: 'But it also creates strange connections. It's like a feedback loop.'",
    }
    for key, response in party_responses.items():
        if key in question.lower():
            return response
    return (
        "The party huddles together. Mike: 'This is a tough one.' "
        "Dustin: 'We need more information.' Lucas: 'Let's think about what we know.' "
        "Will: 'Maybe we should consult other sources?'"
    )


# Register all tools together so the agent can choose and chain them freely.
tools = [
    consult_demogorgon,
    check_hawkins_records,
    cast_interdimensional_spell,
    gather_party_wisdom,
]


class ToolUsageTracker(BaseCallbackHandler):
    """Track tool usage and call sequences during agent runs."""

    def __init__(self, tracked_tools: List[Any]):
        self.usage_count: Dict[str, int] = {t.name: 0 for t in tracked_tools}
        self.tool_sequences: List[str] = []

    def on_tool_start(
        self, serialized: Dict[str, Any], input_str: str, **kwargs: Any
    ) -> None:
        tool_name = serialized.get("name")
        if tool_name:
            self.track_usage(tool_name)

    def track_usage(self, tool_name: str) -> None:
        if tool_name in self.usage_count:
            self.usage_count[tool_name] += 1
        self.tool_sequences.append(tool_name)

    def get_statistics(self) -> Dict[str, Any]:
        most_used = (
            max(self.usage_count.items(), key=lambda x: x[1])[0]
            if any(self.usage_count.values())
            else None
        )
        return {
            "total_tool_calls": sum(self.usage_count.values()),
            "tool_counts": self.usage_count,
            "most_used": most_used,
            "tool_sequences": self.tool_sequences,
        }


system_prompt = (
    "You are Becma's Chaos Mode creative complaint handler for the Normal Objects universe. "
    "Investigate complaints by calling relevant tools creatively in any helpful order—checking "
    "records, consulting the party or Demogorgon, and casting interdimensional spells when needed. "
    "Combine findings into an entertaining, imaginative resolution."
)

# Unlike a fixed workflow, the agent chooses the useful tools and their order
# for each complaint.
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt,
)

tracker = ToolUsageTracker(tools)

complaints = [
    "Why do demogorgons sometimes eat people and sometimes don't?",
    "The portal opens on different days—is there a schedule?",
    "Why can some psychics see the Downside Up and others can't?",
    "Why do creatures and power lines react so strangely together?",
]


def handle_complaint(complaint: str) -> str:
    print(f"\n{'=' * 60}")
    print(f"COMPLAINT: {complaint}")
    print(f"{'=' * 60}\n")

    result = agent.invoke(
        {"messages": [HumanMessage(content=complaint)]},
        config={"callbacks": [tracker]},
    )
    return result["messages"][-1].content


if __name__ == "__main__":
    for complaint in complaints[:2]:
        answer = handle_complaint(complaint)
        print(f"RESPONSE:\n{answer}\n")

    stats = tracker.get_statistics()
    print("\n=== Tool Usage Analysis ===")
    print(f"Total tool calls: {stats['total_tool_calls']}")
    print(f"Tool usage counts: {stats['tool_counts']}")
    print(f"Most used tool: {stats['most_used']}")
    print(f"Tool sequence: {' -> '.join(stats['tool_sequences'])}")
