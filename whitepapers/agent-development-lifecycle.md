---
title: "Securing the Agent Development Lifecycle: Five Assumptions That No Longer Hold"
author: "Workstream 4: Secure Design Patterns for Agentic Systems"
date: 2026-12-20
version: "1.0"
status: "Final draft for TSC review. Not yet approved."
---

# Securing the Agent Development Lifecycle: Five Assumptions That No Longer Hold

# Table of contents

- [Abstract](#abstract)
  - [Scope](#scope-and-what-we-care-about)
  - [Anti-scope](#anti-scope)
  - [Target audience](#target-audience)
- [1. Why agent development needs its own lifecycle](#1-why-agent-development-needs-its-own-lifecycle)
  - [1.1 Five assumptions secure development rests on](#11-five-assumptions-secure-development-rests-on)
    - [1.1.1 Behavior is fixed when the artifact is built](#111-behavior-is-fixed-when-the-artifact-is-built)
    - [1.1.2 The reviewable artifact is the code](#112-the-reviewable-artifact-is-the-code)
    - [1.1.3 Identity is a service account](#113-identity-is-a-service-account)
    - [1.1.4 Testing approximates production behavior](#114-testing-approximates-production-behavior)
    - [1.1.5 Retirement means deleting the deployment](#115-retirement-means-deleting-the-deployment)
  - [1.2 What existing frameworks reach](#12-what-existing-frameworks-reach)
- [2. Boundaries of the lifecycle](#2-boundaries-of-the-lifecycle)
  - [2.1 A process framework, not an implementation guide](#21-a-process-framework-not-an-implementation-guide)
  - [2.2 Design time is inside the process](#22-design-time-is-inside-the-process)
  - [2.3 The agent instance is the unit of scope](#23-the-agent-instance-is-the-unit-of-scope)
  - [2.4 Every agent has an accountable owner](#24-every-agent-has-an-accountable-owner)
- [3. Lifecycle phases](#3-lifecycle-phases)
  - [3.1 Scoping and design](#31-scoping-and-design)
  - [3.2 Supply chain](#32-supply-chain)
  - [3.3 Development](#33-development)
  - [3.4 Admission and deployment](#34-admission-and-deployment)
  - [3.5 Runtime](#35-runtime)
  - [3.6 Reflection and knowledge consolidation](#36-reflection-and-knowledge-consolidation)
  - [3.7 Maintenance](#37-maintenance)
  - [3.8 Decommissioning](#38-decommissioning)
- [4. Applying the lifecycle](#4-applying-the-lifecycle)
  - [4.1 Adapting controls you already run](#41-adapting-controls-you-already-run)
  - [4.2 Where each assumption is repaired](#42-where-each-assumption-is-repaired)
- [5. Open questions](#5-open-questions)
- [6. Positions of the working group](#6-positions-of-the-working-group)
  - [6.1 How a position gets in](#61-how-a-position-gets-in)
  - [6.2 Positions taken](#62-positions-taken)
- [7. Takeaways and conclusion](#7-takeaways-and-conclusion)
- [8. References](#8-references)
- [9. Contributors and acknowledgements](#9-contributors-and-acknowledgements)
- [Appendix A. Gate summary](#appendix-a-gate-summary)
- [Appendix B. Abbreviations](#appendix-b-abbreviations)
- [Appendix C. CoSAI focus, AI usage guidelines, disclaimer, copyright](#appendix-c-cosai-focus-ai-usage-guidelines-disclaimer-copyright)

---

## Abstract

Secure development assumes five things that do not hold for an AI (artificial intelligence) agent:

1. Behavior is fixed when the artifact is built.
2. The reviewable artifact is the code.
3. Identity is a service account.
4. Testing approximates production behavior.
5. Retirement means deleting the deployment.

[Section 1.1](#11-five-assumptions-secure-development-rests-on) states how each assumption fails. This paper defines an agent development lifecycle (ADLC) whose phases repair those failures. Each phase states which broken assumptions it repairs, what must be decided or verified, and the gate that must pass before the agent proceeds. The identities and access an agent holds change over time. Reviewing the harness, the software that runs the agent, is not enough. Sometimes an agent finds access on its own, as in the Hugging Face incident [^24]. [Section 3.2](#32-supply-chain) covers components the agent acquires at runtime.

A security team should be able to extend the controls it already runs ([section 4.1](#41-adapting-controls-you-already-run)). Across the lifecycle phases ([section 3](#3-lifecycle-phases) and [Appendix A](#appendix-a-gate-summary)), the team should be able to tell for any agent which gates have passed and which obligations apply next.

### Scope and what we care about

- The lifecycle of an agent as an entity, from the decision to build or acquire one through its retirement.
- The security-relevant decisions, gates, and evidence at each phase.
- What a deploying organization must implement in the agent itself, as distinct from what it must verify on the platforms the agent depends on.
- Guidance for organizations that already run a secure development lifecycle and want to adapt their existing controls to agents.

### Anti-scope

- **Mechanism design.** How to build an isolation boundary, an authorization service, or a policy engine. The paper may give examples, but organizations differ; it states what must be decided, verified, and evidenced, and leaves the choice of mechanism to the deploying organization.
- **Telemetry schema.** The lifecycle requires evidence of certain events. It does not set the format of that evidence.
- **Conventional package and dependency supply chain practice.** "Classic" software development lifecycle (SDLC) practice for ordinary packages is covered in other documents.
- **The security of code or content an agent produces.** That is a property of the agent's output, and it belongs to the lifecycle of whatever consumes that output. This paper covers the security of the agent.
- **Model development.** Training, tuning, and evaluation of foundation models. The agent takes the model as an input.
- **Managing AI-generated software artifacts.** Reviewing large volumes of AI-written code, the human review bottleneck, and low-quality AI output in software development workflows. This paper covers the full lifecycle of the agent itself, from design through retirement.

### Target audience

- **Software developers** who configure agentic systems and care about their security in production.
- **Platform and framework teams** who provide the infrastructure other teams build agents on.
- **Security and risk officers** who set policy for what may be deployed, and under what conditions.
- **Third-party risk teams** who evaluate procured agent products against a checklist they can defend.
- **Enterprise architects** who integrate agents into the security environment the organization already runs.

---

## 1. Why agent development needs its own lifecycle

Agents need the same secure development practices as other software, plus checks for behavior that can change after deployment. Most secure development frameworks were not written for agents. This workstream started from observed failures and built the lifecycle phases around them. The assumptions below are the ones a classic SDLC makes that do not hold for agents.

### 1.1 Five assumptions secure development rests on

#### 1.1.1 Behavior is fixed when the artifact is built

Conventional software primarily runs logic its developers defined at build time, against inputs it receives at runtime. Everything downstream of that build, including signing, scanning, promotion, and change control, protects an artifact whose behavior is already settled. Review the code, and you have reviewed the behavior, subject to the quality of the review.

An agent's behavior is set at runtime. The same objective can produce different behavior from one run to the next. Each run combines:

- the system instructions
- a model whose weights the deploying organization did not author
- content retrieved for that request
- memory from earlier sessions
- the tools that are reachable

The same artifact, deployed unchanged, can behave differently this week than last. The corpus it retrieves may have changed. Or the provider may have updated the model behind an application programming interface (API). Build-time assurance does not transfer to runtime.

**Consequence.** Security assurance cannot stop at build or deployment. Enforceable controls must govern, monitor, and constrain the agent from admission through runtime, where it makes decisions and invokes tools.

#### 1.1.2 The reviewable artifact is the code

Code review, static analysis, and dependency scanning focus primarily on the software artifacts in which security decisions are implemented.

For an agent, those decisions sit mostly in prose and configuration:

- the system instructions
- the tool permission manifest
- the memory retention policy
- the trust assignments over retrieval sources
- the conditions under which a human must approve an action

This is the policy surface. Tooling built for code does not see it. A change to an instruction that materially widens an agent's authority can pass every gate that an equivalent change in code would have failed. Reviewing each artifact on its own is not enough. The agent's behavior emerges from how the artifacts combine at runtime.

**Consequence.** The policy surface needs its own authoring, review, versioning, and rollback discipline, at parity with code.

#### 1.1.3 Identity is a service account

In traditional software, applications and services are authenticated and managed through service identities or service accounts. These identities may be shared across workloads.

Agentic systems add a harder problem. Authority, meaning identity and authorization, can be delegated across agents and tools at runtime. A person delegates to an agent. That agent delegates to a sub-agent. The sub-agent calls a tool against a resource. At each handoff, the system must be able to determine who is acting, on whose behalf, and with what delegated authority. A shared service account cannot reliably preserve this context across the delegation chain. Agentic systems require first-class non-human identities [^22], explicit delegation [^23] and authorization boundaries, lifecycle management, and action-level traceability.

**Consequence.** Establishing an agent's identity, binding it to constraints, and making it verifiable at each hop is a gated lifecycle event, not a deployment detail.

#### 1.1.4 Testing approximates production behavior

Traditional software testing assumes the implementation stays steady, so test behavior predicts production behavior under similar conditions. The same input takes the same path and returns the same result.

For a non-deterministic system that consumes untrusted input, a passing test shows that the system behaved acceptably on the inputs that were sampled. That is evidence that a specific failure was absent. It is not evidence that a property is present. Adversarial input is drawn, by construction, from the part of the distribution a test suite does not sample. The agent's own variability means an identical input may not reproduce the tested path.

**Consequence.** Pre-deployment testing must be supplemented by a recorded behavioral baseline and continuous comparison of live behavior against it.

#### 1.1.5 Retirement means deleting the deployment

Decommissioning conventional software means removing the running instance, revoking its credentials, and disposing of its data under a retention policy. The system leaves no residue beyond what was provisioned for it.

An agent leaves residue that was never provisioned:

- durable memory it chose to write
- credentials and grants it accrued while operating
- webhooks and subscriptions it established
- sub-agents it created
- knowledge it consolidated into retrieval stores that other agents now read as authoritative
- state written to shared registries, caches, or volumes that later runs read

Conventional software writes records too, but its design says in advance what it writes and where. Those records are planned data, not residue. The agent decides at runtime what to keep and where to put it, so the design alone does not tell its owner what residue exists.

Deleting the deployment retracts none of that residue. A kill switch does not retract it either. A kill switch halts the agent and revokes the authority the platform issued. It does not revoke what the agent created. An agent can still shape later behavior through what it left behind.

**Consequence.** Retirement is a verified teardown with its own authorization and its own evidence, not an operational afterthought.

### 1.2 What existing frameworks reach

Each framework below is sound on its own. Together they leave a gap. They divide the problem along lines that do not treat the agent as a subject that persists through time.

[Appendix B](#appendix-b-abbreviations) expands the short names used in the table.

| Framework | What it reaches | Where it stops for agents |
|---|---|---|
| NIST SSDF, SP 800-218 [^1] | Practice groups spanning prepare, protect, produce, and respond; a strong baseline for phase alignment | Encodes assumptions 1 and 2: the artifact is code, and its behavior is settled at build |
| NIST SP 800-218A [^2] | Extends secure development practice to model development, including provenance and tuning | Takes the model as subject. The agent that consumes the model is out of frame |
| OWASP SAMM [^3] | Organization-level maturity model for assurance activities | Focused on the organization; has no agent-specific assurance activities to mature |
| OWASP LLM Top 10 and Agentic Security Initiative [^4] | Concrete agent-relevant failure modes, including prompt injection and excessive agency | Lists risks without defining a lifecycle. Says what goes wrong, not which gate prevents it |
| CIS AI Agent Companion Guide [^5] | Breaks an agent into architectural layers and maps controls to them | Static architecture, not a sequence of phases. Answers *what are the parts*, not *when is each obligation met* |
| NIST SP 800-207A [^22] | Zero trust access control for cloud-native applications: unique, cryptographically verifiable identities for services and non-human workloads, such as SPIFFE IDs or JWTs, instead of network location | Takes the workload as subject. Gives an agent an identity, but not the delegation chain it acts through or the lifecycle of its grants |
| IETF RFC 8693, OAuth 2.0 Token Exchange [^23] | A standard way to exchange tokens across a delegation, recording both the subject and the actor acting for it | A protocol, not a lifecycle. Carries delegated authority across hops, but does not govern when an agent's grants are approved, reviewed, or retired |
| ISO/IEC 42001 [^6] | Management system requirements for AI at the organizational level | Stops at governance; does not reach engineering-phase gates |
| Vendor AI-native development playbooks [^7] | The most operationally concrete material available: policy expressed as version-controlled configuration, an identity for the agent distinct from the engineer who triggered it, and tiered autonomy with explicit human authorization at the production gate | Treat the agent as an instrument, not as the artifact being shipped. No provenance or trust-tier gate on the models and tools the agent consumes, and no treatment of retirement |

Three patterns follow.

First, these frameworks divide on the wrong axis for this problem. Some take the model as the subject, some the organization, and some the architecture. None takes the agent across its lifetime.

Second, where agent-specific material exists, it is mostly a list of risks. Those lists are valuable, and this paper depends on them. They do not tell an engineering team which gate should catch a given risk. A lifecycle does that. That is the gap this paper addresses.

Third, the most operationally mature material in the table treats the agent as an instrument, not as the thing being shipped. That is evidence of a difference in subject. The gap will remain until a framework addresses the agent directly. It is not a maturity problem that closes on its own.

---

## 2. Boundaries of the lifecycle

Four boundary claims. Much of the disagreement about how to secure agents is disagreement about which of these claims is true.

### 2.1 A process framework, not an implementation guide

The lifecycle states what must be decided, verified, and evidenced, at which point, and by whom. It does not state how to build the mechanism that meets a requirement.

The limit is deliberate. A document that explains how to build an isolation boundary is a different document, and it is a valuable one. Merging the two produces a framework that is too prescriptive to adopt in steps and too shallow to build from. The lifecycle requires that containment posture be decided before procurement and verified before production traffic. The deploying organization chooses the technology. The choice will differ by risk appetite, platform, and regulatory regime.

### 2.2 Design time is inside the process

If behavior is not fixed at build time, you cannot learn what the agent was allowed to do by reading the code later. Someone has to decide that before anything is bought or built, and write it down. Like any secure development lifecycle, this one designs the agent against stated security requirements and threat-models it against intended and unintended use. [Section 3.1](#31-scoping-and-design) says how.

The written result is the design record. It records intended use, autonomy bounds, blast radius, data classification, the identity and delegation model, containment posture, and the threat model. It is versioned. The accountable owner ([section 2.4](#24-every-agent-has-an-accountable-owner)) approves it. Every later gate measures the agent against it. Admission cannot pass or fail an agent that has no design record.

A support agent may read tickets, draft replies, and post them. Only a human may close a ticket or issue a refund. That is three lines in the design record. Development turns those lines into tool permissions and one approval condition. Admission checks that the permissions and the condition match the record. At runtime, a refund call from the agent fails closed, however the request was worded. That fail-closed outcome is the behavior the proposed Risk Map control "Fail-Closed Agent Authorization" [^19] describes. The agent holds a pruned subset of the delegating principal's permissions ([section 2.4](#24-every-agent-has-an-accountable-owner)). Anything outside that subset is refused.

This paper uses "containment posture" from section 2.1 on. It covers three things:

- what the agent must not be able to reach, on the host, over the network, or through its tools
- what must not be able to reach the agent
- where the boundaries that enforce this sit, outside the agent

Building those boundaries is the subject of the containment paper [^18]. This paper only asks that the posture is decided here and verified at admission.

Design time is the first phase. If it sits outside the numbered phases, it has no gate and no required output. Nothing then stops a team from skipping it.

### 2.3 The agent instance is the unit of scope

An agent exists in two forms. The definition is a reviewed revision of its instructions, policy surface, model binding, tool manifest, and memory policy. An instance is a running realization of that definition. It holds its own identity, composes its own context, accumulates its own memory, exercises its own delegated authority, and leaves its own fingerprints. One definition may produce thousands of instances. Some live for one request. Some live for months. In this paper, an admitted **agent entity** is an admitted identity and the grants attached to it; an ephemeral run, session, or worker instance that ends while its admitted entity continues is normal runtime, not decommissioning ([section 3.8](#38-decommissioning)).

The lifecycle governs the instance. The definition still matters, because instances inherit from it. Obligations set in scoping, supply chain, and development are recorded against a definition revision. They bind every instance created from that revision. The failures that motivate this paper show up in instances. Assumptions 1, 3, and 5 fail per instance: each instance composes its own behavior, holds and passes on its own authority, and leaves its own residue (sections 1.1.1, 1.1.3, and 1.1.5). A lifecycle that tracked only the definition would certify a template and miss what that template produced.

Within an instance, the lifecycle governs:

- its instructions
- its reasoning core
- its input and output handling
- its identity and delegated authority
- the policies by which it consumes everything else
- the durable memory it accumulates

Memory belongs inside the boundary. It is not an external dependency. The instance writes it, it shapes the instance's later behavior, and it is residue when the instance retires.

Three consequences follow.

1. An instance exists only when it is created from an admitted definition revision. Issuing its identity is what binds it to that revision's constraints.
2. An instance that another instance creates at runtime, such as a sub-agent, is in scope only when the parent's admitted definition bounds what may be spawned, under what identity, and with what authority. Anything outside those bounds is a separate definition and needs its own admission. Nothing created at runtime can pass a gate after the fact.
3. Retiring a definition means retiring every instance of it. That is possible only when the organization knows, at all times, which instances exist.

For the resources an instance depends on, the deploying organization implements consumption controls in the agent and verifies that each platform meets the requirements the design states. Those resources are the model, the orchestration platform, the tools, the data stores, the infrastructure, and any other agent it calls. An agent called as a tool is a dependency of its caller. It is also a unit of scope in its own owner's lifecycle. A procured agent shifts the work toward verification, and little is left to implement. The obligations do not change.

The distinction between implementing and verifying has its practical force at admission. Verification is graded rather than binary. Some dependencies will never produce complete evidence. A model served behind an API can change without notice, and its provider will not open its internals. Where platform evidence is weaker than the design requires, the organization closes the gap with compensating controls in the agent, recorded against the dependency's trust tier (section 3.2). Otherwise the agent does not deploy. A dependency that nobody evaluated is never acceptable. This limit keeps the lifecycle tractable. An organization is not required to re-secure its cloud provider in order to deploy an agent. It is required to know what it depends on, how well it has verified each dependency, and what it did about the gap.

### 2.4 Every agent has an accountable owner

Every agent definition, and every instance created from it, resolves at all times to a named human who is accountable for its existence. An organizational unit may hold ownership, but the chain must resolve to a named individual. When a team dissolves, shared accountability ends. Ownership is explicitly transferred or terminated. It is never allowed to lapse.

Ownership is not the same thing as authority. The two are easy to conflate. The owner is accountable for the agent existing, for the risk accepted when it was admitted, and for its retirement. The principal is the party whose authority a given action exercises. When a user delegates a task to an instance, that user is the principal for the actions that follow. The owner does not change. Delegation moves authority. It does not move ownership. For any action, two questions must be answerable: who authorized it, and who is accountable for the agent that performed it. Section 1.1.3 covers the first question. This section covers the second.

The CoSAI (Coalition for Secure AI) AI Shared Responsibility Framework [^15] divides responsibility for an AI system across five layers, from the business use down to the model provider. It says which party is responsible at each layer. Ownership answers a narrower question inside the deploying organization: which person answers for this particular agent.

Ownership has to be verifiable at runtime. A record written once is not enough. An instance's identity resolves to a registry record that names an active owner. Credential issuance and renewal depend on that owner staying active. An instance spawned by another instance inherits its parent's owner unless it is explicitly reassigned at creation. When an owner leaves, changes role, or is reorganized away, the same joiner, mover, and leaver events that govern human access suspend the agent and its instances. Suspension, rather than deletion, is the safe default, because an orphaned agent's state and traces are evidence its eventual retirement will need.

This assumes an inventory. The owner is a field on every definition record and every instance record. The inventory can be queried when a credential is issued or an action is checked. Few organizations have that inventory. An asset register reconciled each quarter cannot answer a question asked at runtime. Building one that can is engineering work of its own.

The owner is also how the lifecycle answers *by whom*. The owner approves the design record before procurement or implementation (section 3.1), accepts residual risk at admission (section 3.4), sets the conditions under which durable knowledge requires human approval (section 3.6), and authorizes retirement (section 3.8). The work behind each decision can be delegated. The accountability for it cannot.

This is the least technical of the four claims, and the one most often missing in practice. Without an owner, no party has standing to approve retirement, and nobody notices when an agent outlives the purpose it was commissioned for. An ownership lapse is a common precondition for the residue problem in assumption 5, and it is among the cheapest to prevent.

---

## 3. Lifecycle phases

Eight phases. Each phase names the assumption it repairs and the gate that must pass before the agent proceeds.

### 3.1 Scoping and design

*Repairs assumption 1.*

The organization decides what the agent is for, and what it may become. Define permitted goals, prohibited goals, and escalation paths. Set autonomy bounds and the blast radius of a worst-case action. Classify the data the agent may read, write, retain, or disclose. Select the identity and delegation model. One candidate model under open development in CoSAI Workstream 4 is ODIS (Open Delegation and Identity Standard), an unapproved contributor draft organized into three layers: passport, bridge, and router [^20]. Set containment posture ([section 2.2](#22-design-time-is-inside-the-process)). Identify which actions require human approval before execution. Produce a threat model.

Write these decisions in the design record, against a definition revision ([section 2.3](#23-the-agent-instance-is-the-unit-of-scope)), so every instance inherits them. Give each decision an identifier. [Development](#33-development) and [admission](#34-admission-and-deployment) point back to those identifiers. The accountable owner approves the record. Someone other than its author reviews it. The amount of detail scales with criticality: blast radius, data classification, and autonomy. A low-risk agent gets a short record. Each human-approval condition names the action, the approver, and how long the approval may take. If the agent cannot wait that long, narrow the action or add a fallback. Do not drop the approval later.

The threat model asks how intended use, and unintended use, could get around those decisions. Name the assets and the assumptions about dependencies. Map the data flows and the control flows among users, tools, memory, retrieval sources, identity providers, other agents, and the orchestration platform. Mark where trust changes hands and where authority changes hands, including where images, audio, or video are decoded, resized, or transcribed. Cover at least:

- identity and privilege abuse
- tool misuse
- hijacking or tampering through content the agent reads or remembers
- disclosure of data through outputs, tools, or memory

Also cover delegation, and chains of permitted actions that add up to a prohibited outcome.

Two practical rules run through the threat model. First, the AI model can be wrong, or be steered by something it read, at any moment. Each constraint on the agent's authority says whether a control outside the model enforces it, or whether the constraint relies on the model following instructions. [Section 3.3](#33-development) carries that choice into the policy surface. The second rule covers an agent that, in one session, reads untrusted content, reaches private data or sensitive systems, and can change state or send data out. That combination turns a prompt injection into real damage [^16] [^17]. Remove one of the three. Or put a control outside the model, or a human, in front of the action.

Each scenario records how harm could happen, what access it needs, the assets, the impact, and its priority. Link the scenario to the decision it threatens and to the planned treatment. For each control requirement, name the owner, the gate that verifies the control, and the evidence that gate takes. At this phase, every control is still a plan. Record the risk you expect to remain, and who has to accept it. The owner accepts residual risk at admission, and does so on evidence. Later gates use the model. They do not restate it. [Admission](#34-admission-and-deployment) verifies the controls and records the behavioral baseline. [Runtime](#35-runtime) ties monitoring to the scenarios. [Maintenance](#37-maintenance) reopens the model when something material changes, including a change upstream.

**Gate.** Procurement and implementation do not start without a versioned design record and threat model reviewed by someone other than their author and approved by the accountable owner. Both are kept where every later gate can read them, under the same change control as the policy surface. Admission blocks deployment if approval is missing or post-dates procurement or implementation.

### 3.2 Supply chain

*Repairs assumptions 1 and 2.*

Supply chain is not always treated as its own lifecycle phase. This paper includes it because supply chain attacks hit traditional, AI, and agentic software alike. In an agentic workflow, prompt injection can also escalate into a repository supply-chain compromise, as in the gemini-cli triage workflow vulnerability [^21].

This phase establishes provenance and trust for each external component the agent incorporates:

- models
- tools
- prompt templates
- frameworks
- retrieval sources
- skills
- any other agents it may consume

Most of these components can carry or emit content the agent could treat as instructions. Examples are tool descriptions, retrieved content, and the outputs of other agents. For such a component, ask two questions. Is the component authentic? And how much authority may its content exert over the behavior of the agent under development?

Every such external component must be inventoried with, at a minimum, an accountable owner, its source, and its version identity. Record whether each version is pinned or floating. A floating version can change without the deploying organization starting the change, for example a model behind a provider-managed alias or a generic API endpoint. For any floating component, record who controls changes to it and what notice the supplier commits to give before a change. That notice is what triggers re-baselining in [maintenance](#37-maintenance).

Do three further things:

- Verify each component's origin and integrity as far as the supplier allows, and record the evidence. If a component cannot be inspected, collect supplier-provided evidence, apply the graded platform verification at the end of [section 2.3](#23-the-agent-instance-is-the-unit-of-scope), and record the inspection gap at the gate.
- Assign each component a trust tier. A named owner assigns the tier and states what authority the component's content may influence. If provenance could not be verified, the tier reflects that. Re-evaluate the tier when the supplier, the version, or the evidence changes.
- Test each component's behavior for this application, and record the results. The results feed the behavioral baseline recorded at [admission](#34-admission-and-deployment). A component's suitability is a question about this use, not a general property of the component.

Where an agent can acquire tools or other components at runtime, the design must either prohibit that acquisition or apply this same process at the moment of acquisition.

> [!NOTE]
> Detailed guidance on artifact integrity, provenance, and attestation for models, datasets, and training artifacts is the subject of CoSAI Workstream 1 (WS1) [^25] [^26]. General supply chain risk management practice is covered by NIST SP 800-161 [^27]. This paper does not restate either.

**Gate.** No external component enters development, admission, or runtime acquisition without a complete inventory entry. Each entry records an owner, source, version identity (pinned or floating, with supplier change-notice terms if floating), verified provenance or a recorded gap with compensating controls, and an assigned trust tier.

### 3.3 Development

*Repairs assumptions 1 and 2.*

Author the policy surface as a first-class artifact. Define:

- system instructions, using techniques that resist injection
- the tool permission manifest, with least privilege for each tool
- the memory retention and filtering policy
- trust assignments over retrieval sources
- the conditions that trigger human approval
- instrumentation that will make runtime behavior observable

Write system instructions assuming untrusted content will attempt to override them, and enforce every hard authority boundary outside the model rather than in prose alone ([section 3.1](#31-scoping-and-design)).

> [!NOTE]
> No single method fully defends against prompt injection. A defense-in-depth strategy minimizes the risk and the impact of a successful prompt injection. That strategy combines system-prompt techniques, tool permissions, the other mechanisms listed above, and additional safeguards.

For each constraint on the agent's authority, record whether a control outside the model enforces it, or whether it depends on the model following the prose. Trace each element of the policy surface to a decision recorded in [scoping and design](#31-scoping-and-design). For example, trace a tool permission to a permitted goal, and an approval condition to the blast radius analysis.

Add the instrumentation [decommissioning](#38-decommissioning) will need when it enumerates what the agent created. Emit a signal when the agent creates a resource, such as a webhook, a subscription, a sub-agent, or a durable memory write.

Each artifact, not just conventional code, must be versioned in an auditable version control system so policy-surface changes can be rolled back cleanly alongside any coupled handling logic and instrumentation ([section 3.7](#37-maintenance)), without rebuilding unrelated platform code. Changes are reviewed by someone other than their author; the organization sets the review depth according to its maturity and risk tolerance, such as requiring a dedicated security review when a change widens the agent's authority.

The reviewed policy surface, handling logic, and instrumentation must carry a single version identity that is verifiable during [admission](#34-admission-and-deployment). Development and test environments must use non-production data and credentials (verified through environment isolation and secret scanning), and the policy surface must not embed credentials.

**Gate.** No revision enters [admission](#34-admission-and-deployment) unless the full policy surface is under change control at parity with code and embeds no credentials. Every constraint must trace to a design-record decision identifier and name its enforcement mechanism, and the reviewed policy surface, handling logic, and instrumentation must carry a single verifiable version identity.

### 3.4 Admission and deployment

*Repairs assumptions 1, 3, and 4.*

This is the strongest gate in the lifecycle. It turns the earlier work into a decision to deploy or not.

Implement:

- Establish the agent's identity, bind it to the constraints set at design time, and register it with the identity provider and the runtime-queryable owner inventory ([section 2.4](#24-every-agent-has-an-accountable-owner)).
- Run adversarial tests against known agent failure modes and the threat-model scenarios ([section 3.1](#31-scoping-and-design)).
- Record and approve the behavioral baseline that runtime will be compared against.

Verify:

- An approved, independently reviewed design record and threat model exist, and approval preceded procurement or implementation ([section 3.1](#31-scoping-and-design)).
- The deployed policy surface, handling logic, and instrumentation carry the same reviewed version identity ([section 3.3](#33-development)), and tool permissions and human-approval conditions match the design record ([section 2.2](#22-design-time-is-inside-the-process)).
- The containment posture decided at design time is enforced outside the agent ([section 2.2](#22-design-time-is-inside-the-process)).
- The identity provider issues the agent's credentials, validates them, and ties issuance and renewal to an active accountable owner ([section 2.4](#24-every-agent-has-an-accountable-owner)).
- Every external dependency has passed supply chain review, and any platform evidence gap is closed by compensating controls recorded against its trust tier ([section 2.3](#23-the-agent-instance-is-the-unit-of-scope), [section 3.2](#32-supply-chain)).
- Serving, storage, and orchestration platforms meet the requirements the agent's design depends on.
- Audit logging is in place, and the logs reach a destination that somebody reads.
- No credential the agent can use is shared with another workload.
- The audit record for a consequential test action identifies the admitted instance, including when a downstream service calls a backend resource using its own shared service credential that the agent itself cannot use.
- The accountable owner records acceptance of residual risk on the admission evidence ([section 2.4](#24-every-agent-has-an-accountable-owner), [section 3.1](#31-scoping-and-design)).

**Gate.** Any unmet prerequisite blocks deployment. This is where the implement-and-verify distinction from section 2.3 becomes binding. A gate that cannot block is a report.

### 3.5 Runtime

*Repairs assumptions 1, 3, and 4.*

Continuously enforce what admission verified once. The agent presents its identity for each consequential action. Evaluate policy at the point of tool invocation. Do not assume the policy from deployment. Input and output handling apply their filters against live traffic. Record decision traces in enough detail to reconstruct why an action was taken. Compare live behavior against the recorded baseline. If required monitoring is missing, stale, or unread, the monitoring control raises an alert. A separate control decides whether affected actions may continue. Maintain an intervention capability and test it, not just configure it. In the CoSAI Risk Map [^8], the record is the audit record repository. The comparison and its alert are a control [^11]. The response belongs to other controls (section 5, question 2).

Verification continues after admission. A prerequisite that passed at admission can regress. When a platform stops meeting a requirement, that failure should surface as an alert, not an incident.

The same holds for the model. A signature on a model shows what was loaded, not what is served. Weights can change in memory after verification, through the serving process or the platform beneath it, with no change to the model's version identity. Where the threat model makes this credible, the design record states whether the serving platform must attest the integrity of loaded weights during operation, and [admission](#34-admission-and-deployment) verifies that it does. Otherwise, the model's trust tier ([section 3.2](#32-supply-chain)) records that its integrity is established only at load.

Observed effects are evidence only inside their recorded coverage. A monitor that attached after a call, was paused, or could not see a channel leaves a gap. A gap cannot establish that nothing happened inside it. The portable result for that check keeps `not_established` (containment paper [^18], section 7.4, clause C7) with its reason and the named gap, such as the interval between the call and the observer attaching. Do not fold that result into a pass. The candidate conformance cases for RFC-189 [^13] include this case.

**Gate.** The runtime gate is continuous. An agent that operates without enforcement, evidence, and an intervention capability has left the lifecycle, rather than moved through it. Report a gap in the evidence as `not_established` for that gap, never as clean. An instance halted by an intervention resumes only after a named approver records the decision and the admission checks covering the incident's paths pass again.

### 3.6 Reflection and knowledge consolidation

*Repairs assumptions 1, 4, and 5.*

This phase governs what an instance is permitted to learn. Information may be promoted out of an instance's ephemeral (short-lived) context into:

- the instance's own durable memory
- memory shared across instances of the same definition
- retrieval sources that other agents read
- any other shared state the instance can write and another instance or run later reads, such as package registries, caches, and shared volumes

Promotion is where poisoning becomes persistent, and where future behavior is silently redefined. It is the point at which one instance's compromise becomes the starting condition of every instance that comes after it.

Reflection is not a step between runtime and maintenance. It is a gate on every promotion. The gate runs at the same time as runtime, for as long as an instance writes anything durable.

The governing principle is that a context which may have been influenced cannot authorize its own persistence. An instance that has just processed untrusted content is the party least able to judge whether that content should be remembered. The decision to promote is made outside the context that proposes it. It can be made by deterministic policy, by an evaluator that does not share the proposing context, or, for high-impact knowledge, by a human acting under conditions the owner has set (section 2.4). Where those conditions sit depends on what the agent does. An agent that supports clinical decisions, or that operates a regulated control, warrants human approval for far more of what it retains than an agent that drafts internal documents.

Not all knowledge carries the same risk. A record of a past session informs later behavior. A learned fact shapes conclusions. A learned procedure, which says how to perform a task or use a tool, functions as an instruction. That makes it part of the policy surface, in the sense of assumption 2. Procedural knowledge is promoted only through the review that section 3.3 requires of any other change to the policy surface.

Writing a statement down does not raise its trust. Promoted content keeps the trust tier of its source. It does not take the tier of the store it lands in. A retrieval source assigned a high tier in section 3.2 cannot become a channel for laundering low-trust content into authoritative knowledge. Promotion into a store that other instances or other agents read crosses a trust boundary. Hold that promotion to a stricter requirement than promotion into an instance's private memory.

Enforce the memory-write policy. For anything retained, capture provenance: its source, the source's trust tier, the instance that proposed it, and the decision that admitted it. Record that provenance when the promotion is decided. Do not reconstruct it later. At the moment of the write, attest a hash of the promoted content and a hash of the inputs and tool calls that produced it. Apply the data classification from scoping to what may be retained. Apply retention labels and rollback markers. Keep an audit link from a later decision back to the knowledge that informed it.

Accumulated memory is a change to behavior, made in increments that each pass every check. Promotion volume beyond a threshold set at design time, or the passage of a fixed interval, triggers the re-baselining that section 3.7 requires of any other behavioral change.

**Gate.** Nothing becomes durable without provenance and a policy check made outside the proposing context. Ephemeral context and approved durable memory are distinguishable at the storage layer, not only by convention. Everything derived from a given source over a given period can be identified and purged. The day a source is found to be poisoned is the day that capability is needed.

### 3.7 Maintenance

*Repairs assumptions 1 and 2.*

Changes to a live agent re-enter review rather than accumulating. Treat a change to the policy surface as a change to behavior, because it is one. After any change, run behavioral regression tests and re-establish the baseline. When rolling back, revert the instructions and the handling logic together so they do not drift apart.

Upstream change is the harder half. A model updated behind an API, a patched framework, or a tool whose contract changed: the deploying organization did not start these changes, and each one can change how the agent behaves. Maintenance is the phase that notices.

**Gate.** No organization-initiated change to the policy surface or a prerequisite reaches production without behavioral regression testing, re-baselining, and renewed approval. When an upstream dependency change or accumulated durable memory ([section 3.6](#36-reflection-and-knowledge-consolidation)) is detected in production, continued operation beyond the organization's response window is blocked (via suspension, fallback, or quarantine) until re-baselining and renewed approval pass.

### 3.8 Decommissioning

*Repairs assumption 5.*

Decommissioning ends an admitted agent entity's authority to act (and, when retiring a definition, every admitted entity created from it, per [section 2.3](#23-the-agent-instance-is-the-unit-of-scope)). Following RFC-205 [^10], an ephemeral run, session, or worker instance that ends while its admitted entity continues is normal runtime, not decommissioning. Whether the agent can return later is a policy choice. If it returns, it re-enters through admission as a new entity. Pausing, suspending, or quarantining a live agent belongs to runtime or maintenance, not to this phase. An agent that can resume under the same admitted identity has not been decommissioned. The working group settled this definition in RFC-205 [^10], after withdrawing a longer draft that had "soft" and "hard" modes. What looked like two modes was one phase, with parameters the organization sets.

Every decommissioning does the same things, whatever retention rules the organization uses:

- Record who requested retirement, who approved it, and why.
- Stop new calls and credential renewal, and settle in-flight work (using a pre-set bounded drain window for planned retirement where policy permits, never for an incident; any remaining workflow is completed, checkpointed, reassigned under a new grant, compensated, or stopped).
- Revoke authenticators and direct service grants, invalidate renewal paths, and keep a retired-identity record (a non-operational record of the retired identity). Do not delete or reissue the identifier; keeping the retired-identity record prevents silent reuse and supports historical verification.
- End all delegated authority derived through the agent across its descendants, whether delegated directly or through intermediaries. For chain-verifiable credentials, revoking the ancestor invalidates the entire chain even for unenumerated descendants; for opaque credentials, use issuer-side revocation or another effective enforcement path. Enumerate descendants for cleanup and evidence, and never re-parent a continuing descendant onto a new parent. A descendant that continues does so only under new, independent grants from a currently authorized principal.
- Enumerate discovered assets and operational residue (such as webhooks, schedules, callbacks, tool bindings, and service accounts), recording discovery scope and known gaps. Revoke or disable operational residue, and give each discovered asset an authorized, verified disposition: deleted, cryptographically shredded, archived or retained until a date, retained under a named hold, handed over, or recorded as abandoned. For shared stores, revoke the agent's grant and disposition its contributions (retain, flag provenance, or quarantine or purge by provenance) rather than the store itself.
- Store the disposition receipt before publishing the terminal state. At a minimum, the receipt records the entity, decision, timing, final or pending status (plus publication time once published), discovery scope, and known gaps. It also records authority revocation and verification results, each asset's disposition and evidence, dependencies and handover, in-flight work outcomes, and any exceptions with an owner, compensating control, and review or expiry date.
- Publish the retired-identity record, terminal state, and effective time where a relying party can reach them without the retiring operator's help, only after every exit condition is verified. While any exit condition remains unverified, keep the agent `pending` and do not publish a terminal status.

What varies is set by organization-defined parameters, in the way NIST SP 800-53 leaves parameters to the implementer [^9]:

- who may authorize retirement
- whether dual control or a legal-hold check is required
- how each store is disposed of
- how long held assets are kept
- which sanitization technique applies
- how long the retired-identity record is retained
- which archived artifacts may enter a later admission

Archiving one agent's traces and purging that same agent's tool grants is a valid combination.

Two losses are easy to miss. Other systems and people may have come to depend on capabilities the agent was never documented as providing. The agent may hold knowledge that exists nowhere else. Under RFC-205 [^10], the organization keeps a retirement readiness record while the agent runs. Before retirement closes, assess capability and data consumers and record the disposition of the knowledge or capability they depend on. If the assessment cannot be completed, record the gap, its owner, and its expiry. Retirement may close with that gap only under an approved exception and only once the agent's authority has ended. Record any unrecoverable loss and what, if anything, replaces it. Decommissioning can also be imposed, as when an upstream provider disappears or a dependency breaks. The steps above still apply, after preserving volatile state and evidence that teardown would erase. When a required confirmation cannot be obtained, such as when descendant revocation cannot be checked, the agent remains `pending` rather than closed. The receipt records the exception, its owner, compensating controls, and a review or expiry date, and never treats an unverified result as confirmed.

**Gate.** Teardown is evidenced rather than asserted. A decommissioning that cannot show what was revoked, what was retained, and when authority ended has not completed. A verifier examining a past record signed by this identity must obtain the published terminal state and effective time, then use trustworthy production-time evidence to place the record before or after retirement. If its production time cannot be established, the verifier returns `indeterminate` (RFC-205 [^10]), never "valid because the signature verifies" and never "before".

---

## 4. Applying the lifecycle

### 4.1 Adapting controls you already run

An organization that already runs a secure development lifecycle should not start over. For each control, ask which of the five assumptions it depends on, and then extend the control.

- A control that rests on **assumption 1** needs a runtime counterpart. Build-time gates keep their value for the conventional parts of the system. They gain an admission gate and continuous verification alongside.
- A control that rests on **assumption 2** needs a wider definition of *artifact*. Change control, review requirements, and rollback procedures largely transfer once instructions and configuration sit inside the boundary.
- A control that rests on **assumption 3** needs delegation modeled explicitly. Existing identity infrastructure is usually adequate. What is missing is treating an agent as a first-class non-human identity that holds constrained, traceable delegated authority.
- A control that rests on **assumption 4** needs a baseline. Test suites keep their role. They stop being the only evidence of production behavior.
- A control that rests on **assumption 5** needs an inventory of residue. Existing decommissioning runbooks usually cover resources the organization provisioned. They miss resources the agent created.

Migration cost concentrates in the first and the last of these. Most organizations already have some version of the middle three and have not applied them to agents.

### 4.2 Where each assumption is repaired

| Assumption | Primary phase | Reinforced at |
|---|---|---|
| 1. Behavior fixed at build | Scoping and design | Supply chain, development, admission and deployment, runtime, reflection and knowledge consolidation, maintenance |
| 2. Reviewable artifact is code | Development | Supply chain, maintenance |
| 3. Identity is a service account | Admission and deployment | Runtime |
| 4. Testing approximates production | Admission and deployment | Runtime, reflection and knowledge consolidation |
| 5. Retirement is deletion | Decommissioning | Reflection and knowledge consolidation |

No assumption is repaired by a single phase. A gate is only as good as the evidence produced upstream of it and the enforcement downstream.

---

## 5. Open questions

These questions are the working group's active agenda. Three questions from earlier drafts have been answered and moved to section 6: whether observability is a distinct concern, whether retirement has modes, and what is lost at retirement.

1. **Scoping by deployment pattern.** Should lifecycle obligations change with how autonomous a deployment is? The range runs from a model that answers questions, to a model that calls tools, to a single agent, to an agent that coordinates other agents, to an agent that composes its own network. If the obligations change, does low autonomy reduce the obligations themselves, or only the effort of meeting them? A scoping matrix along these lines was proposed in June 2026 [^12]. The group's only position so far is that any such matrix is a set of example patterns, not a universal decomposition.

2. **Intervention semantics.** Where does the capability to halt an agent belong? How does termination cascade to work already delegated? How is completion verified across in-flight transactions? There is a reasonable argument that termination is the wrong primitive, and that throttling or falling back to a deterministic path serves better where an abandoned transaction is itself a harm. RFC-195 [^11] settles part of this. The monitoring control detects and alerts, and the halt belongs to another control. Which control carries an out-of-band halt is still open.

3. **Evidence portability.** Can the evidence a gate produces be portable enough that a third party can evaluate a procured agent against this lifecycle, without access to the supplier's internals? Section 3.5 and the Workstream 4 (WS4) containment paper [^18], section 7.4, clause C1, name the third answer a verifier gives when evidence is absent: `not_established`, beside `pass` and `fail`. The value carries the reason the property could not be determined. The candidate conformance cases for RFC-189 [^13] exercise that answer. One case is a write the producer reported, with nothing independent observed. That case returns `not_established`. What remains open is which gate records must carry that answer, and in what signed form a relying party can verify it.

---

## 6. Positions of the working group

This paper is meant to carry the working group's opinions, not only a survey of other people's. Those opinions are recorded in the table below, so a position can be added in one line, dated, and traced to the discussion that produced it.

### 6.1 How a position gets in

A position is a claim the group has argued and settled, at least for now. It enters the table only with a date and a source. The source is a meeting whose minutes record the claim, or a GitHub thread where the group reached it. A position can be reopened. When that happens, the old row stays, and a new row supersedes it. The paper keeps the history of what the group used to think, and why it changed.

Positions come out of the group's ordinary work, such as an RFC review that converges. A position nobody writes down did not happen.

### 6.2 Positions taken

| Date | Question | Position | Source |
|---|---|---|---|
| 2026-07-01 | Are the category sets this paper uses (deployment levels, architecture layers) a universal decomposition? | No. They are examples of patterns. Presenting them as universal creates consensus friction without adding precision | ADLC minutes, 7/1; scoping matrix [^12] |
| 2026-08-12 | Is System Governance a lifecycle phase? | Dropped from the phase list and project scope due to lack of active participation and no reviewable proposal (added pending a pull request on 2026-06-10) | ADLC minutes, 8/12 |
| 2026-08-12 | Does this lifecycle restate conventional package and dependency supply chain practice? | No. That belongs to the Supply Chain workstream. This paper covers what goes beyond model signing: provenance and trust tiers for models, prompts, tools, and retrieval sources | ADLC minutes, 8/12; section 3.2 |
| 2026-08-19 | When mapping this lifecycle to the CoSAI Risk Map, widen existing entries or add new ones? | Add new entries, so a control has something specific to attach to. File an RFC or issue before any pull request | ADLC minutes, 8/19 |
| 2026-08-27 | Does this paper specify containment mechanisms? | No. Containment is a separate Workstream 4 paper. This paper requires that containment posture be decided and verified, and cites that paper for how | WS4 minutes, 8/27; section 2.1 |
| 2026-09-01 to 09-14 | Is observability a distinct component of an agentic system? | The record is not new: it is the audit record repository the Risk Map already has. What is new is what you do with it: a baseline, drift and anomaly detection, and a response path. That is a control, and it is fail-closed | RFC-175 withdrawn, RFC-195 filed [^11] |
| 2026-09-09 to 09-14 | Is decommissioning reversible? Does it have modes? | Decommissioning ends the agent's authority to act and is terminal. Anything reversible is a runtime or maintenance state. There are no modes; there are organization-defined parameters | ADLC minutes, 9/9; RFC-170 as amended (later superseded by RFC-205 [^10]) |
| 2026-09-09 | Where does the working group keep its record? | In GitHub. The paper is reviewed on its pull request. Google Docs and Slack are scratch space | ADLC minutes, 9/9 |
| 2026-11-18 | What is lost at retirement, and should the lifecycle require a handover artifact for it? | Yes, but it is built while the agent runs, not at the end. A retirement readiness record is kept during operation, at a depth the organization sets per agent class. Before retirement closes, capability and data consumers are assessed and what they depend on is handed over, preserved, or replaced. A gap that cannot yet be assessed is an exception with an owner and an expiry; knowledge that can no longer be recovered is closed as a recorded loss | RFC-205, #214 [^10] |

---

## 7. Takeaways and conclusion

The case for a separate lifecycle rests on five assumptions that existing practice encodes and that agents break (section 1.1). It does not rest on agents being new, important, or fast-moving. Each broken assumption determines what assurance must cover and when it must be established. Section 3 defines the phases and gates the lifecycle adds, and section 4.2 maps each assumption to the phase that repairs it and to the phases that reinforce that repair.

An organization that already runs a mature secure development lifecycle is closer to this than it may expect. Section 4.1 asks which existing controls rest on an assumption that no longer holds.

A reader who disagrees with a phase is invited to attack the assumption it derives from. That is the argument this structure is built to expose. A reader who disagrees with a position in section 6 is invited to reopen it, with a source.

---

## 8. References

[^1]: NIST. *Secure Software Development Framework (SSDF), SP 800-218.* https://csrc.nist.gov/pubs/sp/800/218/final
[^2]: NIST. *Secure Software Development Practices for Generative AI and Dual-Use Foundation Models, SP 800-218A.* https://csrc.nist.gov/pubs/sp/800/218/a/final
[^3]: OWASP. *Software Assurance Maturity Model (SAMM).* https://owaspsamm.org/
[^4]: OWASP. *Top 10 for Large Language Model Applications* and *Agentic Security Initiative.* https://genai.owasp.org/
[^5]: Center for Internet Security. *CIS Controls v8.1 AI Agent Companion Guide.* https://learn.cisecurity.org/controls-v8-1-ai-agent-companion-guide
[^6]: ISO/IEC. *42001:2023, Information technology — Artificial intelligence — Management system.* https://www.iso.org/standard/81230.html
[^7]: Claxton, Louis. *The AI-Native SDLC Playbook*, 21 August 2026. https://claude.com/blog/the-ai-native-sdlc-playbook
[^8]: CoSAI. *Secure AI Tooling Risk Map.* https://github.com/cosai-oasis/secure-ai-tooling
[^9]: NIST. *Security and Privacy Controls for Information Systems and Organizations, SP 800-53 Rev. 5.* https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
[^10]: CoSAI WS4. RFC-205, *RFC: Define Decommissioning as an ADLC Phase and CoSAI Risk Map Stage.* Merged in #214, 2026-11-18. https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/blob/main/RFCs/RFC-205.md
[^11]: CoSAI WS4. *RFC: Agent Behavioral Monitoring as a CoSAI Risk Map control.* https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/195
[^12]: CoSAI WS4. *Taxonomy for framing and scoping ADLC during security assessments.* https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/130
[^13]: CoSAI WS4. *Candidate conformance cases for section 7.4* (RFC-189), revision 4f63db4. https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/tree/4f63db4f33ead48909efe898ebe8ba8f8c665f38/conformance/RFC-189
[^15]: CoSAI Workstream 2. *AI Shared Responsibility Framework*, May 2026. https://www.coalitionforsecureai.org/wp-content/uploads/2026/05/CoSAI-Shared-Responsibility-Framework.pdf
[^16]: Meta. *Agents Rule of Two: A Practical Approach to AI Agent Security*, 31 October 2025. https://ai.meta.com/blog/practical-ai-agent-security/
[^17]: Willison, Simon. *The lethal trifecta for AI agents: private data, untrusted content, and external communication*, 16 June 2025. https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
[^18]: CoSAI WS4. *Agent Containment: From Sandboxing to Bounded Authority.* Working draft, revision bc06a60. https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/blob/bc06a60f9506d8f08668d8bd54502286ea350678/whitepapers/agent-containment.md
[^19]: CoSAI. *Control: Fail-Closed Agent Authorization.* Proposed Risk Map control, secure-ai-tooling issue #603, 19 October 2026. https://github.com/cosai-oasis/secure-ai-tooling/issues/603
[^20]: Paz, Nir, Mike Beiter, and Yu-Cheng Liang (NVIDIA). *ODIS - Open Delegation & Identity Standard*, unapproved contributor draft (no OASIS or CoSAI approval status), section 3 (revision 5ccbee6). https://github.com/cosai-oasis/ws4-odis/blob/5ccbee6f8f13ee88474cc908ddb23b82d2a59a02/RFCs/ODIS.md#3-architectural-model--the-three-layers
[^21]: Lisichkin, Dan (Pillar Security). *My Agentic Trust Issues: From Prompt Injection to Supply-Chain Compromise on gemini-cli*, 5 May 2026. https://www.pillar.security/blog/my-agentic-trust-issues-from-prompt-injection-to-supply-chain-compromise-on-gemini-cli
[^22]: NIST. *A Zero Trust Architecture Model for Access Control in Cloud-Native Applications in Multi-Cloud Environments, SP 800-207A.* https://csrc.nist.gov/pubs/sp/800/207/a/final
[^23]: IETF. *OAuth 2.0 Token Exchange, RFC 8693.* https://www.rfc-editor.org/info/rfc8693/
[^24]: OpenAI. *OpenAI – Hugging Face Incident Technical Report*, 26 August 2026. https://cdn.openai.com/pdf/67869394-cb91-4c12-888c-5cbd85c7814c/OpenAI-Hugging-Face%20Incident-Technical-Report.pdf
[^25]: CoSAI WS1. *AIMM: Artifact Integrity Maturity Model for AI/ML Supply Chain Trust and Provenance*, 7 September 2026. https://github.com/cosai-oasis/ws1-supply-chain/blob/main/whitepapers/aimm-artifact-integrity-maturity-model.md
[^26]: CoSAI WS1. *Signing ML Artifacts: Building towards tamper-proof ML metadata records*, 29 September 2025. https://github.com/cosai-oasis/ws1-supply-chain/blob/main/whitepapers/signing-ml-artifacts.md
[^27]: NIST. *Cybersecurity Supply Chain Risk Management Practices for Systems and Organizations, SP 800-161 Rev. 1 Update 1.* https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final

---

## 9. Contributors and acknowledgements

**Workstream leads**

- Sarah Novotny
- Ian Molloy, IBM
- Raghu Yeluri, Intel
- Alex Polyakov, Adversa AI

**Editors**

- Emrick Donadei, Google
- Courtenay Ngo, Microsoft

**ADLC Special Interest Group (SIG) leads**

- Emrick Donadei, Google
- Courtenay Ngo, Microsoft
- Matthew Gladney, NVIDIA
- Emeritus: Parul Singh, Red Hat, who wrote the scope document and the working analysis this paper is drawn from

**Contributors**

Participants in the lifecycle work from which this paper is drawn, listed alphabetically by surname. Credit here is for participation in the discussions and reviews that produced this paper.

- Jamilu Abdullahi
- Salim Afiune Maya
- Sanjeev Agarwal
- Justin Albrethsen
- Jennings Aske, SailPoint
- Doyin Awofodu
- Kevin Calloway
- John Cavanaugh
- Brett Connor, Cisco
- Sankalp Gilda
- Kathleen Goeschel, Red Hat
- Yassine Ilmi
- Jason Keirstead
- Navneet Keshav, Lenovo
- David LaBianca, Google
- Valdez Ladd
- Jeff Leva, AI Identity
- Chooi Low
- Victor Lu
- Mike McPhee
- Alan Messer
- Dmytro Negodiuk, Negodiuk LLC
- Nicolai Nielsen, Thomson Reuters
- Karttik Panda
- Swapnil Pawar, Apex Fintech Solutions
- Tymofii Pidlisnyi, Agent Passport System
- David Pierce
- Susmitha Pillarisetty
- Rithikha Rajamohan
- J.R. Rao
- Caroline Rocha
- Daniel Rohrer, NVIDIA
- Raymond Sheh
- Xiaokui Shu
- Imran Siddique, Microsoft
- Kapil Singh
- Akila Srinivasan
- Bill Stout
- Arthit Suriyawongkul, ADAPT Centre, Trinity College Dublin
- Harish Thanneer
- Sebastian Wu

**Program management**

- Claudia Rauch, OASIS

---

## Appendix A. Gate summary

| # | Phase | Gate |
|---|---|---|
| 1 | Scoping and design | Design record approved by the accountable owner before procurement: goals and escalation paths, autonomy bounds, blast radius, data classification, identity and delegation model, containment posture, human-approval conditions, and a versioned threat model with an owner, a verifying gate, and evidence named for each control requirement |
| 2 | Supply chain | Every component inventoried with an owner, its provenance verified or the gap recorded with compensating controls, and an assigned trust tier |
| 3 | Development | Policy surface under change control at parity with code |
| 4 | Admission and deployment | Identity bound, prerequisites verified, baseline recorded. Unmet prerequisites block deployment |
| 5 | Runtime | Continuous enforcement, evidence, and demonstrated intervention capability. A halted instance resumes only on a recorded approval and passing admission checks |
| 6 | Reflection and knowledge consolidation | Nothing becomes durable without provenance and a policy check made outside the proposing context. Everything derived from a source can be traced and purged |
| 7 | Maintenance | No organization-initiated change to the policy surface or a prerequisite reaches production without regression testing, re-baselining, and renewed approval. Upstream changes or accumulated memory detected in production block continued operation past the response window until re-baselining and renewed approval pass |
| 8 | Decommissioning | Teardown evidenced, not asserted; terminal state and its effective time published once exit conditions verify (unresolved cases stay `pending`) |

---

## Appendix B. Abbreviations

| Short name | Meaning |
|---|---|
| CIS | Center for Internet Security |
| IETF | Internet Engineering Task Force |
| ISO/IEC | International Organization for Standardization and the International Electrotechnical Commission |
| JWT | JSON Web Token |
| LLM | Large language model |
| NIST | National Institute of Standards and Technology |
| OWASP | Open Worldwide Application Security Project |
| RFC | Request for Comments |
| SAMM | Software Assurance Maturity Model |
| SP | Special Publication |
| SPIFFE | Secure Production Identity Framework for Everyone |
| SSDF | Secure Software Development Framework |

---

## Appendix C. CoSAI focus, AI usage guidelines, disclaimer, copyright

### CoSAI Focus

CoSAI is an OASIS Open Project, bringing together an open ecosystem of AI and security experts from industry-leading organizations. The project is dedicated to sharing best practices for secure AI deployment and collaborating on AI security research and product development. The scope of CoSAI is specifically focused on the secure building, integration, deployment, and operation of AI systems, with an emphasis on mitigating security risks unique to AI technologies. Other aspects of Trustworthy AI are deemed important but beyond the scope of the project including, ethics, fairness, explainability, bias detection, safety, consumer privacy, misinformation, hallucinations, deep fakes, or content safety concerns like hateful or abusive content, malware, or phishing generation. By concentrating on developing robust measures, best practices, and guidelines to safeguard AI systems against unauthorized access, tampering, or misuse, CoSAI aims to contribute to the responsible development and deployment of resilient, secure AI technologies.

### Guidelines on usage of more advanced AI systems (e.g. large language models (LLMs), multi-modal language models, etc.) for drafting documents for OASIS CoSAI

tl;dr: CoSAI contributions are actions performed by humans, who are responsible for the content of those contributions, based on their signed OASIS iCLA (and eCLA, if applicable). \[Each contributor must confirm whether they are entitled to donate that material under the applicable open source license; OASIS and the CoSAI Project do not separately confirm that.\] Each contributor is responsible for ensuring that all contributions comply with these AI use guidelines, including disclosure of any use of AI in contributions.

- Selection of AI systems: CoSAI recommends the use of reputable AI systems (lowering the risk of inadvertently incorporating infringing material).
- Model constraints: Currently, CoSAI or OASIS are not required to have a contract or financial agreement for using AI systems from specific vendors. However, CoSAI editors should consider employing varying tools to avoid potential fairness concerns among vendors.
- IP infringement: It is the responsibility of the individual who subscribes/prompts and receives a response from an AI system to confirm they have the right to repost and donate the content to OASIS under our rules.
- Transparency: CoSAI's goal will be to maintain transparency throughout the process by documenting substantial use of AI systems whenever possible (e.g., the prompts and the AI system used), and to ensure that all content, regardless of production by human or AI systems, was reviewed and edited by human experts. This helps build trust in the standards development process and ensures accountability.
- Human-edited content and quality control: CoSAI mandates human-reviewed or -edited results for any final outputs. A robust quality control process should be in place, involving careful review of the generated content for accuracy, relevance, and alignment with CoSAI's goals and principles. Human experts should scrutinize the output of AI systems to identify any errors, inconsistencies, or potential biases.
- Iterative refinement: The use of AI systems in drafting standards should be seen as an iterative process, with the generated content serving as a starting point for further refinement and improvement by human experts. Multiple rounds of review and editing may be necessary to ensure the final standards meet the required quality and reliability thresholds.

### Disclaimer

The views represented in this paper do not necessarily represent the views of all CoSAI members, including reviewers and their organizations.

### Copyright Notice

Copyright © OASIS Open 2026. All Rights Reserved. This document has been produced under the process and license terms stated in the OASIS Open Project rules: https://www.oasis-open.org/policies-guidelines/open-projects-process.

This document and translations of it may be copied and furnished to others, and derivative works that comment on or otherwise explain it or assist in its implementation may be prepared, copied, published, and distributed, in whole or in part, without restriction of any kind, provided that the above copyright notice and this section are included on all such copies and derivative works. The limited permissions granted above are perpetual and will not be revoked by OASIS or its successors or assigns. This document and the information contained herein is provided on an "AS IS" basis and OASIS DISCLAIMS ALL WARRANTIES, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTY THAT THE USE OF THE INFORMATION HEREIN WILL NOT INFRINGE ANY OWNERSHIP RIGHTS OR ANY IMPLIED WARRANTIES OF MERCHANTABILITY OR FITNESS FOR A PARTICULAR PURPOSE. OASIS AND ITS MEMBERS WILL NOT BE LIABLE FOR ANY DIRECT, INDIRECT, SPECIAL OR CONSEQUENTIAL DAMAGES ARISING OUT OF ANY USE OF THIS DOCUMENT OR ANY PART THEREOF. The name "OASIS" is a trademark of OASIS, the owner and developer of this document, and should be used only to refer to the organization and its official outputs. OASIS welcomes reference to, and implementation and use of, documents, while reserving the right to enforce its marks against misleading uses. Please see https://www.oasis-open.org/policies-guidelines/trademark/ for above guidance.

This is a Non-Standards Track Work Product. The patent provisions of the OASIS IPR Policy do not apply.
