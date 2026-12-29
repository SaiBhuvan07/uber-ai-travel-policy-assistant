import json
import re
import ollama

from src.memory import ConversationMemory
from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END

from src.tools import (
    check_employee_eligibility,
    validate_trip,
    calculate_reimbursement
)
from src.rag import TravelPolicyRAG


LLM_MODEL = "llama3.2:3b"


class AgentState(TypedDict, total=False):
    question: str
    action: str
    answer: str


class TravelPolicyAgent:

    def __init__(self):
        self.rag = TravelPolicyRAG()
        self.graph = self.build_graph()
        self.memory = ConversationMemory()

    def classify_question(self, question):
        """Use the LLM to identify the required action."""

        prompt = f"""
        Classify the user's request into exactly one action:

        eligibility:
        The user asks whether an employee is eligible.

        trip_validation:
        The user wants to validate a business or airport trip.

        reimbursement:
        The user wants to calculate reimbursement.

        policy_question:
        The user asks a general question about travel policies,
        limits, approvals, expenses or airport rules.

        Return ONLY valid JSON:
        {{"action": "eligibility"}}

        User question: {question}
        """

        try:
            response = ollama.chat(
                model=LLM_MODEL,
                messages=[{"role": "user", "content": prompt}],
                format="json",
                options={"temperature": 0}
            )

            result = json.loads(response["message"]["content"])
            action = result.get("action", "policy_question")

            allowed_actions = {
                "eligibility",
                "trip_validation",
                "reimbursement",
                "policy_question"
            }

            if action in allowed_actions:
                return action

        except Exception:
            pass

        # Fallback if the LLM response cannot be parsed.
        q = question.lower()

        if any(word in q for word in ["eligible", "eligibility"]):
            return "eligibility"

        if any(word in q for word in ["reimburse", "reimbursement", "calculate"]):
            return "reimbursement"

        if any(word in q for word in ["validate", "trip", "ride"]):
            return "trip_validation"

        return "policy_question"

    def extract_details(self, question):
        """Extract employee ID, amount, time and trip information."""

        employee_match = re.search(r"\bEMP\d+\b", question, re.IGNORECASE)

        employee_id = (
            employee_match.group(0).upper()
            if employee_match
            else None
        )

        time_match = re.search(
            r"\b([01]?\d|2[0-3]):([0-5]\d)\b",
            question
        )

        trip_time = time_match.group(0) if time_match else None

        # Remove employee ID and time before extracting the amount.
        amount_text = re.sub(
            r"\bEMP\d+\b",
            "",
            question,
            flags=re.IGNORECASE
        )

        amount_text = re.sub(
            r"\b([01]?\d|2[0-3]):([0-5]\d)\b",
            "",
            amount_text
        )

        amount_match = re.search(
            r"(?:₹|\$|\bINR\b|\bUSD\b)?\s*([\d,]+(?:\.\d+)?)",
            amount_text,
            re.IGNORECASE
        )

        amount = None

        if amount_match:
            amount = float(amount_match.group(1).replace(",", ""))

        q = question.lower()

        trip_type = "airport" if "airport" in q else "business"

        business_purpose_approved = any(
            phrase in q
            for phrase in [
                "approved business",
                "approved work",
                "business purpose is approved",
                "approved for business"
            ]
        )

        justification = None

        if "justification:" in q:
            justification = question.lower().split(
                "justification:", 1
            )[1].strip()

        return {
            "employee_id": employee_id,
            "amount": amount,
            "trip_time": trip_time,
            "trip_type": trip_type,
            "business_purpose_approved": business_purpose_approved,
            "business_justification": justification
        }

    def router_node(self, state: AgentState):
        action = self.classify_question(state["question"])
        return {"action": action}

    def tool_node(self, state: AgentState):
        question = state["question"]
        action = state["action"]

        details = self.extract_details(question)

        employee_id = details["employee_id"]

        if not employee_id:
            result = {
                "status": "missing_information",
                "message": "Please provide the employee ID, for example EMP001."
            }

        elif action == "eligibility":
            result = check_employee_eligibility(employee_id)

        elif action == "trip_validation":
            if details["amount"] is None:
                result = {
                    "status": "missing_information",
                    "message": "Please provide the trip amount."
                }
            else:
                result = validate_trip(
                    employee_id=employee_id,
                    amount=details["amount"],
                    trip_type=details["trip_type"],
                    trip_time=details["trip_time"],
                    business_purpose_approved=details[
                        "business_purpose_approved"
                    ],
                    business_justification=details[
                        "business_justification"
                    ]
                )

        elif action == "reimbursement":
            if details["amount"] is None:
                result = {
                    "status": "missing_information",
                    "message": "Please provide the trip amount."
                }
            else:
                result = calculate_reimbursement(
                    employee_id=employee_id,
                    amount=details["amount"],
                    business_purpose_approved=details[
                        "business_purpose_approved"
                    ]
                )

        else:
            result = {
                "status": "error",
                "message": "Unable to identify the required tool."
            }

        return {"answer": json.dumps(result, indent=2)}

    def rag_node(self, state: AgentState):
        result = self.rag.ask(state["question"])

        answer = result.get("answer", "No answer returned.")
        sources = result.get("sources", [])

        formatted_answer = str(answer)

        if sources:
            formatted_answer += "\n\nSources:\n"
            formatted_answer += "\n".join(str(source) for source in sources)

        return {"answer": formatted_answer}

    def build_graph(self):
        workflow = StateGraph(AgentState)

        workflow.add_node("router", self.router_node)
        workflow.add_node("tools", self.tool_node)
        workflow.add_node("rag", self.rag_node)

        workflow.set_entry_point("router")

        workflow.add_conditional_edges(
            "router",
            lambda state: (
                "rag"
                if state["action"] == "policy_question"
                else "tools"
            ),
            {
                "rag": "rag",
                "tools": "tools"
            }
        )

        workflow.add_edge("tools", END)
        workflow.add_edge("rag", END)

        return workflow.compile()

    def ask(self, question, session_id="default"):

        history = self.memory.get_history(session_id)

        context = ""

        if history:
            context = "\nPrevious conversation:\n"

            for item in history:
                context += (
                    f"{item['role']}: {item['message']}\n"
                )

        contextual_question = (
            context +
            f"\nCurrent question: {question}"
        )

        result = self.graph.invoke({
            "question": contextual_question
        })

        answer = result.get("answer", "No response generated.")

        self.memory.save_message(
            session_id, "user", question
        )

        self.memory.save_message(
            session_id, "assistant", answer
        )

        return answer


if __name__ == "__main__":
    agent = TravelPolicyAgent()

    print("AI Travel and Policy Assistant")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("You: ")

        if question.lower() in ["exit", "quit"]:
            break

        try:
            answer = agent.ask(question)
            print("\nAssistant:", answer, "\n")

        except Exception as error:
            print("Error:", error)
