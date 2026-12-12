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
# %% Step 5: Analyse agent behaviour (reads run_log from Step 4)
# ---------------------------------------------------------------------------


class ToolUsageTracker:
    """Count tool calls and keep them in call order, for analysis."""

    def __init__(self) -> None:
        # Start every tool at 0 so tools the agent never picked still show up.
        self.usage_count: Dict[str, int] = {t.name: 0 for t in tools}
        self.tool_sequences: List[str] = []

    def track_usage(self, tool_name: str) -> None:
        """Record one call. Unknown names are ignored so a typo can't add a fake tool."""
        if tool_name in self.usage_count:
            self.usage_count[tool_name] += 1
            self.tool_sequences.append(tool_name)

    def get_statistics(self) -> Dict:
        """Return totals, per-tool counts, the most used tool, unused tools and the call order."""
        total = sum(self.usage_count.values())
        return {
            "total_tool_calls": total,
            "tool_counts": self.usage_count,
            # max() would pick an arbitrary tool when every count is 0, so say None.
            "most_used": max(self.usage_count, key=self.usage_count.get) if total else None,
            "unused_tools": [name for name, n in self.usage_count.items() if n == 0],
            "tool_sequences": self.tool_sequences,
        }


# Feed the tracker from Step 4's log instead of calling the agent again:
# the analysis then describes exactly the run you saw, and costs no API calls.
# In the Interactive window each cell only sees what earlier cells created,
# so fail with a clear message if Step 4 hasn't run in this session.
if "run_log" not in globals():
    raise RuntimeError("run_log not found: run the Step 4 cell first, then rerun Step 5.")

tracker = ToolUsageTracker()
for entry in run_log:
    tracker.track_usage(entry["tool"])

# Ordered tool sequence per complaint. Start from `complaints` so a complaint
# with no tool calls still appears (with an empty sequence).
sequences: Dict[str, List[str]] = {c: [] for c in complaints}
for entry in run_log:
    sequences.setdefault(entry["complaint"], []).append(entry["tool"])


if __name__ == "__main__":
    stats = tracker.get_statistics()
    avg = stats["total_tool_calls"] / len(sequences) if sequences else 0

    print("\n=== Tool Usage Analysis ===")
    print(f"Total tool calls: {stats['total_tool_calls']}")
    print(f"Average calls per complaint: {avg:.1f}")
    print(f"Most used tool: {stats['most_used']}")
    print(f"Unused tools: {stats['unused_tools'] or 'none'}")

    print("\nCalls per tool:")
    width = max(len(name) for name in stats["tool_counts"])
    for name, n in stats["tool_counts"].items():
        print(f"  {name:<{width}} {'█' * n} {n}")

    print("\nTool sequence per complaint:")
    for i, (complaint, seq) in enumerate(sequences.items(), 1):
        print(f"  {i}. {complaint}")
        if seq:
            print(f"     {' -> '.join(seq)}")
            print(f"     first: {seq[0]} | last: {seq[-1]}")
        else:
            print("     (no tools used)")

    # Free-form agents pick the order themselves, so this is usually False.
    # It's the key contrast with the fixed workflow in Lab 2 (LangGraph).
    same_order = len({tuple(seq) for seq in sequences.values()}) == 1
    print(f"\nEvery complaint used the same order: {same_order}")


# ---------------------------------------------------------------------------
# %% Step 5 (visual): the same analysis as charts, saved for lab_proof.md
# ---------------------------------------------------------------------------
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

names = [t.name for t in tools]
short = [n.split("_")[-1] for n in names]  # records, wisdom, demogorgon, spell
# Fixed colours: each tool keeps the same colour in every chart.
COLORS = dict(zip(names, ["#257de0", "#f47230", "#00b894", "#f2a600"]))

if __name__ == "__main__":
    fig, (ax1, ax2, ax3) = plt.subplots(
        1, 3, figsize=(16, 4.8), gridspec_kw={"width_ratios": [1, 1.6, 1]}
    )

    # 1. Which tools were used, and how often
    counts = [tracker.usage_count[n] for n in names]
    ax1.barh(short, counts, color=[COLORS[n] for n in names])
    for i, c in enumerate(counts):
        ax1.text(c + 0.1, i, str(c), va="center")
    ax1.invert_yaxis()
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.set_title("Calls per tool")

    # 2. Order of calls: one row per complaint, one cell per step
    seqs = list(sequences.values())
    max_len = max((len(s) for s in seqs), default=1)
    for row, seq in enumerate(seqs):
        for step, name in enumerate(seq):
            ax2.add_patch(plt.Rectangle((step, row), 0.95, 0.9, color=COLORS[name]))
            ax2.text(step + 0.47, row + 0.45, name.split("_")[-1],
                     ha="center", va="center", fontsize=8)
    ax2.set_xlim(0, max_len)
    ax2.set_ylim(len(seqs), 0)
    ax2.set_xticks([i + 0.47 for i in range(max_len)], [f"step {i+1}" for i in range(max_len)])
    ax2.set_yticks([i + 0.45 for i in range(len(seqs))], [f"C{i+1}" for i in range(len(seqs))])
    ax2.tick_params(length=0)
    ax2.spines[:].set_visible(False)
    ax2.set_title("Tool order per complaint")
    ax2.legend(handles=[Patch(color=COLORS[n], label=n) for n in names],
               loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2,
               frameon=False, fontsize=8)

    # 3. Chaining: how often tool A was directly followed by tool B
    idx = {n: i for i, n in enumerate(names)}
    matrix = [[0] * len(names) for _ in names]
    for seq in seqs:
        for a, b in zip(seq, seq[1:]):
            matrix[idx[a]][idx[b]] += 1
    top = max(max(r) for r in matrix) or 1
    ax3.imshow(matrix, cmap="Blues", vmin=0)
    ax3.set_xticks(range(len(names)), short, rotation=30)
    ax3.set_yticks(range(len(names)), short)
    for i, r in enumerate(matrix):
        for j, v in enumerate(r):
            ax3.text(j, i, v, ha="center", va="center",
                     color="white" if v > top / 2 else "black")
    ax3.set_xlabel("next tool")
    ax3.set_ylabel("tool")
    ax3.set_title("Tool → next tool")

    fig.tight_layout()
    fig.savefig("step5_analysis.png", dpi=150)
    plt.show()
