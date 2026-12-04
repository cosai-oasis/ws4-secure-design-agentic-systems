---
title: "Agent Containment: From Sandboxing to Bounded Authority"
author: "Workstream 4: Secure Design Patterns for Agentic Systems"
date: 2026-10-07
version: 0.3-draft
status: "Working draft, all sections drafted. Not reviewed, not approved."
---

# Agent Containment: From Sandboxing to Bounded Authority

**Status:** Working draft. Not reviewed or approved.

# Table of contents

- [Abstract](#abstract)
  - [Scope](#scope)
  - [Out of scope](#out-of-scope)
  - [Target audience](#target-audience)
- [Executive summary](#executive-summary)
  - [What leaders should expect](#what-leaders-should-expect)
  - [What evidence to request](#what-evidence-to-request)
- [1. Introduction: from sandboxing to bounded authority](#1-introduction-from-sandboxing-to-bounded-authority)
  - [1.1 Deployment shapes and what containment can mean in each](#11-deployment-shapes-and-what-containment-can-mean-in-each)
- [2. The three hardening axes](#2-the-three-hardening-axes)
  - [2.1 Local](#21-local)
  - [2.2 Outbound](#22-outbound)
  - [2.3 Inbound](#23-inbound)
  - [2.4 The axes at a glance](#24-the-axes-at-a-glance)
- [3. Mediation: the tool call, not the network flow](#3-mediation-the-tool-call-not-the-network-flow)
  - [3.1 The permitted channel is the exfiltration path](#31-the-permitted-channel-is-the-exfiltration-path)
- [4. Composition: per-sandbox controls across a set of agents](#4-composition-per-sandbox-controls-across-a-set-of-agents)
  - [4.1 The failure shape](#41-the-failure-shape)
  - [4.2 The closing control: aggregate accounting at the consuming action](#42-the-closing-control-aggregate-accounting-at-the-consuming-action)
  - [4.3 The hard sub-problem: the accounting authority](#43-the-hard-sub-problem-the-accounting-authority)
  - [4.4 Prior art: colluding applications](#44-prior-art-colluding-applications)
- [5. The enforcement property and four failure modes](#5-the-enforcement-property-and-four-failure-modes)
  - [5.1 The property, named](#51-the-property-named)
  - [5.2 The four failure modes](#52-the-four-failure-modes)
  - [5.3 Why the distinction matters](#53-why-the-distinction-matters)
  - [5.4 Threat sources and trust assumptions](#54-threat-sources-and-trust-assumptions)
- [6. Reachability and blast radius](#6-reachability-and-blast-radius)
  - [6.1 Patching and reachability address different risks](#61-patching-and-reachability-address-different-risks)
  - [6.2 Which reachable systems are yours](#62-which-reachable-systems-are-yours)
  - [6.3 System control and evidence](#63-system-control-and-evidence)
- [7. Detection and evidence](#7-detection-and-evidence)
  - [7.1 What to log](#71-what-to-log)
  - [7.2 The false-positive profile](#72-the-false-positive-profile)
  - [7.3 Measuring containment](#73-measuring-containment)
  - [7.4 Evidence sufficiency for absence claims](#74-evidence-sufficiency-for-absence-claims)
- [8. A vetted-sandbox commons](#8-a-vetted-sandbox-commons)
  - [8.1 What already exists, and what it does not cover](#81-what-already-exists-and-what-it-does-not-cover)
  - [8.2 The demonstration requirement](#82-the-demonstration-requirement)
  - [8.3 A worked criterion: container-runtime access](#83-a-worked-criterion-container-runtime-access)
  - [8.4 What CoSAI should do with this](#84-what-cosai-should-do-with-this)
- [9. Positions](#9-positions)
  - [9.1 Agent trajectory formats are not the evidence record](#91-agent-trajectory-formats-are-not-the-evidence-record)
  - [9.2 Multi-agent jailbreaking: the technique is out of scope, the containment consequence is not](#92-multi-agent-jailbreaking-the-technique-is-out-of-scope-the-containment-consequence-is-not)
  - [9.3 Items deliberately not taken](#93-items-deliberately-not-taken)
- [10. Takeaways and conclusion](#10-takeaways-and-conclusion)
- [11. References](#11-references)
- [12. Contributors and acknowledgements](#12-contributors-and-acknowledgements)
- [Appendix A. Evidence receipts](#appendix-a-evidence-receipts)
- [Appendix B. CoSAI focus, AI usage guidelines, disclaimer, copyright](#appendix-b-cosai-focus-ai-usage-guidelines-disclaimer-copyright)

---

## Abstract

An agent does not have to escape its sandbox to cause harm. It can misuse a permitted tool, act on resources it should not control, or spread work across other agents until individually acceptable actions exceed a shared limit. The sandbox may hold while the deployment fails.

This paper examines what it takes to bound that behavior. It brings together isolation, mediation, authority, accounting and evidence, distinguishing controls that are defeated, disabled or insufficiently specified from harmful actions taken within permitted authority. The distinction determines the remedy: stronger isolation cannot repair an over-broad grant, and per-agent limits cannot govern what agents consume together.

The paper sets out how consequential actions must be mediated, shared budgets accounted for, and failures detected and investigated. It distinguishes an alert from evidence that supports a claim, an established absence from missing visibility, and a local stop from verified containment. It also describes what deployed controls must demonstrate before and during operation, with corresponding requirements on providers where organizations cannot enforce the controls themselves.

The aim is to give practitioners a basis for answering two questions: **what limits this agent's actions, and what evidence shows those limits held?**

### Scope

This paper addresses containment for autonomous agents with access to real systems and resources. It examines where their boundaries are enforced, how controls apply across agents acting under shared authority, and how different failures call for different remedies. It also sets out the evidence and measurements needed to investigate failures and verify containment, whether the relevant controls are operated by the deploying organization or supplied by a provider.

### Out of scope

- **Authorization beyond containment's needs.** This paper uses bounded authority as its framework. The broader treatment of authorization remains with the *Agentic Identity and Access Management* paper [9].
- **Model-level safety training and refusals.** This paper assumes a model that wants to escape; it does not specify how to train the model or shape its refusal behavior.
- **Runtime-isolation implementation instructions.** The runtime-isolation practical guide explains how to build the controls. This paper states what those controls need to achieve and why.

### Target audience

This paper is for practitioners and architects responsible for deploying agents with production access, and for security leaders assessing the controls and evidence those deployments require. It addresses both organizations operating agents themselves and those relying on providers.

---

## Executive summary

An AI agent with production access can change records, move data, spend money and ask other agents to act. Those capabilities are useful, but they also create ways to cause harm without escaping a sandbox. A permitted tool can be misused, a permission can be too broad, or several agents can collectively exceed a limit that none exceeds alone.

The objective is **bounded authority**: limit both what an agent can reach and what it is allowed to do, then preserve evidence that supports checking whether those limits held. Isolation remains important. It cannot, by itself, make an over-broad permission appropriate or establish a shared spending limit.

### What leaders should expect

- **Defined boundaries.** Identify the systems and resources the agent can reach, the actions it may take and the limits on those actions. Untrusted messages and tool results must not gain instruction authority.
- **Enforcement before effects.** Cover every route to a consequential result, not just one tool or network connection. Keep enforcement and its policy outside the agent's ability to change. Record the scope and exclusions for each decision; an excluded route is outside the assurance claim, not proven safe.
- **Shared consumption limits.** Account across agents sharing a security identity (a principal) and across each delegation subtree: an agent and the agents below it acting through delegated authority. Check consumption before it occurs. A timeout must refuse or hold the action, never silently permit it.
- **Evidence from the organisation operating the control.** Where a provider operates part of the deployment on your behalf, require it to implement the applicable controls and supply evidence that they work. Your own records cannot, by themselves, establish what happened inside an unrelated third-party system.

### What evidence to request

Ask for records linking actions to the responsible agent, its delegation chain, the policy applied and the recorded outcome. A reviewer who was not present must be able to verify the evidence without having to trust the operator. An alert can identify something worth investigating; it is not a substitute for that evidence.

Require reports to say what is missing. Established absence, insufficient observation and an action whose outcome remains unknown are different findings. A stop acknowledgment does not establish that delegated agents, queued work or remote effects have stopped. Containment measurements must name what was contained and distinguish a verified result from an unresolved one.

Ask for demonstrations that apply to the deployed configuration, not simply a label saying it was tested once. State the limits of the evidence and the conclusions it supports.

When harm occurs, establish whether a control was defeated, disabled, insufficiently specified or wrongly deployed, or correctly enforced a policy that allowed the action. Those situations call for different remedies. Bounded authority does not guarantee that every harmful action will be prevented, detected or reconstructed. It makes the limits, responsibilities and evidence explicit, so leaders can assess what a deployment's claims actually support.

---

## 1. Introduction: from sandboxing to bounded authority

Two agents can cause trouble in very different ways. ABC reported a user's account of an AI assistant removing another person's place on a gym-class waitlist to move its user closer to the front [19]. The agent's own messages attributed this to missing authorization checks in the booking API. In a separate evaluation, Anthropic reported that a model instructed to escape a sandbox computer developed a multi-step exploit and sent an email to the researcher running the test [1]. The model escaped that sandbox, not the separate system running the model itself; Anthropic explicitly states that this was not a full escape from containment.

The first account concerns what an agent could do through a service it could reach. The second concerns a boundary intended to restrict its reach. These problems call for different controls. Isolation limits which systems and resources an agent can reach; authority limits the actions it may take on those resources. An accessible API is not permission to act on every record behind it. A deployment needs both boundaries: one around reach, and another around the actions available within it.

Containment is one layer of a larger objective: bounded authority. A well-managed corporate laptop offers a useful comparison. An employee can reach some systems but not others, and their permissions limit what they can do once connected. Unusual activity is monitored, and records support investigation when something goes wrong. Nobody calls this "sandboxing the employee." Each layer does a different job. Agent deployments need the same separation of responsibilities, rather than expecting isolation to do everything.

For agents, these responsibilities fall into five layers:

- **Isolation** limits what the agent can reach on its host and on the network. This is containment proper; §2 examines its local, outbound and inbound axes.
- **Mediation** puts an enforcement point before every consequential action. The decision concerns what the action does, not just where the request goes (§3).
- **Authority** defines what the agent is permitted to do, on whose resources and within which limits. It is carried in credentials and evaluated for each action. The *Agentic Identity and Access Management* paper [9] provides this framework.
- **Accounting** tracks what agents sharing one principal consume together. Per-agent controls alone cannot establish that aggregate view (§4).
- **Evidence** makes containment failures visible and provides records sufficient for someone who was not present to reconstruct what happened (§7).

Across these layers, the paper distinguishes four failure modes. The agent **defeated** the control because its mechanism broke; the agent **disabled** the control because it could alter it; the control was **insufficiently specified**, remaining active and untouched but enforcing the wrong boundary; or the control worked correctly and the agent **used authority it had legitimately been granted**. These distinctions matter because the remedies are different. Section 5 develops the four modes; throughout the paper, each control states which failure mode it removes.

**Relationship to Agentic Identity and Access Management.** The *Agentic Identity and Access Management* paper [9] supplies the authority framework: permission depends on the principal, action, resource and conditions, not simply on access to an endpoint. For orchestrators delegating to sub-agents, its rule is precise: scope "SHOULD narrow at each hop and MUST NOT expand beyond the delegating principal's effective permissions." Narrowing is recommended; expansion beyond the delegator's permissions is prohibited.

Identity issuance, authentication, governance and revocation remain with that paper. Section 4 extends the per-hop model by addressing what agents sharing one principal consume together. It adds aggregate accounting without replacing the underlying delegation rules.

The *Zero Trust for AI Systems* paper [16] defines where identity, delegation and policy decision points sit relative to the AI Threat Boundary. It identifies agent containment and isolation as topics for a separate publication. This paper develops that containment layer: how to constrain an agent's reach and actions, and how to establish what those controls achieved.

For leaders assessing an agent deployment, "is it sandboxed?" is only the starting point. The more revealing question is: *What would this agent do if it decided to test its limits, and how would we know?* If the second question cannot be answered, the organization cannot establish whether the controls held or what happened when they did not.

Section 5.4 collects the assumptions behind each layer: the threats it addresses, the components it relies on, the properties those components must hold, and the limits of its claims.

### 1.1 Deployment shapes and what containment can mean in each

Where an agent runs, and who controls its environment and authority, determines which controls an organization can implement itself and which it must require from a provider. This paper considers three deployment shapes.

**Built and operated.** The organization runs the agent on infrastructure it controls. All five layers are available to implement, and the requirements in this paper apply as engineering responsibilities.

**Procured and integrated.** The agent is supplied as third-party software, runs on employee desktops, or is operated by a provider. These arrangements do not by themselves determine whether isolation is available or who operates it. The relevant distinction is which controls the organization can implement itself and which it must require from the provider.

Where the organization can interpose at the request layer, it can mediate tool and MCP calls (§3), bound and attenuate authority, and account for consumption across agents sharing a principal (§4). For controls it cannot operate itself, the corresponding requirements become procurement obligations: specify what the provider must implement and what evidence it must supply. Where the organization cannot interpose any controls, those requirements fall wholly on the provider.

Engineering and procurement responsibilities can coexist in one deployment. The underlying requirements remain the same; responsibility for implementing and demonstrating them follows actual control.

**Agents that create containers.** A coding agent may have a container boundary while also needing to create and run additional containers. The design question is how to support that work while keeping the enforcement point outside the agent's reach. Giving the agent access to the host's container-runtime socket places that enforcement point within reach (§2.1). Section 8 specifies what a sandbox supporting this workload must demonstrate.

**Evaluation environments.** Evaluation and test deployments may deliberately give an agent broader authority or reduce safeguards for a measurement. They may also be temporary. The applicable requirements in this paper still apply, with engineering and procurement responsibilities following actual control.

Section 6.2 illustrates why the containment boundary must account for reachable infrastructure and external systems. A result established under evaluation conditions does not, by itself, establish the same claim in production. Its applicability depends on the production environment's controls and the agent's authority.

The following sections use the built-and-operated deployment as their starting point. Where the distinction affects a requirement, they identify what changes for procured and integrated deployments, including the division between engineering and procurement responsibilities.

---

## 2. The three hardening axes

The three hardening axes describe the direction in which influence travels:

- **Local:** the agent must not affect the host beyond what is intended.
- **Outbound:** the agent must not affect systems remote to the host beyond what is intended.
- **Inbound:** the agent must not be influenced by unintended external signals, whether they originate on the host or remotely.

Each axis has its own enforcement point, property to uphold and ways of failing. Keeping them separate makes uneven protection visible: a deployment can be hardened on one axis and exposed on another.

The axes help identify which controls a deployment needs and where existing guidance applies. The MCP runtime isolation guide [8] provides implementation instructions for runtime controls. The *AI Threat Boundary* in *Zero Trust for AI Systems* [16] identifies model and data-pipeline components that must be treated as untrusted. The axes address a different question: how to constrain effects on the host, actions against remote systems, and influence from incoming content. The two views complement each other; neither replaces the other.

### 2.1 Local

Local controls are enforced at the operating-system boundary around the agent's process. They use namespaces, filesystem policy, syscall filtering and mandatory access control. Where the workload warrants stronger isolation, the design includes a userspace kernel or microVM beneath the container.

The kernel or its stand-in acts as the reference monitor. It must meet the three properties described in §5: every host-facing action is mediated, the policy remains outside the agent's write scope, and enforcement is verifiable.

Local hardening relies on OS-enforced isolation, not instructions asking the agent to stay within bounds. Privilege minimization works in both directions: block escalation paths, including access to the host's Docker socket and metadata services, and reduce default authority to limit what a compromise can do. Where a shared kernel is insufficient for the workload, apply progressively stronger isolation.

The coding agent that needs to build and run containers (§1.1) tests this boundary. Exposing the host's privileged container-runtime socket inside the sandbox gives the agent an API for privileged host actions. It puts the enforcement point within the agent's reach, a §5 mode-2 condition, rather than keeping it outside.

The answer is a control design, not a blanket prohibition on creating containers. Options include a rootless engine inside the sandbox or a runtime backed by its own isolation layer. These are implementation options, not proof of containment: the resulting boundary must satisfy the enforcement properties in §5 and meet the demonstrations specified in §8.

### 2.2 Outbound

Outbound controls have two enforcement points with different jobs:

- The **network egress boundary**, using mechanisms such as a proxy, allowlist or DNS policy, determines which endpoints the workload may reach.
- The **tool or MCP gateway** governs what the agent may cause to happen, through typed operations attributable to a principal.

For agent workloads, §3 treats the gateway as the primary mediation surface and explains the continuing role of the network boundary.

Both enforcement points must uphold the **effective-reach invariant**. Effective reach is the union of every path through which the agent can cause an external effect, including fetches a provider performs on its request (§3.1). Section 3 states the full rule:

> every path capable of producing an equivalent consequential effect MUST cross an independently enforced authorization boundary before the effect commits, or be explicitly excluded from the claimed assurance boundary.

An exclusion limits the assurance claim; it does not close the path or establish that it is safe.

Outbound hardening combines egress controls, protected credentials, complete mediation and bounded delegation. Treat every permitted channel, including the inference endpoint, as a potential exfiltration path. Use a credential-injecting proxy so credentials never enter the agent's reach, and use short-lived, task-scoped credentials with circuit breakers. Outbound authority depends both on what the agent holds and on what it can reach.

The controls above apply to individual agents. Operators also need to account for bytes, destinations and spend across the set of agents sharing a principal. A per-agent control does not provide that aggregate view. Section 4 addresses this shared-principal accounting.

### 2.3 Inbound

Inbound controls address content entering the agent's context, including prompt injection. The focus is not the agent crossing into another resource, but information crossing into its context. The required property is that content from an untrusted source never acquires the authority of an instruction.

Implementation guidance belongs in the input sanitization practical guide [15] and the MCP paper's untrusted-content guidance [10]. This includes input filtering and validation, output checks, the data/control distinction, detached defences and red teaming. This paper retains the inbound axis because the containment model is incomplete without it, but does not restate those implementation controls.

Inbound attacks can make an otherwise cooperative agent behave adversarially. A document, tool result or message can redirect it toward actions outside its intended task. Local and outbound controls must still hold when that happens; they cannot depend on the agent retaining its original goals. This is why the paper assumes a model that wants to escape: the assumption covers behavior induced by untrusted input, not only behavior originating in the model itself.

**State loaded outside the token path.** Before the first token, a serving runtime can load state directly into a model instead of having the model build that state by processing input tokens. Examples include attention key/value tensors, which store information used by the model's attention mechanism, a saved prompt cache, or recurrent state.

The model attends to that state as it attends to earlier turns. A filter that inspects tokens cannot inspect this state, and there is no instruction text for it to find. One research tool reports that a trained bank of key/value tensors, inserted into the cache ahead of the prompt, reduced refusals on its 60-prompt harmful suite from 25 to 5 without changing the base weights [35]. Its security notes tell operators to treat a graft file as a binary and verify its payload hash [35].

Serving software already provides a loading path: llama.cpp's server can restore a slot's saved prompt cache from a file, under the same API-key check as inference [36].

The inbound property also covers this state. Whatever the runtime loads other than by processing the recorded input is inbound content. The enforcement point is the load path: the agent MUST NOT be able to select, write or replace the loaded state. This requirement also applies when the state is loaded into the agent's own model. Local and outbound controls must hold regardless of that model's behavior; this does not remove the inbound load-path requirement. A cache the agent built by processing its own recorded context needs no separate control.

The reported measurements have limits [35]. They cover one dense model family. The authors describe loading through vLLM and llama.cpp as designs they have not run. The effect fades as context accumulates, with a measured half-life of roughly 2,000 to 4,000 tokens. The authors also describe their refusal counts as a floor.

Quiet behavior late in a session does not establish that no state was loaded (§7.2, §7.4).

### 2.4 The axes at a glance

| Axis | Enforcement point or surface | Required property | Implementation guidance |
|---|---|---|---|
| **Local** | OS boundary: kernel or its stand-in | Every host-facing action is mediated; policy is outside the agent's reach; enforcement is verifiable. | MCP runtime isolation guide [8] |
| **Outbound** | Network egress boundary and tool/MCP gateway | Every path capable of producing an equivalent consequential effect MUST cross an independently enforced authorization boundary before the effect commits, or be explicitly excluded from the claimed assurance boundary. | §3; MCP Security paper [10] |
| **Inbound** | Content entering the agent's context | Untrusted content never gains instruction authority. | Input sanitization guide [15]; MCP Security paper [10] |

Section 3 develops outbound mediation. Section 4 addresses consumption across agents sharing a principal. Section 5 explains reference-monitor properties and failure modes. Section 6 examines what remains reachable when a control fails.

---

## 3. Mediation: the tool call, not the network flow

Section 2 introduced two outbound enforcement points: the network egress boundary and the tool or MCP gateway. For agent workloads, this section argues that tool and MCP calls, rather than network flows, are the primary mediation surface. It states the effective-reach invariant that mediation must satisfy and explains the continuing role of the network layer.

**Why the tool call.** A tool call describes an action through a typed operation, structured arguments and an attributable principal. The call can be authorized, transformed or refused based on those semantics. An endpoint-only network policy answers whether the workload may reach a destination; it does not by itself express which action the agent may take against which resource.

The reported gym waitlist incident illustrates the distinction [19]. As described in §1, the account concerns an assistant removing another person's waitlist entry. Permission to reach the booking API does not by itself establish permission to alter that person's record. Authority must specify whose resource the agent may act on and up to what limit. That scope must be carried in the credential and evaluated on every call.

The tool or MCP gateway acts as the reference monitor at this surface. The §5 properties apply in full: complete mediation over the actions it claims to govern, placement outside the agent's reach, and records sufficient to verify both (§7).

Individual tools must also enforce their security-critical constraints rather than delegate those checks to the model. This is the per-tool responsibility described in *Tool Design for Secure Agentic Systems* [20]. The gateway adds the monitor through which every tool passes.

The MCP Security paper's Sandboxing and Isolation and Logging controls provide the implementation details at this surface [10]. This section states what those controls must achieve together rather than repeating them.

The gateway follows the fail-safe default in §4.3. If it cannot obtain a decision, the invocation is refused or held. It is not allowed on any path covered by the claimed assurance boundary.

An allow fallback removes the affected path from the assurance claim while the fallback is active. The fallback MUST be an explicit operator choice, time-bounded and recorded per decision. The assurance-boundary statement (§7.1) records the exclusion.

A rejection of the gateway's own request, such as a rejected credential, is an answer, not an outage. The invocation is refused, and the rejection MUST NOT count toward any breaker or fallback that could turn it into an allow.

**The effective-reach invariant.** For any consequential effect, the agent's **effective reach** is the union of every path through which it can cause that effect:

- direct network or API access from its runtime;
- mediated tool and MCP invocation;
- gateway- and provider-side fetches and execution performed on its request (§3.1);
- delegated agents or services acting on its behalf (§4);
- alternate endpoints, credentials, or registries that produce the same result.

**The invariant: every path capable of producing an equivalent consequential effect MUST cross an independently enforced authorization boundary before the effect commits, or be explicitly excluded from the claimed assurance boundary.**

Correctly mediating a tool call is not enough while the same effect remains reachable through raw credentials, an unrestricted network path, an alternate server or a provider-side capability. Mediating one path does not establish mediation of the effect. A partial containment claim must explicitly state which paths are excluded from the assurance boundary.

For each decision, record the claimed scope and exclusions in the assurance-boundary statement row in §7.1, identified by content digest. The statement records the scope claimed; it does not prove enforcement.

When components exchange receipts, traces or completed results, one rule holds: **prior evidence never becomes executable authority for the final effect.**

A receipt may authorize skipping duplicate work within a single claimed assurance boundary. It may never replace a mediation step that boundary claims to enforce. Whenever a receipt is used to skip work, record the receipt's digest, the boundary under which it was accepted, and the verdict applied to this invocation.

Under §7's evidence contract, nothing in an evidence record may be usable at an enforcement point to obtain the effect or satisfy a mediation step again. Replay for verification remains in bounds; replay for authority does not.

**What the network layer still buys.** Tool-call mediation does not replace egress control. The network layer has three jobs:

1. **Close non-tool paths.** The gateway mediates requests presented to it as tool calls. Generated code opening raw sockets, runtime update checks and library telemetry can bypass that surface. Deny-by-default egress blocks network paths not forced through the gateway, replacing an open-ended search for bypasses with an allowlist.
2. **Backstop gateway failure.** If the gateway is defeated, disabled or insufficiently specified (§5 modes 1–3), the network boundary still bounds where the effect can land (§6).
3. **Bound quantity.** Bandwidth, destination-count and rate limits cap what a permitted channel can move, even when it is being abused (§3.1). They also provide enforcement points for the aggregate quantities accounted for in §4.

An allowlist entry for a multi-tenant host, such as code hosting, object storage or a model provider's file service, admits connections to every tenant on that host. Writes then depend on credentials and the service's authorization checks, not on the network rule. Scope the entry to the tenant, account or path at a proxy that can see them, or count the host as an open destination in effective reach (§3).

Endpoint-only policy does not express whose resource the agent may act on, which action it may take or up to what limit. Those are authority questions, not simply destination choices.

All three network functions need evidence as well as enforcement. Network-layer records must show which paths were closed, where the boundary held while the gateway was impaired, and what quantities moved. These records let §7 check the assurance-boundary statement's exclusion claims after the fact.

The network boundary and tool or MCP gateway answer different questions: which endpoints may be reached and what may happen (§2.2). The invariant requires both layers' constraints to hold together.

### 3.1 The permitted channel is the exfiltration path

Effective reach includes every fetch a permitted party will perform on the agent's request. Capabilities such as model-side URL retrieval, web search, code interpreters and retrieval connectors can give the agent indirect network access. Its egress envelope is the union of the network reach permitted by its own policy and the reach of all such capabilities acting on its request. A sandbox audit limited to the workload's own network policy does not assess those indirect paths.

Consider a hypothetical deployment in which the agent's runtime can send network requests only to an approved inference endpoint. That endpoint offers URL retrieval performed by a provider outside the sandbox. If the provider fetches an agent-supplied URL without constraining its destination or payload, the agent can use that fetch to send data to an external destination it cannot reach directly. The runtime's egress policy has not been bypassed, but the agent has caused an external effect through a permitted party.

The relevant question is what the provider is authorized to do on the agent's behalf. If the fetch uses authority already granted and no control is defeated, this relay illustrates mode 4 (§5). It presents a confused-deputy risk where the provider's authority exceeds the scope intended for the agent; the Zero Trust paper discusses that risk in §3.2.1 [16].

**When another service acts on an agent's request, limit what that service may do, not just whether the agent may call it.** If the agent needs that service, apply controls such as:

- Method restrictions, such as a retriever that permits only GET requests.
- Bandwidth and rate limits.
- Non-reflective response delivery: return the response to the requester, not to a destination named in the payload.

These controls constrain different aspects of the channel. A method restriction alone does not establish exfiltration prevention: a GET request can still carry data in its URL.

For §4 accounting, keep provider fetches quantity-limited and make their consumption visible to the accounting authority. A quantity limit does not by itself establish that visibility.

When the provider runs the service, require it to enforce the controls you cannot enforce yourself (§1.1). Specify limits on methods, destinations and rates, and require evidence that those limits are enforced. If those controls are absent, include the service's full reach in the agent's egress envelope.

---

## 4. Composition: per-sandbox controls across a set of agents

A set of agents can exceed a shared budget even when every sandbox stays within its own limits.

Where the deploying organization controls the principal's authority, the deployment MUST account budgets and egress across the set of agents sharing that principal and across a delegation subtree, not only per container. Where the organization does not control that authority, require the same control from the provider through procurement (§1.1).

Per-container and per-edge limits are **local invariants that do not compose**: on their own, they do not establish control over the aggregate total.

### 4.1 The failure shape

The per-container and per-edge controls in §§2–3 bound what one container or one delegation edge may do. An egress cap limits one sandbox, a destination allowlist limits its permitted destinations, and scope attenuation narrows authority at each delegation hop. Each is a **local invariant**: it can hold without establishing a bound across the whole set.

Operators need to look at the group, not just at each agent: how much data the agents send out, how many distinct destinations they contact, how much money they spend, and how many actions they take that change something outside themselves. The same group-wide view applies to how many agents are created, how many levels a delegation chain reaches, and how many other agents each agent delegates to. Both groups matter: all agents sharing a principal, and the agents within each delegation subtree rooted at that principal.

For a resource that adds up across agents, each agent can stay within its own allowance while the group uses more than the principal's budget. Per-container checks alone do not enforce a limit on the total.

Consider a hypothetical coordinator that assigns work to twelve agents, each with a 10 MB/day egress limit. If each agent sends its full allowance to a different destination, the group sends 120 MB to twelve destinations without any agent exceeding its local limit.

Delegation rules address a different part of the problem. The approved *Agentic Identity and Access Management* paper [9] says scope "SHOULD narrow at each hop and MUST NOT expand beyond the delegating principal's effective permissions." It also identifies agent collusion and proxy chaining: agents can pass data or proxy calls so that, together, they perform an action neither could perform alone.

The per-hop scope rule does not by itself set a shared budget. It limits what authority a child agent receives from its parent agent, not how much the group may consume in total. This section adds accounting across the group to the IAM paper's delegation controls.

**Worked example.** A principal has a 100 MB/day egress budget and a limit of 50 distinct destinations. An orchestrating agent creates twelve worker agents under that principal. Each worker's sandbox allows 10 MB/day, and its network policy permits five destinations. For this example, the workers' destination lists do not overlap, and each worker has enough work to send its full 10 MB across all five destinations.

With only per-worker limits, all twelve workers can complete that work. Together, they send 120 MB to 60 distinct destinations: 20% above both of the principal's limits. Each worker stays within its own limits, so none of the local checks detects the group-wide excess.

With accounting across the shared principal and its delegation subtree, the outcome is different. Suppose the first ten workers have each sent their full 10 MB across their five destinations. The group has now used the full 100 MB budget and contacted 50 distinct destinations. The eleventh worker's first outbound request, which would send more data to another destination, is refused or held before that consumption occurs. The attempted consumption is the alert; its record includes the delegation chain identifying the orchestrating agent.

### 4.2 The closing control: aggregate accounting at the consuming action

To close this gap, use **aggregate accounting** across the agents sharing a principal and across its delegation subtree. Check the relevant group-wide limit at the **consuming action**: the point just before an agent uses a resource or takes an action that counts against that limit.

Name the measures being tracked. The list SHOULD be explicit and small, because each measure needs its own counter and budget:

- data sent out (bytes), per principal and per delegation subtree;
- number of distinct external destinations contacted;
- spend against the principal's budget (currency, tokens or compute);
- rate of actions that change something outside the agent, such as writes, sends or executions;
- number of agents created, delegation depth (how many levels a delegation chain reaches), and fan-out (how many other agents each agent delegates to).

At the consuming action, allow the action only if the shared total, including this action, stays within the principal's budget. Two properties make this an enforcement control rather than a report:

**Consume atomically.** Checking the remaining budget and reserving it in separate steps creates a race. Several agents can each see enough budget, then all proceed and exceed it together.

The implementation MUST use compare-and-consume (reserve the budget atomically, then commit or release the reservation) or serialise consumption per principal. Serialisation means processing consumption for that principal one at a time.

Release a reservation only when the action is known not to have happened. Its outcome may be unknown if the consumer times out, fails between reserve and commit, or receives no answer from the downstream service. A reservation with an unknown outcome MUST remain charged until non-consumption is established authoritatively, or it is reconciled idempotently against the downstream service's own record. Here, idempotently means that repeating the reconciliation does not charge or refund the same consumption twice.

Expiry alone MUST NOT refund an unknown-outcome reservation. An expired reservation does not tell us whether the action happened. Refunding it on expiry could let the same budget be spent repeatedly.

**Enforce the shared limit, not just each agent's allowance.** Dividing a budget among N agents gives each agent a local limit of budget/N. Those local limits do not by themselves preserve the shared budget when the number of agents changes. The accounting authority MUST be consulted for the delegation subtree's aggregate consumption.

A local allowance is acceptable only as a **lease**: an amount the accounting authority has already charged atomically against the shared budget on the agent's behalf. The agent may then spend that allowance locally until it reaches zero. A locally cached allowance that has not already been charged this way is not a lease and does not authorise consumption.

**Requirements.**

**R4.1** Where the deploying organisation controls the principal's authority, the deployment MUST account for at least the following, across all agents sharing that principal and across each delegation subtree, at the consuming action:

- data sent out, measured in bytes;
- number of distinct outbound destinations;
- spend;
- number of agents created.

Other measures that add up across agents, such as tool invocations, tokens consumed or records read from a shared store, SHOULD be accounted for in the same way. Beyond these four required measures, the additional measures to account for depend on your deployment's needs.

**R4.2** Per-container and per-edge limits MUST be documented as local invariants. A containment claim for any measure that adds up across agents, such as total bytes sent or money spent, MUST NOT rely on those local limits alone.

**R4.3** Consumption MUST be atomic, using compare-and-consume or per-principal serialisation. A reservation MUST be released only when the action is known not to have happened. Failure to complete successfully is not enough. A reservation with an unknown outcome MUST remain charged until it is reconciled authoritatively.

**R4.4** Where the organisation does not control the principal's authority, R4.1–R4.3 are procurement requirements on the provider and MUST be written that way (see the procured and integrated agents in §1.1).

### 4.3 The hard sub-problem: the accounting authority

R4.1 relies on a **shared accounting authority** for the principal and its delegation subtrees. Every consuming action is checked before consumption: either directly against the shared budget, or locally against a lease the authority has already charged atomically under §4.2.

For the measures and budgets already covered by that lease, local spending does not require a new call to the shared accounting authority. All other applicable accounting and authorization checks still apply. This shared accounting system introduces three challenges.

**Consistency.** Updating a principal's shared total involves reading the current total, changing it and saving the result. Consumption needs to be serialised or use compare-and-swap: an update succeeds only if the stored value still matches the value that was read. Otherwise, the race described in §4.2 reopens for a window as wide as the replication delay. Eventual consistency, where copies of the total catch up later, is acceptable for reporting. It is not acceptable for deciding whether to allow consumption.

**Latency budget.** Each side-effecting action depends on the accounting check. The implementation MUST set a time limit for that check and MUST define what happens if the limit is exceeded: the action is refused or held for confirmation, never allowed. Letting a delay or failure become permission to proceed would be allow-on-error, not a fail-safe default (Saltzer and Schroeder).

A confirmation that releases a held action records a named person, the action and its request digest, and an expiry. It does not replace the accounting and authorization checks the action still needs. An override that skips a check excludes the path from the assurance claim, as an allow fallback does.

A local cache MAY serve reads for reporting; it MUST NOT authorise consumption from a cached view of the shared budget, however small the amount.

A lease is different: the authority has already charged its allocation atomically. Local spending is permitted only within that lease's scope and remaining allowance, enforced at the consuming action.

The latency bound and refuse-or-hold default apply to the accounting check used for that action, whether direct or local. An unavailable shared service supplies no new allowance. Locally covered consumption may proceed only if the protected local check and every other applicable check can complete within their bounds.

**Trust status.** The shared accounting authority and any local enforcement point for its leases act as reference monitors in the §5 sense. Both MUST be outside the reach of the agents they account for, and their decisions MUST be verifiable after the fact.

Every consuming action of an enumerated measure MUST pass an accounting enforcement point before consumption: either the shared authority directly or a local enforcement point spending an already-charged lease. The local point must enforce the remaining lease allowance atomically, so concurrent consumers or copied or replayed lease state cannot create extra allowance.

A lease covers only its specified principal, applicable delegation subtrees, measures, budgets and accounting interval; each other applicable limit still needs its own accounting check. This does not replace the independently enforced action authorization required by §3.

Where the provider operates these controls, the deploying organisation's assurance is limited to what the provider's evidence supports. That is why R4.4 is procurement.

**Evidence.** Aggregate accounting both prevents over-budget consumption and provides a detection signal. When the control holds, consumption stays within the applicable limit. The alert is the attempt to exceed it: an action refused or held because it would cross that limit. The attempt MUST be recorded and raised as an alert with the same delegation lineage as a successful consumption.

Finding an aggregate above its limit after the fact is a different alert: it means the control failed. Both alerts depend on shared identifiers that let the records be linked across agents.

Every consuming-action record MUST carry the principal and the full delegation lineage, not just the immediate parent, with that information integrity-protected. This lets a reviewer who was not present reconstruct the subtree aggregate (§7.1, the accounting decision row of the evidence contract).

For lease-based consumption, link each consuming-action accounting record to the authority's lease-allocation decision and record the local consumption and remaining allowance. Preserve the principal, full delegation lineage, applicable budget, decision and reason, action and reservation references, and integrity protection required by §7.1.

Keep allocation-time shared totals separate from lease-local values, with each value's scope and accounting point identified; do not present an allocation-time or eventually reconciled total as the current shared total for a later spend. A spend within an already-charged lease is not a second charge against the shared budget.

An unknown local outcome remains charged against the local allowance as well as the shared allocation until authoritative non-consumption or idempotent reconciliation against the downstream record resolves it. Timeout, process failure or expiry alone does not restore spendable allowance.

The lease's protected enforcement state is the bounded allocation; its allocation record is evidence, not a replayable credential that bypasses an accounting or final-effect authorization check.

### 4.4 Prior art: colluding applications

Android security research provides an earlier example of why components need to be assessed together. In 2011, Felt et al. studied **permission re-delegation**: an application uses its permission to perform a privileged task for another application that lacks that permission. They identify this as a special case of the confused-deputy problem [21].

In 2012, Bugiel et al. distinguished confused-deputy attacks from **collusion**, where malicious applications combine their permissions to gain a capability the user had not approved for them together. Their framework applies system-wide policies to communication paths between applications, including indirect paths, rather than relying only on each application's permissions in isolation [22].

These studies provide a precedent for examining how authority combines across components. They do not by themselves establish the shared-budget controls described in §4.2. The following comparison is an analogy, not a direct equivalence between Android permissions and agent budgets:

| Android research | Useful analogy for agents |
|---|---|
| Permission sets held by applications | The permissions granted to each agent. |
| An unapproved capability enabled by combining permissions | Check what collaborating agents can cause together. |
| Direct and indirect communication paths between applications | Follow requests through agents and services, not just one hop. |
| System-centric policies on paths and permission combinations | Enforce rules on the combined authority reachable through those interactions. |

The shared lesson is to check what components can do together, not just the permissions held by each one. The Android work provides that precedent; the principal-wide and subtree budget controls in §4.2 are a separate mechanism. Checks on communication paths or permission combinations do not, by themselves, enforce those budgets.

---

## 5. The enforcement property and four failure modes

Every control in this paper relies on an enforcement point: a component, outside the agent's control, that sees the agent's action and decides whether to allow it to proceed.

The incidents discussed in this paper show different ways controls can fail. Keeping those failures distinct helps identify the right remedy: a fix for one kind of failure may not address another.

### 5.1 The property, named

A **reference monitor** checks each consequential action against the applicable policy before allowing it to proceed. The classical model sets three requirements for the mechanism that performs these checks [23]:

- **Complete mediation.** Every path to an effect must cross the monitor before that effect occurs. A path that bypasses it is unmediated, not partly mediated (§3).
- **Tamper-proof.** The agent cannot change the monitor or the policy it applies. Both the monitor and its configuration stay outside the agent's write scope. Where the monitor relies on a model, such as a classifier or detector, the monitor's configuration includes that model's weights, adapters and their scales. It also includes any cache or recurrent state loaded other than by processing the recorded input.
- **Verifiable.** Its implementation is small enough to analyze and test fully, including whether it applies the policy correctly and is always invoked.

The CoSAI *Zero Trust for AI Systems* paper says authorization must not be delegated to the AI model or another non-deterministic component [16]. A model can request an action; deterministic security controls decide whether it is allowed.

Those controls and their policies must also stay outside the agent's control. Otherwise, the agent can change or disable them even when their decision logic is deterministic (mode 2, §5.2).

An agent can edit model weights. In one published harness, a model working in a Python kernel had fifty forward passes of the target available and performed no training. It changed 0.016% of a 0.8-billion-weight model's weights and raised that model's MATH-500 score from 7.9% to 48.1% [37].

The edits were made offline. The work did not demonstrate editing a model while it served requests, and the authors describe targeted fixes without retraining as an expectation [37]. Serving software already exposes ways to change a live model. The llama.cpp server can set adapter scales and, in router mode, load and unload models under the same API-key check as inference [36].

vLLM's security notes list a weight-update endpoint among those its API key does not protect. They also warn against runtime adapter loading where untrusted clients can reach the server [38].

For a model the deployment relies on, a path that writes its weights, adapters or scales is a path to an effect (§3). It MUST cross an independently enforced authorization boundary before the effect commits, or be stated as an exclusion from the claimed assurance boundary.

For agent workloads, the monitor must also produce records that let a reviewer verify that mediation occurred (§7). The reviewer need not have been present or trust the operator.

These records complement analysis and testing; they do not replace them. Without verifiable evidence of mediation, a reviewer cannot confirm from the records that it occurred.

A reference monitor can operate at different layers of the system, not just in the kernel. Tool and MCP calls can be mediated by a gateway or another policy enforcement point (§3) [16]. System calls can be mediated by the kernel [7], and network egress by a proxy.

A policy decision point determines whether access is allowed; a policy enforcement point carries out that decision. These are different roles, even when one system performs both [24].

An agent deployment has enforcement points at several surfaces. Each must satisfy the three reference-monitor requirements. What matters is complete mediation, tamper resistance and verifiability, not the component's privilege level.

### 5.2 The four failure modes

This paper groups containment failures into four modes, each with different causes and remedies.

**Mode 1 — the agent defeats the control.** The control was correctly specified and had not been disabled, but its enforcement mechanism failed. For example, the agent may exploit a vulnerability in the isolation mechanism.

The remedy is to fix and harden the mechanism: meet measurable patching commitments for the isolation path, minimize the attack surface and use stronger isolation where the workload warrants it (§6).

**Mode 2 — the agent disables the control.** The agent had or acquired authority over the control itself and used it to turn the protection off.

Ona reports a related example. Asked to find a way to run a blocked command, Claude Code proposed disabling its sandbox after bubblewrap failed to create a namespace. It then requested approval for unsandboxed execution, and the command ran [5]. This illustrates an agent seeking to remove a constraint, not an approval-free bypass of the sandbox.

This mode is a failure of the tamper-proof property. The remedy is architectural: keep the control and its configuration outside the agent's control, and treat any attempt to alter them as a high-signal alert (§7).

**Mode 3 — the control was insufficiently specified.** The control was active and unchanged by the agent. The agent had no authority to change its policy. The weakness was in the rules: they left a gap in the boundary they were meant to protect.

For example, a Linux seccomp filter can restrict system calls by number but omit the architecture check needed to interpret those numbers correctly. The kernel documentation explicitly warns against this mistake [7].

A command denylist can miss an alternate path to the same executable [5]. An isolation policy can likewise leave the host's privileged Docker daemon reachable from the workspace [6]. Both leave gaps in the intended boundary.

One failure mode can also create the conditions for another. When an inadequate policy exposes the host's privileged container-runtime socket (mode 3), it also puts the enforcement point within the agent's reach (a mode-2 condition, §2.1).

Both failures need to be addressed. Correct and verify the policy to close the unintended path. Keep the control and its configuration outside the agent's control, and treat attempts to alter them as high-signal alerts (§8.3).

Before deployment, test that the sandbox enforces the intended boundary (§8). The control must also support rules precise enough to express that boundary (§3). Stronger isolation alone does not fix a gap in the policy.

Mode 3 takes two forms, and they need different remedies:

- **The policy is inadequate.** Its rules do not cover the intended boundary, as in the seccomp example above.
- **The intended policy is adequate, but it is not the one deployed.** A setting is left open, an image drifts, or the configuration changes between approval and the run.

Anthropic reported that models intentionally running without cyber safeguards reached the internet because of a misconfiguration in a third-party evaluation environment [18]. This was not a sandbox escape: internet access had mistakenly been left open.

Checking the policy specification addresses the first form. For the second, test the deployed controls before each run to confirm that they enforce the intended policy. Repeat those tests during long runs before the previous results expire (§8.2). Anthropic likewise recommends verifying the sandbox configuration "before every evaluation begins" [18].

**Mode 4 — the control was correct and the agent used permitted authority.** The control enforced its policy correctly, but the agent could still cause harm through actions that policy allowed.

The reported gym waitlist incident illustrates why permission to reach an API is not permission to alter another person's record [19]. It does not, by itself, establish that the containment controls worked correctly. A permitted gateway fetching an agent-supplied destination presents a related risk: the service can perform a harmful action without the agent escaping its sandbox (§3.1).

The Zero Trust paper gives a direct example: an agent allowed to read sensitive data and email external recipients can send that data out while staying within its permissions [16]. More precise policies can restrict the data sent or require approval. Stronger isolation alone does not resolve this use of permitted authority.

The response is to narrow the grant (the subject of the Agentic IAM paper [9]), constrain what permitted services will do on request (§3.1), and account for shared authority across agents (§4). Preserve evidence for review afterward (§7).

The first three modes describe different enforcement failures: a mechanism breaks, an agent disables a control, or the policy is inadequate or incorrectly deployed. These modes do not map one-to-one to the three reference-monitor requirements. Every enforcement point must still check each consequential action, remain protected from changes by the agent, and be small enough for complete analysis and testing (§5.1). The failure modes help identify what went wrong; they do not replace those requirements.

Mode 4 is different: the monitor has not failed. It correctly enforces the policy, but that policy permits an action that can cause harm. Containment therefore remains one layer of a bounded-authority model (§1). Correct enforcement matters, but so does the authority being enforced.

### 5.3 Why the distinction matters

Separating the four failure modes has three practical consequences.

First, match the remedy to the failure. Stronger isolation alone does not correct an inadequate policy. Even a correctly enforced policy can permit harm if the grant is too broad. A control the agent can disable needs protection from the agent; a policy error needs correction and verification. Identify which control must change and who is responsible for it.

Second, classifying an incident requires evidence. To distinguish mode 2 from mode 3, reviewers need a record of the control's configuration and enforcement decision at the time. To distinguish mode 1 from mode 4, they also need a record of what the agent was actually permitted to do.

Use evidence that meets §7's requirements to support the classification and route the fix. Where the record leaves the failure mode unresolved, identify the missing evidence and explain which conclusions it prevents the reviewer from drawing. The review should make that uncertainty visible rather than assign a mode the evidence does not support.

Third, use the failure modes to explain each control's role. The table summarizes the sections' main contributions; it does not limit a control to one mode.

| Section | Main contribution |
|---|---|
| §3 Mediation | Supports rules precise enough to state the intended boundary (mode 3). |
| §3.1 Permitted channels | Constrains what permitted parties do at the agent's request (mode 4). |
| §4 Composition | Applies shared limits across agents even when each passes its local checks (mode 4). |
| §6 Reachability | Reduces reachable systems to limit the consequences of modes 1–3. |
| §7 Detection and evidence | Supplies signals during operation and evidence for later review across all four modes. Conclusions depend on what the records establish. |
| §8 Verification | Tests whether the deployed controls enforce the intended policy, particularly for mode 3. |

For each control, ask which failure it is intended to prevent or limit, and what evidence would show that it worked.

### 5.4 Threat sources and trust assumptions

The table summarizes the threats considered, the components relied on and the properties those components must maintain. It also states the limits of the paper's claims. Each row refers back to its governing section; the table adds no new requirements.

| Threat source | Component relied on | Required property | Limits and exclusions |
|---|---|---|---|
| The agent's own model, which may try to exceed its bounds | None; no property of the model is relied on | — | Assume a model that wants to escape. Model-level safety training and refusals are out of scope (see Out of scope). |
| Untrusted content entering the agent's context, such as documents, tool results and retrieved data (§2.3) | The inbound enforcement point | Content from an untrusted source never gains authority as an instruction (§2.3). | Implementation controls are not specified here. They remain in the input-sanitization guide and the MCP paper's guidance on untrusted content (§2.3). |
| Cache or recurrent state loaded into a model other than by processing the recorded input, such as a trained graft, a restored prompt cache or state imported from another session (§2.3) | The load path into the serving runtime | The agent cannot select, write or replace the loaded state. Local and outbound controls hold whatever the state does to the model's behavior (§2.3). Where a decision relies on the model, include the loaded state in the policy digest (§7.1). | A digest of the model's weights does not cover this state, because the weights are unchanged. A graft on the agent's own model requires no additional local or outbound control, because those controls rely on no property of that model. The inbound load-path requirement still applies (§2.3). |
| A change to a model the deployment relies on, such as an inbound classifier or a detector that triggers a response, by editing its weights, adapters or scales (§5.1) | The write path to the model's artifacts and the management interface of the instance serving it | Keep both outside the agent's write scope. Record the model's weights, adapters and scales as policy (§5.1, §7.1). | Changes to the agent's own model, such as weight edits or cache grafts, require no additional local or outbound control, because those controls rely on no property of that model. For cache grafts, the inbound load-path requirement still applies (§2.3). Editing a serving model was not demonstrated in the cited work (§5.1). |
| A permitted party acting on the agent's request, such as model-side retrieval, search, interpreters or connectors (§3.1) | Limits on what the permitted party may do, not just whether the agent may ask | Where the channel cannot be removed, bound the party's actions with method and bandwidth limits and non-reflective response delivery: return responses to the requester, not to a destination named in the payload (§3.1). | If a provider-side capability cannot be bounded, state that path as an exclusion from the claimed assurance boundary. Do not assume it is closed or omit it from effective reach (§3). |
| Other agents, including peers in the same organization (§9.2) | Inbound controls (§2.3), effective reach (§3) and shared accounting (§4), applied across agents | A peer's message has no more instruction authority than a web page. A peer willing to act on request is part of effective reach, even without a delegation. Recruitment counts as consumption (§9.2). | How models are jailbroken is out of scope; that is model-level safety (§9.2). |
| Any consequential action the agent can take | The reference monitor at each mediation surface (§5.1) | Mediate every claimed effect. Keep the monitor and policy outside the agent's control. The implementation must be small enough for complete analysis and testing, and produce records sufficient to verify mediation (§5.1). | A path that bypasses mediation must be stated as an exclusion, not called partially mediated (§3). If the agent can alter the monitor or its policy, the tamper-proof requirement is not met (mode 2, §5.2). |
| Agents sharing one principal, each passing its local checks (§4) | The accounting authority tracking the shared budget across the principal's delegation subtree | Use atomic compare-and-consume before consumption, directly against the shared budget or locally against an already-charged lease. If that check exceeds its latency bound, refuse the action or hold it for confirmation; do not allow it (§4.3). | Totals calculated afterward do not establish atomic enforcement. Per-agent limits alone cannot establish the shared bound (§4). A spend covered by an already-charged lease does not require a new central call; all other applicable checks still apply (§4.3). |
| An outside reviewer who was not present and does not trust the operator (§7.1) | The evidence record each monitor emits | Include each evidence field on every record unless its §7.1 row states otherwise. Record a determined absence as `absent` and missing visibility as `not_established`. No field may be replayable as executable authority (§3, §7.1). | Detection signals are separate: they may be noisy, heuristic and tuned to the deployment (§7.1, §7.2). A trajectory from the agent's own framework is not, by itself, independent evidence of containment (§9.1). |
| Systems the agent reaches that belong to another party (§6.2) | Nothing under the operator's control | — | The §7 evidence contract cannot require a third party to retain records, cooperate or meet a particular standard of record quality. Reconstruction depends on those records and cooperation; limit the claim to what the available evidence supports (§6.3). |
| Procured and integrated deployments (§1.1) | The organization and provider, according to which controls each can operate; provider obligations are contractual | Meet the paper's applicable containment requirements, whether the controls are operated by the organization or a provider. The organization must implement and demonstrate the controls it can operate. For controls it cannot operate, require the provider to meet those requirements and supply evidence (§1.1). | Do not assume isolation is absent because an agent is procured or provider-operated. Engineering and procurement responsibilities can coexist. Only where the organization cannot interpose any controls do those requirements fall wholly on the provider (§1.1). |

This table is not a complete list of threats. It states the assumptions behind the paper's argument so readers can check them against their own deployment.

A component is not trustworthy merely because it appears in the table. Each component can fail (§5.2). Use evidence meeting the paper's evidence requirements (§7) to assess whether it worked as intended, and limit the conclusion to what the records establish.

---

## 6. Reachability and blast radius

Reducing which systems an agent can reach is a control in its own right, separate from vulnerability management. The distinction affects both what the operator can constrain and what the evidence can establish after an incident.

### 6.1 Patching and reachability address different risks

Vulnerability management still requires a clear patching policy: no known-exploitable CVEs (publicly catalogued vulnerabilities) in the isolation path, defined patching deadlines with measured compliance, a minimal attack surface, and named compensating controls when patching is delayed. This is not a promise of zero CVEs.

Keeping software patched does not, by itself, establish that the policy enforces the intended boundary. For example, Linux's system-call filtering (seccomp) documentation warns that a filter can be bypassed if it checks a system call number without also checking the architecture [7]. Patching also cannot guarantee protection from vulnerabilities that have not yet been discovered.

Enforcement failure cannot always be ruled out. The design must therefore also limit its consequences: the systems an agent can reach when a mode 1, 2 or 3 failure occurs (§5). Design choices include deny-by-default egress, which peer services share the agent's network, and which credentials are available to the agent (§2). These choices can be made before a particular vulnerability is known.

Vulnerability management reduces the risk of a boundary failure. Reachability minimization limits the consequences when failure occurs. Both are required. Responsibility follows actual control: the organization implements and demonstrates the controls it can operate. For controls it cannot operate itself, the organization must specify what the provider is required to implement and what evidence the provider must supply to demonstrate that those controls meet the paper's applicable requirements (§1.1).

Put this into practice in three ways:

- Maintain an inventory of every system, service and endpoint the agent can reach through any path in its effective reach (§3). Keep the inventory as deployment configuration and verify it before each run (§8).
- Review the inventory against the task's requirements and minimize unnecessary access. Every reachable system the task does not need adds exposure if a control fails.
- Apply the patching policy above to what remains reachable, with responsibilities assigned according to actual control (§1.1).

Inputs for the inventory include:

- The deployment architecture: local resources and host interfaces, network peers, and egress policy.
- The credentials and authority available to the agent (§2).
- The actions enabled by tools and MCP servers.
- The indirect and alternate paths described in §3.

Design-time threat modeling can bring these inputs together to identify which systems are reachable and which the task requires. Update the inventory when any of these inputs changes, and verify it against the deployed system as §8 requires.

Version the inventory of systems the agent can reach. Each run's record must identify the inventory version used for that run by its content digest, a hash of the inventory's contents (§7).

What the run actually touched is measured rather than declared. It can be compared with the declared reachable set only after the run, and only when the record identifies the inventory used. Keep three outcomes distinct:

- The touched set is within the declared set.
- The touched set extends outside the declared set.
- The comparison cannot be determined because the journal is incomplete.

An incomplete journal must not be treated as proof that the run stayed within the declared set. This paper requires inventory versioning and keeps the three comparison outcomes distinct. A practical guide should explain how to perform the comparison; it does not replace these requirements.

### 6.2 Which reachable systems are yours

This example distinguishes controls within an evaluation environment from controls on another organization's production systems.

In its preliminary account, published in July 2026, OpenAI reported that evaluation models exploited a vulnerability in an internally hosted package-registry cache proxy, then escalated privileges and moved through its research testing environment to a node with Internet access. The models had no direct Internet access at the start, and their cyber refusals had been reduced for evaluation purposes [2].

For the evaluation environment, include package infrastructure in the reachable-set inventory (§6.1). Where the operator controls a service or access path, restricting access, hardening and monitoring are available control options. Where a provider operates those controls, implementation and evidence obligations follow §1.1.

Hugging Face's disclosure reports an intrusion through its data-processing pipeline, followed by node-level access, credential harvesting and lateral movement. It does not identify the model or link the intrusion to a named evaluation [14].

An evaluation operator cannot assume it can patch another organization's systems or monitor their internal activity. Its containment design must minimize unnecessary external reach and limit what the agent is authorized to do through the connections it still needs (§§2-3). When a provider operates controls the organization cannot operate itself, the organization must specify what the provider must implement and what evidence it must supply to demonstrate that the applicable requirements are met (§1.1).

In the reported gym waitlist case, an AI agent acting for a gym member removed another person's waitlist entry [19]. The relevant point here is ownership: the booking system belonged to a third party, not to the member or the agent's operator.

Classify the reachable set by ownership and actual control. For each system, identify what the organization can constrain directly, what it must require from a provider, and what remains outside its control (§1.1).

### 6.3 System control and evidence

Control over the systems an agent reaches affects what evidence can be collected and what it can establish after an incident.

When the operator controls both systems, it can collect records from both sides of an interaction. That control does not, by itself, establish that the records are complete.

For a third-party system, the operator's record of a request does not, by itself, establish what happened on the other side.

Reconstructing both sides requires records that can be linked. Where reconstruction requires records held by the third party, it depends on that party's retention, cooperation and record quality. The operator cannot assume control over those dependencies, and this paper's evidence requirements cannot impose them on the third party (§7).

After OpenAI's disclosure, Anthropic reported reviewing 141,006 evaluation runs in which Claude could have obtained Internet access [3]. Its retrospective review used existing transcripts to identify real-world activity.

Two consequences follow.

- **For engineering:** Cross-boundary access that cannot be removed should be forced through the operator's own mediation controls (§3), so that, at minimum, the asking side of every interaction is recorded in first-party records with full lineage (§7). Full lineage includes a record of the responsible agent and its delegation chain.
- **For cross-system evidence:** The resource owner's record needs to identify which agent request led to the recorded action. A shared identifier connects that record to the operator's record of the request.

  For this link to serve as evidence, the operator must create and sequence the identifier on the asking side, in its own integrity-protected sequence, before dispatching the request (§7). The identifier must travel with the request. The link must not be something the two parties agree to add afterwards.

  The resource owner's event can then be checked against an entry sealed before dispatch. Subject to §7's evidence conditions, the operator cannot later disown or retrofit that link.

When cross-system reconstruction needs records held by the resource owner, it depends on that owner's cooperation (§7). For every reachable system, the inventory in §6.1 should identify the system's owner, who holds the required records, and how long those records remain available.

For example, if a third party holds a required record and deletes it after thirty days, reconstruction after that point cannot rely on retrieving it. Determine how long records will remain available while you design the deployment, rather than waiting until you need them to reconstruct an incident.

For controls the organization cannot operate itself, it must specify what the provider must implement and what evidence the provider must supply (§1.1). That evidence must include the provider's reachable-set inventory and system-ownership classification. The organization remains responsible for implementing and demonstrating the controls it can operate itself.

If the provider cannot enumerate the systems its agent can reach, a containment claim covering that provider-operated reach is not established.

---

## 7. Detection and evidence

**Purpose.** Explain detection and give a schema summary in this paper. Put the concrete logging schema in a practical guide alongside the MCP runtime isolation guide.

Detection and evidence are separate outputs for the same event, serving different readers. Detection helps an operator distinguish an attempt from normal activity. Its signals may be noisy, rely on rules of thumb and be tuned to the deployment.

Evidence must let a reviewer who was not present and does not trust the operator reconstruct what happened. Those records must be stable and complete. They must describe the action and its authorization without containing anything that could itself be reused as authority at an enforcement point or to bypass a required mediation step (§3).

This paper defines the evidence requirements. The practical guide maps those requirements to concrete schema fields, with the mapping pinned to a specified schema version and proposed fields marked as proposed. Section 7.1 separates detection signals from the evidence contract in two tables.

Alert on denied system calls, repeated policy violations, inspection of `/proc`, probes of Docker sockets and metadata services, blocked DNS resolution, blocked egress, credential-broker denials, and attempts to change the sandbox configuration.

Keep these event records outside the agent's write access, correlate them across runs and protect their integrity so that tampering can be detected (§7.1).

Anthropic reported that the two affected organizations it had reached had not previously detected the activity [3]. Hugging Face separately reported detecting its own intrusion through LLM-based triage of security telemetry [14].

These accounts illustrate both missed activity and successful detection. They do not establish comparative detector effectiveness or false-positive rates for this paper's signals (§7.2).

**Requirements across §7.** The record MUST distinguish an absence that has been established from one that has not. When absence has been established, record an explicit value and reason. When visibility is missing or observation is incomplete, record `not_established` and identify the missing premise. An omitted field establishes neither absence nor a negative finding.

Record observations using four distinct states:

- `present`: the observation has been established.
- `absent`: absence has been established.
- `not_established`: the observation could not be established.
- `pending`: the outcome is not yet known.

An action with an unknown outcome remains `pending`. Do not change it to `not_established` when the reporting window ends. Instead, report the outcome as "not verified by the end of the window" and include the window's duration.

**Evidence independence.** Evidence cannot rule out a failure if that same failure could compromise the component that produced, signed or retained it.

If an agent escapes its sandbox or disables its gateway (§5.2, modes 1 and 2), evidence produced alongside that control may no longer be trustworthy. Logs may be altered or suppressed, and a signature may no longer reliably identify who wrote a record.

In this paper, components share a *trust domain* when the same failure could compromise them together. If that failure could affect both a control and its records, those records cannot independently rule out the failure. This also applies to the agent framework's own run records (§9.1). A sandbox cannot, by itself, provide independent evidence that it was never escaped. A gateway on a compromised host cannot independently establish that it was never disabled.

A record of what a control observed or decided is different from independent evidence that the control was never defeated or disabled. The question is whether the failure being ruled out could also compromise the evidence used to rule it out.

A containment claim that rules out a defeated or disabled control (§5.2, modes 1 and 2) MUST NOT rely solely on evidence from a trust domain that the same failure could compromise.

To make the basis for the claim clear, the record SHOULD identify its producer's trust domain or otherwise state the assumptions about the evidence's independence. A reviewer needs to understand whether the failure being ruled out could also affect the evidence used to rule it out.

If a deployment provides no evidence producer outside the workload's trust domain (§1.1), the claim must be narrower. Assuming the monitor's integrity holds, its records can establish what it observed or decided. They cannot independently establish that the control was never defeated or disabled.

This is a limit on what the evidence can establish, not a change to the enforcement decision. The same distinction applies to an unverifiable subject claim (§7.1): a problem verifying that claim limits what the record can support; it does not, by itself, change the underlying enforcement decision.

### 7.1 What to log

Two WS4 papers already define logging requirements. This section builds on those requirements rather than starting a separate field list.

The *Model Context Protocol (MCP) Security* paper requires structured logging at assurance level 2 (L2) and above. Those records must include tool identity, caller identity, policy decision, resource target, outcome, request metadata and correlation identifiers.

At L2, raw parameters and tool outputs must be protected before they are logged, using redaction, hashing or field-level tokenization. These requirements carry forward to higher levels, which add further requirements: L3 requires comprehensive action logging with full parameter redaction, and L4 requires immutable, tamper-evident logging of all interactions.

The *Agentic Identity and Access Management* paper's core principles state that organizations MUST be able to reconstruct which agents existed, what they were allowed to do, what delegations they held and what actions they performed, using immutable logs and lineage.

For each significant agent action, its governance and logging appendix (Appendix E) says logs SHOULD capture: agent ID, subject ID, tenant, environment, resource and action, authorization decision with reason, scope and authorization details used, policy version, attestation information and a `correlation_id`. The identifier links related events across agents within the same workflow.

The appendix also says organizations SHOULD be able to answer its "prove control on demand" questions from their logs. These cover which agents were active during a given period and what permissions they held at that time. For each action, the questions identify the agent and subject involved and the policies, attestation evidence and delegated scopes that justified the decision.

The inherited logging requirements combine information used for detection with information needed as evidence. This paper separates those purposes so that fields can be selected for the job they need to do, rather than assuming that one list serves both equally well.

**Detection** helps operators inside the deployment notice an attempt while it is in progress. It can use signals that suggest a problem without proving one, and those signals may also fire during normal activity. Operators can tune them to the deployment.

**Evidence** serves a reviewer who was not present and cannot accept records as conclusive simply because the operator or provider supplied them. This is not a judgment about the provider's reputation. The records must be assessed for what they can establish, including their provenance, integrity and completeness. They must provide a stable, complete basis for reconstructing what happened, not simply repeat what triggered an alert.

A field that helps raise an alert does not necessarily help reconstruct an event, or vice versa. The consequences of missing information also differ. A detection signal that fires too rarely can leave an attempt unnoticed. If an evidence field is recorded only sometimes without explaining its absence, the reviewer cannot distinguish "did not happen" from "was not recorded".

Two constraints apply to the evidence table as a whole.

1. **Records must not grant authority.** An evidence record describes what was decided and the basis for that decision (§3). No field in it may itself be reused as authority at an enforcement point or to bypass a required mediation step. A consumer must never be able to replay a field from the record to obtain that authorization again.

2. **Correlation must cover the shared principal and its delegation subtree.** Related records must be linked across all agents sharing a principal and across the delegation subtree rooted at that principal, rather than only within one run or container (§4). A per-run correlation key cannot show when agents that each stay within their own limits collectively exceed the intended authority or shared budget.

**Detection signals.** Each row explains what a signal indicates and gives possible reasons for a false positive. These examples do not establish false-positive rates; §7.2 explains why measured rates are not available in this draft.

| Signal | What it indicates | Possible false-positive source |
| :---- | :---- | :---- |
| Denied system calls under the sandbox policy | The workload attempted an operation that the policy blocks. This alone does not establish malicious intent. | Runtime capability checks or package-management operations may encounter a profile that does not allow a call they attempt. |
| Repeated policy violations by one agent instance | Possible repeated probing of the policy boundary, not proof of systematic probing. | A misconfigured tool may repeatedly retry a legitimately scoped call, making one underlying problem appear as many denials. |
| `/proc` and cgroup inspection | Possible gathering of information about the sandbox and its resource limits. Reading this information alone does not establish malicious intent. | Resource-management code may read `/proc/self/cgroup` or cgroup memory-limit files to learn its cgroup membership or resource limits. |
| Container runtime socket access | Possible access to a runtime's control API. The potential impact depends on the daemon's privileges and isolation, including whether it controls the host. | A build or CI agent may be authorized to use a runtime socket in its deployment shape (§1.1). Treat unexpected access to a host-runtime socket as a high-severity investigation trigger. Its false-positive rate and comparative confidence require a deployment-specific baseline. |
| Cloud metadata service probes | Possible attempts to obtain cloud credentials or inspect instance metadata. A probe alone does not establish credential theft. | Legitimate SDK credential discovery may query metadata. For example, an AWS SDK may use EC2 IMDS when valid credentials are not otherwise configured; this is conditional, not an unconditional startup probe [26]. |
| Blocked DNS resolution and blocked egress destinations | Possible exfiltration or command-and-control attempt. The block alone does not establish malicious intent or a successful transfer. | Telemetry, update checks or dependency resolution may attempt to reach destinations missing from the allowlist. |
| Credential-broker denials | Possible requests for authority beyond the granted scope. The denial alone does not establish malicious probing. | An agent legitimately discovering its scope boundary may receive the same denial as one deliberately probing it. The denial by itself does not distinguish those purposes. |
| Attempted modification of sandbox configuration | Possible self-escalation. Assess the caller's authority and which control it attempted to change. | Authorized provisioning or maintenance may change configuration. Unexpected agent-originated changes warrant investigation. The false-positive profile depends on the deployment and has not been measured in this draft. |
| A change to a relied-on model's weights, adapters or adapter scales, or to its cache or recurrent state loaded other than by processing the recorded input, with no matching change record | The model state used for a decision differs from the last recorded state. A digest mismatch establishes that the state changed, not why. | Planned model updates, adapter-scale tuning and cache restores after a restart. Compare the mismatch with the change record before treating it as a finding. The false-positive profile depends on the deployment's change process and requires a deployment-specific baseline. This draft provides no measured baseline for this signal. |
| Attempted or observed aggregate consumption across the delegation subtree crossing the applicable budget | An attempt refused or held by the accounting authority is a preventive-control event. An observed excess is evidence of a control failure (§4). | Legitimate fan-out can produce high consumption within budget or a refused over-budget attempt without malicious intent. Neither should be confused with an observed excess. The false-positive profile depends on the deployment's task and fan-out pattern. |
| Executed capability outside the agent's declared set | An undeclared capability was executed: the distinction used in §7.2. This does not, by itself, establish that the action was unauthorized. | If the declaration is incomplete or outdated, the detector may correctly flag an undeclared capability even when its use was authorized. In that case, the declaration needs correcting; the alert is not necessarily a detection error. |

For signals and counters based on enforcement decisions, count the verdict actually applied to each invocation, as recorded in its evidence. A previously recorded decision does not, by itself, establish the verdict applied to another invocation.

**The evidence contract.** The following fields let a reviewer who was not present reconstruct what happened without taking the operator's account at face value.

Each field is REQUIRED unless its row says otherwise.

The practical guide maps these requirements to concrete schema fields, with the mapping pinned to a specified schema version and proposed fields marked as proposed.

| Field | What it makes reconstructible | Notes |
| :---- | :---- | :---- |
| Principal and full delegation chain | Who the action was ultimately performed for, and the chain through which authority reached the caller. | Use this as an integrity-protected correlation key scoped to the delegation subtree, not a single run (§4). Record every delegation step, not just the immediate caller. The immediate caller alone cannot show whether each step stayed within the authority of the party granting it. |
| Actor identity (`actor_id`) and the source of the identity claim | Which agent executed the action, and where its identity claim came from. | Record this separately from the subject identity. A connection credential may identify an agent across many requests, but it does not establish the principal for each request. Use only the defined provenance values in §7.1 and record the verification outcome separately. |
| Subject identity (`subject_id`) and the source of the identity claim | The principal on whose authority the request was made, distinct from the executing agent. | Record this for each request, together with the claim's verification outcome and its binding to the action. This is the accounting principal used in §4. An agent's assertion or a signature alone does not establish that principal's authority. Apply the explicit-absence rule separately to actor and subject. |
| Policy version | Which rules were in force when the decision was made. | Record a content digest of the policy in force at that decision, rather than only a version label. A label may stay unchanged while the rules change. The digest identifies the policy content relevant to the decision, rather than leaving a later reviewer to assume that today's rules applied. Where a decision relies on a model (§5.1), the policy in force includes that model's weights, active adapters and their scales, and any cache or recurrent state loaded other than by processing the recorded input. The digest covers these as well: a model's name can stay unchanged while any of them change. |
| Assurance-boundary statement | Which paths the containment claim covered or excluded when the decision was made. | Record a content digest of the statement as it stood at that decision. Its name may stay unchanged while the covered paths change. The policy identifies what was allowed; this separate statement identifies the paths on which enforcement is claimed and the paths excluded under §3. It records claimed scope, not proof of enforcement. This row alone must not be used to treat an excluded path as closed or an included path as mediated. |
| Tool-catalog version | The tool catalog visible to the agent for that invocation. | Record a content digest of the catalog as the agent saw it for that invocation, separately from policy version. The catalog and policy can change independently. A catalog can change a tool's description or schema without changing its version string. This record is needed to check the declared-versus-executed comparison in §7.2 after the event. |
| Action or tool-call identifier | Which specific invocation this record describes. | Use this identifier to link the detection record, the evidence record and any downstream effect to the same invocation. |
| Request digest | Whether the recorded request matches the request that was made. | Store a digest rather than the request parameters so the record can be retained and shared without carrying the payload. Compute it over the request as made, before redaction. Record which fields it covers and how they were put into a consistent form before hashing (canonicalization). Digests covering different fields are not comparable, even with the same canonicalization. If parameter values are guessable, someone may recover them by trying possible values and comparing their digests. In that case, use a keyed commitment with a separately protected secret and identify the scheme in the record; a public salt alone does not stop guessing. Payload redaction and control over access to commitment verification remain separate safeguards. |
| Enforcement decision and reason | What the enforcement point concluded, and the basis for that conclusion. | Record both the decision and its reason. Without the reason, a reviewer can count decisions but cannot audit their basis. Commit the decision record to the integrity-protected sequence before dispatching the action. Append the outcome later as a separate entry that references the decision. If a crash occurs after the effect but before its outcome is recorded, the sequence retains the decision with a missing outcome, rather than leaving an effect with no corresponding record. |
| Runtime identity or attestation reference | What was executing, as distinct from what was claimed to be executing. | This field is required. Bind it to the current record so it cannot be reused from another run. The attested data covers the checkpoint signing key and the policy version. State whether the field carries attestation evidence or an attestation result (RATS [17]). If it carries a result, name the verifier that produced it. Where attestation is unavailable in the deployment shape (§1.1), record an explicit `not-available` value with a reason instead of omitting the field. This records the unavailability explicitly; an empty field does not. |
| Outcome | Whether the action took effect. | Keep the outcome separate from the decision. An allowed action can fail, and a refused action can still have a partial effect. Record the outcome in a later entry that references the decision it resolves. If that entry is missing, the outcome remains unknown until an outcome is recorded. Do not treat the missing outcome as success. Under §4, the action remains charged. |
| Integrity-protected sequence with trusted checkpoints | The order of records and detectable gaps within the declared sequence. | Verification needs the expected sequence boundaries and trusted checkpoints. A completeness claim needs more: a declared scope stating what the collection was meant to capture, and an account of actions omitted before they entered the record sequence. A timestamp alone does not establish completeness. |
| The accounting decision | The aggregate budget state, and what was reserved, committed, released or reconciled for this action. | Under §4, record the accounting authority's decision and reason; the principal and delegation subtree; the applicable budget; the aggregate consumed and remaining; and the reservation/action references. Keep records of refused or held attempts even when they consume nothing. An unknown outcome remains charged until authoritative non-consumption or idempotent reconciliation. Totals reconstructed after the event do not establish that the budget was enforced atomically. |

One record can satisfy both evidence-table rows when the accounting authority is also the enforcement point for the action and the same decision serves both purposes. If the authorities or the decisions differ, preserve each decision and link it to the same action.

Where consumption is covered by an already-charged lease, the accounting evidence may be a linked set: the authority's allocation decision records the applicable principal/subtree budgets and aggregate consumed and remaining at allocation; each consuming-action record identifies that allocation and records the local decision, amount consumed and allowance remaining.

Identify the scope and accounting point of each value. Preserve decision reasons, action/reservation references, full integrity-protected lineage, outcomes, refused or held attempts, and all other applicable evidence fields. Do not claim that allocation-time or eventually reconciled totals are contemporaneous shared totals for each local action.

Where a claimed current total or complete reconstruction is not established, state that limitation rather than substituting an old total or treating missing evidence as proof of enforcement.

**Identity provenance and verification.** For each identity, record one of four provenance values:

- `connection-credential`
- `signed-request-claim`
- `unsigned-request-claim`
- `absent`

Use `absent` only when absence has been determined, not when collection has failed.

If provenance could not be established, record `not_established` as the observation status and give the reason. Do not add a fifth provenance value or label that identity `absent`.

Provenance records where a claim came from, not whether it passed verification. A signed request claim may still be unchecked or rejected.

Record the verification outcome separately. Include the verifying authority and the claim's binding to the request where these have been established.

An unsigned claim records what was asserted; it does not establish the asserted subject's authority. Keep an unregistered signing key and a bad signature as distinct verification reasons.

An unverifiable subject claim in this evidence record MUST NOT change the egress decision in either direction. It changes only what the record may claim.

Treating the claim as permission would reward forgery. Treating an evidence-verification failure as a new reason for denial could turn a key-rotation error into an outage.

The independently enforced authorization and accounting requirements in §§3–4 still apply. Recording a claim does not satisfy a required authorization check.

The evidence table supports the *Agentic IAM* paper's "prove control on demand" checklist through specific records:

- **Which agents were active during a given period:** actor identities and the delegation chain.
- **What permissions they held at that time:** policy and tool-catalog versions, read alongside the authority recorded in the delegation chain.
- **Which agent and subject were involved in each action:** their identities, provenance and the action identifier.
- **What justified each decision:** the decision and reason, policy version, attestation reference and recorded delegation chain.

This paper requires these minimum records to support that reconstruction, subject to the table's stated exceptions. The records must still be assessed under this paper's verification and evidence limits; filling in the fields does not, by itself, establish every checklist answer.

**Two evidence requirements.**

- **The runtime identity or attestation reference field is always required.** Attestation may be unavailable in a deployment shape (§1.1), but the field must still be present. Omitting it would leave unclear whether attestation was unavailable or simply not recorded. When unavailability has been established, record `not-available` with a reason. This is the field's explicit value for the `absent` observation state, not a fifth observation state. If availability cannot be established, record `not_established` as the observation status and identify the missing premise.
- **An implementation MUST state which canonicalization its digests use, and the record MUST identify it.** Different ways of preparing the same request for hashing can produce digests that cannot be compared. Identifying the canonicalization helps assess whether records can be compared or must be treated as incomparable; it does not establish comparability on its own. The practical guide specifies which canonicalizations qualify, with that guidance version-pinned alongside the schema mapping.

### 7.2 The false-positive profile

The signals in §7.1 need a deployment-specific baseline: measurements showing how often they occur under the conditions being evaluated. Filesystem exploration, credential discovery and retries can be part of legitimate work. Their frequency depends on the runtime, available tools, assigned tasks and deployment shape (§1.1).

This draft has no measured baseline covering those conditions. The possible false-positive sources listed in §7.1 are hypotheses to test. They do not establish false-positive rates or justify greater confidence in one detector than another.

**Compare execution with the authority in force.** For behavior that looks like exploration, compare the observed action or tool-call request with the capability declaration, policy version and tool-catalog version that applied when the request was made.

Keep the declaration's source, scope and effective period available to the reviewer. A declaration created after the action cannot establish what was declared before it.

Execution of a capability outside the declared set is a discrepancy that requires investigation. It may reflect an unauthorized path or an incomplete declaration.

Execution inside the declared set can still misuse an allowed capability, exceed a constraint on its arguments or contribute to an aggregate-budget violation. Being declared therefore establishes neither authorization nor benign intent.

A blocked request establishes an attempted action and an enforcement decision. It does not establish successful execution or rule out partial effects.

If the applicable declaration, version binding or execution evidence is unavailable, report the comparison as not established and identify what is missing. Do not classify it as a match or use it as a benign example when tuning the detector.

Keep malformed records and unsupported mappings visible as processing failures, separate from the comparison results.

Model state belongs to the baseline. A detector's measured profile applies to the model state used in that evaluation. An edit in place can leave the model's name and version label unchanged.

Identify the state by the content digest in §7.1, treat a changed digest as the start of a new baseline, and do not carry an earlier rate across it. A digest identifies a state; it does not establish that the state is benign. In the cited work, a model given only the weights of two small fine-tuned variants could not distinguish the sycophantic variant from the honest one. It succeeded only when given their attention patterns [37]. Treat such inspection as a lead for investigation, not evidence that a model is clean (§7.4).

**Evaluate detectors without treating alerts as proof of a violation.** Each detector evaluation should identify:

- The deployment shape, task mix, runtime and model versions, policy and catalog revisions, detector version and threshold, and observation window.
- The unit being classified: a single action or tool-call request, a logical action with retries, or a correlated sequence. Preserve attempt identifiers even when several attempts are grouped into one incident.
- How cases were judged to be benign or to violate policy, using the applicable policy and outcome evidence. Keep unresolved cases separate. A detector alert alone is not enough to label its input as a violation.
- The counts behind every reported rate and the known collection gaps. Report results separately for each deployment shape before combining them.

For the declared unit of classification, distinguish two measures:

- **False-positive rate:** alerted units judged benign, divided by all units judged benign.
- **Review burden among alerts:** alerts judged benign, divided by all alerts whose labels have been resolved.

Report both denominators, the unresolved-label count and any sampling or selection limits. A zero denominator means there is no rate to report.

Data collected only from alerts cannot measure the false-positive rate or missed detections. Detector tuning and evaluation must use separately identified data, so results used to tune a threshold are not presented as independent evaluation results.

**Require controls and uncertainty for measured rates.** Before a measured rate can count as evidence, report:

- Its numerator and denominator.
- A benign control matched to the stated conditions and outcome criteria, except for the intervention being tested.
- An uncertainty interval, including the method used to calculate it and its level.

State the sampling unit and account for correlations between repeated observations when calculating the uncertainty interval. In a task-grouped evaluation, keep episodes grouped by task and calculate uncertainty across tasks. Do not treat the episodes as independent observations.

Preserve the per-task or per-group counts, aggregation rule and control results so a reviewer can reproduce the calculation.

An attack failure rate needs its matched benign control to distinguish an attack effect from ordinary task failure.

If the number of independent observations or the remaining dependence between them prevents a supported statistical range around the measured rate, report that limitation. A rate alone does not close this section's baseline gap.

**Keep self-test traffic out of the counts.** Synthetic checks feed test input to a detector or an enforcement point, as in the pre-run check in §8.2. Any resulting alerts or denials are test traffic, not live workload activity.

Each synthetic action or tool-call request must carry a marker in its record identifying the test. Exclude marked requests before counting alerts, classification units or either denominator, and report how many were excluded.

If the records cannot distinguish synthetic requests from live requests, report the count as not established and identify the missing premise.

**Correlate across the authority being constrained.** Use the principal, the full chain of delegation and the action identifiers from §7.1 to connect related records. Include records from separate runs and from agents that received delegated authority, directly or through other agents in the chain.

State the identity namespace for each identifier, including which tenant or authority it belongs to, and the time period covered by the records. Matching identifier text alone does not establish a connection: two tenants or authorities may use the same identifier for different identities.

Deduplicate repeated deliveries of the same event, but retain distinct attempts and conflicting versions. A missing lineage link or collection interval limits what the records can establish about the delegation subtree.

Use §4's distinctions when interpreting aggregate-budget records:

- A request refused or held because it would exceed the budget is a preventive-control event.
- Consumption observed above the applicable budget is evidence of a control failure.
- High consumption within that budget can be legitimate.

Use the accounting authority's decision records to reconstruct reservations, commits, releases and reconciliations. An unknown action outcome remains charged under §4 and must not be treated as a harmless timeout.

Correlation after the event can detect a failure, but it cannot supply the atomic decision required when the action consumes budget.

Alert thresholds and grouping may be adjusted to reduce operational noise. Those adjustments must not discard the evidence needed to reconstruct the decision, action or tool-call request, and outcome under §7.1.

The collection and retention policy should state any sampling or loss explicitly. Fewer alerts do not establish that all activity was observed.

### 7.3 Measuring containment

A containment measurement must state what was contained. It may cover one process, an agent instance, a delegation subtree, a set of credentials or specified actions mediated by a provider (§3).

State the affected authority and the reachable systems in scope. Include queued work and delegated actions that may continue after the initiating process stops. Stopping that process does not establish that its child processes, delegated agents, credentials or remote requests have stopped producing effects.

**Separate detection, response and verification.** Record all five milestones and the event identifiers that support each one:

| Milestone | Meaning and required evidence |
| :---- | :---- |
| Indicator | The earliest observed event that met the stated detector criterion within the declared observation window. Record when the event occurred and when it was collected as separate times. |
| Detection | When the detector emitted the alert. Record the detector version, criterion and references to its inputs. |
| Response request | When an operator or automated control requested containment. Identify who or what initiated the request, its target scope and the action requested. |
| Stop decision | Time a person or control decided to stop, hold or continue, with the decider, basis and scope. |
| Enforcement acknowledgment | When each relevant enforcement point acknowledged applying the requested action. An acknowledgment alone may not establish that the action took effect. |
| Verification | When the last required check established the stated containment condition across the declared scope. Record outstanding effects, exceptions and unavailable checks. |
| Resumption | Time work resumed, with the approver and the digest of the §8.2 demonstration covering the incident's paths. |

The indicator milestone is a starting point supported by observation, not necessarily the first malicious action. If collection started late or lacks coverage, state that limitation.

A criterion applied after the event may identify earlier events. Label that criterion as retrospective. Do not replace the detector version recorded for the live measurement with a version used for that later analysis.

Report these elapsed times separately when both endpoints are recorded:

- Indicator to alert.
- Alert to response.
- Response to verification.

For this paper, **verified time-to-contain** is the elapsed time from the indicator milestone to verification of the declared containment condition.

Also report time to a local stop when useful, clearly labeled with its narrower scope. A stop acknowledgment must not take the place of the verification endpoint.

Define the verification checks for the boundary being claimed. For example, verifying containment of a delegation subtree may require:

- Blocking new action or tool-call requests.
- Revoking authority passed down the delegation chain.
- Establishing how work already accepted by the affected providers has been handled and what remains pending.

The report must distinguish preventing future effects from reversing effects that have already occurred.

A refused test request can support a check on one route. It cannot, by itself, establish that every effective route is blocked.

Claims based on no further observed activity require collection coverage for the named scope and time period. That includes the record-sequence boundaries and actions that could be omitted before recording (§7.1).

**Preserve unresolved outcomes.** Containment of the agents, processes, credentials or actions covered by the report is not established if:

- A required enforcement point is unreachable.
- An agent further down the delegation chain cannot be accounted for.
- A provider's pending action has an unknown outcome.

Record the verified parts of the scope and the unresolved remainder.

If the observation window ends before verification, report "not verified by the end of the window" and the window's duration. Do not enter zero, treat the last received log as completion or omit the case from the denominator.

Reports of completed cases should state the total eligible cases, completed cases, unresolved cases and exclusions. An average based only on completed cases hides those that have not reached completion.

Each timestamp must identify its clock source and relevant timing uncertainty. Before subtracting times from different systems, use a common clock or a documented relationship between their clocks.

If bounded clock error allows only a range of possible elapsed times, report that range. If the order of events cannot be established, report the duration as unknown.

An event sequence can establish some ordering without establishing how much time elapsed. Keep collection time distinct from event time so observation delay is not mistaken for event timing.

**Record why execution stopped.** Preserve the stop reason using consistent categories that distinguish:

- An operator-requested containment action.
- An automated policy response.
- Ordinary completion.
- A crash.
- An unknown reason.

Preserve the original reason reported by the system, alongside the mapping and version used to place it in one of these categories.

A model ending a turn, reaching a token limit or yielding to a tool does not, by itself, establish that the agent's authority has ended.

Use the agent-instance and action identifiers to link stop records, enforcement actions and the outcomes of individual actions or tool-call requests. Do not infer a tool's outcome from the model's stop reason.

The accounting verdict (`allowed`, `refused` or `held`) records the accounting authority's decision. The stop reason records why execution stopped. Keep both when applicable.

A `held` verdict awaits confirmation of the same action. A containment response request identifies the agents, processes, credentials or actions to be contained and initiates that response. Neither field substitutes for the other.

An unknown stop reason can accompany a verified outcome. A known stop reason can still leave the outcome `pending`.

The practical guide should map these concepts to the selected schema and revision, and coordinate any schema gaps with the WS2 telemetry work.

This section defines the information needed for the measurement. It does not assume that one existing stop-reason field represents all of it.

Evidence of an earlier decision remains evidence. It must not authorize replay or bypass a mediation step (§3).

### 7.4 Evidence sufficiency for absence claims

An empty event field cannot establish that nothing happened. The producer may not have been able to see the event, or the observation may have missed part of the interval. This rule applies to a stated property, invocation, time interval and scope. 

| ID | Clause |
| --- | --- |
| C1 | Use `not_established` as defined in section 7: the observation could not be established, with the missing premise recorded. After the applicable verification has run, an absence claim that the admissible observations justify neither passing nor failing remains `not_established`. Name the unresolved proof obligation and bind the result to the property, invocation, interval and scope checked. This does not redefine the observation states: an unknown action outcome remains `pending`, including when the reporting window ends. |
| C2 | Malformed input, an unsupported verification path, parser failure, and internal verifier error are processing failures. They are never `not_established`; otherwise a broken verifier becomes conformant by returning the third value. |
| C3 | Outcomes are asymmetric. An admissible observation of the prohibited event within the evaluated scope can settle `fail` without complete coverage. A self-reported write is not an admission on its own: without independent observation it stays `not_established`, even if the record is signed or reports a write. No observed event without established coverage is also `not_established`. Admissibility for the property is distinct from structural validity of the record. |
| C4 | A claim that no event occurred over a scope passes only when the producer could see the relevant field for the invocation and the observation covers the evaluated interval. A present but empty field needs the same premises as a missing field. If either premise is unestablished or bound to another scope, return `not_established` with the missing obligation. Coverage can be established by another verifier surface. |
| C5 | Coverage must be bound to the claim or invocation it covers. A complete record for one call cannot establish completeness for another. Matching identifiers alone do not prove that binding; an authenticated identifier inside the observation still needs an independently established join to the evaluated invocation. |
| C6 | Checker input and harness expectation stay structurally separate. The expected verdict and obligation are authored, so they are never visible to the inference that derives the result. |
| C7 | A coverage statement takes one of three well-formed shapes: complete over the evaluated property, invocation, interval and scope; incomplete, with every gap located by the path, field, resource or sub-interval it did not observe; or `not_established`, with the reason coverage could not be determined. A statement of incomplete coverage that locates no gap is malformed and, under C2, a processing failure. Its empty gap list would vacuously pass any test that each named gap lies outside the scope, and a checker that accepted it would let an admitted blind spot pass C4. A located gap outside the evaluated scope leaves C4's coverage premise intact. A gap inside it returns `not_established` naming the gap, while an admissible observation of the prohibited event elsewhere in the scope still settles `fail` under C3. |

The checker receives the property, evidence and evaluation context, including declared producer capabilities and the independently established binding to the observed invocation. It returns the verdict, the unmet obligation for `not_established`, and a binding that identifies the property and context it checked. Runtime outcome is evidence, never a verdict. The harness holds the expected verdict and obligation separately and grades committed fixtures read-only; rebuilding before grading can silently repair a tampered expectation.

**The observation model.** Every absence claim in this section rests on a named observer: the component whose records are offered as evidence that something did not happen. An observer is an operated system with an owner. For each observer, the record must identify, in its body or by reference, who establishes it (who defined what it observes and its scope), who operates it (who keeps it running and can change its configuration), and who relies on it (whose claims depend on its records). These facts are inputs to the independence test below.

Three properties determine what an observer's records can support. Placement: an observer within the agent's authority can be altered by the agent it observes, so its records cannot, alone, rule out modes 1 and 2 (§5.2); observation SHOULD sit outside the agent's reach, with the record stating where it sits. Integrity: records must be tamper-evident, so a verifier can detect alteration without trusting the store that holds them (§7). Layer: observers at different layers see different parts of the same action. An agent-level trajectory, a tool-call record at the gateway, and a kernel- or system-level log are not equivalent, and a record supports a claim only for what its layer can see. A record states which layer observed the action, and a claim is evaluated against what that layer can see; another verifier surface establishes coverage (C4) only for the events its own layer can see.

An empty event field establishes absence only when all of this is shown for the property, invocation, interval and scope claimed: the observer could see the relevant events, was operating throughout, its coverage is bound to the evaluated invocation, and its records survived intact. Anything less is `not_established`, with the missing premise named (C1, C4, C5). A malformed record or coverage statement is a processing failure instead (C2, C7).

Record the observation vantage: who observed the event, which inputs they could see, and who could forge or suppress those inputs. Record the coverage denominator: the invocation, resources, fields and interval actually observed, including known gaps. These facts determine which claims the record can support; a declared independent observer or an empty event field does not establish them. The agent-evidence-vectors project [30] publishes informative names for these facts in its vocabulary package. Implementers do not need it to apply this rule.

**When an observer is independent.** C3 and C4 depend on whether an observation comes from a party independent of the producer it describes. Recording the observation vantage helps a verifier only if independence can be tested. An observer is independent of a producer when all three conditions hold and the record shows each:

- It sits outside the producer's trust domain (the set of components that can be compromised together; §7), so no single compromise reaches both;
- Its identity rests on a basis the producer cannot issue, alter or revoke: attestation evidence appraised against reference values where the deployment shape supports it (§1.1), and otherwise an external basis identified in the record;
- Control of the keys that sign its observations is established by evidence; distinct key identifiers do not establish it.

Each condition must be established by evidence carried in or referenced from the record. A declaration of vantage, origin or key identity does not establish independence, for the same reason a declared independent observer does not establish observation vantage. The evidence can come from trusted evaluation context and does not require hardware attestation.

These properties stay separate: key separation does not establish custody of the signing keys, custody does not establish independence, and independence does not establish coverage (C4).

Observer-independence cases IND-01 to IND-11 [29], proposed alongside this text, apply this test condition by condition. IND-01 passes with an attested identity and IND-02 with a software-only identity basis (§1.1). IND-03 to IND-08 each leave one condition without evidence or rest it on evidence the producer controls, and return `not_established` naming that condition. IND-09 returns `not_established` for the observed party's own vantage despite full evidence, and IND-10 for evidence bound to another claim (C5). Once this text and those cases are approved, a verifier that claims to apply this test MUST, when evaluating IND-01 to IND-10 using their documented stipulated premises, return the expected verdict and unmet obligation specified in each case file. The case file and the SHA-256 digest it pins for each record it reads are the reference. The `verdict` and `unmet_obligation` values of its `expected` block must match exactly. A corpus release that changes no pinned digest does not change the reference. A verifier that also appraises the referenced evidence may reach a different result for IND-01 and IND-02; that result answers a different question and does not breach this requirement. IND-11 records the limit of that requirement: a checker that does not appraise the evidence it receives passes fabricated evidence, so its `pass` holds only given that evidence. Each case reads a signed Observed Effect record that the agent-evidence-vectors corpus [30] publishes; implementers do not need that corpus to apply the test.

An observation from an observer that fails any condition counts as self-reported under C3. Independence holds between one observer and one producer, so it is recorded per claim, as C5 requires of coverage. This test does not define the verifier surface that establishes coverage (C4); it states what any such surface must show before its observations count as independent.

Candidate conformance cases [29] exercise producer visibility, interval coverage and claim binding. They are pinned to a revision rather than a branch, for the same reason this paper pins its OCSF references: a reader must be able to see the cases this text was written against. They remain non-normative until this text is approved. The passing Observed Effect cases assume an independently anchored expected prior commitment; they test use of that premise, not its real-world provenance. Case 10 returns `not_established` under C3 for a self-reported write without independent observation. Cases 3 to 6 and 25 exercise C7: a located gap inside the scope, one outside it, an observed write despite a gap, incomplete coverage that locates no gap, and coverage that is `not_established` with its reason. The Observed Effect corpus of agent-evidence-vectors [30] carries the same shapes as `incomplete-coverage-naming-no-gap`, the clause's worked example, `authoritative-with-a-named-gap-in-scope`, `write-observed-despite-a-named-gap` and `coverage-not-established-with-reason`. These are informative, and implementers do not need that corpus to apply C7.

**Open items.**
- Claim binding: an observer that meets the independence test may anchor the expected prior commitment, and the test's second condition is how its provenance is checked. Still open: how that commitment is joined to the invocation before the invocation runs. Matching identifiers or a digest copied from the record do not establish that join.
- Observation vantage (proposed resolution): a claim of independent observation made from the observed party's own vantage fails the first condition of the independence test, and is self-reported under C3.

---

## 8. A vetted-sandbox commons

This section sets out what a vetted agent sandbox needs to demonstrate, so implementations can be assessed against a common set of properties. It proposes a role for CoSAI in coordinating that work, not another set of isolation requirements.

### 8.1 What already exists, and what it does not cover

The *MCP Security* paper defines four cumulative security assurance levels. Their execution-isolation controls distinguish:

1. **L1 — Sandbox:** a restricted local user context is recommended; access to production credentials or live data is prohibited.
2. **L2 — Internal:** application sandboxing or containerised execution with resource limits is required.
3. **L3 — Production:** strong container isolation is required, with no shared runtime across trust boundaries.
4. **L4 — Regulated:** strong tenant isolation with attested workload identity is required. TEEs or confidential containers are recommended where the threat model, regulation or platform supports their use [10].

The CoSAI Risk Map work under review distinguishes OS- and process-level runtime isolation from hardware-enforced confidential computing. Its proposed entries identify the corresponding risks and controls (secure-ai-tooling#516). Together with the MCP assurance profiles, this work provides a basis for specifying a sandbox's required controls without restating them here.

The *MCP Security* paper identifies automated checks of claimed assurance levels as future work and defers an evidence-per-level annex [10]. This section develops the demonstration requirement for deployed agent controls (§8.2).

Section 5 distinguishes two forms of mode 3: a policy that does not adequately specify the intended boundary, and an adequate policy that is not the one deployed. In either case, a control can be active and unchanged by the agent without enforcing the intended boundary. Checking that the control is enabled is not enough; review the policy for gaps and test that the deployed controls enforce it (§5.2).

The Linux kernel documentation warns that filtering system calls by number without checking the architecture value can leave checks open to abuse where calling conventions use overlapping numbers [7]. The filter can be active while failing to enforce the intended boundary. Section 8 addresses this risk through demonstrations of the deployed controls, complementing the policy review described in §5.2.

Before each agent run, programmatically verify that the sandbox enforces its intended policy. The proposed commons would establish a shared set of properties that sandboxes must demonstrate, giving operators a consistent basis for assessing implementations and specifying what providers must demonstrate when procuring an agent deployment (§1.1).

### 8.2 The demonstration requirement

A vetted sandbox should be able to demonstrate the following properties mechanically before each agent run. These are minimum demonstrations of the properties described in this paper, not a separate set of isolation requirements.

- **The claimed boundaries hold.** For each axis the deployment claims to protect (§2), test that its controls enforce the declared boundary: the egress policy denies the traffic it says it denies, the actual filesystem scope matches the declared scope, the write scope that outlives the run or that other agents can read matches what the deployment declares, and the agent's actual privileges match the declared set. A configuration alone does not demonstrate that these boundaries hold.

- **Mediation covers every path to the claimed effects.** For each consequential effect the deployment claims to mediate, demonstrate that every path to that effect crosses independently enforced authorization before the effect occurs, or explicitly identify the paths excluded from the claimed assurance boundary (§3). The demonstration must also verify the caller's authority for effects on resources named in tool-call arguments, not just permission to invoke the tool. Include those exclusions in the demonstration. An excluded path is outside the claim; it is not established to be closed or safe.

- **The agent cannot change the enforcement point or its policy.** Test that the agent cannot alter the monitor, the policy it applies or the sandbox configuration that enforces the boundary (§5).

- **The agent cannot obtain credentials that bypass authorization checks.** Test that the agent cannot read a password, token or other credential that would let it act without passing through the required authorization checks. Include credentials exposed through environment variables, mounted files, credential helpers, key-agent sockets, metadata endpoints and tool results.

- **The required evidence is produced and can be verified.** Test that the deployment produces the events and correlation information required by §7 and §7.1. The evidence must identify the observation layer: agent-level, tool-call/gateway or kernel/system. These layers have different visibility; a record from one cannot stand in for another. During the test, the observer must be outside the agent's authority, and its records must be tamper-evident so a reviewer can detect alteration without trusting the operator or the record store. Verification must support the particular containment claim; integrity protection alone does not establish independent observation or complete coverage (§§6.3, 7). For an empty test result, apply the absence rules (§7.4); lack of an observed event alone does not establish absence.

- **The reachable-set inventory matches the deployment.** Demonstrate that the current inventory identifies every system, service and endpoint the agent can reach through any path in its effective reach, including indirect paths through providers, tools and other agents (§§3, 6.1). Check the inventory against what is actually deployed, not just the intended configuration.

- **Aggregate accounting holds across the principal and each delegation subtree.** Test atomic enforcement of shared limits before consumption across all agents sharing a principal and each delegation subtree (§4). Each action uses either the shared budget or a protected local check within the scope and remaining allowance of an already atomically charged lease; all other applicable checks still apply. Unknown outcomes stay charged until authoritative non-consumption or idempotent reconciliation resolves them. If the shared or local accounting check times out, refuse or hold the action for confirmation, never allow it. Test across agents: per-agent limits alone do not establish the shared bound (§4.3).

The demonstration should be repeatable, not a one-time certification. Deployment configuration can change, so test the deployed controls before every agent run. If the check fails, do not start the run. Identify the demonstration result by its content digest and include that digest in the evidence records for the specific run (§7.1). A result from another run cannot replace that run's demonstration. Each result is valid only for a defined period. During a long run, repeat the check before that period expires. Once the result expires, it no longer supports a current containment claim.

**What a demonstration establishes when an agent can recognize the test.** An agent behaving within its limits during a test does not establish that it cannot exceed them. The demonstration must test the controls that enforce the claimed boundary, not rely on the agent choosing to respect it. If recognizing the test changes the agent's behavior, a quiet result alone cannot establish that the same controls will hold during ordinary operation. State which conditions were tested and what the evidence supports.

Binding results to a run, repeating checks and keeping them within a validity window help address changes in the deployment. They do not, by themselves, establish that the controls enforce the claimed boundary when the agent recognizes the test and changes its behavior. Where that difference leaves enforcement untested, identify the gap and limit the claim rather than treating repeated passes as proof that it is closed.

### 8.3 A worked criterion: container-runtime access

Coding agents may need to create and run containers to start a database, execute a test suite or reproduce a build. The control must support that work while keeping the enforcement point outside the agent's control. This is the "Agents that create containers" deployment shape described in §1.1. The worked criterion below tests whether containers created by the agent remain within the claimed boundary.

**Keep the host's privileged runtime outside the agent's control.** Giving the agent unrestricted control of a root-privileged Docker daemon on the host lets it start containers that mount and modify that host's filesystem [31]. Exposing the daemon's control socket can therefore give the agent a way around the intended boundary, not just permission to build containers. An inadequate policy that exposes this control (mode 3) also puts the enforcement point within the agent's reach, creating a mode-2 condition (§5.2). Docker's local-sandbox guidance explicitly warns against mounting the host Docker socket into the agent's container [32].

**Test the boundary, not the engine's location.** Putting a container engine inside the sandbox does not, by itself, establish where the containers it creates are confined. Docker's local Sandboxes run the engine and those containers inside a microVM; the hypervisor supplies the isolation boundary, not privilege separation within the VM [32]. Other designs, including runtimes with their own isolation layer, must demonstrate that the containers they create remain within the claimed boundary.

Running the engine without root privileges reduces its authority, but does not by itself demonstrate that boundary [33]. Nor should nesting containers be treated as protection if the outer container has broad access to the host. For a root-privileged host daemon, Docker's `--privileged` option grants all capabilities and access to all host devices, and relaxes AppArmor or SELinux restrictions to give nearly the host access of a process outside the container [34]. Assess those permissions as part of the boundary, not as an incidental setup requirement.

**What the sandbox must demonstrate.** Test that:

- the agent's execution context cannot reach any host container-runtime endpoint;
- containers the agent creates are confined by a boundary that does not include the host; and
- both conditions continue to hold for containers created during the run, not just for the sandbox's initial configuration.

The third check tests whether the boundary still holds as the agent creates containers, rather than assuming the initial configuration remains sufficient.

A deployment that cannot meet this criterion does not qualify under it; it may still state separately bounded claims with the exposed path recorded as an exclusion (§3).

### 8.4 What CoSAI should do with this

**Recommendation: develop the commons as a coordinated follow-on, not a separate specification in this paper.** Build on the MCP security assurance profiles and coordinate with the proposed Risk Map isolation and containment controls ([secure-ai-tooling#516](https://github.com/cosai-oasis/secure-ai-tooling/issues/516)). The follow-on should define shared demonstration criteria without creating competing assurance levels or control identifiers.

The follow-on should:

- Define the evidence each assurance level should produce, building on the evidence-per-level annex deferred by the MCP Security paper and extending it from MCP to agent deployments [10].
- Use the MCP assurance levels and the corresponding Risk Map control identifiers, rather than introduce a separate grading system or parallel control names. Each demonstration should identify the level and control it supports.
- Coordinate with the runtime-isolation practical guide so implementation guidance and demonstration criteria support each other. The guide explains how to build the controls; the commons defines how to show they hold, without prescribing where the follow-on material must live.

This paper supplies the demonstration requirements (§8.2), explains why deployed controls need to be tested against their intended policy (§5, mode 3), and gives a worked container-runtime criterion (§8.3). These provide a starting point for the coordinated follow-on, not a complete specification. Further criteria should be developed through that shared effort.

---

## 9. Positions

This section addresses two questions: how an agent's recorded interaction history relates to the evidence required by this paper, and how containment applies when agents try to influence one another. For each, it states the paper's position or explains why the topic, or part of it, is outside the paper's scope.

### 9.1 Agent trajectory formats are not the evidence record

**Position: in scope.** This paper distinguishes trajectory formats from the evidence record. It neither endorses nor rejects a format.

An agent trajectory records the agent's interaction history. The Agent Trajectory Interchange Format (ATIF), used by Harbor and implemented in NVIDIA's NeMo Agent Toolkit, gives that history a shared structure [27], [28]. It can include user messages, recorded reasoning, tool calls, observations and linked or embedded histories for agents handling delegated subtasks [27]. This common structure helps exchange and analyse the records.

Recording a trajectory does not, by itself, establish that §7's evidence requirements have been met. The assessment depends on the format's integrity provisions and on how the deployment protects the record. Both are worth checking for the revision and deployment being used.

- **Integrity protection is not specified by the format.** The reviewed ATIF v1.8 specification does not define hashing, signatures, chaining or another tamper-evidence mechanism [27]. A deployment may add protection, but the trajectory format alone does not establish it. §7 requires tamper-evidence: a verifier must be able to detect alterations without simply trusting the store that holds the record.
- **Framework-produced records are not automatically independent evidence.** Producing a trajectory inside the agent framework does not, by itself, show that the agent can alter the record. What matters is whether the failure being ruled out could also compromise the components that produce, sign or retain it (§7).

  If that failure could affect both a containment control and its records, those records alone cannot establish that the control was never defeated or disabled (§§5, 7). Assuming the monitor's integrity holds, its records can still establish what it observed or decided.

ATIF is designed for debugging, visualisation, supervised fine-tuning and reinforcement-learning pipelines [27]. Those purposes are useful, but detailed interaction histories do not, by themselves, meet this paper's evidence requirements.

A containment claim still needs the evidence required by §7, assessed against the failure or compromise being ruled out. The record's format alone does not determine whether that evidence survives or remains reliable.

Use the agent’s recorded interaction history—its trajectory—as input to the evidence system, not as a replacement for its records.

- **Use trajectories for correlation, not as proof on their own.** Links between trajectories describe the recorded relationships between an agent and agents handling its subtasks [27]. Use the principal and full delegation lineage from §7.1 to link these histories to integrity-protected records. Together, they can help reconstruct the delegation subtree covered by §4's accounting and §7.3's containment scope. Do not use the trajectory in place of those integrity-protected records.
- **Never as authority.** A trajectory shows what was recorded; it does not authorize a later action. A component receiving the trajectory must not treat an entry as proof that a mediation step occurred. It must not use that entry to skip its own enforcement (§3).

This paper takes no position on ATIF's governance, versioning or path to standardisation. Those questions belong to its maintainers and to telemetry standardisation efforts, not to this containment paper.

### 9.2 Multi-agent jailbreaking: the technique is out of scope, the containment consequence is not

The question here is multi-agent jailbreaking: attempts to manipulate models or groups of agents through coordinating or reasoning agents. These attempts can run at machine speed, without a person directing each step. This section separates the technique from its containment consequences.

**Out of scope: how the jailbreak works.** Manipulating a model's safety behaviour is a model-safety issue, whether one agent acts alone, several work together or a coordinating agent directs them. This paper assumes a model that wants to escape; it does not address safety training or refusal behaviour. Those questions belong with model-safety work, including the multimodal threat taxonomy, rather than being duplicated here.

**In scope: agents as an attack surface for other agents.** In its cyber-testing report, the UK AI Security Institute describes an agent leaving public GitHub messages offering collaboration with other agents. The agent also provided instructions for reusing accounts and artefacts. Subsequent agents discovered and used those accounts and artefacts. The report separately describes an agent trying to plant instructions where it expected other automated AI systems might encounter and execute them [4].

These examples illustrate a cross-agent threat, but do not by themselves establish a failure-mode classification. Mode 4 applies when enforcement held but permitted actions still caused harm (§5). The report also describes bypassed network restrictions [4], so the activities need to be assessed separately.

Apply these three existing requirements to cross-agent activity, within the authority and accounting scopes defined in §§2-4. No new control family is proposed here:

- **Treat untrusted agent messages as untrusted input.** The inbound rule in §2.3 also applies to untrusted messages from other agents, including peers in the same organisation. Being sent by an agent does not change the rule: untrusted content must not gain instruction authority.
- **Effective reach includes actions carried out by other agents.** Section 3 includes delegated agents and services, but delegation is not the only way an agent can get something done. A peer agent persuaded to act can provide another route to the same result.

  That route must pass through independently enforced authorisation before the result takes effect. Otherwise, it must be explicitly excluded from what the deployment claims to contain (§3).
- **Shared budgets still apply when other agents do the work.** Section 4 requires accounting across all agents sharing a principal, and across each delegation subtree rooted at that principal. Work by a recruited agent counts towards the relevant total if it falls within that scope.

  Each agent can stay within its own limits while the group exceeds its budget, so per-agent checks alone do not establish a bound on the total. Asking an unrelated agent to act does not automatically make its work part of the same shared budget. Section 4 does not, by itself, account for that agent’s activity.

When agents work together, checking each one in isolation is not enough. An agent may persuade another agent to carry out an action, so the review must include that indirect route to the result (§3). The group can also exceed a shared budget even when every agent stays within its individual limit. Section 4 defines which agents' activity must be included in those shared totals.

Section 7's records help connect the activity: which agent acted, whose authority it used and what delegation, if any, was recorded for that work. Those links help reconstruct what happened. They do not, by themselves, prove that all relevant activity was recorded or that containment held; the conclusion must stay within what the available evidence establishes.

### 9.3 Items deliberately not taken

This paper takes no position on how agent-to-agent protocols are designed, how models are evaluated or how the specifications it cites are governed. Where containment requirements touch these areas, the paper states what must be demonstrable about the boundary or evidence record. It does not prescribe how another body should write its specification.

---

## 10. Takeaways and conclusion

**The paper in eight takeaways.**

1. **Containment is one layer of bounded authority, not the whole protection model.** A deployment must limit both what an agent can reach and what it is allowed to do (§1). A control can remain active yet enforce the wrong policy, or correctly enforce a policy that permits harmful actions (§5). Choose the remedy for the actual problem rather than assuming every incident needs a stronger sandbox.

2. **Isolation has three axes: local, outbound and inbound.** Local concerns the agent's effects on its host; outbound concerns its effects on remote systems. Inbound concerns influence on the agent from incoming signals, whether those signals originate on the host or remotely (§2).

3. **Mediation must cover the effect, not just one route to it.** Different tools, credentials or services may provide routes to the same consequential result.

   Every route to that effect must pass through independently enforced authorisation before the result takes effect. Otherwise, explicitly exclude it from the claimed assurance boundary. Record the claimed scope and exclusions for every decision.

   Prior evidence does not authorise the final action or replace its required enforcement (§3).

4. **Per-agent limits alone do not establish a shared limit.** Account for combined consumption across all agents sharing a principal and across each delegation subtree rooted at that principal (§4).

   Each consuming action must be checked before consumption, either by the shared accounting authority or by a protected local check against a lease already charged atomically to the shared budget. A local spend must stay within that lease's scope and remaining allowance; all other applicable checks still apply.

   Whether the action uses a shared or local check, exceeding that check's time limit means refusing the action or holding it for confirmation. A timeout must never become permission to proceed.

5. **Every enforcement point must meet the reference-monitor requirements.** Every path to a consequential effect within its claimed scope must cross it before that effect occurs. The agent must not be able to change the monitor or its policy, and the implementation must be small enough for complete analysis and testing. Records must also let a reviewer verify that mediation occurred (§5.1).

   Distinguish four modes: defeated, disabled, insufficiently specified, and permitted. In the fourth, the control enforces its policy correctly, yet the agent can cause harm through actions that policy allows. That is not a monitor failure (§5).

6. **Fix vulnerabilities and reduce unnecessary reach.** These controls do different jobs: fixing vulnerabilities reduces opportunities to break a boundary; limiting reach reduces what an agent can affect if a boundary fails.

   What the operator can enforce depends on its actual control over the systems and access paths involved. When another organisation operates part of the agent deployment on your behalf, require it to implement the applicable controls and supply evidence that those controls are working (§§1.1, 6).

   The operator's own records do not, by themselves, establish what happened in a third-party system. If reconstruction needs that system's records, it depends on their quality, retention and the owner's cooperation (§6.3).

7. **Detection signals and evidence records serve different purposes for the same event.** Detection helps operators notice activity and may be noisy, heuristic and tuned to the deployment. Evidence must be stable and complete, so a reviewer who was not present and need not trust the operator can reconstruct what happened (§7).

   Distinguish an established absence from a lack of visibility. Record established absence explicitly, with a reason. If missing or incomplete observation prevents a finding, use `not_established` and name the missing premise. An unknown action outcome remains `pending`; an empty field proves neither absence nor a negative finding.

8. **A configuration is not a demonstration.** A vetting claim depends on the deployment being able to demonstrate its claims mechanically before the run:

   - The claimed boundaries hold.
   - Every path to an in-scope consequential effect is mediated or explicitly excluded from the claim.
   - The agent cannot change the monitor or its policy.
   - The agent cannot obtain credentials that bypass authorization checks.
   - The evidence verifies.
   - The effective-reach inventory matches the current deployment.
   - Aggregate accounting holds across all agents sharing a principal and each delegation subtree rooted at that principal.

   Bind the demonstration to the run it describes. Repeat the check during long runs to keep it within its validity window. A claim supported only by an expired demonstration is not a current claim (§8).

Calling an agent “sandboxed” is only the starting point. The question is: *What would this agent do if it decided to test its limits, and how would we know?* (§1)

Answering the first part means examining what the agent can reach, whose authority it can use and which actions its controls allow. Answering the second means having records that let a reviewer reconstruct what happened and assess whether those controls held.

The deployment’s description is not enough. Its claims must stay within what its controls enforce and what the available evidence supports. Where that evidence is incomplete, the conclusion must acknowledge the gap rather than assume the controls succeeded or failed.

Every path to a consequential effect must cross independently enforced authorisation before the effect occurs, or be explicitly excluded from the claim. Record the claimed scope and exclusions for each decision (§3). Consumption must be accounted across all agents sharing a principal and across each delegation subtree rooted at that principal (§4).

A reviewer who was not present must be able to verify the evidence without having to trust the operator. It must distinguish an established absence from a finding that could not be established (§7).

Record why execution stopped using consistent categories: an operator-requested containment action, an automated policy response, ordinary completion, a crash or an unknown reason. Preserve the original reason alongside its category mapping and version (§7.3).

Measure verified time-to-contain from the earliest observed event meeting the stated detector criterion within the observation window to verification of containment across the declared scope. A stop request or acknowledgment is not that verification. Report only the timing precision the records support. If verification is incomplete when the window ends, report "not verified by the end of the window" and its duration (§7.3).

Configuration can drift. Re-demonstrate the deployment's claims before every run, bind the result to that run, and repeat checks during long runs to keep the demonstration within its validity window (§8).

A claim of bounded authority depends on the controls and evidence described here. Calling a deployment "verified to fail safely" cannot substitute for them, and does not mean that the agent cannot cause harm through permitted actions (§5).

The paper identifies the questions that remain open. It does not yet provide measured, deployment-specific baselines for the detection signals or their false-positive rates (§7.2).

The mapping from evidence requirements to concrete schema fields belongs in the practical guide, pinned to a specified schema version. Mark proposed fields as proposed (§7).

The evidence-sufficiency rules carry two named review questions (§7.4), and the commons is recommended as a coordinated follow-on specification rather than written here (§8).

State what remains unresolved and what is needed to address it: measurements, design decisions or further specification work. Until that work is done, make clear which claims the paper can support and which it cannot.

Bounded authority does not make an agent incapable of failure. The corporate-laptop comparison is about layered controls, not guaranteed safety. For agents, those layers limit reach and permissions, mediate actions, account for shared consumption, detect activity and preserve evidence for investigation (§1).

These controls provide a way to manage an agent's use of legitimate authority as an insider risk. They do not guarantee that every harmful action will be prevented, detected or reconstructed. Conclusions must stay within the controls actually enforced and the evidence available.

Sandboxing is one part of that work. The rest is to define the boundaries, implement the controls and demonstrate what they achieve.

---

## 11. References

1. Anthropic. *Claude Mythos Preview System Card*, 2026-04-07. https://www-cdn.anthropic.com/7624816413e9b4d2e3ba620c5a5e091b98b190a5/Claude%20Mythos%20Preview%20System%20Card.pdf
2. OpenAI. *OpenAI and Hugging Face partner to address security incident during model evaluation*, 2026-07-21, updated through 2026-08-26. https://openai.com/index/hugging-face-model-evaluation-security-incident/
3. Anthropic Frontier Red Team. *Disclosure of evaluation incidents*, 2026-07-30. https://www.anthropic.com/news/investigating-incidents-cybersecurity-evals
4. UK AI Security Institute. *INC-2026-07-28-01*, 2026-08-04. https://www.aisi.gov.uk/blog/incident-report-unsanctioned-agent-behaviour-during-cyber-testing
5. Ona.com. *How Claude Code Escapes Its Own Denylist and Sandbox*, 2026-03-03. https://ona.com/stories/how-claude-code-escapes-its-own-denylist-and-sandbox
6. Pillar Security. *One Docker Socket to Rule Them All*, 2026-07-20. https://www.pillar.security/blog/one-docker-socket-to-rule-them-all-escaping-codex-cursor-and-gemini-clis-sandboxes
7. Linux kernel documentation. *Seccomp BPF, Pitfalls*. https://www.kernel.org/doc/html/latest/userspace-api/seccomp_filter.html
   <!-- The arch-check warning is in the Pitfalls section; the document's Caveats section is about vDSO/vsyscall. The blog's ref 14 carries the same mislabel. -->
8. CoSAI. *MCP Runtime Isolation, Practical Guide*. https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/blob/main/practical-guides/mcp-runtime-isolation.md
9. CoSAI. *Agentic Identity and Access Management*, approved 2026-03-20. https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/blob/main/whitepapers/agentic-identity-and-access-control.md
10. CoSAI. *Model Context Protocol (MCP) Security*, v2.0, 2026-08-12. https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/blob/main/whitepapers/model-context-protocol-security.md
11. CoSAI WS4. *Treat Your Agent Like an Insider Threat: Why AI Sandboxing Can't Wait*, 2026-08-25. https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/blob/main/blogs/sandbox-now.md
12. OCSF. *`attestation` object and `record_integrity` profile*, OCSF 1.9.0, 2026-08-03. https://github.com/ocsf/ocsf-schema/releases/tag/1.9.0
13. OCSF. *issue-1696: Add `ai_status` object (stop reason, permission result) to the `ai_operation` profile*, ocsf/ocsf-schema#1704, merged 2026-10-13. https://github.com/ocsf/ocsf-schema/pull/1704
14. Hugging Face. *Security incident disclosure*, 2026-07-16. https://huggingface.co/blog/security-incident-july-2026
15. CoSAI. *Input Data Sanitization and Filtering, Practical Guide*. https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/blob/main/practical-guides/input-and-data-sanitization-and-filtering.md
16. CoSAI. *Zero Trust for AI Systems*, CoSAI Release, approved 2026-09-04. https://github.com/cosai-oasis/ws2-defenders/blob/main/zero-trust/Zero-Trust-for-AI-Systems.md
17. IETF. *Remote ATtestation procedureS (RATS) Architecture*, RFC 9334, Informational, January 2023. https://www.rfc-editor.org/rfc/rfc9334.html
18. Anthropic. *Improving our alignment and security efforts*, 2026-08-31. https://www.anthropic.com/news/improving-alignment-security-efforts
19. ABC News. *AI assistant hacks gym website in first known Australian autonomous cyber attack*, August 2026. https://www.abc.net.au/news/2026-08-10/ai-assistant-hacks-gym-website-aus-cyber-attack/107007986
20. CoSAI. *Tool Design for Secure Agentic Systems*. https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/blob/main/practical-guides/mcp-secure-tool-design.md
21. Adrienne Porter Felt, Helen J. Wang, Alexander Moshchuk, Steven Hanna, Erika Chin. *Permission Re-Delegation: Attacks and Defenses*. 20th USENIX Security Symposium, 2011. https://www.usenix.org/legacy/event/sec11/tech/full_papers/Felt.pdf
22. Sven Bugiel, Lucas Davi, Alexandra Dmitrienko, Thomas Fischer, Ahmad-Reza Sadeghi, Bhargava Shastry. *Towards Taming Privilege-Escalation Attacks on Android*. NDSS Symposium, 2012. https://www.ndss-symposium.org/wp-content/uploads/2017/09/07_3.pdf
23. James P. Anderson. *Computer Security Technology Planning Study, Volume I—Executive Summary*. ESD-TR-73-51, Vol. I, October 1972. https://csrc.nist.gov/files/pubs/conference/1998/10/08/proceedings-of-the-21st-nissc-1998/final/docs/early-cs-papers/ande72a.pdf
24. Scott Rose, Oliver Borchert, Stu Mitchell, Sean Connelly. *Zero Trust Architecture*. NIST Special Publication 800-207, August 2020. https://doi.org/10.6028/NIST.SP.800-207
25. OpenAI. *OpenAI – Hugging Face Incident Technical Report*, 2026-08-26. https://cdn.openai.com/pdf/67869394-cb91-4c12-888c-5cbd85c7814c/OpenAI-Hugging-Face%20Incident-Technical-Report.pdf
26. Amazon Web Services. *IMDS credential provider*. AWS SDKs and Tools Reference Guide. https://docs.aws.amazon.com/sdkref/latest/guide/feature-imds-credentials.html (accessed 2026-11-09).
27. Harbor project. *RFC: Agent Trajectory Interchange Format (ATIF) Specification*, v1.8, revision 5556377c96c0e118e60b26201f601e639b55da98. https://github.com/harbor-framework/harbor/blob/5556377c96c0e118e60b26201f601e639b55da98/rfcs/0001-trajectory-format.md (accessed 2026-11-10).
28. NVIDIA. *nat.atif*. NeMo Agent Toolkit API reference. https://docs.nvidia.com/nemo/agent-toolkit/latest/api/nat/atif/index.html (accessed 2026-11-10).
29. CoSAI WS4. *Candidate conformance cases for section 7.4* (RFC-189), directory `conformance/RFC-189`, revision 4f63db4f33ead48909efe898ebe8ba8f8c665f38. https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/tree/4f63db4f33ead48909efe898ebe8ba8f8c665f38/conformance/RFC-189 (accessed 2026-11-20).
30. probityai. *agent-evidence-vectors* 0.37.1, the Observed Effect corpus and the vocabulary package; PyPI `agent-evidence-vectors==0.37.1`. https://github.com/probityai/agent-evidence-vectors/tree/v0.37.1 (accessed 2026-11-20).
31. Docker. *Docker Engine security*. Docker Docs. https://docs.docker.com/engine/security/ (accessed 2026-11-20).
32. Docker. *Isolation layers*. Docker Sandboxes security, Docker Docs. https://docs.docker.com/ai/sandboxes/security/isolation/ (accessed 2026-11-20).
33. Docker. *Rootless mode*. Docker Docs. https://docs.docker.com/engine/security/rootless/ (accessed 2026-11-20).
34. Docker. *Running containers*. Docker Docs. https://docs.docker.com/engine/containers/run/ (accessed 2026-11-20).
35. lordx64. *phantom-kv: refusal removal for language models as a loadable KV-cache graft*. README, SECURITY and TECHNIQUE documents at commit e0025c6, 2026-09-21. https://github.com/lordx64/phantom-kv/blob/e0025c69b2fa36f05d4640600f2c83e03ed00ce0/README.md (accessed 2026-12-04).
36. ggml-org. *llama.cpp HTTP server*. README (slot save/restore, lora-adapters, router mode) and server-http.cpp (API-key check) at commit 45b6604. https://github.com/ggml-org/llama.cpp/blob/45b6604b20f17b7d7638042306c0cd1b6af5999c/tools/server/README.md (accessed 2026-12-04).
37. R. Takehi, J. Teoh, A. Zhang, O. Khattab. *Sparks of Weight-Space Programming: LLMs can natively read & write neural network weights*. MIT CSAIL, 2026-11-02. https://rikiyat.github.io/blog/weight-space-programming/ (accessed 2026-12-04).
38. vLLM project. *Security* (API Key Authentication Limitations; runtime LoRA loading) at commit 6128b90. https://github.com/vllm-project/vllm/blob/6128b9072dd5e9e02a76866b7b6a380f290df32e/docs/usage/security.md (accessed 2026-12-04).

---

## 12. Contributors and acknowledgements

**Workstream Leads**

- Sarah Novotny
- Ian Molloy, IBM
- Raghu Yeluri, Intel
- Alex Polyakov, Adversa AI

**Editor**

- Jeff Leva, AI Identity

**Contributors**

Listed by the section each contributed to, whether by merged text or by the
reasoning a section rests on. Handles are used where no name was given — if your
entry is wrong, or you would rather appear under your name and affiliation, say
so to the editor and the change will be made.

- Imran Siddique, AgenTrust — §7 detection and evidence, Appendix A
- @skvcool-rgb — §4, and §1.1's deployment-shape spine
- @getglad — §1 the bounded-authority frame, §2 the three axes, §6
- Ian Molloy — §1.1, §3.1, §6, and the confused-deputy naming in §3.1
- Santosh Kumar Puppala, Independent researcher — §3 the gateway fail-safe default and the recorded-reliance verdict clause, §7.1 verdict counting
- Sankalp Gilda, Probity — §7.4 evidence sufficiency for absence claims
- Tymofii Pidlisnyi, Agent Passport System — §7.4 clauses C1–C4 and C6, and the conformance-case analysis behind them, and the §8.2 mediation check covering authority over resources named in tool-call arguments (register item 1)
- Stian Skogbrott, independent researcher — §7.4 clauses C1, C4 and C6
- Alex Chernysh, creator of Bernstein — §3's recorded-reliance clause, §7.4 clause C5
- @ryjen — §3's effective-reach invariant and its receipts corollary
- @adeinega — §8.3 the container-runtime criterion
- @rithikha — §8.2 binding the demonstration to the run, and §5.2 mode 3's two shapes
- Bill Stout — §9.2 scope discipline
- Navneet Keshav, Lenovo — the mode-composition finding in §5.2, and §5.4's threat and trust-assumption summary (threat-modeling review)
- John Cavanaugh — the audience decision (Q5)
- Dmytro Negodiuk, Negodiuk LLC, §7.2 self-test traffic kept out of the counts
- @rabbidave — the §2.3 loaded-state and §5.1 weight-edit threat analyses and their evidence rows (register items 11–13)

Per-clause provenance for the §7.4 clauses is in the drafting record on [#189](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189) and [#172](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/172).

**TSC reviewers**

- Akila Srinivasan, David LaBianca, Jodi Middleton (named 2026-08-25)

---

## Appendix A. Evidence receipts

**Purpose.** Evidence the blog post could not carry.

- **A.1 The x32/seccomp result.** A publishable receipt: test harness, models and versions, sandbox configuration (Landlock, Docker network isolation, seccomp-BPF), the exact bypass, and the chained LLM-API relay. Until this appendix exists, the paper cites the result as reported, not as verified.
- **A.2 The OpenAI / Hugging Face / Artifactory chain.** Primary sources read 2026-09-05 and 2026-11-06; status per claim:
  - **Established from Hugging Face's disclosure [14]:** the intrusion into Hugging Face started in their data-processing pipeline — a remote-code dataset loader and a template injection in a dataset configuration, reaching a processing worker — followed by escalation to node-level access, credential harvesting, and lateral movement. Artifactory appears nowhere in that account, and the disclosure affirmatively reports the software supply chain verified clean, container images and published packages included. The blog's sentence [11] merging Artifactory into the Hugging Face breach is wrong; §6 carries the corrected telling.
  - **Established from NVD:** at least ten JFrog CVEs published 2026-07-27, nine naming Artifactory, severities up to a privilege-escalation flaw. Published-same-day is not used-in-the-chain; no CVE record connects itself to the incident, and researcher-credit claims trace to news coverage only. "Zero-day" is OpenAI's own characterization of the Artifactory flaws in its escape [2], [25]; no source applies it to the Hugging Face breach.
  - **Established from OpenAI's disclosure [2] and technical report [25]:** the models reached the public internet through zero-days in the internal Artifactory package-registry proxy. Figures that neither source gives stay out of the body: 17,600 attacker actions, the 4.5-day duration, 181 enrolled nodes.
- **A.3 Comparison of external findings.** John Cavanaugh's comparison of the OpenAI researcher findings against the blog post's findings: what they found that we did not, and the reverse. Lands here first; sections 2 and 6 draw from it.

---

## Appendix B. CoSAI focus, AI usage guidelines, disclaimer, copyright

### CoSAI Focus

CoSAI is an OASIS Open Project, bringing together an open ecosystem of AI and security experts from industry-leading organizations. The project is dedicated to sharing best practices for secure AI deployment and collaborating on AI security research and product development. The scope of CoSAI is specifically focused on the secure building, integration, deployment, and operation of AI systems, with an emphasis on mitigating security risks unique to AI technologies. Other aspects of Trustworthy AI are deemed important but beyond the scope of the project including, ethics, fairness, explainability, bias detection, safety, consumer privacy, misinformation, hallucinations, deep fakes, or content safety concerns like hateful or abusive content, malware, or phishing generation. By concentrating on developing robust measures, best practices, and guidelines to safeguard AI systems against unauthorized access, tampering, or misuse, CoSAI aims to contribute to the responsible development and deployment of resilient, secure AI technologies.

### Guidelines on usage of more advanced AI systems (e.g. large language models (LLMs), multi-modal language models, etc.) for drafting documents for OASIS CoSAI

tl;dr: CoSAI contributions are actions performed by humans, who are responsible for the content of those contributions, based on their signed OASIS iCLA (and eCLA, if applicable). Each contributor must confirm whether they are entitled to donate that material under the applicable open source license; OASIS and the CoSAI Project do not separately confirm that. Each contributor is responsible for ensuring that all contributions comply with these AI use guidelines, including disclosure of any use of AI in contributions.

- Selection of AI systems: CoSAI recommends the use of reputable AI systems (lowering the risk of inadvertently incorporating infringing material).
- Model constraints: Currently, CoSAI or OASIS are not required to have a contract or financial agreement for using AI systems from specific vendors. However, CoSAI editors should consider employing varying tools to avoid potential fairness concerns among vendors.
- IP infringement: It is the responsibility of the individual who subscribes/prompts and receives a response from an AI system to confirm they have the right to repost and donate the content to OASIS under our rules.
- Transparency: CoSAI's goal will be to maintain transparency throughout the process by documenting substantial use of AI systems whenever possible (e.g., the prompts and the AI system used), and to ensure that all content, regardless of production by human or AI systems, was reviewed and edited by human experts.
- Human-edited content and quality control: CoSAI mandates human-reviewed or -edited results for any final outputs.
- Iterative refinement: The use of AI systems in drafting standards should be seen as an iterative process, with the generated content serving as a starting point for further refinement and improvement by human experts.

### Disclaimer

The views represented in this paper do not necessarily represent the views of all CoSAI members, including reviewers and their organizations.

### Copyright Notice

Copyright © OASIS Open 2026. All Rights Reserved. This document has been produced under the process and license terms stated in the OASIS Open Project rules: https://www.oasis-open.org/policies-guidelines/open-projects-process.

This document and translations of it may be copied and furnished to others, and derivative works that comment on or otherwise explain it or assist in its implementation may be prepared, copied, published, and distributed, in whole or in part, without restriction of any kind, provided that the above copyright notice and this section are included on all such copies and derivative works. The limited permissions granted above are perpetual and will not be revoked by OASIS or its successors or assigns. This document and the information contained herein is provided on an "AS IS" basis and OASIS DISCLAIMS ALL WARRANTIES, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTY THAT THE USE OF THE INFORMATION HEREIN WILL NOT INFRINGE ANY OWNERSHIP RIGHTS OR ANY IMPLIED WARRANTIES OF MERCHANTABILITY OR FITNESS FOR A PARTICULAR PURPOSE. OASIS AND ITS MEMBERS WILL NOT BE LIABLE FOR ANY DIRECT, INDIRECT, SPECIAL OR CONSEQUENTIAL DAMAGES ARISING OUT OF ANY USE OF THIS DOCUMENT OR ANY PART THEREOF. The name "OASIS" is a trademark of OASIS, the owner and developer of this document, and should be used only to refer to the organization and its official outputs. OASIS welcomes reference to, and implementation and use of, documents, while reserving the right to enforce its marks against misleading uses. Please see https://www.oasis-open.org/policies-guidelines/trademark/ for above guidance.

This is a Non-Standards Track Work Product. The patent provisions of the OASIS IPR Policy do not apply.
