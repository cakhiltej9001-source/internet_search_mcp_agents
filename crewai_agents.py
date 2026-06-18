"""
CrewAI version: Search Agent + Summary Agent using the same custom MCP server.

Run:
    python crewai_agents.py "Find top updates about AI agents and summarize them"
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from crewai import Agent, Crew, LLM, Process, Task  # noqa: E402
from crewai.mcp import MCPServerStdio  # noqa: E402


SERVER_FILE = Path(__file__).with_name("internet_search_mcp_server.py")
MODEL = os.getenv("CREWAI_MODEL", "openai/gpt-4o-mini")


def build_crew(user_query: str) -> Crew:
    """Create CrewAI agents and tasks."""
    llm = LLM(model=MODEL)

    internet_search_mcp = MCPServerStdio(
        command=sys.executable,
        args=[str(SERVER_FILE)],
        env=dict(os.environ),
        cache_tools_list=True,
    )

    search_agent = Agent(
        role="Search Agent",
        goal="Use the internet_search MCP tool to collect relevant web search results.",
        backstory=(
            "You are a research specialist. You always call the available MCP search tool "
            "when the task needs current internet information."
        ),
        mcps=[internet_search_mcp],
        llm=llm,
        verbose=True,
    )

    summary_agent = Agent(
        role="Summary Agent",
        goal="Clean up raw search results and turn them into a useful answer.",
        backstory=(
            "You are a concise analyst. You remove duplicates, group similar points, "
            "and write clear summaries with source URLs."
        ),
        llm=llm,
        verbose=True,
    )

    search_task = Task(
        description=(
            f"Use the internet_search MCP tool to search for: {user_query}\n"
            "Return the most relevant results with title, URL, and snippet."
        ),
        expected_output="A structured list of useful search results with title, URL, and snippet.",
        agent=search_agent,
    )

    summary_task = Task(
        description=(
            "Using the Search Agent output, create a final answer. "
            "Include a short answer, 5-7 bullet points, and sources."
        ),
        expected_output="A clean summary with bullet points and source URLs.",
        agent=summary_agent,
        context=[search_task],
    )

    return Crew(
        agents=[search_agent, summary_agent],
        tasks=[search_task, summary_task],
        process=Process.sequential,
        verbose=True,
    )


def main() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Copy .env.example to .env and add your API key. "
            "Direct MCP testing works without an API key: python test_mcp_direct.py"
        )

    user_query = " ".join(sys.argv[1:]).strip() or "latest AI agent frameworks"
    crew = build_crew(user_query)
    result = crew.kickoff()
    print("\n\n===== FINAL CREW RESULT =====\n")
    print(result)


if __name__ == "__main__":
    main()
