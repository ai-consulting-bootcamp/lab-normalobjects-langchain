"""Normal Objects creative complaint handler."""

# -----------------------------
# Step 1: Setup and project structure
# -----------------------------
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool


# Load the OpenAI API key from the local .env file.
load_dotenv()

# Initialize the language model. No API request is made at this point.
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7,
)


# -----------------------------
# Step 2, Tool 1: Demogorgon perspective
# Test: pass a complaint and confirm one predefined response is returned.
# -----------------------------
@tool
def consult_demogorgon(complaint: str) -> str:
    """Get the Demogorgon's creative perspective on an Upside Down complaint."""
    # These fictional responses come from the lab instructions.
    responses = [
        f"The Demogorgon tilts its head. It seems confused by '{complaint}'. Perhaps the issue is that you're thinking in three dimensions?",
        "The Demogorgon makes a sound that might be agreement. It suggests that the problem might be temporal - things work differently in the Upside Down's time.",
        f"The Demogorgon appears to be eating something. It doesn't seem to understand the concept of '{complaint}' - maybe consistency isn't a priority there?",
    ]

    import random

    return random.choice(responses)


# -----------------------------
# Step 2, Tool 2: Hawkins records lookup
# Test: search for a known keyword and an unknown topic.
# -----------------------------
@tool
def check_hawkins_records(query: str) -> str:
    """Search fictional Hawkins historical records for information."""
    # The records are fictional, hardcoded examples required by the lab.
    records = {
        "portal": "Records show portals have opened on various dates with no clear pattern. Weather, electromagnetic activity, and unknown factors seem involved.",
        "monsters": "Historical records indicate creatures from the Upside Down behave differently based on environmental factors, time of day, and proximity to certain individuals.",
        "psychics": "Records show that psychic abilities vary greatly. Some individuals can move objects but not see the future, while others can see visions but not move things.",
        "electricity": "Hawkins has a history of electrical anomalies. Records suggest a connection between the Upside Down and electromagnetic fields.",
    }

    # Match keywords without caring about uppercase/lowercase letters.
    for key, value in records.items():
        if key in query.lower():
            return value

    return f"Records don't contain specific information about '{query}', but they note that many unexplained events have occurred in Hawkins over the years."


# -----------------------------
# Step 2, Tool 3: Interdimensional spell caster
# Test: low creativity returns 1 spell; high creativity returns 3 spells.
# -----------------------------
@tool
def cast_interdimensional_spell(
    problem: str, creativity_level: str = "medium"
) -> str:
    """Suggest creative interdimensional spells to fix a problem."""
    # Convert the requested creativity level into a number of suggestions.
    creativity_multiplier = {"low": 1, "medium": 2, "high": 3}[creativity_level]

    # These fictional spell ideas come from the lab instructions.
    spells = [
        f"Try chanting 'Bemca Becma Becma' three times while holding a Walkman. This might recalibrate the interdimensional frequencies related to: {problem}",
        f"Create a salt circle and place a compass in the center. The magnetic anomalies might help stabilize: {problem}",
        f"Play 'Running Up That Hill' backwards at the exact location of the issue. The temporal resonance could fix: {problem}",
        f"Gather three items: a lighter, a compass, and something personal. Arrange them in a triangle while thinking about: {problem}. The emotional connection might help.",
    ]

    import random

    # Randomly choose the requested number without repeating a spell.
    selected = random.sample(spells, min(creativity_multiplier, len(spells)))
    return "\n".join(selected)


# -----------------------------
# Step 2, Tool 4: Party wisdom
# Test: search for a known keyword and an unknown topic.
# -----------------------------
@tool
def gather_party_wisdom(question: str) -> str:
    """Ask the D&D party for collective wisdom about a question."""
    # These fictional responses are attributed to party members in the lab.
    party_responses = {
        "portal": "Mike: 'Portals are unpredictable, but they usually open near strong emotional events or electromagnetic disturbances.' Dustin: 'Also, they seem to follow some kind of pattern related to the Mind Flayer's activity.'",
        "monsters": "Lucas: 'Demogorgons are territorial but also opportunistic.' Will: 'They can sense fear and strong emotions. Maybe that's why they act differently sometimes.'",
        "psychics": "Mike: \"El's powers seem connected to her emotional state.\" Dustin: \"And they're limited by her physical and mental energy. That's probably why she can't do everything.\"",
        "electricity": "Lucas: 'The Upside Down seems to interfere with electrical systems.' Dustin: 'But it also creates strange connections. It's like a feedback loop.'",
    }

    # Match keywords without caring about uppercase/lowercase letters.
    for key, response in party_responses.items():
        if key in question.lower():
            return response

    return "The party huddles together. Mike: 'This is a tough one.' Dustin: 'We need more information.' Lucas: 'Let's think about what we know.' Will: 'Maybe we should consult other sources?'"


# -----------------------------
# Step 2: Register all creative tools
# -----------------------------
# The agent will receive this list in Step 3.
tools = [
    consult_demogorgon,
    check_hawkins_records,
    cast_interdimensional_spell,
    gather_party_wisdom,
]

print(f"Created {len(tools)} creative tools:")
for registered_tool in tools:
    print(f"  - {registered_tool.name}")


# -----------------------------
# Step 3: Create the creative agent
# -----------------------------
# The agent can choose and combine the registered tools in any order.
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=(
        "You are Becma's Chaos Mode complaint handler. "
        "Solve problems creatively when handling complaints about the Normal Objects universe. "
        "Use the available tools whenever they can provide useful information. "
        "You may use tools in any order and combine their results."
    ),
)


# -----------------------------
# Step 5: Track agent behavior
# -----------------------------
class ToolUsageTracker:
    """Track which tools the modern agent calls and in what order."""

    def __init__(self):
        self.usage_count = {registered_tool.name: 0 for registered_tool in tools}
        self.tool_sequences = []

    def track_usage(self, tool_name: str):
        """Record one tool call if it is one of our registered tools."""
        if tool_name in self.usage_count:
            self.usage_count[tool_name] += 1
            self.tool_sequences.append(tool_name)

    def track_result(self, result: dict):
        """Read tool calls from a modern create_agent result."""
        for message in result["messages"]:
            for tool_call in getattr(message, "tool_calls", []) or []:
                self.track_usage(tool_call["name"])

    def get_statistics(self):
        """Return a summary of tool usage and call order."""
        return {
            "total_tool_calls": sum(self.usage_count.values()),
            "tool_counts": self.usage_count,
            "most_used": (
                max(self.usage_count.items(), key=lambda item: item[1])[0]
                if self.usage_count
                else None
            ),
            "tool_sequences": self.tool_sequences,
        }


tracker = ToolUsageTracker()


# -----------------------------
# Step 4: Test with sample complaints
# -----------------------------
# These are the sample complaints provided by the lab.
complaints = [
    "Why do demogorgons sometimes eat people and sometimes don't?",
    "The portal opens on different days—is there a schedule?",
    "Why can some psychics see the Upside Down and others can't?",
    "Why do creatures and power lines react so strangely together?",
]


def handle_complaint(complaint: str) -> str:
    """Send one complaint to the modern LangChain agent."""
    print(f"\n{'=' * 60}")
    print(f"COMPLAINT: {complaint}")
    print(f"{'=' * 60}\n")

    result = agent.invoke(
        {
            "messages": [
                {"role": "user", "content": complaint}
            ]
        }
    )
    tracker.track_result(result)
    return result["messages"][-1].content


if __name__ == "__main__":
    # The lab tests the first two complaints.
    print("Testing agent with sample complaints...\n")
    for complaint in complaints[:2]:
        response = handle_complaint(complaint)
        print(f"\nRESPONSE: {response}\n")

    # Print Step 5 analysis after the sample complaints finish.
    print("\n=== Tool Usage Analysis ===")
    stats = tracker.get_statistics()
    print(f"Total tool calls: {stats['total_tool_calls']}")
    print(f"Tool usage counts: {stats['tool_counts']}")
    print(f"Most used tool: {stats['most_used']}")
    print(f"Tool sequence: {' -> '.join(stats['tool_sequences'])}")
