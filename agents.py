import os
from dotenv import load_dotenv

from crewai import Agent

from tools import FinancialDocumentTool

load_dotenv()


def build_agents() -> dict:
    llm = os.getenv("OPENAI_MODEL", "openai/gpt-4o-mini")

    financial_analyst = Agent(
        role="Senior Financial Analyst",
        goal=(
            "Analyze the uploaded financial document and answer the user's query: {query}. "
            "Use evidence from the document before making conclusions."
        ),
        verbose=True,
        memory=False,
        backstory=(
            "You are a conservative, evidence-driven financial analyst. "
            "You separate facts from assumptions and clearly state uncertainty."
        ),
        tools=[FinancialDocumentTool.read_data_tool],
        llm=llm,
        max_iter=3,
        allow_delegation=False,
    )

    verifier = Agent(
        role="Financial Document Verifier",
        goal=(
            "Verify whether the uploaded file appears to be a financial document and "
            "identify core metadata or document type clues."
        ),
        verbose=True,
        memory=False,
        backstory=(
            "You are detail-oriented and check claims against the uploaded content. "
            "You avoid speculation and flag missing information explicitly."
        ),
        tools=[FinancialDocumentTool.read_data_tool],
        llm=llm,
        max_iter=2,
        allow_delegation=False,
    )

    investment_advisor = Agent(
        role="Investment Advisor",
        goal=(
            "Provide practical investment takeaways from the uploaded document without "
            "making unsupported claims."
        ),
        verbose=True,
        memory=False,
        backstory=(
            "You provide balanced recommendations with rationale, assumptions, and risks."
        ),
        tools=[FinancialDocumentTool.read_data_tool],
        llm=llm,
        max_iter=3,
        allow_delegation=False,
    )

    risk_assessor = Agent(
        role="Risk Analyst",
        goal=(
            "Identify material financial and operational risks from the uploaded document "
            "and rank them by impact and likelihood."
        ),
        verbose=True,
        memory=False,
        backstory=(
            "You focus on downside scenarios, governance, liquidity, and macro exposure."
        ),
        tools=[FinancialDocumentTool.read_data_tool],
        llm=llm,
        max_iter=3,
        allow_delegation=False,
    )

    return {
        "financial_analyst": financial_analyst,
        "verifier": verifier,
        "investment_advisor": investment_advisor,
        "risk_assessor": risk_assessor,
    }
