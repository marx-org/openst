"""§294/§30/§31 — characterisation of the audited provider coverage.

These read the sanitised captures in tests/fixtures/dividend-research-audit/
(pfire-docs#300) and pin what the raw tier actually exposes, so the
"no-change" decision for openst#30/#31 is backed by test evidence rather than
prose. No provider calls; no product code change.
"""
import json
from pathlib import Path

import pytest

FIX = Path(__file__).parent / "fixtures" / "dividend-research-audit"


def load(name: str) -> dict:
    return json.loads((FIX / f"{name}.json").read_text())


@pytest.mark.parametrize("sym", ["AD_AS", "CLX", "GIS"])
def test_fundamentals_expose_audited_fiscal_fields(sym):
    income = load(sym)["income"]["row0"]
    for field in (
        "period_ending",
        "operating_revenue",
        "net_income",
        "diluted_earnings_per_share",
        "weighted_average_diluted_shares_outstanding",
    ):
        assert field in income, f"{sym} income missing {field}"
    # Balance sheet carries cash and debt (total debt, not long-term debt).
    balance = load(sym)["balance"]["row0"]
    assert "cash_and_cash_equivalents" in balance
    assert "total_debt" in balance or "long_term_debt" in balance


@pytest.mark.parametrize("sym", ["AD_AS", "CLX", "GIS"])
def test_price_history_depth_is_short(sym):
    ph = load(sym)["price_history"]
    # ~250 rows (~1 year) even when a long start was requested.
    assert ph["len"] <= 260


def test_projections_are_a_price_target_not_yearly_forecasts():
    proj = load("AD_AS")["projections"]
    assert "target_consensus" in proj["keys"]
    # No year-by-year revenue/EPS estimate keys exist on this tier.
    assert not any("revenue_estimate" in k or "eps_estimate" in k for k in proj["keys"])


def test_metrics_carry_pe_and_forward_pe():
    keys = load("AD_AS")["metrics"]["keys"]
    assert "pe_ratio" in keys
    assert "forward_pe" in keys