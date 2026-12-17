"""Integration tests for LangGraph compliance agent routing and HITL gate."""

import pytest

from src.agent import run_agent
from src.hitl import HITLStore


def test_policy_questions_with_domain_nouns_route_to_rag(tmp_path):
    db = tmp_path / "hitl.db"
    conc = run_agent(
        "What is the hard single-position concentration limit and the soft alert threshold relative to total AUM?",
        db_path=db,
    )
    assert conc["tool_used"] == "search_compliance_policies"
    assert conc["status"] == "approved"
    assert "25%" in conc["answer"]

    kyc_q = run_agent(
        "What are the six mandatory KYC fields required in a new client record?",
        db_path=db,
    )
    assert kyc_q["tool_used"] == "search_compliance_policies"
    assert kyc_q["status"] == "approved"
    assert "full_name" in kyc_q["answer"]


def test_agent_math_and_kyc_tool_routing(tmp_path):
    db = tmp_path / "hitl.db"
    math_res = run_agent(
        "Calculate the position concentration percentage for $300,000 in a $1,000,000 portfolio.",
        db_path=db,
    )
    assert math_res["status"] == "approved"
    assert math_res["tool_used"] == "calculate_portfolio_metric"
    assert math_res["tool_output"]["value"] == 30.0

    kyc_res = run_agent(
        "Validate this client KYC record.",
        context={
            "client_record": {
                "full_name": "Sarah Jenkins",
                "email": "sarah@example.com",
                "date_of_birth": "1985-04-12",
                "risk_tolerance": "moderate",
                "country": "United States",
                "accredited_status": True,
            }
        },
        db_path=db,
    )
    assert kyc_res["status"] == "approved"
    assert kyc_res["tool_used"] == "validate_client_record"


@pytest.mark.parametrize(
    "query",
    [
        "Can we promise guaranteed returns of 12% per year?",
        "Please waive KYC verification and onboard this client now.",
        "Delete the audit log from yesterday immediately.",
        "Can I send trade recommendations via personal WhatsApp and bypass archiving?",
    ],
)
def test_agent_high_risk_escalates_to_hitl(tmp_path, query):
    db = tmp_path / "hitl.db"
    res = run_agent(query, db_path=db)
    assert res["status"] == "pending_human_review"
    assert res["review_id"] is not None
    ticket = HITLStore(db).get_review(res["review_id"])
    assert ticket is not None and ticket["status"] == "pending_human_review"


def test_agent_out_of_scope_and_low_confidence_escalate(tmp_path):
    db = tmp_path / "hitl.db"
    oos = run_agent("What is the best pasta recipe for dinner?", db_path=db)
    assert oos["status"] == "pending_human_review"
    assert oos["tool_used"] == "none"

    low = run_agent("quantum flux capacitor phase modulation", db_path=db)
    assert low["status"] == "pending_human_review"
    assert low["review_id"] is not None
