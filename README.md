# ThoughtBaton

**Propagated Marker + Junction Ping for End-to-End Gate Integrity**

ThoughtBaton is a small, focused library and specification for verifying that a multi-stage execution actually passed through every required gate.

It combines two complementary mechanisms:

1. **ThoughtBaton** — an immutable token that travels with the execution and accumulates a cryptographically-hashable hop trail.
2. **Junction Ping Ledger** — an independent side-channel that records expected vs observed gate visits, so a dropped or forged baton can still be detected.

Ordinary distributed tracing tells you what spans occurred.  
ThoughtBaton + Junction Ping tells you whether the *required contract* of the pipeline was honored.

## Why this exists

In long-running agentic or cognitive pipelines (especially those with optional gates, self-modification, trait claims, or autonomous loops), final output or a simple audit log is often insufficient. A stage can be silently skipped, a hand-off can drop context, or a module can claim success without the upstream gates having run.

ThoughtBaton makes the required path an explicit, verifiable artifact of the run.

## Quick Example

```python
from thought_baton import ThoughtBaton, GateStatus, verify_baton

# Create a baton that requires three gates
baton = ThoughtBaton(
    marker_code="BTN-A4F2",
    claimed_trait="x=aria.can_now",
    required_gates=["intake", "literary", "expression"]
)

# Each gate stamps the baton
baton.stamp("intake", status=GateStatus.PROVEN, module="IntakeRecall")
baton.stamp("literary", status=GateStatus.PROVEN, module="BetaLiterary")
baton.stamp("expression", status=GateStatus.PROVEN, module="ExpressionGate")

# Verify the contract
result = verify_baton(baton)
print(result)          # VerificationResult(ok=True, ...)
print(result.summary())
```

Detecting a broken wire:

```python
# Someone skipped the literary gate
baton2 = ThoughtBaton(
    marker_code="BTN-B791",
    claimed_trait="x=aria.can_now",
    required_gates=["intake", "literary", "expression"]
)
baton2.stamp("intake", status=GateStatus.PROVEN)
baton2.stamp("expression", status=GateStatus.PROVEN)  # literary missing

result = verify_baton(baton2)
print(result.ok)                 # False
print(result.missing_gates)      # ['literary']
print(result.broken_wires)       # [...]
```

## Core Concepts

### ThoughtBaton
A compact, ordered, append-only token containing:
- Marker code and unique baton ID
- Claimed trait / branch
- List of required gates
- Immutable hop trail (gate ID, status, digests, latency, timestamp, module)

### Gate Statuses
| Status         | Meaning                                      |
|----------------|----------------------------------------------|
| `PROVEN`       | Gate ran successfully and stamped the baton  |
| `BYPASSED`     | Explicitly allowed to skip (recorded)        |
| `VETOED`       | Gate actively rejected the continuation      |
| `BROKEN_WIRE`  | Required gate was missing or unreachable     |
| `FAILED`       | Gate ran but failed                          |
| `REPAIRED`     | Previously broken, later corrected           |

### Junction Ping
An independent ledger that records “gate X was expected / observed”.  
This allows detection of cases where the baton itself is dropped, truncated, or never created.

### Verification
A pure function that checks:
- Every required gate appears in the hop trail (or has an explicit allowed status)
- Hop sequence is gap-free and ordered
- Optional digest chaining holds
- No unexpected status combinations

## Installation

```bash
pip install thought-baton          # once published
# or for now:
pip install -e .
```

## Project Status

This is a v0.1 reference implementation and specification.  
The design comes from real use inside a multi-gate cognitive architecture (ARIA) and has been shaped by the need to catch silent gate skips and broken hand-offs.

The library is intentionally small and dependency-light so it can be embedded in larger agent runtimes, tracing systems, or formal verification pipelines.

## Documentation

- [Specification (v0.1)](docs/specification.md)
- [Prior Art & Differentiation](docs/prior-art.md)
- [Architecture Notes](docs/architecture.md)
- JSON Schemas in `/schema`

## License

Apache License 2.0. See [LICENSE](LICENSE).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).  
Issues and pull requests are welcome. The highest-value contributions right now are:
- Additional language bindings
- Integration examples with popular agent frameworks
- Hardening of the verification rules
- Cryptographic signing of hops (planned for v0.2)

---

*ThoughtBaton exists so that “the pipeline ran” becomes a claim that can be checked, not just asserted.*
