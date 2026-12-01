# Agent behavioral monitoring in practice

**Practical guide (draft)** · ADLC SIG with the WS2 telemetry work

> **Status:** Placeholder. Scope, outline and examples are still to be agreed. Proposed at the ADLC SIG meeting on 2026-11-11.

Contributors: Emrick Donadei (@edonadei), Wendy Overton (Signal Loom)

---

## Goal

[RFC-195 (PR #220)](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/220) proposes behavioral monitoring as a Risk Map control: compare what an agent does with what it was approved to do, and alert when the two diverge. This guide will show how to put that control in place.

## Questions this guide should answer

- How do you write down an agent's expected behavior?
- Which telemetry do you need to collect, and at which layer?
- How do you turn a divergence into an alert someone can review?
- How do you notice when monitoring itself has stopped working?

Response and enforcement (halting or quarantining an agent) are out of scope, as in the RFC.

## Related work

- [RFC-195 (PR #220)](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/220), the control this guide applies
- [WS2 CoSAI AI Telemetry RFC](https://github.com/cosai-oasis/ws2-defenders/blob/main/telemetry/CoSAI-AI-Telemetry-RFC.md), which this guide should build on rather than duplicate

## Outline

*TBD*

## Proof of concept

[`poc/`](poc/) is a small runnable sketch of the control for one agent. It reads OpenTelemetry GenAI spans, checks them against an approved profile, and writes OCSF Detection Findings, reusing the WS2 AITF rules where they overlap. It has been run end to end against Claude Code, headless, in a sandbox: the normal run raised nothing, and the drift run was caught. It is there to give the questions above something concrete to argue with.

## Contributing

Comment on the PR that added this file or open an issue to join. See the [CoSAI Contributing policy](../../CONTRIBUTING.md).
