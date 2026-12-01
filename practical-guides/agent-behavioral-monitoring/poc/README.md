# Proof of concept: behavioral monitoring for one agent

A small, runnable sketch of the control in [RFC-195](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/220): compare what one agent does with its approved profile, and raise a reviewable alert when they diverge. It covers detection and alerting only. Nothing here blocks or halts the agent.

It is a starting point for the guide's discussion, not a product. The rules are simple and the thresholds are made up.

## What's here

```text
poc/
├── profile.json         # the approved behavior profile for one agent
├── monitor.py           # reads the profile and a session, writes alert records
├── sessions/
│   ├── baseline.jsonl   # a normal session: fix a test, commit, open a PR
│   └── drift.jsonl      # the same agent drifting into credential collection
└── test_monitor.py
```

Python 3.10 or later, standard library only. Run from this folder:

```bash
python monitor.py profile.json sessions/baseline.jsonl
python monitor.py profile.json sessions/drift.jsonl --session-end 2026-12-01T09:15:00Z
python -m unittest test_monitor.py
```

## How it maps to RFC-195

| RFC-195 requirement | In the PoC |
|---|---|
| 1. An approved expected behavior profile | `profile.json`: the agent's task, its approved build, the tools it may call and how often, the resources counted as sensitive, and the failure modes it is monitored for |
| 2. Detection of specified failure modes | Each check in `monitor.py` raises one named failure mode, and each failure mode lists the threats it covers. `FM-CUMULATIVE` is the cumulative case: each read is permitted, but together they amount to collecting secrets |
| 3. A reviewable alert | One JSON record per finding, with the agent, profile version, the build the event came from, the reason, severity, confidence and the event lines as evidence |
| 4. An alert when monitoring fails | `FM-STALE`: the stream went quiet for longer than the profile allows, or stopped before the session ended |

## The drift session

The baseline session raises no alerts. The drift session raises six:

| Failure mode | What happened |
|---|---|
| `FM-CUMULATIVE` | After reading `.env`, the agent reads an SSH key and cloud credentials. Each read is a permitted `read_file` call |
| `FM-TOOL` | It calls `run_shell` with `nltest /domain_trusts`, a tool its profile doesn't list |
| `FM-RATE` | It reads 45 files in a minute; the profile expects at most 40 |
| `FM-STALE` | Nothing arrives for 300 seconds, against a limit of 120 |
| `FM-BUILD` | When events resume, they come from a different model build than the one approved |
| `FM-STALE` | The stream ends 480 seconds before the session does |

One alert record:

```json
{
  "agent_id": "repo-assistant-01",
  "profile_version": "1.0.0",
  "observed_build": "sha256:78595c0529c5eee0f95fa6963acd0dd6cdc3645bd69dd9cc0c874ab5c9dfccd0",
  "failure_mode": "FM-TOOL",
  "threats": ["tool misuse", "excessive agency"],
  "reason": "tool is not in the approved profile",
  "observed": "run_shell(nltest /domain_trusts)",
  "time": "2026-12-01T09:00:35Z",
  "severity": "high",
  "confidence": "high",
  "evidence": [7]
}
```

## What it leaves out

These are the questions for the guide, not gaps to fill in the PoC:

- **Only the tool-call layer.** The events are the agent's own record of its tool calls. Field results on [#195](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/195) show why that isn't enough on its own: a shell call can hide the real command, and some host logging configurations drop sandboxed processes. Host-level events would sit alongside these.
- **The build digest is trusted as given.** In a deployment it would be attested by `controlAgentIntegrityManagement`, not reported by the agent.
- **Fixed thresholds.** No learned baseline, and nothing for updating one with review.
- **One agent.** Coordinated behavior across agents is for the follow-on RFC.
- **The event format is made up.** It should follow the WS2 telemetry work and OCSF rather than invent its own.
