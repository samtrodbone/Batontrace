from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional


class GateStatus(str, Enum):
    PROVEN = "PROVEN"
    BYPASSED = "BYPASSED"
    VETOED = "VETOED"
    BROKEN_WIRE = "BROKEN_WIRE"
    FAILED = "FAILED"
    REPAIRED = "REPAIRED"


@dataclass(frozen=True)
class HopRecord:
    seq: int
    gate_id: str
    status: GateStatus
    timestamp: str
    module_name: Optional[str] = None
    input_digest: Optional[str] = None
    output_digest: Optional[str] = None
    delta_summary: Optional[str] = None
    latency_ms: Optional[float] = None
    evidence: Optional[dict[str, Any]] = None

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["status"] = self.status.value
        # convert to camelCase-ish for schema compatibility if needed
        return {
            "seq": d["seq"],
            "gateId": d["gate_id"],
            "moduleName": d["module_name"],
            "status": d["status"],
            "inputDigest": d["input_digest"],
            "outputDigest": d["output_digest"],
            "deltaSummary": d["delta_summary"],
            "latencyMs": d["latency_ms"],
            "timestamp": d["timestamp"],
            "evidence": d["evidence"],
        }


@dataclass
class ThoughtBaton:
    """
    Propagated marker token.

    The baton is intentionally mutable only via the `stamp` method so that
    the hop trail remains append-only from the caller's perspective.
    """

    marker_code: str
    required_gates: list[str]
    claimed_trait: Optional[str] = None
    baton_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    hops: list[HopRecord] = field(default_factory=list)
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.required_gates:
            raise ValueError("required_gates must contain at least one gate")
        if not self.marker_code:
            raise ValueError("marker_code must be non-empty")

    def stamp(
        self,
        gate_id: str,
        status: GateStatus | str = GateStatus.PROVEN,
        *,
        module_name: Optional[str] = None,
        input_digest: Optional[str] = None,
        output_digest: Optional[str] = None,
        delta_summary: Optional[str] = None,
        latency_ms: Optional[float] = None,
        evidence: Optional[dict[str, Any]] = None,
        timestamp: Optional[str] = None,
    ) -> HopRecord:
        """Append an immutable hop record for the given gate."""
        if isinstance(status, str):
            status = GateStatus(status)

        seq = len(self.hops)
        ts = timestamp or datetime.now(timezone.utc).isoformat()

        hop = HopRecord(
            seq=seq,
            gate_id=gate_id,
            status=status,
            timestamp=ts,
            module_name=module_name,
            input_digest=input_digest,
            output_digest=output_digest,
            delta_summary=delta_summary,
            latency_ms=latency_ms,
            evidence=evidence,
        )
        self.hops.append(hop)
        return hop

    def to_dict(self) -> dict[str, Any]:
        return {
            "markerCode": self.marker_code,
            "batonId": self.baton_id,
            "claimedTrait": self.claimed_trait,
            "requiredGates": list(self.required_gates),
            "hops": [h.to_dict() for h in self.hops],
            "createdAt": self.created_at,
            "metadata": self.metadata,
        }

    def __repr__(self) -> str:
        return (
            f"ThoughtBaton(marker={self.marker_code!r}, "
            f"id={self.baton_id[:8]}..., "
            f"gates={self.required_gates}, "
            f"hops={len(self.hops)})"
        )
