import os
from dotenv import load_dotenv

from crewai.tools import tool
try:
    from crewai_tools import SerperDevTool
except Exception:  # Backward compatibility with older crewai-tools layouts.
    from crewai_tools.tools.serper_dev_tool import SerperDevTool

load_dotenv()

search_tool = SerperDevTool()


class FinancialDocumentTool:
    @staticmethod
    @tool("read_financial_document")
    def read_data_tool(path: str = "data/sample.pdf") -> str:
        """Read and return extracted text from a PDF financial document."""
        if not path:
            return "No file path was provided."

        if not os.path.exists(path):
            return f"File not found: {path}"

        try:
            from pypdf import PdfReader
        except Exception:
            return "PDF reader dependency is missing. Install pypdf."

        try:
            reader = PdfReader(path)
            parts = []
            for page in reader.pages:
                page_text = (page.extract_text() or "").strip()
                if page_text:
                    parts.append(page_text)

            if not parts:
                return "No extractable text found in the PDF."

            # Keep output bounded for token efficiency.
            return "\n\n".join(parts)[:24000]
        except Exception as exc:
            return f"Failed to read PDF: {exc}"


class InvestmentTool:
    @staticmethod
    @tool("analyze_investment_snapshot")
    def analyze_investment_tool(financial_document_data: str) -> str:
        """Create a lightweight investment-oriented summary from document text."""
        text = (financial_document_data or "").strip()
        if not text:
            return "No financial document text available for investment analysis."

        words = text.split()
        return (
            "Document text received. "
            f"Approximate length: {len(words)} words. "
            "Use this as context for valuation, growth, and profitability discussion."
        )


class RiskTool:
    @staticmethod
    @tool("create_risk_snapshot")
    def create_risk_assessment_tool(financial_document_data: str) -> str:
        """Create a lightweight risk-oriented summary from document text."""
        text = (financial_document_data or "").lower()
        if not text:
            return "No financial document text available for risk assessment."

        risk_terms = ["debt", "liquidity", "lawsuit", "regulation", "decline", "loss"]
        hits = [term for term in risk_terms if term in text]

        if not hits:
            return "No explicit common risk terms detected in extracted text."

        return "Detected risk-related terms: " + ", ".join(hits)
