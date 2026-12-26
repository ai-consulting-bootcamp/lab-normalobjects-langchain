
"""
Downside-Up Complaint Bureau
Becma's Chaos Mode — LangChain creative agent

The four tools can be tested offline.
The AI agent is configured separately and is not called
until explicitly requested.
"""

import os
import random

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_openai import ChatOpenAI


# ---------------------------------------------------------
# TOOL 1: Consult the Demogorgon
# ---------------------------------------------------------

@tool
def consult_demogorgon(complaint: str) -> str:
    """Ask the Demogorgon for a chaotic and humorous response
    to a complaint about the Upside Down."""

    responses = [
        f"The Demogorgon has reviewed your complaint about '{complaint}' and recommends filing it under 'Things That Smell Like Lunch'.",
        f"Regarding '{complaint}': the Demogorgon says the customer is always right, unless the customer is human.",
        f"The Demogorgon investigated '{complaint}' but ate the paperwork. Please submit your complaint again in edible format."
    ]

    return random.choice(responses)


# ---------------------------------------------------------
# TOOL 2: Check Hawkins Records
# ---------------------------------------------------------

@tool
def check_hawkins_records(query: str) -> str:
    """Search Hawkins records for information about portals,
    monsters, psychics or electricity."""

    records = {
        "portal": "Hawkins Portal Report: The gate between dimensions remains unstable. Opening hours are unpredictable.",
        "monsters": "Monster Registry: Demogorgons are carnivorous, territorial and generally poor house guests.",
        "psychics": "Psychic Research File: Individuals with unusual mental abilities may influence objects and access other dimensions.",
        "electricity": "Electrical Incident Report: Unusual electrical activity has been associated with disturbances from the Upside Down."
    }

    topic_keywords = {
        "portal": ["portal", "gate", "dimension"],
        "monsters": ["monster", "monsters", "demogorgon", "demogorgons", "creature", "creatures"],
        "psychics": ["psychic", "psychics", "psychic abilities", "mental abilities", "telekinesis"],
        "electricity": ["electricity", "electrical", "power", "lights", "flickering"]
    }

    query_lower = query.lower()

    for topic, keywords in topic_keywords.items():
        if any(keyword in query_lower for keyword in keywords):
            return records[topic]

    return "No matching Hawkins record found. Try searching for portal, monsters, psychics or electricity."


# ---------------------------------------------------------
# TOOL 3: Cast an Interdimensional Spell
# ---------------------------------------------------------

@tool
def cast_interdimensional_spell(
    problem: str,
    creativity_level: str = "medium"
) -> str:
    """Generate one, two or three imaginative magical solutions
    to a problem. Creativity level can be low, medium or high."""

    creativity_levels = {
        "low": 1,
        "medium": 2,
        "high": 3
    }

    multiplier = creativity_levels.get(creativity_level.lower(), 2)

    spells = [
        f"Reverse Reality: Make '{problem}' happen backwards until the universe corrects itself.",
        f"Quantum Bubble: Place '{problem}' inside a bubble and send it to another dimension.",
        f"Temporal Reset: Rewind time until '{problem}' becomes somebody else's problem.",
        f"Interdimensional Negotiation: Offer the universe three waffles in exchange for solving '{problem}'."
    ]

    selected_spells = random.sample(
        spells,
        min(multiplier, len(spells))
    )

    return "\n".join(selected_spells)


# ---------------------------------------------------------
# TOOL 4: Gather Party Wisdom
# ---------------------------------------------------------

@tool
def gather_party_wisdom(question: str) -> str:
    """Ask the Hawkins party for advice about portals,
    monsters, psychics or electricity."""

    party_wisdom = {
        "portal": "Mike: We need a plan. Nobody goes near that portal alone.",
        "monsters": "Dustin: Technically, we should study the monster before attempting to defeat it. Science!",
        "psychics": "Lucas: Psychic powers are useful, but we still need a sensible backup plan.",
        "electricity": "Will: The lights are flickering again. I really don't like what that means."
    }

    topic_keywords = {
        "portal": ["portal", "gate", "dimension"],
        "monsters": ["monster", "monsters", "demogorgon", "demogorgons", "creature", "creatures"],
        "psychics": ["psychic", "psychics", "psychic abilities", "mental abilities", "telekinesis"],
        "electricity": ["electricity", "electrical", "power", "lights", "flickering"]
    }

    question_lower = question.lower()

    for topic, keywords in topic_keywords.items():
        if any(keyword in question_lower for keyword in keywords):
            return party_wisdom[topic]

    return "The whole party gathers for an emergency huddle. Everyone has an opinion, nobody agrees, and Dustin is already building something."


# ---------------------------------------------------------
# AGENT CONFIGURATION
# ---------------------------------------------------------

def build_agent():
    """
    Create the LangChain agent and connect the four tools.

    This function does not send a request to OpenAI.
    The API is contacted only when the agent is invoked.
    """

    api_env_path = (
        r"C:\Users\prins\OneDrive\Desktop\ironhack"
        r"\Week 1\Day 4\API.env"
    )

    load_dotenv(dotenv_path=api_env_path)

    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError(
            "OPENAI_API_KEY was not found. "
            "Check the variable name in your API.env file."
        )

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7
    )

    tools = [
        consult_demogorgon,
        check_hawkins_records,
        cast_interdimensional_spell,
        gather_party_wisdom
    ]

    system_prompt = """
    You are Becma's Chaos Mode, the creative complaint handler
    of the Downside-Up Complaint Bureau.

    You handle complaints about inconsistencies and strange
    events in the Normal Objects universe.

    Your responsibilities:
    - Understand the complaint.
    - Use the available tools when they can help.
    - Decide which tools are useful and in what order.
    - Combine information from multiple tools when appropriate.
    - Provide an imaginative, entertaining and relevant solution.
    - Explain your proposed solution clearly.
    - Never invent information from Hawkins records.
    - You may be humorous, but always address the complaint.

    You are allowed to explore different combinations of tools.
    There is no mandatory tool order.
    """

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=system_prompt
    )

    return agent


# ---------------------------------------------------------
# OFFLINE TESTS
# ---------------------------------------------------------

if __name__ == "__main__":

    print("\n=== DOWNSIDE-UP COMPLAINT BUREAU ===")

    print("\n1. DEMOGORGON CONSULTATION")
    print(consult_demogorgon.invoke({
        "complaint": "Demogorgons keep eating the neighbours"
    }))

    print("\n2. HAWKINS RECORDS — MATCH")
    print(check_hawkins_records.invoke({
        "query": "What do we know about the portal?"
    }))

    print("\n3. HAWKINS RECORDS — NO MATCH")
    print(check_hawkins_records.invoke({
        "query": "Where did the missing bicycles go?"
    }))

    print("\n4. SPELLS — LOW CREATIVITY")
    print(cast_interdimensional_spell.invoke({
        "problem": "The portal is unstable",
        "creativity_level": "low"
    }))

    print("\n5. SPELLS — MEDIUM CREATIVITY")
    print(cast_interdimensional_spell.invoke({
        "problem": "The portal is unstable",
        "creativity_level": "medium"
    }))

    print("\n6. SPELLS — HIGH CREATIVITY")
    print(cast_interdimensional_spell.invoke({
        "problem": "The portal is unstable",
        "creativity_level": "high"
    }))

    print("\n7. PARTY WISDOM — MATCH")
    print(gather_party_wisdom.invoke({
        "question": "How should we deal with the monsters?"
    }))

    print("\n8. PARTY WISDOM — NO MATCH")
    print(gather_party_wisdom.invoke({
        "question": "Who ate all the waffles?"
    }))

    print("\n=== ALL EIGHT OFFLINE TESTS FINISHED ===")
