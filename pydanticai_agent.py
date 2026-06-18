"""
PydanticAI agent that connects to the custom Internet Search MCP server.

Run:
    python pydanticai_agent.py "Find top updates about AI agents and summarize them"
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio


load_dotenv()

SERVER_FILE = Path(__file__).with_name("internet_search_mcp_server.py")
MODEL = os.getenv("PYDANTIC_AI_MODEL", "openai:gpt-4o-mini")


server = MCPServerStdio(
    sys.executable,
    args=[str(SERVER_FILE)],
    timeout=30,
)

agent = Agent(
    MODEL,
    toolsets=[server],
    instructions=(
        "You are an Internet Search Agent. "
        "When the user asks for online/current information, use the internet_search MCP tool. "
        "After using the tool, summarize the key points clearly and include source URLs."
    ),
)


async def main() -> None:
    user_query = " ".join(sys.argv[1:]).strip() or "What are the latest trends in AI agents?"

    prompt = (
        f"Search the internet for this query and summarize the results:\n{user_query}\n\n"
        "Return: 1) short answer, 2) bullet summary, 3) sources."
    )

    async with agent:
        result = await agent.run(prompt)
        print(result.output)


if __name__ == "__main__":
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Copy .env.example to .env and add your API key. "
            "Direct MCP testing works without an API key: python test_mcp_direct.py"
        )

    asyncio.run(main())
