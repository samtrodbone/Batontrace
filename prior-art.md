# Prior Art & Differentiation

ThoughtBaton builds on several mature lines of work while combining them in a way that is uncommon in current agent and cognitive-architecture tooling.

## 1. Distributed Tracing & Context Propagation

Systems such as OpenTelemetry, W3C Trace Context, Jaeger, Zipkin, and commercial APM tools propagate a trace/span context across process and network boundaries. Each service creates child spans and the resulting tree can be reconstructed.

**Relation**: ThoughtBaton re-uses the core idea of a propagating identifier and ordered records.  
**Difference**: Ordinary tracing records *what happened*. ThoughtBaton records whether a *declared contract* (the set of required gates) was satisfied, and treats missing required stages as first-class failures (`BROKEN_WIRE`).

## 2. Execution Provenance & Evidence Tracing for LLM Agents

A growing body of 2025–2026 research focuses on execution provenance, evidence tracing, and process-level accountability for LLM agents (see surveys on evidence tracing and execution provenance). These systems model the graph of retrievals, tool calls, memory operations, and intermediate claims.

**Relation**: Shared goal of moving beyond final-answer correctness to process integrity.  
**Difference**: ThoughtBaton is deliberately narrower and more operational: it focuses on ordered gate contracts and independent observation (Junction Ping) rather than full semantic provenance graphs.

## 3. Agent Hand-off / Baton Systems

Several projects in 2025–2026 use “baton” terminology for inter-agent hand-offs, evidence ledgers, or verified continuation packets between coding agents. Examples include various open-source orchestrators and research prototypes that package state for one agent to continue another’s work.

**Relation**: Shared metaphor and the need for reliable transfer of work.  
**Difference**: Most existing baton-style systems focus on *inter-agent* messaging or task continuation. ThoughtBaton is designed for *intra-pipeline* gate integrity inside a single (possibly multi-module) execution, with an explicit required-gate contract and independent ping ledger.

## 4. Identity & Authority Propagation

Work on identity propagation, transaction tokens, and per-hop credentials in agentic systems emphasizes carrying authority and attribution across hops.

**Relation**: Both care about what travels with the execution.  
**Difference**: ThoughtBaton currently focuses on *integrity of the path* rather than authorization policy. The two can be composed.

## 5. Audit Ledgers & Tamper-Evident Logs

Hash-chained logs, signed receipts, and independent audit trails appear in security and compliance tooling.

**Relation**: The Junction Ping Ledger is a lightweight instance of an independent observation channel.  
**Difference**: ThoughtBaton pairs the independent ledger with a traveling token that itself accumulates the primary evidence, giving two complementary views of the same run.

## Summary of Differentiation

ThoughtBaton’s distinctive combination is:

- A compact, immutable, contract-carrying token (the ThoughtBaton)
- An explicit list of required gates fixed at creation time
- A small, purposeful status vocabulary oriented toward gate integrity (`PROVEN`, `BYPASSED`, `VETOED`, `BROKEN_WIRE`, …)
- An independent Junction Ping Ledger that can detect missing batons or dropped stages
- A pure verification function that answers “did this execution honor its declared gate contract?”

This sits between classical distributed tracing (too general) and full semantic provenance systems (often heavier). It is intended to be small enough to embed and strict enough to catch the silent failures that appear in multi-gate cognitive and agent pipelines.

## References (selected)

- OpenTelemetry and W3C Trace Context specifications
- Surveys on evidence tracing and execution provenance in LLM agents (2025–2026)
- Various agent hand-off and orchestration projects that use baton-style metaphors
- Work on identity/authority propagation and transaction tokens in multi-agent systems

(Full bibliographic entries can be expanded in a formal paper version of this document.)
