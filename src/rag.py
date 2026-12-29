
import ollama

from src.embeddings import PolicyVectorStore
from src.prompts import SYSTEM_PROMPT, build_user_prompt


# Configuration
LLM_MODEL = "llama3.2:3b"
TOP_K = 3

# Initial retrieval threshold.
# Tune this after evaluating actual queries.
MIN_SIMILARITY = 0.25


class TravelPolicyRAG:

    def __init__(self):

        print("Initializing Travel Policy RAG...")

        self.vector_store = PolicyVectorStore()

        # Load existing FAISS index instead of rebuilding it
        self.vector_store.load_vector_store()

        print("Travel Policy RAG initialized successfully.")

    def retrieve_context(self, question, top_k=TOP_K):
        """Retrieve relevant policy chunks from FAISS."""

        results = self.vector_store.search_policy(
            query=question,
            top_k=top_k
        )

        # Filter low-relevance results
        relevant_results = [
            result
            for result in results
            if result["similarity_score"] >= MIN_SIMILARITY
        ]

        return relevant_results

    def generate_answer(self, question, retrieved_chunks):
        """Generate an answer using the Ollama LLM."""

        user_prompt = build_user_prompt(
            question,
            retrieved_chunks
        )

        response = ollama.chat(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            options={
                "temperature": 0.1
            }
        )

        return response.message.content.strip()

    def ask(self, question):
        """Complete RAG workflow."""

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        question = question.strip()

        # Step 1: Retrieve policy context
        retrieved_chunks = self.retrieve_context(question)

        # Step 2: Handle no relevant information
        if not retrieved_chunks:

            return {
                "answer": (
                    "I could not find this information in the "
                    "available company policy documents."
                ),
                "sources": [],
                "retrieved_chunks": [],
                "status": "not_found"
            }

        # Step 3: Generate LLM response
        answer = self.generate_answer(
            question,
            retrieved_chunks
        )

        # Step 4: Collect unique source documents
        sources = list(dict.fromkeys(
            chunk["metadata"]["source"]
            for chunk in retrieved_chunks
        ))

        # Step 5: Return structured response
        return {
            "answer": answer,
            "sources": sources,
            "retrieved_chunks": [
                {
                    "source": chunk["metadata"]["source"],
                    "content": chunk["content"],
                    "score": round(
                        chunk["similarity_score"], 4
                    )
                }
                for chunk in retrieved_chunks
            ],
            "status": "success"
        }


def main():

    rag = TravelPolicyRAG()

    test_questions = [
        "What is the standard travel limit in India?",
        "What is the standard travel limit in the US?",
        "Are airport trips allowed?",
        "Does the company reimburse hotel expenses?"
    ]

    for question in test_questions:

        print("\n" + "=" * 65)
        print(f"QUESTION: {question}")
        print("=" * 65)

        try:
            result = rag.ask(question)

            print("\nANSWER:")
            print(result["answer"])

            print("\nPOLICY SOURCES:")

            if result["sources"]:
                for source in result["sources"]:
                    print(f"- {source}")
            else:
                print("No supporting policy source found.")

            print("\nRETRIEVED CHUNKS:")

            for chunk in result["retrieved_chunks"]:
                print(
                    f"- {chunk['source']} "
                    f"(score: {chunk['score']})"
                )

            print(f"\nSTATUS: {result['status']}")

        except Exception as error:
            print(f"RAG execution failed: {error}")


if __name__ == "__main__":
    main()
