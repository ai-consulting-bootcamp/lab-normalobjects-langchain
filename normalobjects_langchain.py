
import random

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_classic.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


# STEP 1: SETUP

load_dotenv()

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7
)


# STEP 2: CREATE THE FOUR CREATIVE TOOLS

@tool
def consult_demogorgon(complaint: str) -> str:
    """Get the Demogorgon's perspective on a complaint about the Upside Down."""

    responses = [
        f"The Demogorgon tilts its head. It seems confused by '{complaint}'. Perhaps the issue is that you're thinking in three dimensions?",
        "The Demogorgon makes a sound that might be agreement. It suggests that things work differently in the Upside Down's time.",
        f"The Demogorgon appears to be eating something. It doesn't seem to understand '{complaint}' - maybe consistency isn't a priority there?"
    ]

    return random.choice(responses)


@tool
def check_hawkins_records(query: str) -> str:
    """Search Hawkins historical records for information."""

    records = {
        "portal": "Records show portals have opened on various dates with no clear pattern. Weather, electromagnetic activity, and unknown factors seem involved.",
        "monsters": "Historical records indicate creatures from the Upside Down behave differently based on environmental factors, time of day, and proximity to certain individuals.",
        "psychics": "Records show that psychic abilities vary greatly. Some individuals can move objects but not see the future, while others can see visions but not move things.",
        "electricity": "Walkins has a history of electrical anomalies. Records suggest a connection between the Downside Up and electromagnetic fields."
    }

    for key, value in records.items():
        if key in query.lower():
            return value

    return f"Records don't contain specific information about '{query}', but they note that many unexplained events have occurred in Hawkins over the years."


@tool
def cast_interdimensional_spell(
    problem: str,
    creativity_level: str = "medium"
) -> str:
    """Suggest a creative interdimensional spell to fix a problem."""

    creativity_multiplier = {
        "low": 1,
        "medium": 2,
        "high": 3
    }.get(creativity_level.lower(), 2)

    spells = [
        f"Try chanting 'Bemca Becma Becma' three times while holding a Walkman. This might recalibrate the interdimensional frequencies related to: {problem}",
        f"Create a salt circle and place a compass in the center. The magnetic anomalies might help stabilize: {problem}",
        f"Play 'Running Up That Hill' backwards at the exact location of the issue. The temporal resonance could fix: {problem}",
        f"Gather three items: a lighter, a compass, and something personal. Arrange them in a triangle while thinking about: {problem}. The emotional connection might help."
    ]

    selected_spells = random.sample(
        spells,
        min(creativity_multiplier, len(spells))
    )

    return "\n".join(selected_spells)


@tool
def gather_party_wisdom(question: str) -> str:
    """Ask the D&D party (Mike, Dustin, Lucas, Will) for their collective wisdom."""

    party_responses = {
        "portal": "Mike: 'Portals are unpredictable, but they usually open near strong emotional events or electromagnetic disturbances.' Dustin: 'They also seem to follow some kind of pattern related to the Mind Flayer's activity.'",
        "monsters": "Lucas: 'Demogorgons are territorial but also opportunistic.' Will: 'They can sense fear and strong emotions. Maybe that's why they act differently sometimes.'",
        "psychics": "Mike: 'El's powers seem connected to her emotional state.' Dustin: 'They are also limited by her physical and mental energy.'",
        "electricity": "Lucas: 'The Upside Down seems to interfere with electrical systems.' Dustin: 'It also creates strange connections. It's like a feedback loop.'"
    }

    for key, response in party_responses.items():
        if key in question.lower():
            return response

    return "The party huddles together. Mike: 'This is a tough one.' Dustin: 'We need more information.' Lucas: 'Let's think about what we know.' Will: 'Maybe we should consult other sources?'"


# CREATE THE TOOL LIST

tools = [
    consult_demogorgon,
    check_hawkins_records,
    cast_interdimensional_spell,
    gather_party_wisdom
]

print(f"Created {len(tools)} creative tools:")

for creative_tool in tools:
    print(f" - {creative_tool.name}: {creative_tool.description[:60]}...")


# STEP 3: CREATE THE AGENT

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are Becma's Chaos Mode, a creative complaint handler
        for inconsistencies in the Normal Objects universe.

        Use your available tools creatively to investigate complaints.
        You can use tools in any order and combine them as you see fit.
        Provide entertaining and imaginative solutions."""
    ),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad")
])

agent = create_openai_tools_agent(llm, tools, prompt)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    return_intermediate_steps=True
)


# STEP 4: SAMPLE COMPLAINTS

complaints = [
    "Why do demogorgons sometimes eat people and sometimes don't?",
    "The portal opens on different days—is there a schedule?",
    "Why can some psychics see the Downside Up and others can't?",
    "Why do creatures and power lines react so strangely together?"
]


# STEP 5: TRACK TOOL USAGE

class ToolUsageTracker:
    """Track tool usage for analysis."""

    def __init__(self):
        self.usage_count = {
            creative_tool.name: 0 for creative_tool in tools
        }
        self.tool_sequences = []

    def track_usage(self, tool_name: str):
        """Track when a tool is used."""

        if tool_name in self.usage_count:
            self.usage_count[tool_name] += 1
            self.tool_sequences.append(tool_name)

    def get_statistics(self):
        """Get tool usage statistics."""

        total_calls = sum(self.usage_count.values())

        most_used = None
        if total_calls > 0:
            most_used = max(
                self.usage_count,
                key=self.usage_count.get
            )

        return {
            "total_tool_calls": total_calls,
            "tool_counts": self.usage_count,
            "most_used": most_used,
            "tool_sequences": self.tool_sequences
        }


tracker = ToolUsageTracker()


# HANDLE EACH COMPLAINT

def handle_complaint(complaint: str) -> str:
    """Handle a single complaint and track the tools used."""

    print(f"\n{'=' * 60}")
    print(f"COMPLAINT: {complaint}")
    print(f"{'=' * 60}\n")

    result = agent_executor.invoke({"input": complaint})

    for action, observation in result["intermediate_steps"]:
        tracker.track_usage(action.tool)

    return result["output"]


# TEST WITH THE FIRST TWO COMPLAINTS

print("\nTesting agent with sample complaints...\n")

for complaint in complaints[:2]:
    response = handle_complaint(complaint)
    print(f"\nRESPONSE: {response}\n")


# ANALYZE TOOL USAGE

print("\n=== Tool Usage Analysis ===")

stats = tracker.get_statistics()

print(f"Total tool calls: {stats['total_tool_calls']}")
print(f"Tool usage counts: {stats['tool_counts']}")
print(f"Most used tool: {stats['most_used']}")
print(f"Tool sequence: {' -> '.join(stats['tool_sequences'])}")
