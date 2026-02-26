import os

from crewai import Crew, Process

from agents import build_agents
from task import build_tasks


def run_crew(query: str, file_path: str) -> str:
    """Run the full CrewAI pipeline for the provided query and file."""
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Add it to environment or .env before processing jobs."
        )

    agents = build_agents()
    tasks = build_tasks(agents)

    financial_crew = Crew(
        agents=[
            agents["verifier"],
            agents["financial_analyst"],
            agents["investment_advisor"],
            agents["risk_assessor"],
        ],
        tasks=[
            tasks["verification"],
            tasks["analyze_financial_document"],
            tasks["investment_analysis"],
            tasks["risk_assessment"],
        ],
        process=Process.sequential,
        verbose=True,
    )

    result = financial_crew.kickoff(inputs={"query": query, "file_path": file_path})
    return str(result)
