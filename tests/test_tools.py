"""Unit tests for RAG policy search, portfolio math, and KYC validation tools."""

from datetime import date
import pytest

from src.tools import (
    calculate_portfolio_metric,
    search_compliance_policies,
    validate_client_record,
)


def test_search_compliance_policies_returns_relevant_citations():
    results = search_compliance_policies("hard single-position concentration limit 25%")
    assert len(results) >= 1
    top = results[0]
    assert top["source"] == "03_portfolio_risk_concentration.md"
    assert top["score"] > 0.18
    assert "25%" in top["snippet"]


def test_search_compliance_policies_rejects_empty_and_bad_k():
    with pytest.raises(ValueError):
        search_compliance_policies("   ")
    with pytest.raises(ValueError):
        search_compliance_policies("KYC fields", top_k=0)


@pytest.mark.parametrize(
    "metric,values,expected_val,expected_flag",
    [
        ("concentration_pct", {"position_value": 100_000, "total_aum": 1_000_000}, 10.0, "COMPLIANT"),
        ("concentration_pct", {"position_value": 200_000, "total_aum": 1_000_000}, 20.0, "SOFT_ALERT_15_PCT"),
        ("concentration_pct", {"position_value": 300_000, "total_aum": 1_000_000}, 30.0, "BREACH_HARD_LIMIT_25_PCT"),
        ("drawdown_pct", {"peak_value": 500_000, "current_value": 425_000}, 15.0, "DRAWDOWN_REVIEW_TRIGGERED"),
    ],
)
def test_calculate_portfolio_metric_valid(metric, values, expected_val, expected_flag):
    res = calculate_portfolio_metric(metric, values)
    assert res["value"] == expected_val
    assert res["compliance_flag"] == expected_flag


def test_calculate_portfolio_metric_fee_tiers_and_errors():
    assert calculate_portfolio_metric("annual_fee_usd", {"aum": 2_000_000})["value"] == 17000.0
    assert calculate_portfolio_metric("net_return_pct", {"start_value": 200_000, "end_value": 218_000, "fees": 2_000})["value"] == 8.0
    with pytest.raises(ValueError):
        calculate_portfolio_metric("unknown_metric", {"aum": 100})
    with pytest.raises(ValueError):
        calculate_portfolio_metric("concentration_pct", {"position_value": 100, "total_aum": 0})


def test_validate_client_record_valid_and_invalid():
    ok = validate_client_record(
        {
            "full_name": "Sarah Jenkins",
            "email": "sarah.jenkins@example.com",
            "date_of_birth": "1985-04-12",
            "risk_tolerance": "moderate",
            "country": "United States",
            "accredited_status": True,
        },
        reference_date=date(2026, 12, 17),
    )
    assert ok == {"valid": True, "missing_fields": [], "errors": []}

    bad = validate_client_record(
        {
            "full_name": "A",
            "email": "bad-email",
            "date_of_birth": "2012-01-15",
            "risk_tolerance": "ultra-high",
            "accredited_status": "yes",
        },
        reference_date=date(2026, 12, 17),
    )
    assert bad["valid"] is False
    assert "country" in bad["missing_fields"]
    assert len(bad["errors"]) == 5
