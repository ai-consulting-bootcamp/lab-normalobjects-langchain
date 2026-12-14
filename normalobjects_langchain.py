"""
NormalObjects Lab 1 - Creative Complaint Handler ("Becma's Chaos Mode")

A freeform LangChain agent that answers complaints about the Normal Objects
universe by chaining themed tools in whatever order it finds useful.
"""

# --- Standard library ---
import os                      # read environment variables (API key check)
import random                  # used later by the tools for random, chaotic answers
from typing import List, Dict  # type hints for helper functions later on

# --- Third-party packages ---
from dotenv import load_dotenv                  # loads variables from the .env file
from langchain_openai import ChatOpenAI         # wrapper around the OpenAI chat models
from langchain_core.tools import tool           # decorator: turns a Python function into an agent tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder  # prompt building blocks
from langchain_classic.agents import AgentExecutor, create_openai_tools_agent  # classic agent loop

# Load OPENAI_API_KEY (and anything else) from .env into the environment
load_dotenv()

# Fail early with a clear message instead of a cryptic API error later
if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY not found. Add it to your .env file.")

# Initialize the LLM.
# temperature=0.7 -> fairly creative answers, which fits "Chaos Mode"
# parallel_tool_calls=False -> FIX after the first test run (see runs/agent_runs_v1_before_fix.md):
#   with parallel calls, gpt-4o-mini sometimes wrote the tool calls as JSON TEXT
#   instead of really executing them, or only "announced" a tool call.
#   Now the model must request one tool at a time.
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7,
    model_kwargs={"parallel_tool_calls": False},
)


# =============================================================================
# STEP 2: Creative tools
# -----------------------------------------------------------------------------
# Each function below becomes a "tool" via the @tool decorator.
# IMPORTANT: the agent never sees our Python code - it only sees the tool's
# NAME, its DOCSTRING and its ARGUMENTS. The docstring is therefore the
# "instruction manual" the LLM uses to decide WHEN to call which tool.
# =============================================================================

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
    # Hardcoded list of 3 chaotic answers (a real version could call an LLM here)
    responses = [
        f"The Demogorgon tilts its head. It seems confused by '{complaint}'. "
        "Perhaps the issue is that you're thinking in three dimensions?",
        "The Demogorgon makes a sound that might be agreement. It suggests that the "
        "problem might be temporal - things work differently in the Upside Down's time.",
        f"The Demogorgon appears to be eating something. It doesn't seem to understand "
        f"the concept of '{complaint}' - maybe consistency isn't a priority there?",
    ]
    # Pick one answer at random -> same input can give different outputs
    return random.choice(responses)


@tool
def check_hawkins_records(query: str) -> str:
    """Search Hawkins historical records for information.

    Hawkins has a long history of strange occurrences. These records might
    contain clues about patterns or explanations. Works best with keywords
    such as: portal, monsters, psychics, electricity.

    Args:
        query: What to search for in the records

    Returns:
        Information from Hawkins historical records
    """
    # Simulated database: 4 records, keyed by topic
    records = {
        "portal": "Records show portals have opened on various dates with no clear pattern. "
                  "Weather, electromagnetic activity, and unknown factors seem involved.",
        "monsters": "Historical records indicate creatures from the Upside Down behave differently "
                    "based on environmental factors, time of day, and proximity to certain individuals.",
        "psychics": "Records show that psychic abilities vary greatly. Some individuals can move "
                    "objects but not see the future, others can see visions but not move things.",
        "electricity": "Hawkins has a history of electrical anomalies. Records suggest a connection "
                       "between the Downside Up and electromagnetic fields.",
    }

    # Simple keyword search: is a topic word contained in the query? (case-insensitive)
    for key, value in records.items():
        if key in query.lower():
            return value

    # Fallback if no keyword matches
    return (f"Records don't contain specific information about '{query}', but they note "
            "that many unexplained events have occurred in Hawkins over the years.")


@tool
def cast_interdimensional_spell(problem: str, creativity_level: str = "medium") -> str:
    """Suggest a creative interdimensional spell to fix a problem.

    Sometimes the best solution is a creative one that doesn't follow normal rules.
    This tool suggests imaginative fixes for Upside Down problems.

    Args:
        problem: The problem to solve
        creativity_level: How creative to be - one of "low", "medium", "high"

    Returns:
        One or more creative spell suggestions (more spells = higher creativity)
    """
    # Map creativity level -> number of spells to return.
    # .get(..., 2) protects us if the LLM sends an unexpected value like "extreme"
    # (the original template would crash with a KeyError here).
    creativity_multiplier = {"low": 1, "medium": 2, "high": 3}.get(
        creativity_level.lower(), 2
    )

    spells = [
        f"Try chanting 'Bemca Becma Becma' three times while holding a Walkman. "
        f"This might recalibrate the interdimensional frequencies related to: {problem}",
        f"Create a salt circle and place a compass in the center. "
        f"The magnetic anomalies might help stabilize: {problem}",
        f"Play 'Running Up That Hill' backwards at the exact location of the issue. "
        f"The temporal resonance could fix: {problem}",
        f"Gather three items: a lighter, a compass, and something personal. Arrange them "
        f"in a triangle while thinking about: {problem}. The emotional connection might help.",
    ]

    # random.sample picks N DIFFERENT spells (no duplicates), N capped at list length
    selected = random.sample(spells, min(creativity_multiplier, len(spells)))
    return "\n".join(selected)


@tool
def gather_party_wisdom(question: str) -> str:
    """Ask the D&D party (Mike, Dustin, Lucas, Will) for their collective wisdom.

    The party has solved many mysteries together. Their combined knowledge
    and different perspectives can provide insights. Works best with keywords
    such as: portal, monsters, psychics, electricity.

    Args:
        question: The question or problem to ask the party about

    Returns:
        The party's collective wisdom and suggestions
    """
    # 4 topic-keyed answers, each attributed to party members
    party_responses = {
        "portal": "Mike: 'Portals are unpredictable, but they usually open near strong emotional "
                  "events or electromagnetic disturbances.' Dustin: 'Also, they seem to follow some "
                  "kind of pattern related to the Mind Flayer's activity.'",
        "monsters": "Lucas: 'Demogorgons are territorial but also opportunistic.' Will: 'They can "
                    "sense fear and strong emotions. Maybe that's why they act differently sometimes.'",
        "psychics": "Mike: 'El's powers seem connected to her emotional state.' Dustin: 'And they're "
                    "limited by her physical and mental energy. That's probably why she can't do everything.'",
        "electricity": "Lucas: 'The Upside Down seems to interfere with electrical systems.' Dustin: "
                       "'But it also creates strange connections. It's like a feedback loop.'",
    }

    # Same keyword matching as the records tool
    for key, response in party_responses.items():
        if key in question.lower():
            return response

    # Generic "huddle" fallback
    return ("The party huddles together. Mike: 'This is a tough one.' Dustin: 'We need more "
            "information.' Lucas: 'Let's think about what we know.' Will: 'Maybe we should "
            "consult other sources?'")


# Collect all tools in one list - this list is handed to the agent in Step 3
tools = [
    consult_demogorgon,
    check_hawkins_records,
    cast_interdimensional_spell,
    gather_party_wisdom,
]


# =============================================================================
# STEP 3: Create the agent
# -----------------------------------------------------------------------------
# Three building blocks:
#   1. Prompt   -> tells the LLM WHO it is and HOW to behave
#   2. Agent    -> LLM + tools + prompt (decides which tool to call next)
#   3. Executor -> the loop that actually runs the tools and feeds results
#                  back to the agent until it produces a final answer
# =============================================================================

SYSTEM_PROMPT = """You are "Becma's Chaos Mode", the creative complaint handler of the
Downside-Up Complaint Bureau in Hawkins.

People send you complaints about inconsistencies in the Normal Objects universe
(portals, monsters, psychics, electricity, the Upside Down ...).

How to work:
- Use your tools to investigate. You may call them in ANY order and as often as
  you find useful - combine sources creatively.
- Good habit: check the records and ask the party for facts, consult the
  Demogorgon for a chaotic second opinion, then cast a spell as a fix.
- The records and party tools work best with keywords like: portal, monsters,
  psychics, electricity. Rephrase your query if a search returns nothing useful.
- Do not use more than 5 tool calls per complaint.
- Always finish your investigation with cast_interdimensional_spell to get the
  official fix - do not invent your own spell instead.

Strict rules (added after test runs v1 and v2, see runs/ folder):
- You MUST call at least one tool before you answer. Start with a tool call.
- NEVER describe or write a tool call as text or JSON. If you want to use a
  tool, actually call it.
- NEVER claim you consulted a source (records, party, Demogorgon, spell)
  unless you actually received its result in this conversation.

Final answer format:
1. A short, empathetic acknowledgement of the complaint
2. What you found out (mention which sources you consulted)
3. A creative "official" solution
Keep it entertaining but under 200 words."""

# ChatPromptTemplate = the message structure sent to the LLM on every turn
prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),                        # fixed role + rules
    ("human", "{input}"),                             # the user's complaint
    MessagesPlaceholder(variable_name="agent_scratchpad"),  # agent's "notepad":
    # here LangChain inserts the tool calls made so far and their results,
    # so the LLM can see what it already found out
])

# create_openai_tools_agent: uses OpenAI's native tool-calling feature
# (the model returns structured "call tool X with argument Y" messages)
agent = create_openai_tools_agent(llm=llm, tools=tools, prompt=prompt)

# AgentExecutor: runs the loop  think -> call tool -> read result -> think ...
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,                    # print every step in the terminal (great for learning)
    max_iterations=6,                # safety net against endless tool loops
    handle_parsing_errors=True,      # don't crash if the LLM produces a malformed call
    return_intermediate_steps=True,  # also return WHICH tools were used (needed in Step 5)
)


# =============================================================================
# STEP 4: Test with sample complaints
# -----------------------------------------------------------------------------
# We send every complaint through the agent and SAVE each run to a file.
# These saved runs are our evidence for lab_proof.md (input -> tools -> output).
# =============================================================================
import json                     # save the runs in a machine-readable format
from datetime import datetime   # timestamp for each run
from pathlib import Path        # easy, OS-independent file paths

# The 4 sample complaints from the lab instructions
complaints = [
    "Why do demogorgons sometimes eat people and sometimes don't?",
    "The portal opens on different days—is there a schedule?",
    "Why can some psychics see the Downside Up and others can't?",
    "Why do creatures and power lines react so strangely together?",
]

# Folder where all run logs are stored (created if it doesn't exist yet)
RUNS_DIR = Path("runs")
RUNS_DIR.mkdir(exist_ok=True)


def handle_complaint(complaint: str) -> Dict:
    """Send one complaint through the agent and return a clean summary dict.

    Returns a dict with: complaint, tools used (name + input + output),
    the final answer and a timestamp.
    """
    print(f"\n{'=' * 60}")
    print(f"COMPLAINT: {complaint}")
    print(f"{'=' * 60}\n")

    result = agent_executor.invoke({"input": complaint})

    # --- Guardrail (added after test run v2) ---
    # The prompt alone was not enough: sometimes the agent answered WITHOUT
    # calling any tool and even claimed it had "consulted the records".
    # A freeform agent has no built-in check for this, so we add one in code:
    # if no tool was used, we retry ONCE with an explicit reminder.
    retried = False
    if not result["intermediate_steps"]:
        print("\n[Guardrail] No tools were used -> retrying once with a reminder...\n")
        retried = True
        result = agent_executor.invoke({
            "input": complaint
            + "\n\n(Reminder from the bureau: you have not used any tools yet. "
              "Investigate with your tools first, then answer.)"
        })

    # intermediate_steps = list of (action, observation) pairs.
    # We turn them into plain dicts so they can be saved as JSON.
    tool_calls = [
        {
            "tool": action.tool,          # which tool was called
            "input": action.tool_input,   # with which arguments (chosen by the LLM!)
            "output": observation,        # what the tool returned
        }
        for action, observation in result["intermediate_steps"]
    ]

    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "complaint": complaint,
        "guardrail_retry": retried,   # True = first attempt used no tools
        "tool_calls": tool_calls,
        "final_answer": result["output"],
    }


def save_runs(runs: List[Dict]) -> None:
    """Save all runs twice: as JSON (for analysis) and as Markdown (for humans)."""
    # 1) JSON - used in Step 5 to analyse tool usage
    (RUNS_DIR / "agent_runs.json").write_text(
        json.dumps(runs, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # 2) Markdown - readable evidence we can link from lab_proof.md
    lines = ["# Agent runs - Becma's Chaos Mode\n"]
    for i, run in enumerate(runs, start=1):
        lines.append(f"## Run {i}: {run['complaint']}\n")
        lines.append(f"*Timestamp:* {run['timestamp']}\n")
        if run.get("guardrail_retry"):
            lines.append("*Guardrail:* first attempt used no tools -> retried once\n")
        lines.append("**Tool calls (in order):**\n")
        if not run["tool_calls"]:
            lines.append("- *(no tools used)*\n")
        for call in run["tool_calls"]:
            lines.append(f"- `{call['tool']}` with `{call['input']}`")
            lines.append(f"  - returned: {call['output']}".replace("\n", " / "))
        lines.append("\n**Final answer:**\n")
        lines.append(run["final_answer"] + "\n")
        lines.append("---\n")
    (RUNS_DIR / "agent_runs.md").write_text("\n".join(lines), encoding="utf-8")


# =============================================================================
# STEP 5: Analyze agent behavior
# -----------------------------------------------------------------------------
# The ToolUsageTracker counts which tools the agent used and in which ORDER.
# Change vs. the lab template: the template stored all tool names in ONE flat
# list, so "sequences" mixed tools from different complaints together.
# Here we store one sequence PER complaint, which makes patterns visible.
# =============================================================================
from collections import Counter  # handy for counting things


class ToolUsageTracker:
    """Track tool usage across agent runs for later analysis."""

    def __init__(self):
        # How often each tool was called (start every tool at 0,
        # so unused tools also show up in the statistics)
        self.usage_count = {t.name: 0 for t in tools}
        # One list of tool names per complaint, e.g. [["records", "party"], [...]]
        self.tool_sequences: List[List[str]] = []
        self.runs_without_tools = 0   # runs where the agent used no tool at all
        self.guardrail_retries = 0    # runs where our guardrail had to step in

    def track_usage(self, tool_name: str):
        """Count a single tool call (kept from the lab template)."""
        if tool_name in self.usage_count:
            self.usage_count[tool_name] += 1

    def track_run(self, run: Dict):
        """Track one complete run (= one complaint) from handle_complaint()."""
        sequence = [call["tool"] for call in run["tool_calls"]]
        for tool_name in sequence:
            self.track_usage(tool_name)
        self.tool_sequences.append(sequence)
        if not sequence:
            self.runs_without_tools += 1
        if run.get("guardrail_retry"):
            self.guardrail_retries += 1

    def get_statistics(self) -> Dict:
        """Summarize everything that was tracked."""
        total_calls = sum(self.usage_count.values())
        n_runs = len(self.tool_sequences)
        # Turn each sequence into a readable string, then count identical ones
        sequence_strings = [" -> ".join(seq) or "(no tools)" for seq in self.tool_sequences]
        return {
            "runs": n_runs,
            "total_tool_calls": total_calls,
            "avg_tools_per_run": round(total_calls / n_runs, 2) if n_runs else 0,
            "tool_counts": self.usage_count,
            "most_used": max(self.usage_count, key=self.usage_count.get) if total_calls else None,
            "never_used": [name for name, c in self.usage_count.items() if c == 0],
            "runs_without_tools": self.runs_without_tools,
            "guardrail_retries": self.guardrail_retries,
            "tool_sequences": sequence_strings,
            # How many DIFFERENT orders did the agent use? (low = very predictable)
            "unique_sequences": len(set(sequence_strings)),
            "most_common_sequence": Counter(sequence_strings).most_common(1)[0] if n_runs else None,
        }

    def print_report(self, title: str = "Tool Usage Analysis"):
        """Pretty-print the statistics in the terminal."""
        stats = self.get_statistics()
        print(f"\n=== {title} ===")
        print(f"Runs (complaints):     {stats['runs']}")
        print(f"Total tool calls:      {stats['total_tool_calls']}")
        print(f"Avg tools per run:     {stats['avg_tools_per_run']}")
        print(f"Tool usage counts:     {stats['tool_counts']}")
        print(f"Most used tool:        {stats['most_used']}")
        print(f"Never used:            {stats['never_used'] or '-'}")
        print(f"Runs without tools:    {stats['runs_without_tools']}")
        print(f"Guardrail retries:     {stats['guardrail_retries']}")
        print(f"Unique tool orders:    {stats['unique_sequences']} of {stats['runs']}")
        print("Tool sequences:")
        for i, seq in enumerate(stats["tool_sequences"], start=1):
            print(f"  Run {i}: {seq}")
        return stats


if __name__ == "__main__":
    # --- Step 4 + 5: run ALL sample complaints, track tool usage, save results ---
    # NOTE: this makes real API calls. To analyse already saved runs WITHOUT
    # new API calls, run:  python analyze_tool_usage.py
    print("Testing agent with sample complaints...\n")
    tracker = ToolUsageTracker()
    all_runs = []
    for complaint in complaints:
        run = handle_complaint(complaint)
        all_runs.append(run)
        tracker.track_run(run)   # Step 5: record which tools were used
        print(f"\nRESPONSE: {run['final_answer']}\n")
        print("Tools used:", " -> ".join(c["tool"] for c in run["tool_calls"]) or "none")

    save_runs(all_runs)
    print(f"\nSaved {len(all_runs)} runs to {RUNS_DIR}/agent_runs.json and agent_runs.md")

    tracker.print_report()
