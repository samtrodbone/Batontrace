#!/usr/bin/env python3
"""Minimal example of ThoughtBaton usage."""

from thought_baton import ThoughtBaton, GateStatus, verify_baton, JunctionPingLedger


def main() -> None:
    # 1. Create a baton that requires three gates
    baton = ThoughtBaton(
        marker_code="BTN-DEMO1",
        claimed_trait="example.success",
        required_gates=["intake", "process", "emit"],
    )

    ledger = JunctionPingLedger()

    # 2. Orchestrator records what it expects
    for gate in baton.required_gates:
        ledger.expected(baton.baton_id, gate)

    # 3. Each gate stamps the baton and p a ping
    baton.stamp("intake", status=GateStatus.PROVEN, module_name="IntakeModule", latency_ms=4.2)
    ledger.observed(baton.baton_id, "intake")

    baton.stamp("process", status=GateStatus.PROVEN, module_name="ProcessModule", latency_ms=18.7)
    ledger.observed(baton.baton_id, "process")

    baton.stamp("emit", status=GateStatus.PROVEN, module_name="EmitModule", latency_ms=2.1)
    ledger.observed(baton.baton_id, "emit")

    # 4. Verify
    result = verify_baton(baton)
    print("Baton:", baton)
    print("Result:", result.summary())
    print("Status summary:", result.status_summary)
    print("Ledger view:", ledger.summary_for(baton.baton_id))
    print()

    # --- Demonstrate a broken wire ---
    print("--- Broken wire demonstration ---")
    broken = ThoughtBaton(
        marker_code="BTN-DEMO2",
        required_gates=["intake", "process", "emit"],
    )
    broken.stamp("intake", status=GateStatus.PROVEN)
    # process is skipped
    broken.stamp("emit", status=GateStatus.PROVEN)

    result2 = verify_baton(broken)
    print("Result:", result2.summary())
    print("Missing gates:", result2.missing_gates)
    print("Details:")
    for d in result2.details:
        print("  -", d)


if __name__ == "__main__":
    main()
