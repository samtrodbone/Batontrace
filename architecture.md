# Architecture Notes

## Dual Mechanism

ThoughtBaton deliberately uses two complementary channels:

1. **Traveling token (ThoughtBaton)**  
   Carries the authoritative ordered hop trail.  
   Advantage: the evidence travels with the work.  
   Risk: if the token is dropped or truncated, evidence is lost.

2. **Independent ledger (Junction Ping)**  
   Records expectations and observations outside the token.  
   Advantage: can detect missing tokens and silent skips.  
   Risk: requires the surrounding orchestration to actually write the pings.

Together they provide a much stronger signal than either alone.

## Embedding Guidance

- Create the baton as early as possible (ideally at the entry point of a logical unit of work).
- Stamp at the *end* of each gate’s successful (or explicitly failed/bypassed) work.
- Prefer stamping even on failure paths so the baton remains a complete record.
- Keep the Junction Ping ledger in the orchestrator or a side process that is harder to bypass than individual gates.
- Treat `verify_baton` as a pure function; call it at decision points or at the end of a run.

## Relationship to Distributed Tracing

ThoughtBaton is complementary to OpenTelemetry-style tracing:

- Continue emitting ordinary spans for latency, errors, and debugging.
- Use ThoughtBaton for the narrower question: “Did this execution satisfy its declared gate contract?”

You can (and often should) put the `batonId` and `markerCode` into span attributes so the two systems can be correlated.

## Design Choices

- **Append-only hops**: simplifies reasoning and makes tampering more obvious.
- **Small status vocabulary**: forces clarity about what actually happened at each gate.
- **No required cryptography in v0.1**: keeps the core tiny and easy to adopt. Signing can be layered on later.
- **Language-agnostic core contract**: the JSON schemas and specification are the real artifact; the Python package is a reference implementation.
