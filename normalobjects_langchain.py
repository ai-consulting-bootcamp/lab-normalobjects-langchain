import random
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.tools import tool

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise SystemExit("No OPENAI_API_KEY found. Check your .env file.")

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
print("Setup OK, model:", llm.model_name)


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
    levels = {"low": 1, "medium": 2, "high": 3}
    creativity_multiplier = levels.get(creativity_level.lower(), 2)

    spells = [
        f"Chant 'Becma Becma Becma' three times while holding a Walkman. This might recalibrate the interdimensional frequencies related to: {problem}",
        f"Create a salt circle and place a compass in the center. The magnetic anomalies might help stabilize: {problem}",
        f"Play 'Running Up That Hill' backwards at the exact location of the issue. The temporal resonance could fix: {problem}",
        f"Gather three items: a lighter, a compass, and something personal. Arrange them in a triangle while thinking about: {problem}. The emotional connection might help.",
    ]

    selected = random.sample(spells, min(creativity_multiplier, len(spells)))
    return "\n".join(selected)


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

print(f"Created {len(tools)} creative tools:")
for t in tools:
    print(f"  - {t.name}: {t.description[:60]}...")


SYSTEM_PROMPT = """You are Becma's Chaos Mode, the creative complaint handler of the Downside-Up Complaint Bureau.
Residents send complaints about inconsistencies in the Normal Objects universe.

How to work:
- Use your tools to investigate before answering. Combine at least two different sources.
- Use the tools in any order you think fits the complaint.
- The records and the party know four topics: portal, monsters, psychics, electricity. Use those words in your queries.
- End with a short, entertaining answer to the resident: what you found, and one creative fix."""

agent = create_agent(model=llm, tools=tools, system_prompt=SYSTEM_PROMPT)


complaints = [
    "Why do demogorgons sometimes eat people and sometimes don't?",
    "The portal opens on different days. Is there a schedule?",
    "Why can some psychics see the Downside Up and others can't?",
    "Why do creatures and power lines react so strangely together?",
]


class ToolUsageTracker:
    def __init__(self):
        self.usage_count = {t.name: 0 for t in tools}
        self.tool_sequences = []

    def track_run(self, tool_names: list):
        for name in tool_names:
            if name in self.usage_count:
                self.usage_count[name] += 1
        self.tool_sequences.append(tool_names)

    def get_statistics(self):
        return {
            "total_tool_calls": sum(self.usage_count.values()),
            "tool_counts": self.usage_count,
            "most_used": max(self.usage_count.items(), key=lambda x: x[1])[0],
            "tool_sequences": self.tool_sequences,
        }


tracker = ToolUsageTracker()


def handle_complaint(complaint: str) -> str:
    print(f"\n{'=' * 60}")
    print(f"COMPLAINT: {complaint}")
    print(f"{'=' * 60}\n")

    result = agent.invoke(
        {"messages": [{"role": "user", "content": complaint}]},
        config={"recursion_limit": 12},
    )

    tools_used = []
    for msg in result["messages"]:
        if msg.type == "ai" and msg.tool_calls:
            for call in msg.tool_calls:
                print(f"TOOL CALL: {call['name']}({call['args']})")
                tools_used.append(call["name"])
        elif msg.type == "tool":
            print(f"TOOL RESULT ({msg.name}): {msg.content[:120]}...")

    tracker.track_run(tools_used)
    return result["messages"][-1].content


print("Testing agent with sample complaints...")
for complaint in complaints[:2]:
    response = handle_complaint(complaint)
    print(f"\nRESPONSE: {response}\n")


print("\n=== Tool Usage Analysis ===")
stats = tracker.get_statistics()
print(f"Total tool calls: {stats['total_tool_calls']}")
print(f"Tool usage counts: {stats['tool_counts']}")
print(f"Most used tool: {stats['most_used']}")
print("\nTool sequence per complaint:")
for number, sequence in enumerate(stats["tool_sequences"], start=1):
    print(f"  Complaint {number}: {' -> '.join(sequence)}")
