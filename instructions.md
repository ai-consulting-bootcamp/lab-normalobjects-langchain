# Chaos agent: tools, lore, questionable judgment

> **How you'll submit this lab**
>
> This repo is your lab. Fork it, do the work described below in your fork, then open a pull
> request back into this repository. An AI reviewer will check your PR against `rubric.md` and
> leave feedback directly on the PR. See `README.md` for the full workflow.

**Scenario**  
Welcome to the Downside-Up Complaint Bureau! You're building "Becma's Chaos Mode" - a creative AI agent that handles complaints about inconsistencies in the Normal Objects universe. This agent uses LangChain's flexible tool-calling to explore creative solutions without strict rules.

DISCLAIMER: This lab is entirely a work of fiction. The names, characters and incidents portrayed in it are the work of the author’s imagination. Any resemblance to actual persons, living or dead, events or localities is entirely coincidental


**Learning Objectives**
- [ ] Build a creative agent using LangChain's tool-calling framework
- [ ] Implement flexible tool chaining for creative problem-solving
- [ ] Create themed tools that work together in freeform ways
- [ ] Understand when freeform agent behavior is appropriate vs structured workflows
- [ ] Compare creative agent approach with structured approaches (LangGraph)

**Estimated Time:** 90-120 minutes

**Prerequisites:**
- [ ] Understanding of LangChain agents
- [ ] Familiarity with tool-calling concepts
- [ ] Basic Python programming
- [ ] OpenAI API access

---

## Core path

1. Complete **Step 1: Setup and Project Structure**.
2. Complete **Step 2: Create Creative Tools**.
3. Complete **Step 3: Create Agent with Tools**.
4. Complete **Step 4: Test with Sample Complaints**.
5. Complete **Step 5: Analyze Agent Behavior**.

> **Work requirement:** The tips provide guidance and partial templates. They do not provide the complete solution. You must do the work, run the checks, and explain your own result.

## Introduction

This lab teaches LangChain agents through a fun, themed project. You'll build an agent that handles "complaints" about the Normal Objects universe creatively, using tools in any order the agent deems appropriate.

**Why this matters:**
- Real-world agents often need flexibility
- Creative problem-solving requires exploratory tool use
- Understanding freeform agents helps you know when to use them vs structured workflows
- This approach is great for open-ended tasks

**Success criteria:**
- [ ] Successfully built LangChain agent with custom tools
- [ ] Agent can handle complaints creatively
- [ ] Tools can be chained in flexible ways
- [ ] Agent provides entertaining, creative solutions

---

## Reference Materials

**Documentation:**
- [LangChain Agents](https://docs.langchain.com/oss/python/agents/)
- [LangChain Tool Calling](https://docs.langchain.com/oss/python/tools/)
- [Creating Custom Tools](https://docs.langchain.com/oss/python/tools/custom_tools/)

**Project Context:**
This is Lab 1 of the NormalObjects project. Lab 2 (next week) will implement the same concept using LangGraph with strict workflows. Write down any pitfalls you might experience in this approach to compare with the lab 2.

---

## Step-by-Step Instructions

### Step 1: Setup and Project Structure

**Objective:** Set up your environment and create the project structure.

**What to do:**
1. Create a new file: `normalobjects_langchain.py`
2. Install required packages
3. Set up OpenAI API key

**First command:**
<details>
<summary>Show code for this step (bash)</summary>

```bash
pip install langchain langchain-openai python-dotenv
```

</details>

**Expected first output:** package installation completes and your script runs without import errors.

**Code template:**
<details>
<summary>Show code for this step (python)</summary>

```python
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.tools import tool
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from typing import List, Dict

load_dotenv()

# Initialize LLM
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

```

</details>

Tip: if you are not using the `os` library, this code will need to be adapted.

Tip: if you are not using `AgentExecutor`, this code will need to be adapted.

Tip: if you are not using `create_openai_tools_agent`, this code will need to be adapted.

Tip: if you are not using `ChatPromptTemplate`, this code will need to be adapted.

Tip: if you are not using `MessagesPlaceholder`, this code will need to be adapted.

Tip: if you are not using `List` and `Dict` from `typing`, this code will need to be adapted.

#### Important:

Tip: if you are using LangChain v1 style (as in `langchain_integration.ipynb`), use:
`from langchain.agents import create_agent`

Tip: if you are using the classic template style with `AgentExecutor` and `create_openai_tools_agent`, use:
`from langchain_classic.agents import AgentExecutor, create_openai_tools_agent`

Tip: in modern LangChain examples, model imports usually come from:
`from langchain_openai import ChatOpenAI`

Tip: in modern LangChain examples, many primitives come from `langchain_core` (for example tools, messages, or runnables), so adapt your imports if you copy code from notebooks.

---

### Step 2: Create Creative Tools

**Objective:** Define themed tools that the agent can use creatively.

**What to do:**
1. Create tools for consulting different "sources" in the Normal Objects universe
2. Make tools flexible and creative
3. Allow tools to be combined in any order

#### Tool Definitions
                                                                                                              
  1. consult_demogorgon(complaint: str) -> str
                                                                                                              
  - Accepts a complaint string about the Upside Down
  - Holds a hardcoded list of 3 possible chaotic/humorous responses                                           
  - Randomly selects and returns one response using random.choice()                                           
   
  2. check_hawkins_records(query: str) -> str                                                                 
                  
  - Accepts a search query string                                                                             
  - Holds a hardcoded dictionary of 4 topic-keyed records (portal, monsters, psychics, electricity)
  - Iterates through dictionary keys and checks if any key appears in the query (case-insensitive)            
  - Returns the matching record value, or a default "not found" message if no key matches                     
                                                                                                              
  3. cast_interdimensional_spell(problem: str, creativity_level: str = "medium") -> str                       
                                                                                                              
  - Accepts a problem string and an optional creativity_level ("low", "medium", or "high")                    
  - Maps creativity level to a numeric multiplier (1, 2, or 3)
  - Holds a list of 4 spell/solution strings, each embedding the problem                                      
  - Uses random.sample() to pick N spells (where N = multiplier, capped at list length)                       
  - Returns the selected spells joined by newlines                                                            
                                                                                                              
  4. gather_party_wisdom(question: str) -> str                                                                
                                                                                                              
  - Accepts a question string
  - Holds a hardcoded dictionary of 4 topic-keyed responses attributed to party members (Mike, Dustin, Lucas,
  Will)                                                                                                       
  - Iterates through keys to find a match in the question (case-insensitive)
  - Returns the matching party response, or a generic "huddle" fallback if no key matches                     
                                                                                                              
                                             

**Code template:**
<details>
<summary>Show code for this step (python)</summary>

```python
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
    # Simulate the Demogorgon's response (in real implementation, this could call an LLM)
    responses = [
        f"The Demogorgon tilts its head. It seems confused by '{complaint}'. Perhaps the issue is that you're thinking in three dimensions?",
        f"The Demogorgon makes a sound that might be agreement. It suggests that the problem might be temporal - things work differently in the Upside Down's time.",
        f"The Demogorgon appears to be eating something. It doesn't seem to understand the concept of '{complaint}' - maybe consistency isn't a priority there?"
    ]
    import random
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
    # Simulate database lookup
    records = {
        "portal": "Records show portals have opened on various dates with no clear pattern. Weather, electromagnetic activity, and unknown factors seem involved.",
        "monsters": "Historical records indicate creatures from the Upside Down behave differently based on environmental factors, time of day, and proximity to certain individuals.",
        "psychics": "Records show that psychic abilities vary greatly. Some individuals can move objects but not see the future, others can see visions but not move things.",
        "electricity": "Walkins has a history of electrical anomalies. Records suggest a connection between the Downside Up and electromagnetic fields."
    }
    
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
    creativity_multiplier = {"low": 1, "medium": 2, "high": 3}[creativity_level]
    
    spells = [
        f"Try chanting 'Bemca Becma Becma' three times while holding a Walkman. This might recalibrate the interdimensional frequencies related to: {problem}",
        f"Create a salt circle and place a compass in the center. The magnetic anomalies might help stabilize: {problem}",
        f"Play 'Running Up That Hill' backwards at the exact location of the issue. The temporal resonance could fix: {problem}",
        f"Gather three items: a lighter, a compass, and something personal. Arrange them in a triangle while thinking about: {problem}. The emotional connection might help.",
    ]
    
    import random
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
    party_responses = {
        "portal": "Mike: 'Portals are unpredictable, but they usually open near strong emotional events or electromagnetic disturbances.' Dustin: 'Also, they seem to follow some kind of pattern related to the Mind Flayer's activity.'",
        "monsters": "Lucas: 'Demogorgons are territorial but also opportunistic.' Will: 'They can sense fear and strong emotions. Maybe that's why they act differently sometimes.'",
        "psychics": "Mike: 'El's powers seem connected to her emotional state.' Dustin: 'And they're limited by her physical and mental energy. That's probably why she can't do everything.'",
        "electricity": "Lucas: 'The Upside Down seems to interfere with electrical systems.' Dustin: 'But it also creates strange connections. It's like a feedback loop.'"
    }
    
    for key, response in party_responses.items():
        if key in question.lower():
            return response
    
    return "The party huddles together. Mike: 'This is a tough one.' Dustin: 'We need more information.' Lucas: 'Let's think about what we know.' Will: 'Maybe we should consult other sources?'"

# Create list of tools
tools = [
    consult_demogorgon,
    check_hawkins_records,
    cast_interdimensional_spell,
    gather_party_wisdom
]

print(f"Created {len(tools)} creative tools:")
for tool in tools:
    print(f"  - {tool.name}: {tool.description[:60]}...")
```

</details>

---

### Step 3: Create Agent with Tools

**Objective:** Build a LangChain agent that can use these tools flexibly.

**What to do:**
1. Create a prompt that encourages creative problem-solving
2. Set up the agent with tools
3. Create an agent executor

---

### Step 4: Test with Sample Complaints

**Objective:** Test the agent with various complaints.

**Code template:**
<details>
<summary>Show code for this step (python)</summary>

```python
# Sample complaints
complaints = [
    "Why do demogorgons sometimes eat people and sometimes don't?",
    "The portal opens on different days—is there a schedule?",
    "Why can some psychics see the Downside Up and others can't?",
    "Why do creatures and power lines react so strangely together?",
]

def handle_complaint(complaint: str) -> str:
    """Handle a single complaint"""
    print(f"\n{'='*60}")
    print(f"COMPLAINT: {complaint}")
    print(f"{'='*60}\n")
    
    result = agent_executor.invoke({"input": complaint})
    return result["output"]

# Test with first complaint
print("Testing agent with sample complaints...\n")
for complaint in complaints[:2]:  # Test first 2
    response = handle_complaint(complaint)
    print(f"\nRESPONSE: {response}\n")
```

</details>

---

### Step 5: Analyze Agent Behavior

**Objective:** Understand how the agent uses tools creatively.

**What to do:**
1. Track which tools are used
2. Analyze tool chaining patterns
3. Compare with structured approaches

**Code template:**
<details>
<summary>Show code for this step (python)</summary>

```python
class ToolUsageTracker:
    """Track tool usage for analysis"""
    def __init__(self):
        self.usage_count = {tool.name: 0 for tool in tools}
        self.tool_sequences = []
    
    def track_usage(self, tool_name: str):
        """Track when a tool is used"""
        if tool_name in self.usage_count:
            self.usage_count[tool_name] += 1
            self.tool_sequences.append(tool_name)
    
    def get_statistics(self):
        """Get usage statistics"""
        return {
            "total_tool_calls": sum(self.usage_count.values()),
            "tool_counts": self.usage_count,
            "most_used": max(self.usage_count.items(), key=lambda x: x[1])[0] if self.usage_count else None,
            "tool_sequences": self.tool_sequences
        }

# Example: Analyze tool usage
tracker = ToolUsageTracker()

# After running complaints, analyze
print("\n=== Tool Usage Analysis ===")
stats = tracker.get_statistics()
print(f"Total tool calls: {stats['total_tool_calls']}")
print(f"Tool usage counts: {stats['tool_counts']}")
print(f"Most used tool: {stats['most_used']}")
print(f"\nTool sequence examples:")
for i in range(min(3, len(stats['tool_sequences']))):
    print(f"  Sequence {i+1}: {' -> '.join(stats['tool_sequences'][i:i+3])}")
```

</details>

---

## Submission Guidelines

Submit one `lab_proof.md` with the code or workflow export, one run or query with its input, the evidence it produced, the final output, and one failure or limitation you hit.

- Make `lab_proof.md` the entry point for the reviewer.
- Keep supporting files next to it and link them from `lab_proof.md`.

## Extension Activities (Optional)

1. **Add more tools:** Create additional themed tools (consult Eleven, check government files, etc.)
2. **Improve tool responses:** Use LLM calls within tools for more dynamic responses
3. **Add memory:** Give the agent conversation memory to reference previous complaints
4. **Create web interface:** Build a simple Streamlit or Gradio interface
5. **Compare performance:** Measure response time and tool usage efficiency

---

## Resources

- [LangChain Agents Documentation](https://docs.langchain.com/oss/python/agents/)
- [Creating Custom Tools](https://docs.langchain.com/oss/python/tools/custom_tools/)
- [Agent Executor Guide](https://docs.langchain.com/oss/python/agents/agent_executor/)

---

## Troubleshooting

**Issue:** Agent doesn't use tools
- **Solution:** Check tool descriptions are clear, verify prompt encourages tool use, ensure tools are properly registered

**Issue:** Agent uses tools in wrong order
- **Solution:** This is expected with creative agents! If you need specific order, use LangGraph instead.

**Issue:** Agent goes into loops
- **Solution:** Set `max_iterations` limit, improve tool descriptions, or add stopping conditions

**Issue:** Responses are too generic
- **Solution:** Improve tool implementations to return more specific information, adjust temperature

## Progressive tips and templates

Use this section after you try the core path.

### Tip 1: Complete one checkpoint

Finish one task and record its evidence before you start the next task.

### Tip 2: Open only the help for the current task

If the lab contains a collapsed code block, open the block for the current step. The block is a partial template. It is not the complete solution.

### Tip 3: Ask for one missing piece

If you are stuck, state the task, the result you expected, the result you observed, and the smallest check you tried.

## Learning flow and CFU

Use this workflow for the lab.

1. Complete the core path before you start optional work.
2. Work on one step at a time. Use a 20-minute work block.
3. After each block, write one sentence: what changed, what you observed, or what you will check next.
4. If you are stuck for 10 minutes, stop. Record the symptom, two possible causes, and the smallest next check.
5. Use AI for explanation, review, or debugging. Keep the final code, evidence, and decisions in your own files.

### CFU check

Submit `lab_proof.md` with these five items:

- The lab goal and the artifact that you changed.
- One input or run and the evidence that it produced.
- The final output.
- One failure, limitation, or unanswered question.
- One reusable rule for your next lab.

Use short sentences. Name files, commands, inputs, and outputs. This check supports clear technical writing, focused task steps, and structured reflection.
