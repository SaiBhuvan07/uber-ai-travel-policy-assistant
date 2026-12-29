import uuid

from flask import Flask, render_template, request, jsonify, session

from src.agent import TravelPolicyAgent
from src.memory import ConversationMemory


app = Flask(__name__)
app.secret_key = "travel-assistant-development-secret-key"

# Initialize the agent and memory
agent = TravelPolicyAgent()
memory = ConversationMemory()


@app.route("/", methods=["GET"])
def home():
    """Render the chat interface."""
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())

    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    """Receive a question and return the assistant response."""

    try:
        data = request.get_json(silent=True) or {}
        question = data.get("question", "").strip()

        if not question:
            return jsonify({
                "error": "Please enter a question."
            }), 400

        session_id = session.get("session_id")

        if not session_id:
            session_id = str(uuid.uuid4())
            session["session_id"] = session_id

        answer = agent.ask(
            question=question,
            session_id=session_id
        )

        return jsonify({
            "question": question,
            "answer": answer,
            "status": "success"
        })

    except Exception as error:
        app.logger.exception("Error processing question")

        return jsonify({
            "error": "Unable to process your question. Please try again."
        }), 500


@app.route("/clear", methods=["POST"])
def clear():
    """Clear conversation history for the current session."""

    session_id = session.get("session_id")

    if session_id:
        memory.clear_history(session_id)

    return jsonify({
        "message": "Conversation cleared successfully.",
        "status": "success"
    })


@app.route("/health", methods=["GET"])
def health():
    """Check whether the Flask application is running."""

    return jsonify({
        "application": "AI Travel and Policy Assistant",
        "status": "healthy"
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
