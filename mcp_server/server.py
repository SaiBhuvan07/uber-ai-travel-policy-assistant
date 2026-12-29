from mcp.server.fastmcp import FastMCP

from src.tools import (
    check_employee_eligibility,
    validate_trip,
    calculate_reimbursement
)

from src.rag import TravelPolicyRAG


mcp = FastMCP("AI Travel and Policy Assistant")

rag_instance = None


def get_rag():
    global rag_instance

    if rag_instance is None:
        rag_instance = TravelPolicyRAG()

    return rag_instance


@mcp.tool()
def check_employee(employee_id: str) -> dict:
    """Check employee travel reimbursement eligibility."""
    return check_employee_eligibility(employee_id)


@mcp.tool()
def validate_business_trip(
    employee_id: str,
    amount: float,
    trip_type: str = "business",
    trip_time: str = "",
    business_purpose_approved: bool = False,
    business_justification: str = ""
) -> dict:
    """Validate a business or airport trip."""
    return validate_trip(
        employee_id=employee_id,
        amount=amount,
        trip_type=trip_type,
        trip_time=trip_time or None,
        business_purpose_approved=business_purpose_approved,
        business_justification=business_justification or None
    )


@mcp.tool()
def calculate_trip_reimbursement(
    employee_id: str,
    amount: float,
    business_purpose_approved: bool = False
) -> dict:
    """Calculate standard trip reimbursement."""
    return calculate_reimbursement(
        employee_id=employee_id,
        amount=amount,
        business_purpose_approved=business_purpose_approved
    )


@mcp.tool()
def ask_travel_policy(question: str) -> dict:
    """Answer travel policy questions using RAG."""
    result = get_rag().ask(question)

    return {
        "answer": result.get("answer", ""),
        "sources": result.get("sources", []),
        "status": result.get("status", "unknown")
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
