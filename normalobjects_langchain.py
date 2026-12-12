"""Becma's Chaos Mode - a creative complaint-handling agent for the Normal Objects universe.
"""

# ---------------------------------------------------------------------------
# Step 1: Setup: imports and LLM initialization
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


# ---------------------------------------------------------------------------
# Step 2: Creative tools (TODO)
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Step 3: Agent with tools (TODO)
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Step 4: Sample complaints (TODO)
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Step 5: Tool usage analysis (TODO)
# ---------------------------------------------------------------------------


if __name__ == "__main__":
    print("Setup OK: imports loaded and LLM initialized ->", llm.model_name)
