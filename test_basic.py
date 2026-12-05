"""Basic tests for ThoughtBaton core functionality."""

import pytest
from thought_baton import (
    ThoughtBaton,
    GateStatus,
    verify_baton,
    JunctionPingLedger,
)


def test_successful_path():
    baton = ThoughtBaton(
        marker_code="BTN-T1",
        required_gates=["a", "b", "c"],
    )
    baton.stamp("a", status=GateStatus.PROVEN)
    baton.stamp("b", status=GateStatus.PROVEN)
    baton.stamp("c", status=GateStatus.PROVEN)

    result = verify_baton(baton)
    assert result.ok is True
    assert result.missing_gates == []
    assert result.broken_wires == []


def test_missing_gate():
    baton = ThoughtBaton(
        marker_code="BTN-T2",
        required_gates=["a", "b", "c"],
    )
    baton.stamp("a", status=GateStatus.PROVEN)
    baton.stamp("c", status=GateStatus.PROVEN)

    result = verify_baton(baton)
    assert result.ok is False
    assert "b" in result.missing_gates


def test_veto():
    baton = ThoughtBaton(
        marker_code="BTN-T3",
        required_gates=["a", "b"],
    )
    baton.stamp("a", status=GateStatus.PROVEN)
    baton.stamp("b", status=GateStatus.VETOED)

    result = verify_baton(baton)
    assert result.ok is False
    assert result.vetoed is True


def test_bypass_policy():
    baton = ThoughtBaton(
        marker_code="BTN-T4",
        required_gates=["a", "b"],
    )
    baton.stamp("a", status=GateStatus.PROVEN)
    baton.stamp("b", status=GateStatus.BYPASSED)

    # Default: bypass not allowed
    result = verify_baton(baton, allow_bypass=False)
    assert result.ok is False

    # Explicitly allow
    result2 = verify_baton(baton, allow_bypass=True)
    assert result2.ok is True


def test_ledger():
    ledger = JunctionPingLedger()
    baton_id = "test-baton-1"
    ledger.expected(baton_id, "gate1")
    ledger.observed(baton_id, "gate1")
    ledger.expected(baton_id, "gate2")
    # gate2 never observed

    summary = ledger.summary_for(baton_id)
    assert "gate1" in summary["EXPECTED"]
    assert "gate1" in summary["OBSERVED"]
    assert "gate2" in summary["EXPECTED"]
    assert "gate2" not in summary["OBSERVED"]


def test_to_dict_roundtrip_shape():
    baton = ThoughtBaton(
        marker_code="BTN-T5",
        claimed_trait="x=test",
        required_gates=["only"],
    )
    baton.stamp("only", status=GateStatus.PROVEN, module_name="Mod")
    d = baton.to_dict()
    assert d["markerCode"] == "BTN-T5"
    assert d["claimedTrait"] == "x=test"
    assert len(d["hops"]) == 1
    assert d["hops"][0]["gateId"] == "only"
    assert d["hops"][0]["status"] == "PROVEN"
