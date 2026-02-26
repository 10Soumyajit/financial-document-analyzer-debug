from crewai import Task

from tools import FinancialDocumentTool


def build_tasks(agents: dict) -> dict:
    verifier = agents["verifier"]
    financial_analyst = agents["financial_analyst"]
    investment_advisor = agents["investment_advisor"]
    risk_assessor = agents["risk_assessor"]

    verification = Task(
        description=(
            "Read the file at {file_path} using `read_financial_document`. "
            "Determine whether it appears to be a financial document and summarize why in 3-5 points."
        ),
        expected_output=(
            "A short verification report with: (1) likely document type, "
            "(2) evidence snippets, and (3) confidence level."
        ),
        agent=verifier,
        tools=[FinancialDocumentTool.read_data_tool],
        async_execution=False,
    )

    analyze_financial_document = Task(
        description=(
            "Read the file at {file_path} using `read_financial_document` and answer this user query: {query}. "
            "Ground conclusions in document evidence, and separate facts, assumptions, and unknowns."
        ),
        expected_output=(
            "A concise analysis with sections: Summary, Key Metrics/Signals, "
            "Implications, and Direct Answer to user query."
        ),
        agent=financial_analyst,
        tools=[FinancialDocumentTool.read_data_tool],
        async_execution=False,
    )

    investment_analysis = Task(
        description=(
            "Using the extracted content from {file_path}, provide investment takeaways. "
            "Include upside, downside, time horizon assumptions, and what data is missing."
        ),
        expected_output=(
            "A balanced recommendation with: Bull Case, Bear Case, Neutral View, "
            "and a final stance with confidence level."
        ),
        agent=investment_advisor,
        tools=[FinancialDocumentTool.read_data_tool],
        async_execution=False,
    )

    risk_assessment = Task(
        description=(
            "From {file_path}, identify top financial/operational risks and rank by impact and likelihood. "
            "Suggest mitigations where possible."
        ),
        expected_output=(
            "A ranked risk table in plain text: Risk, Impact (High/Med/Low), "
            "Likelihood (High/Med/Low), and Mitigation."
        ),
        agent=risk_assessor,
        tools=[FinancialDocumentTool.read_data_tool],
        async_execution=False,
    )

    return {
        "verification": verification,
        "analyze_financial_document": analyze_financial_document,
        "investment_analysis": investment_analysis,
        "risk_assessment": risk_assessment,
    }
