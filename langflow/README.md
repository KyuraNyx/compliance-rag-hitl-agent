# LangFlow Visual Prototyping Guide

This guide maps the repository's **LangGraph Compliance Agent** (`src/agent.py`) to a visual workflow in **LangFlow** for interactive prototyping and demos.

## Node-by-Node Mapping

| LangGraph Node (`src/agent.py`) | LangFlow Component Equivalent | Purpose |
| :--- | :--- | :--- |
| `plan_and_route` | **Prompt / Conditional Router** | Precondition-aware routing across Policy RAG, Portfolio Math, KYC Validation, HITL Escalation, and Out-of-Scope |
| `execute_tools` -> `search_compliance_policies` | **Retriever / Custom Python Tool** | Queries Markdown compliance policies and returns ranked citations with cosine similarity scores |
| `execute_tools` -> `calculate_portfolio_metric` | **Custom Python Component** | Deterministic calculation of `concentration_pct`, `drawdown_pct`, `annual_fee_usd`, `net_return_pct` |
| `execute_tools` -> `validate_client_record` | **Custom Python Component** | Validates the 6 mandatory client KYC fields before onboarding |
| `hitl_gate` | **Conditional Router (`If-Else`)** | Escalates low-confidence (`score < 0.18`), out-of-scope, or prohibited requests to SQLite review queue |
| `synthesize` | **ChatModel (Gemini / Groq)** + **Prompt** | Synthesizes grounded compliance answer strictly from retrieved policy citations and tool outputs |
