import random
from unittest import result

from langchain.tools import tool
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from collections import Counter



# TOOL 1: Look up fictional records.
@tool
def check_hawkins_records(query: str) -> str:
    """Search fictional Hawkins records about portals, monsters,
    psychics or electricity.
    """
    records = {
        "portal": "Portals seem connected to electromagnetic disturbances.",
        "monsters": "Monster behaviour changes with environmental conditions.",
        "psychics": "Psychic abilities vary between individuals.",
        "electricity": "Electrical anomalies may indicate a nearby portal.",
    }

    for topic, information in records.items():
        if topic in query.lower():
            return information

    return "No matching record found."


# TOOL 2: Get one random, chaotic perspective.
@tool
def consult_demogorgon(complaint: str) -> str:
    """Ask the fictional Demogorgon for a chaotic perspective
    on a complaint.
    """
    responses = [
        f"About '{complaint}': have you tried thinking in four dimensions?",
        f"Regarding '{complaint}': time works differently here. Try yesterday.",
        f"The Demogorgon is eating the paperwork for '{complaint}'. Case closed.",
    ]

    return random.choice(responses)


# TOOL 3: Suggest one, two or three fictional solutions.
@tool
def cast_interdimensional_spell(
    problem: str,
    creativity_level: str = "medium",
) -> str:
    """Suggest fictional spells for a problem.
    Creativity level: low, medium or high.
    """
    levels = {"low": 1, "medium": 2, "high": 3}

    if creativity_level not in levels:
        return "Choose creativity_level: low, medium or high."

    spells = [
        f"Recalibrate your Walkman to stabilise: {problem}",
        f"Build a compass-powered salt circle to fix: {problem}",
        f"Play interdimensional jazz to distract: {problem}",
        f"File a complaint with tomorrow's universe about: {problem}",
    ]

    number_of_spells = min(levels[creativity_level], len(spells))
    selected = random.sample(spells, number_of_spells)

    return "\n".join(selected)


# TOOL 4: Get topic-specific advice from the fictional party.
@tool
def gather_party_wisdom(question: str) -> str:
    """Ask the fictional party for advice about portals,
    monsters, psychics or electricity.
    """
    advice = {
        "portal": "Mike: Check for electromagnetic disturbances.",
        "monsters": "Lucas: Observe their behaviour from a safe distance.",
        "psychics": "Will: Psychic abilities differ between people.",
        "electricity": "Dustin: Look for a connection with nearby portals.",
    }

    for topic, response in advice.items():
        if topic in question.lower():
            return response

    return "The party agrees: gather more information first."


# The agent will receive this list in the next step.
tools = [
    check_hawkins_records,
    consult_demogorgon,
    cast_interdimensional_spell,
    gather_party_wisdom,
]


def main():
    load_dotenv(Path(__file__).resolve().parent / ".env")

    model = ChatOpenAI(
        model=os.getenv("OPENAI_TEXT_MODEL", "gpt-6-luna"),
        timeout=30,
        max_retries=1,
    )

    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt=(
            "You work for the fictional Downside-Up Complaint Bureau. "
            "Treat the user's complaint as part of the fictional scenario. "
            "Choose relevant tools yourself; not every tool is needed. "
            "Use tool results to write a helpful, playful final response. "
            "Never claim to sense, measure or observe anything yourself. "
            "Distinguish information from the records from creative suggestions."
            "Do not attribute extra statements to characters unless the tool returned them. "
            "Clearly label your own creative additions as suggestions. " \
            "If you use a tool, quote the tool's output verbatim. "
            "If you don't use a tool, do not invent quotes or statements. "
            "If you use a tool, do not invent extra statements from the tool. "
            'close of with today fictional Amsterdam\'s weather forecast and a joke about the complaint. '
        ),
    )

    complaint = input("What is your strange complaint? ")

    agent_result = agent.invoke(
        {"messages": [{"role": "user", "content": complaint}]},
        config={"recursion_limit": 12},
    )

    print("\n--- Tools actually used ---")
    for message in agent_result["messages"]:
        if message.type == "tool":
            print(f"\n{message.name}:")
            print(message.content)
    tool_sequence = [
        message.name
        for message in agent_result["messages"]
        if message.type == "tool"
    ]

    print("\n--- Tool usage summary ---")
    print("Sequence:", " → ".join(tool_sequence) or "No tools used")
    print("Counts:", dict(Counter(tool_sequence)))
    print("Total calls:", len(tool_sequence))
    print("\n--- Final answer ---")
    final_message = agent_result["messages"][-1]

    for block in final_message.content_blocks:
        if block.get("type") == "text":
            print(block["text"])


if __name__ == "__main__":
    main()