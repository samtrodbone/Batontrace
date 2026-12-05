"""
ThoughtBaton — Propagated Marker + Junction Ping for End-to-End Gate Integrity
"""

from .token import ThoughtBaton, GateStatus, HopRecord
from .verifier import verify_baton, VerificationResult
from .ledger import JunctionPingLedger, PingEvent

__version__ = "0.1.0"
__all__ = [
    "ThoughtBaton",
    "GateStatus",
    "HopRecord",
    "verify_baton",
    "VerificationResult",
    "JunctionPingLedger",
    "PingEvent",
]
