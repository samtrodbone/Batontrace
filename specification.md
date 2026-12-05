# ThoughtBaton Specification v0.1

**Status**: Draft  
**Date**: 2026-12  
**License**: Apache-2.0

This document defines the ThoughtBaton token, the hop record, the Junction Ping Ledger, and the verification rules.

## 1. Goals

- Make the *required execution path* of a multi-stage pipeline an explicit, inspectable artifact.
- Detect silent skips, dropped hand-offs, and broken wires without relying solely on final output or ordinary logs.
- Remain lightweight enough to embed inside agent runtimes, cognitive architectures, and tracing systems.
- Support both pure verification (given a baton, is the contract satisfied?) and independent observation (Junction Ping).

## 2. Terminology

| Term                | Meaning                                                                 |
|---------------------|-------------------------------------------------------------------------|
| **Gate**            | A named, ordered stage that must (or may) process the execution.        |
| **ThoughtBaton**    | The token that travels with the execution and accumulates hop records.  |
| **Hop**             | A single stamp made by a gate on the baton.                             |
| **Junction Ping**   | An independent record that a gate was expected or observed.             |
| **Marker Code**     | Short human-readable identifier (e.g. `BTN-A4F2`).                      |
| **Baton ID**        | Globally unique identifier for this particular baton instance.          |
| **Claimed Trait**   | Optional semantic claim the execution is trying to establish.           |

## 3. ThoughtBaton Token

A ThoughtBaton is a structured object with the following required and optional fields.

### 3.1 Required Fields

```json
{
  "markerCode": "BTN-A4F2",
  "batonId": "550e8400-e29b-41d4-a716-446655440000",
  "requiredGates": ["intake", "literary", "expression"],
  "hops": [ /* ordered list of Hop records */ ],
  "createdAt": "2026-12-05T12:00:00.000Z"
}
```

### 3.2 Optional Fields

| Field            | Type     | Description                                      |
|------------------|----------|--------------------------------------------------|
| `claimedTrait`   | string   | Semantic claim (e.g. `"x=aria.can_now"`)         |
| `gateInstructions` | array  | Ordered list of expected GateInstructions        |
| `metadata`       | object   | Free-form application data                       |
| `signature`      | string   | Optional cryptographic signature over the baton  |

### 3.3 Invariants

- `hops` is append-only. Once a hop is added it must never be modified or removed.
- `requiredGates` is fixed at creation time.
- Sequence numbers in hops must be contiguous starting from 0 or 1.

## 4. Hop Record

Each hop records the passage through one gate.

```json
{
  "seq": 0,
  "gateId": "intake",
  "moduleName": "IntakeRecall",
  "status": "PROVEN",
  "inputDigest": "sha256:...",
  "outputDigest": "sha256:...",
  "deltaSummary": "optional short description",
  "latencyMs": 12.4,
  "timestamp": "2026-12-05T12:00:00.012Z",
  "evidence": null
}
```

### 4.1 Status Values

| Status         | Meaning                                                                 | Allowed for required gate? |
|----------------|-------------------------------------------------------------------------|----------------------------|
| `PROVEN`       | Gate executed successfully and stamped the baton                        | Yes                        |
| `BYPASSED`     | Gate was explicitly skipped under a declared policy                     | Only if policy allows      |
| `VETOED`       | Gate actively rejected further progress                                 | Yes (terminal)             |
| `BROKEN_WIRE`  | Required gate was never reached or the hand-off failed                  | Detection result           |
| `FAILED`       | Gate ran but produced a failure                                         | Yes                        |
| `REPAIRED`     | A previous failure or broken wire was later corrected                   | Yes                        |

## 5. Junction Ping Ledger

The Junction Ping Ledger is an independent, append-only log that does **not** travel inside the baton.

Each entry:

```json
{
  "batonId": "550e8400-e29b-41d4-a716-446655440000",
  "gateId": "literary",
  "event": "EXPECTED" | "OBSERVED" | "MISSING",
  "timestamp": "2026-12-05T12:00:00.015Z",
  "source": "orchestrator" | "gate" | "verifier"
}
```

Purpose:
- Detect cases where the baton is dropped, truncated, or never created.
- Provide an independent source of truth for “which gates should have run”.
- Enable post-hoc reconstruction even if the final baton is incomplete.

## 6. Verification Rules (v0.1)

A baton is considered **PROVEN** (verification succeeds) if and only if all of the following hold:

1. **Completeness**  
   Every gate listed in `requiredGates` appears in the hop trail with a status of `PROVEN`, `BYPASSED` (if allowed), `VETOED`, `FAILED`, or `REPAIRED`.

2. **No gaps**  
   Sequence numbers are contiguous and start at the expected origin (0 or 1).

3. **Order**  
   Hops appear in the same order as the corresponding required gates (extra non-required hops are permitted).

4. **Terminal consistency**  
   If any hop has status `VETOED`, no later hop may have status `PROVEN`.

5. **Digest chaining** (optional, enabled by configuration)  
   If digests are present, `outputDigest` of hop *n* must equal `inputDigest` of hop *n+1*.

6. **Junction agreement** (when a ledger is supplied)  
   Every required gate has at least one corresponding `OBSERVED` or explicitly justified `MISSING` entry in the Junction Ping Ledger.

A verification result object should contain:
- `ok: bool`
- `missing_gates: list[str]`
- `broken_wires: list[str]`
- `status_summary: dict`
- `details: list[str]` (human-readable findings)

## 7. Threat / Failure Model Addressed

ThoughtBaton + Junction Ping is designed to surface:

- Silent gate skips
- Dropped hand-offs between modules
- Truncated batons
- Forged success claims without upstream evidence
- Ordering violations
- Missing required stages in autonomous or self-modifying loops

It does **not** (in v0.1) protect against:
- A malicious gate that lies about its status while still stamping the baton
- Compromise of the process that holds the baton in memory
- Side channels that completely bypass the gate mechanism

Stronger guarantees (signed hops, remote attestation, etc.) are planned for later versions.

## 8. Extensibility

Future versions may add:
- Cryptographic signatures over individual hops or the whole baton
- Support for parallel / branching gates
- Richer evidence payloads
- Integration profiles for OpenTelemetry, popular agent frameworks, and formal verification tools

## 9. Versioning

This is version 0.1 of the specification.  
Breaking changes will increment the major version. Additive changes may increment the minor version.

Implementations SHOULD declare which version of the specification they implement.
