"""
Test the MCP server independently without any LLM.

Run:
    python test_mcp_direct.py "AI engineering roadmap 2026"
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


SERVER_FILE = Path(__file__).with_name("internet_search_mcp_server.py")


def _extract_tool_result(result: Any) -> Any:
    """Handle SDK field naming differences across versions."""
    structured = getattr(result, "structuredContent", None)
    if structured is None:
        structured = getattr(result, "structured_content", None)
    if structured is not None:
        return structured

    if getattr(result, "content", None):
        first = result.content[0]
        text = getattr(first, "text", None)
        if text:
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                return text

    return str(result)


async def main() -> None:
    query = " ".join(sys.argv[1:]).strip() or "latest AI agent frameworks"

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_FILE)],
        env=dict(os.environ),
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("Available MCP tools:")
            for tool in tools.tools:
                print(f"- {tool.name}: {tool.description}")

            print(f"\nCalling internet_search for: {query!r}\n")
            result = await session.call_tool(
                "internet_search",
                arguments={"query": query, "max_results": 5},
            )

            parsed = _extract_tool_result(result)
            print(json.dumps(parsed, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
