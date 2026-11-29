"""Run a fictional complaint handler offline or with an explicitly enabled OpenAI model."""

import argparse
import json
import os
import random
from typing import Literal

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.errors import GraphRecursionError
from langsmith import tracing_context


DEFAULT_QUERY = "My hallway has a portal. What does the Hawkins record recommend?"
RECORD_NOT_FOUND = "No Hawkins record matched the search terms."
SYSTEM_PROMPT = """You handle fictional Upside Down complaints with dry humor.
Use relevant tools before answering. You may combine tools in any useful order.
For lore claims, name the source tool and quote the supporting record text.
If the records don't answer the question, say what remains unknown.
Label improvised spells and character opinions as creative suggestions.
Never invent a record, case status, or outcome. Keep the answer brief."""


@tool
def consult_demogorgon(complaint: str) -> str:
    """Collect a chaotic, fictional opinion on an Upside Down complaint."""
    responses = [
        "The Demogorgon ate the complaint form and rated it three staples.",
        "The Demogorgon recommends replacing the doorbell with a polite growl.",
        "The Demogorgon opened a ticket by scratching a triangle into a filing cabinet.",
    ]
    return random.choice(responses)


@tool
def check_hawkins_records(query: str) -> str:
    """Look up a fictional Hawkins record by keyword: portal, monsters, psychics, electricity."""
    records = {
        "portal": "Record HK-P01: Mark both sides of the doorway with chalk and log the time it appeared.",
        "monsters": "Record HK-M02: Log the footprint count and location before requesting a sighting review.",
        "psychics": "Record HK-Y03: Ask the witness to write down the time and wording of the message.",
        "electricity": "Record HK-E04: Record which lights flickered and whether they flashed in the same sequence.",
    }
    search = query.casefold()
    for topic, record in records.items():
        if topic in search:
            return record
    return RECORD_NOT_FOUND


@tool
def cast_interdimensional_spell(
    problem: str, creativity_level: Literal["low", "medium", "high"] = "medium"
) -> str:
    """Invent one to three fictional spells as creative suggestions for a complaint."""
    count = {"low": 1, "medium": 2, "high": 3}[creativity_level]
    spells = [
        f"Moonlit Post-it: Write '{problem}' on a note and ask the moon to countersign.",
        f"Backward Bingo: Turn '{problem}' into a five-square reverse bingo card.",
        f"Polite Echo: Whisper '{problem}' into a paper cup and offer the echo a biscuit.",
        f"Spare Sock Circle: Lay out four socks and nominate '{problem}' as chair.",
    ]
    return "\n".join(random.sample(spells, k=min(count, len(spells))))


@tool
def gather_party_wisdom(question: str) -> str:
    """Ask for fictional advice by naming Mike, Dustin, Lucas, or Will."""
    advice = {
        "mike": "Mike: Have one person write down what the group actually observed.",
        "dustin": "Dustin: Map the odd events on graph paper and look for a pattern.",
        "lucas": "Lucas: Double-check the location from the complaint before drawing conclusions.",
        "will": "Will: Draw a quick sketch of where it happened while the layout is fresh.",
    }
    search = question.casefold()
    for member, response in advice.items():
        if member in search:
            return response
    return "The party suggests a huddle to decide what information is missing."


class OfflineRecordsModel(BaseChatModel):
    """Script one records lookup and build the answer from its returned message."""

    @property
    def _llm_type(self) -> str:
        return "offline-records-demo"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        last = messages[-1]
        if isinstance(last, ToolMessage):
            if last.content == RECORD_NOT_FOUND:
                answer = "The Hawkins records provide insufficient evidence to answer this complaint."
            else:
                answer = f'According to check_hawkins_records, "{last.content}"'
            reply = AIMessage(content=answer)
        else:
            reply = AIMessage(
                content="",
                tool_calls=[
                    {"name": "check_hawkins_records", "args": {"query": last.content}, "id": "records-1"}
                ],
            )
        return ChatResult(generations=[ChatGeneration(message=reply)])


def build_agent(model: BaseChatModel):
    return create_agent(
        model=model,
        tools=[consult_demogorgon, check_hawkins_records, cast_interdimensional_spell, gather_party_wisdom],
        system_prompt=SYSTEM_PROMPT,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default=DEFAULT_QUERY)
    parser.add_argument("--live", action="store_true", help="Opt in to billable OpenAI calls.")
    args = parser.parse_args()

    if args.live:
        load_dotenv()
        if not os.getenv("OPENAI_API_KEY"):
            parser.error("--live requires OPENAI_API_KEY in your environment or local .env.")
        model = ChatOpenAI(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0,
            timeout=30,
            max_retries=0,
        )
    else:
        model = OfflineRecordsModel()

    agent = build_agent(model)
    try:
        with tracing_context(enabled=False):
            result = agent.invoke(
                {"messages": [HumanMessage(content=args.query)]},
                config={"recursion_limit": 12},
            )
    except GraphRecursionError:
        parser.exit(1, "Agent reached its step limit before producing a final answer.\n")

    print("MODE", "live OpenAI" if args.live else "offline scripted model")
    print("QUERY", args.query)
    for message in result["messages"]:
        if isinstance(message, AIMessage):
            for call in message.tool_calls:
                print("TOOL CALL", json.dumps(call, ensure_ascii=False))
        elif isinstance(message, ToolMessage):
            print(f"TOOL RESULT [{message.tool_call_id}] {message.name}: {message.text}")
    print("FINAL", result["messages"][-1].text)


if __name__ == "__main__":
    main()
