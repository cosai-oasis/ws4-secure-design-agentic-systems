# Contributing

Thank you for your interest in contributing to the Secure Design Patterns for Agentic Systems workstream. This guide outlines the process for proposing new work and submitting contributions.

## Repository Structure

This repository contains:
- `Charter.md` - TSC and PGB approved charter
- `SIGs/` - Special Interest Group subgroups with approved charters
- `RFCs/` - Approved topics for community work
- `whitepapers/` - TSC and PGB approved whitepapers
- `practical-guides/` - Practical guides, code examples, and cookbooks

## RFC Process

All new work must be approved through the Request for Comments (RFC) process:

1. **Submit RFC**: Create a [new GitHub issue](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/new?template=rfc-template.md) with the `rfc` label. This will automatically mark it as `In Review`. You can find the [template here](rfc-template.md). The RFC should describe the current gap or topic, and may be broad, narrow, or abstract.

2. **_(Optional)_ Submit a Pull Request**: The issue identifies the gap, while the pull request will formalize definition. When the RFC is proposing a solution, specification, or scope, the PR will merge in `RFC/RFC-{num}.md` into `main`. This gives us one authoritative place where the RFC's scope and status live, reviewable by direct suggestion and diff rather than by comment thread in the GitHub issue which can be lost.

3. **Approval**: Approved RFCs will be:
   - Marked as `Approved` in GitHub
   - Committed to the `RFCs/` folder with an RFC number corresponding to the originating issue number
   - Work should assign a named lead or leads for the work. 
   - Work can proceed in a separate branch and merged into `main` following the necessary TSC and WS lead reviews. 
   - In some instances acceptance of the RFC PR may conclude the work.

To gain support and collaboration from the community, we recommend taking the following actions during the process.

**Notify Community**: Post notifications on:
- Slack channel to [#ws4-secure-design-agentic-systems](https://cosai-op.slack.com/archives/C08ET0T8L57)
- WS4 [mailing list](mailto:cosai-agentic-systems-ws@lists.oasis-open-projects.org)

**Present RFC**: Time will be allocated to present your RFC at the next available meeting.

**Community Review**: After presentation, at least one additional week will be provided for community feedback. Gain the support for other CoSAI members. 

## Pull Request Guidelines

- **Required Reference**: Each pull request must address either:
  - An open issue (non-RFC), or
  - An approved RFC
  
- **Unlinked PRs**: Pull requests not addressing an RFC or issue may be marked and closed.

## Working with WS4 tooling

Repeatable PM tasks (meeting agendas, issue triage) are defined under [`skills/`](skills/) — one self-contained `<skill>/SKILL.md` folder per task, installable with the `skills` CLI and usable with any LLM assistant. Workstream specifics (repo, leads, cadence, recognised labels, milestones) live in tables inside each definition. Meeting minutes are synced out-of-band by `scripts/fetch_meeting_minutes.py` (setup in [`scripts/README.md`](scripts/README.md)); agenda drafts land in `agenda_drafts/` for chair review.

## Questions?

If you have questions about the contribution process, please reach out through our Slack channel or mailing list.

## AI Usage Policy

Please read and observe the [CoSAI AI Usage Policy](https://github.com/cosai-oasis/oasis-open-project/blob/main/AI-USAGE-GUIDELINES.md).
