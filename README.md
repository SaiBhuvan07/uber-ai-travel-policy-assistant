# AI Travel & Policy Assistant

An AI-powered corporate travel assistant that helps employees understand company travel policies, validate business trips, check reimbursement eligibility, and calculate reimbursement amounts.

The application combines Retrieval-Augmented Generation (RAG), LangGraph agents, Python policy tools, conversation memory, MCP, and a Flask-based chat interface.

---

## 1. Project Overview

Employees often need to refer to lengthy travel policy documents to understand travel limits, eligibility, approval requirements, and reimbursement rules.

This project provides a conversational assistant that can:

- Answer questions using company travel policy documents.
- Retrieve relevant policy information through semantic search.
- Check employee reimbursement eligibility.
- Validate business travel expenses against country-specific limits.
- Identify trips requiring additional manager approval.
- Check late-night airport travel justification requirements.
- Calculate standard reimbursement amounts.
- Maintain conversation history.

**Note:** This project uses fictional employee records and sample company policies for demonstration and learning purposes.

---

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core programming language |
| Pandas | Data processing |
| Sentence Transformers | Text embeddings |
| FAISS | Vector similarity search |
| Ollama | Local LLM inference |
| Llama 3.2 | Language model |
| LangGraph | Agent workflow orchestration |
| SQLite | Conversation memory |
| MCP | Exposing assistant capabilities as tools |
| Flask | Backend application |
| HTML, CSS, JavaScript | Chat interface |
| Git | Version control |

---

## 3. Project Architecture

The application follows this workflow:

1. Policy documents are loaded and processed.
2. Documents are split into text chunks.
3. Sentence Transformers generates embeddings.
4. FAISS stores and retrieves relevant policy chunks.
5. The LangGraph agent identifies the user's request.
6. The agent routes requests to policy retrieval or Python business tools.
7. Ollama generates natural-language responses.
8. SQLite stores conversation history.
9. Flask provides the user interface and API endpoints.

### Architecture Flow

```text
              Employee
                  |
                  v
           Flask Chat UI
                  |
                  v
             Flask API
                  |
                  v
          LangGraph Agent
                  |
          Intent Classification
                  |
       +----------+----------+
       |                     |
       v                     v
  Policy Questions       Business Tools
       |                     |
       v                     v
   RAG Pipeline       Eligibility Check
       |              Trip Validation
       v              Reimbursement
   FAISS Search              |
       |                     |
       +----------+----------+
                  |
                  v
             Ollama LLM
                  |
                  v
             Final Answer
                  |
                  v
           SQLite Memory