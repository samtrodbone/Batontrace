from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .token import ThoughtBaton, GateStatus


@dataclass
class VerificationResult:
    ok: bool
    missing_gates: list[str] = field(default_factory=list)
    broken_wires: list[str] = field(default_factory=list)
    vetoed: bool = False
    status_summary: dict[str, str] = field(default_factory=dict)
    details: list[str] = field(default_factory=list)

    def summary(self) -> str:
        if self.ok:
            return "PROVEN — all required gates satisfied"
        parts = []
        if self.missing_gates:
            parts.append(f"missing: {', '.join(self.missing_gates)}")
        if self.broken_wires:
            parts.append(f"broken wires: {', '.join(self.broken_wires)}")
        if self.vetoed:
            parts.append("vetoed")
        return "FAILED — " + "; ".join(parts)


def verify_baton(
    baton: ThoughtBaton,
    *,
    allow_bypass: bool = False,
    require_digest_chain: bool = False,
) -> VerificationResult:
    """
    Verify that a ThoughtBaton satisfies its required-gate contract.

    Parameters
    ----------
    baton:
        The baton to check.
    allow_bypass:
        If True, a status of BYPASSED counts as satisfying a required gate.
    require_digest_chain:
        If True, consecutive hops must have matching output/input digests
        when both are present.
    """
    details: list[str] = []
    status_summary: dict[str, str] = {}
    seen: dict[str, GateStatus] = {}

    # Collect observed statuses (last one wins if a gate appears multiple times)
    for hop in baton.hops:
        seen[hop.gate_id] = hop.status
        status_summary[hop.gate_id] = hop.status.value

    missing: list[str] = []
    broken: list[str] = []
    vetoed = False

    for gate in baton.required_gates:
        status = seen.get(gate)
        if status is None:
            missing.append(gate)
            broken.append(gate)
            details.append(f"Required gate '{gate}' never appeared in hop trail")
            continue

        if status == GateStatus.VETOED:
            vetoed = True
            details.append(f"Gate '{gate}' vetoed continuation")
        elif status == GateStatus.BROKEN_WIRE:
            broken.append(gate)
            details.append(f"Gate '{gate}' recorded as BROKEN_WIRE")
        elif status == GateStatus.BYPASSED and not allow_bypass:
            missing.append(gate)
            details.append(
                f"Gate '{gate}' was BYPASSED but allow_bypass=False"
            )
        elif status in (GateStatus.PROVEN, GateStatus.REPAIRED, GateStatus.FAILED):
            # These satisfy the "accounted for" requirement
            pass
        elif status == GateStatus.BYPASSED and allow_bypass:
            details.append(f"Gate '{gate}' explicitly bypassed (allowed)")
        else:
            details.append(f"Gate '{gate}' has unhandled status {status}")

    # Sequence gap check
    for i, hop in enumerate(baton.hops):
        if hop.seq != i:
            details.append(
                f"Sequence gap or disorder: expected seq={i}, found {hop.seq}"
            )

    # Optional digest chaining
    if require_digest_chain:
        for i in range(len(baton.hops) - 1):
            a = baton.hops[i]
            b = baton.hops[i + 1]
            if a.output_digest and b.input_digest:
                if a.output_digest != b.input_digest:
                    details.append(
                        f"Digest mismatch between hop {i} and {i+1}"
                    )

    # Terminal consistency: nothing after a VETOED should be PROVEN
    seen_veto = False
    for hop in baton.hops:
        if hop.status == GateStatus.VETOED:
            seen_veto = True
        elif seen_veto and hop.status == GateStatus.PROVEN:
            details.append(
                f"Hop for '{hop.gate_id}' is PROVEN after a VETOED gate"
            )

    ok = (
        len(missing) == 0
        and len(broken) == 0
        and not any("Digest mismatch" in d or "Sequence gap" in d for d in details)
    )

    # A pure veto of a required gate still means the overall contract
    # was not successfully completed, but we surface it distinctly.
    if vetoed and ok:
        ok = False
        details.append("Execution was vetoed")

    return VerificationResult(
        ok=ok,
        missing_gates=missing,
        broken_wires=broken,
        vetoed=vetoed,
        status_summary=status_summary,
        details=details,
    )
