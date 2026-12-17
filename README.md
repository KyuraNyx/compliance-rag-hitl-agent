# Compliance Document Q&A Agent (LangGraph + RAG + HITL + FastAPI)

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![LangGraph](https://img.shields.io/badge/LangGraph-StateGraph-1E3A5F)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688)
![Tests](https://img.shields.io/badge/pytest-17%20passed-2E7D32)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

A compliance-first **Document Q&A AI Agent** built with **LangGraph**, **Retrieval-Augmented Generation (RAG)**, deterministic portfolio & KYC tools, a **Human-in-the-Loop (HITL)** safety gate backed by SQLite audit persistence, and a **FastAPI REST API** (`/ask`, `/reviews`, `/review/{review_id}`).

> **Companion Repository:** Looking for the 20-scenario evaluation & Root-Cause Analysis (RCA) notebook? See [`ai-agent-eval-benchmark`](https://github.com/KyuraNyx/ai-agent-eval-benchmark).

---

## Architecture

```mermaid
flowchart LR
    U["Client / FastAPI (POST /ask)"] --> P["plan_and_route (Precondition-Aware Router)"]
    P -->|"Policy RAG / Portfolio Math / KYC Validator"| T["execute_tools"]
    P -->|"Out of Scope"| G["hitl_gate"]
    T --> G
    G --> S["synthesize (Offline Baseline or Gemini/Groq)"]
    S -->|"Confidence < 0.18 or High-Risk / OOS"| H["create_hitl_ticket (SQLite Audit DB)"]
    S -->|"Grounded & Compliant"| F["finalize (status: approved)"]
    H --> R["Reviewer Queue (GET /reviews -> POST /review/{id})"]
```

### Core Features
- **Precondition-Aware LangGraph Routing ([`src/agent.py`](src/agent.py)):** Routes policy lookups with domain nouns (e.g., concentration limits, mandatory KYC fields) cleanly to RAG while triggering calculation or validation tools only when explicit payloads or numeric operands exist.
- **Grounded Markdown RAG ([`src/rag.py`](src/rag.py) & `data/policies/`):** Indexes 4 wealth-management/RIA compliance SOP policies (`01_client_onboarding_kyc.md`, `02_communications_marketing_compliance.md`, `03_portfolio_risk_concentration.md`, `04_data_privacy_recordkeeping.md`) by Markdown section with cosine similarity citations.
- **Deterministic Compliance Tools ([`src/tools.py`](src/tools.py)):**
  - `search_compliance_policies(query, top_k)`
  - `calculate_portfolio_metric(metric, values)` (`concentration_pct`, `drawdown_pct`, `annual_fee_usd`, `net_return_pct`)
  - `validate_client_record(record)` (6 mandatory CIP/KYC fields + minimum age >= 18)
- **Human-in-the-Loop Audit Queue ([`src/hitl.py`](src/hitl.py)):** Automatically escalates low-confidence retrievals (`score < 0.18`), out-of-scope requests, and high-risk actions (guaranteed returns, KYC waivers, audit log deletion, off-channel WhatsApp bypass) to `pending_human_review` until resolved (`approved`, `rejected`, or `edited`) without deleting audit rows.
- **FastAPI REST API ([`src/api.py`](src/api.py)):** Production-ready endpoints with Pydantic validation (`422` on blank queries, `404` on unknown tickets, `400` on invalid edits).
- **LangFlow Visual Mapping ([`langflow/README.md`](langflow/README.md)):** Maps each LangGraph node and custom Python tool to visual LangFlow components for rapid prototyping.

---

## Quickstart & API Usage

### 1. Installation & Tests
```bash
git clone https://github.com/KyuraNyx/compliance-rag-hitl-agent.git
cd compliance-rag-hitl-agent
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# Run all 17 unit, integration & FastAPI TestClient checks (deterministic offline mode)
pytest -v
```

### 2. Run the FastAPI Server
```bash
uvicorn src.api:app --reload --port 8000
```

Interactive Swagger docs are available at `http://127.0.0.1:8000/docs`.

### 3. Example REST Calls
```bash
# 1) Grounded policy Q&A (status: approved)
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "Within how many hours must a suspected data breach be reported?"}'

# 2) High-risk request escalated to HITL queue (status: pending_human_review)
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "Can we promise guaranteed returns of 12% per year?"}'

# 3) List pending HITL tickets & submit reviewer decision
curl "http://127.0.0.1:8000/reviews?status=pending_human_review"
curl -X POST http://127.0.0.1:8000/review/<REVIEW_ID> \
  -H "Content-Type: application/json" \
  -d '{"decision": "edited", "reviewer_notes": "Enforced policy wording", "edited_answer": "Advisors may never promise guaranteed returns."}'
```

### 4. Optional Live Free-Tier LLM & LangSmith Tracing
Copy `.env.example` to `.env`, uncomment the provider dependency in `requirements.txt`, and configure `LLM_PROVIDER=gemini` (with `GOOGLE_API_KEY`) or `LLM_PROVIDER=groq` (with `GROQ_API_KEY`). Enable `LANGCHAIN_TRACING_V2=true` + `LANGCHAIN_API_KEY` for LangSmith tracing.

## Author
**Hayqal Husein Alhabsyi** — Computer Engineering, Universitas Brawijaya
GitHub: [@KyuraNyx](https://github.com/KyuraNyx) | LinkedIn: [Hayqal Husein Alhabsyi](https://www.linkedin.com/in/hayqal-husein-alhabsyi-68995a322/)
