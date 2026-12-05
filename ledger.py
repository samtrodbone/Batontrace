from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional


class PingEvent(str, Enum):
    EXPECTED = "EXPECTED"
    OBSERVED = "OBSERVED"
    MISSING = "MISSING"


@dataclass
class PingEntry:
    baton_id: str
    gate_id: str
    event: PingEvent
    timestamp: str
    source: str = "unknown"


@dataclass
class JunctionPingLedger:
    """
    Independent side-channel ledger.

    Records expected vs observed gate visits so that a dropped or
    never-created baton can still be detected.
    """

    entries: list[PingEntry] = field(default_factory=list)

    def record(
        self,
        baton_id: str,
        gate_id: str,
        event: PingEvent | str,
        *,
        source: str = "unknown",
        timestamp: Optional[str] = None,
    ) -> PingEntry:
        if isinstance(event, str):
            event = PingEvent(event)
        ts = timestamp or datetime.now(timezone.utc).isoformat()
        entry = PingEntry(
            baton_id=baton_id,
            gate_id=gate_id,
            event=event,
            timestamp=ts,
            source=source,
        )
        self.entries.append(entry)
        return entry

    def expected(self, baton_id: str, gate_id: str, source: str = "orchestrator") -> PingEntry:
        return self.record(baton_id, gate_id, PingEvent.EXPECTED, source=source)

    def observed(self, baton_id: str, gate_id: str, source: str = "gate") -> PingEntry:
        return self.record(baton_id, gate_id, PingEvent.OBSERVED, source=source)

    def missing(self, baton_id: str, gate_id: str, source: str = "verifier") -> PingEntry:
        return self.record(baton_id, gate_id, PingEvent.MISSING, source=source)

    def for_baton(self, baton_id: str) -> list[PingEntry]:
        return [e for e in self.entries if e.baton_id == baton_id]

    def summary_for(self, baton_id: str) -> dict[str, list[str]]:
        """Return gates grouped by event type for a given baton."""
        result: dict[str, list[str]] = {
            "EXPECTED": [],
            "OBSERVED": [],
            "MISSING": [],
        }
        for e in self.for_baton(baton_id):
            result[e.event.value].append(e.gate_id)
        return result
