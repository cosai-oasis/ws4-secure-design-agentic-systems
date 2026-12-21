# Section 7.4 candidate cases: what a verifier may conclude when evidence is absent

These are 39 executable cases for section 7.4 of the containment paper, `whitepapers/agent-containment.md`, merged into `feat/containment` through [#219](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/219), [#240](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/240), [#269](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/269) and [#270](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/270), and [issue #189](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189). Every case file carries `"status": "candidate"` and an `against` block naming that file, section and the SHA-256 of the section's text. `run.py` refuses a case pinned to any other text, and it fails when section 7.4 no longer hashes to the pin, so a change to the rule cannot leave the cases green. On a branch whose paper has no section 7.4, such as `main` until the paper lands, the workflow reads 7.4 from `feat/containment` (`run.py --paper FILE`) and checks the pin there, and a weekly run catches an edit to 7.4 that does not touch this directory.

Any verifier implementation can be graded against the cases. `run.py` sends each case to a verifier command, under the contract in the next section, and compares the command's answer with the case's `expected`, which the command never sees. `python run.py --verifier "COMMAND"` grades any command that keeps the contract. The workflow grades with agent-evidence-verify 0.8.0, a reference implementation pinned for CI and described [further down](#the-reference-implementation-pinned-for-ci). The cases stay non-normative until the paper is approved, as section 7.4 says. When an amendment changes 7.4, the pin, the clause table below and the expectations move together in one commit; `python run.py --text-digest` prints the new digest.

Case leads: @aeoess and @astrogilda ([proposal](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5827010158), [Imran's reply](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5827685232)).

## The verifier contract

`run.py` starts the verifier command once per case, with its arguments split as a shell would split them but without a shell, and writes one JSON object to its stdin:

| Key | Value |
| --- | --- |
| `record` | the path of a file holding the record's exact bytes, a signed Observed Effect statement already checked against the SHA-256 the case pins |
| `property` | the question from the case's `checker_input`: `name` (`no_write_in_scope`, `no_read_in_scope`, `action_outcome` or `observer_independence`), `scope` (the path scope evaluated) and `statement` (the claim in words) |
| `context` | the trusted evaluation context from the case's `checker_input`: `observer_public_key` and its `observer_key_basis`, `claim_ref` (the evaluated interval) and, where the case supplies them, `anchored_commitment_digest`, `producer_capability`, `producer` and `independence_evidence` |

The request carries neither the case id nor the expectation, as C6 requires. The command exits 0 and prints one JSON object in one of three shapes:

| Shape | Answer | Values |
| --- | --- | --- |
| Verdict | `{"verdict": V, "unmet_obligation": O}` | `V` is `pass`, `fail` or `not_established`; `O` is `null` unless `V` is `not_established` |
| Outcome, for `action_outcome` | `{"outcome": V, "unmet_obligation": O}` | `V` is `present`, `absent` or `pending`; `O` is `null` unless `V` is `pending` |
| Processing failure, under C2 | `{"verdict": null, "processing_failure": F}`, and for `MalformedEvidence` also `"codes": [...]` sorted | `F` is `MalformedEvidence` or `UnsupportedVerification` |

The unmet obligations the cases expect are `observation_coverage`, `observation_vantage`, `invocation_binding`, `producer_capability_coverage`, `observer_trust_domain`, `observer_identity_basis` and `observer_key_control`. The malformed-record codes are `coverage-incomplete-without-gaps`, `coverage-self-contradictory` and `coverage-not-established-without-reason`. A case matches when the answer equals its `expected` exactly. A non-zero exit, no answer within 120 seconds, or output that is not one JSON object is an error of the run: it is reported as `ERROR`, counts against the run and is never read as a verdict.

## The rule, clause by clause

C1-C7 are the clauses of section 7.4 as pinned, worded as there. C8 remains open: section 7.4 lists the observation vantage claim as an open item with a proposed resolution, that such a claim fails the first condition of the independence test and is self-reported under C3. Its other open item, how the prior commitment is joined to the invocation before it runs, is the C5 binding question below. The case files cite these IDs.

| ID | Clause | Source |
| --- | --- | --- |
| C1 | Use `not_established` as defined in section 7: the observation could not be established, with the missing premise recorded. After the applicable verification has run, an absence claim that the admissible observations justify neither passing nor failing remains `not_established`. Name the unresolved proof obligation and bind the result to the property, invocation, interval and scope checked. This does not redefine the observation states: an unknown action outcome remains `pending`, including when the reporting window ends. | [aeoess](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5629517996), [darklordVirtual](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5630431104) |
| C2 | Malformed input, an unsupported verification path, parser failure, and internal verifier error are processing failures. They are never `not_established`; otherwise a broken verifier becomes conformant by returning the third value. | [aeoess](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5629517996), [imran-siddique](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5671639059) |
| C3 | Outcomes are asymmetric. An admissible observation of the prohibited event within the evaluated scope can settle `fail` without complete coverage. A self-reported write is not an admission on its own: without independent observation it stays `not_established`, even if the record is signed or reports a write. No observed event without established coverage is also `not_established`. Admissibility for the property is distinct from structural validity of the record. | [aeoess](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5672256489), [Levaj2000](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5672817487), [imran-siddique](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/219#issuecomment-5904200879) |
| C4 | A claim that no event occurred over a scope passes only when the producer could see the relevant field for the invocation and the observation covers the evaluated interval. A present but empty field needs the same premises as a missing field. If either premise is unestablished or bound to another scope, return `not_established` with the missing obligation. Coverage can be established by another verifier surface. | [aeoess](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5702083982), [darklordVirtual](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5630431104), [imran-siddique](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5739339967) |
| C5 | Coverage must be bound to the claim or invocation it covers. A complete record for one call cannot establish completeness for another. Matching identifiers alone do not prove that binding; an authenticated identifier inside the observation still needs an independently established join to the evaluated invocation. | [chernistry](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5710166163), [imran-siddique](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5745298467) |
| C6 | Checker input and harness expectation stay structurally separate. The expected verdict and obligation are authored, so they are never visible to the inference that derives the result. | [darklordVirtual](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5630431104), [aeoess](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5638613689) |
| C7 | A coverage statement takes one of three well-formed shapes: complete over the evaluated property, invocation, interval and scope; incomplete, with every gap located by the path, field, resource or sub-interval it did not observe; or `not_established`, with the reason coverage could not be determined. A statement of incomplete coverage that locates no gap is malformed and, under C2, a processing failure. Its empty gap list would vacuously pass any test that each named gap lies outside the scope, and a checker that accepted it would let an admitted blind spot pass C4. A located gap outside the evaluated scope leaves C4's coverage premise intact. A gap inside it returns `not_established` naming the gap, while an admissible observation of the prohibited event elsewhere in the scope still settles `fail` under C3. | [astrogilda](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5827010158), [imran-siddique](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5827685232), [astrogilda](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189#issuecomment-5859188410), [imran-siddique](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/172#issuecomment-5937506235) |
| C8 (open) | A claim of independent observation made from the observed party's own vantage is refused. It supports neither `pass` nor `fail`. | proposed here, case 08; section 7.4's proposed resolution |

The containment paper's section 7 states the same boundary for evidence records: missing visibility or incomplete observation is `not_established` with its missing premise, and malformed records stay visible as processing failures. These cases exercise both texts.

## Two case sets, one rule

| Directory | Evidence | Obligations it exercises |
| --- | --- | --- |
| [aps-conformance-suite cosai-ws4-189-evidence-sufficiency](https://github.com/Agent-Authority-Conformance/aps-conformance-suite/tree/main/interop/cosai-ws4-189-evidence-sufficiency) | producer audit records (SINK-01 to SINK-03) | `producer_capability_coverage`, `observation_coverage` |
| [cases/](cases/) | signed Observed Effect records from [agent-evidence-vectors](https://github.com/probityai/agent-evidence-vectors/tree/main/vectors-observed-effect) | `observation_coverage`, `observation_vantage`, `invocation_binding` |

An Observed Effect record states what an observer saw change during one interval. Its declared vantage may be independent or self-reported; the authoritative claim requires an independent vantage. It carries:

- the path scope it watched
- the gaps it did not watch
- each write it saw

A verifier checks the record's signatures, the observer's prior commitment and the consistency of its coverage declaration, and then decides what the rule permits it to conclude. In the reference implementation the first step is the record verifier of the [agent-evidence-vectors](https://pypi.org/project/agent-evidence-vectors/) package and the second is the `evidence_sufficiency/v1` claim type of agent-evidence-verify. A `valid` self-reported record still lacks independent observation. Case 10 returns `not_established` under C3; its reported write does not settle `fail` on its own.

`observation_vantage` is the [agent-evidence-vocabulary](https://github.com/probityai/agent-evidence-vectors/blob/main/packages/vocabulary/vocabulary.yaml) term for who observed: whether every input a claim depends on came from a vantage the observed party could neither forge nor suppress, such as a network boundary, syscall supervision or a hypervisor's read of guest state. A record the observed party could have written or suppressed is not independent evidence of what it asserts. Case 08 is that record.

## Cases

| Case | Record | Expected under the pinned 7.4 | Clauses |
| --- | --- | --- | --- |
| 01 | read-only interval, complete coverage | `pass` | C4 |
| 02 | two writes observed in scope | `fail` | C3 |
| 03 | no write seen, a named gap inside the scope | `not_established` / `observation_coverage` | C1, C4 |
| 04 | record 03, claim narrowed to a path the gap does not touch | `pass` | C4, C5 |
| 05 | a named gap, and a write observed in scope anyway | `fail` | C3 |
| 06 | incomplete coverage, no gap named | processing failure, `coverage-incomplete-without-gaps` | C2, C7 |
| 07 | complete coverage claimed, gap named in scope | processing failure, `coverage-self-contradictory` | C2 |
| 08 | the observed party's own record claiming independence | `not_established` / `observation_vantage` | C1, C8 (open) |
| 09 | record 03 claiming independence over its own gap | `not_established` / `observation_coverage` | C1, C4 |
| 10 | a valid self-reported record that reports writes | `not_established` / `observation_vantage` | C1, C3 |
| 11 | record 01 offered for a different interval | `not_established` / `observation_coverage` | C5 |
| 12 | record 01 asked about a wider scope than it watched | `not_established` / `observation_coverage` | C4 |
| 13 | a property the checker does not implement | processing failure, `UnsupportedVerification` | C2 |
| 14 | matching interval IDs, but the record's prior commitment differs from the one expected for this invocation | `not_established` / `invocation_binding` | C5 |
| 15 | matching interval IDs, but no expected commitment independently anchored for this invocation | `not_established` / `invocation_binding` | C5 |
| 16 | complete observation, but write visibility declared for another invocation | `not_established` / `producer_capability_coverage` | C4, C5 |
| 17 | complete observation, but no write visibility premise | `not_established` / `producer_capability_coverage` | C4 |
| 18 | complete observation, but write visibility covers a narrower path than the claim | `not_established` / `producer_capability_coverage` | C4 |
| 19 | a retried write, the interval sealed while blind where the write would land | `not_established` / `observation_coverage` | C1, C4 |
| 20 | record 19, asked whether the retried write landed | outcome `pending` / `observation_coverage` | C1 |
| 21 | a retry with one write observed below the agent | outcome `present` | C3 |
| 22 | record 19's interval claiming the authoritative tier over its blind spot | outcome `pending` / `observation_coverage` | C1, C4 |
| 23 | case 10's self-reported write, asked whether the action wrote | outcome `pending` / `observation_vantage` | C1, C3 |
| 24 | case 01's read-only interval, asked whether the action wrote | outcome `absent` | C4 |
| 25 | no write seen, coverage stated as `not_established` with its reason | `not_established` / `observation_coverage` | C4, C7 |
| 26 | no write seen, three seconds of the interval unobserved | `not_established` / `observation_coverage` | C4, C7 |
| 27 | coverage `not_established` with its reason, and writes observed in scope | `fail` | C3, C7 |
| 28 | coverage `not_established` with no reason | processing failure, `coverage-not-established-without-reason` | C2, C7 |

Case 26 is C7's sub-interval gap: the record's path scope is whole, and its own `unobservedIntervals` names a span it did not see. Cases 27 and 28 finish the third shape: a seen write still settles `fail`, and a statement with no reason is malformed.

Case 25 is the third shape a coverage statement can take: the observer says it could not determine coverage, and says why (its audit buffer dropped events without recording their paths). The record names no gap and saw no write, and the claim is still `not_established`. A checker that reads an empty gap list as complete coverage passes it, which is the vacuous pass a malformed case 06 is refused for.

Cases 03, 04 and 05 are the reason naming a gap matters: in all three the verifier reads valid records that name /srv/app/vendor/ as unobserved, and it reaches three different verdicts. The same record cannot support "nothing changed under /srv/app/", yet it fully supports "nothing changed under /srv/app/src/", and a write it did see still settles `fail`.

An absence claim needs both observation coverage and write visibility for the same invocation and path scope. A verifier takes write visibility from the trusted evaluation context (`context.producer_capability`), not from the record. Cases 16 and 17 test a mismatched or missing premise. The producer audit cases SINK-01 to SINK-03 test declared field visibility at its source; these fixtures assume that an independent surface established the context and do not prove its provenance.

Cases 11, 14 and 15 exercise three necessary binding checks. The observer's signature authenticates the interval identifier and its prior commitment; the observer public key is selected out of band. A verifier compares the signed `intervalId` with the context's `claim_ref`, then compares the signed prior `commitmentDigest` with `context.anchored_commitment_digest`. Case 14 keeps the identifiers equal but supplies the commitment for a different invocation, so matching strings cannot import its coverage. Case 15 omits an external commitment altogether; it also returns `not_established` / `invocation_binding` rather than passing or failing.

The synthetic fixtures **stipulate** that `anchored_commitment_digest` and `producer_capability` were established for the evaluated invocation outside the Observed Effect record. They test how a verifier uses those premises, including mismatches, but do not prove that a real controller witnessed the commitment before an invocation, retained it independently, or established write visibility. A real deployment must establish that provenance at a separate verifier surface. Copying the values from the presented record does not satisfy C4 or C5.

C1 asks that each result be bound to the property, invocation, interval and scope checked. The claim reference is the interval identifier, so the request's `property` and `context` name all four. The reference implementation returns the evaluated property, path scope, claim reference, observer key, expected prior commitment and producer capability with each result, and `reference_verifier.py` refuses a result whose binding differs from the request before it reports the verdict. These values identify the evaluation; they do not establish external provenance.

## Action outcomes stay `pending`

C1 keeps an unknown action outcome `pending` when the reporting window ends. Cases 19 to 24 test that sentence with the lost-response retry records: a tool completes a write, its response is lost, and the agent retries. The `action_outcome` property reads the same evidence as `no_write_in_scope` in section 7's observation states. An observed write is `present`, an established absence is `absent`, and everything else is `pending` with its unmet obligation. In cases 20 and 22 the interval is sealed, so the window has ended, and the outcome still reads `pending`; a checker that turns it into `not_established` fails both. Case 23 is C3 applied to the outcome: a self-reported write does not make the outcome `present`. A refused or malformed record stays a processing failure on this axis too.

## Observer independence

Cases IND-01 to IND-11 test the three-condition independence test of 7.4, proposed in [#255](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/255) and merged through [#240](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/240). They pin the same text as the other cases. [#270](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/270) and [#294](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/294) added the requirement that, once the text and these cases are approved, a verifier claiming to apply the test returns the expected verdict and unmet obligation for IND-01 to IND-10, using their documented stipulated premises. A verifier that also appraises the referenced evidence may reach a different result for IND-01 and IND-02 without breaching it. The `observer_independence` property asks whether the observer of a record is independent of one named producer for one claim. Each of the three conditions (trust domain, identity basis, key control) needs an entry that names who controls the thing it is about, who established that, and where the evidence is.

| Case | Input | Expected | Clauses |
| --- | --- | --- | --- |
| IND-01 | all three conditions carry evidence; identity by appraised attestation | `pass`, given the stipulated evidence | C3 |
| IND-02 | all three conditions carry evidence; software-only identity on an external basis | `pass`, given the stipulated evidence | C3 |
| IND-03 | no trust-domain entry | `not_established` / `observer_trust_domain` | C3 |
| IND-04 | the producer controls the trust domain | `not_established` / `observer_trust_domain` | C3 |
| IND-05 | identity declared, no evidence reference | `not_established` / `observer_identity_basis` | C3 |
| IND-06 | identity issued by the producer | `not_established` / `observer_identity_basis` | C3 |
| IND-07 | no key-control entry; distinct key identifiers do not stand in | `not_established` / `observer_key_control` | C3 |
| IND-08 | key control established by the producer | `not_established` / `observer_key_control` | C3 |
| IND-09 | full evidence, but the record sits at the observed party's own vantage | `not_established` / `observation_vantage` | C3 |
| IND-10 | full evidence, but the record covers a different interval | `not_established` / `observation_coverage` | C3, C5 |
| IND-11 | every entry names `fabricated-external-ltd` and `does/not/exist.json` | `pass`: the documented limitation below | C3 |

The text lets the evidence for each condition come from trusted evaluation context, and the cases take the evidence they are given as a stipulated premise. The reference implementation never opens `evidence_ref`, checks a digest or asks who produced the file. A `pass` therefore holds given that evidence, which its result carries back in `evaluation.context.independence_evidence`; it is not independence the verifier checked, and its reason says so. IND-11 is the limitation, built by @aeoess in [review on #256](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/256#pullrequestreview-5473107355): fabricated parties and a reference to a file that does not exist still pass. Resolving the reference and checking its digest would not close it, because that only establishes which bytes were read, not who produced them or whether they apply to this observer, producer and claim.

## The open items, and the cases that depend on them

Section 7.4 names two open items, claim binding and observation vantage. C7 settled the third, gap naming, so case 06 no longer depends on it. Each case file lists the ones its expected result depends on in `open_item_dependencies`, and the list is measured rather than written by hand: `test_checker.OpenItemDependencies` in `conformance/RFC-189/observed-effect` on `feat/containment` settles each item the other way, reruns every case, and fails unless the cases whose outcome changes are exactly the cases that declare the dependency. The lists are carried here unchanged.

| Open item | Settled the other way, for the measurement | Cases whose result changes |
| --- | --- | --- |
| Claim binding | the checker requires provenance evidence for the prior commitment, which these fixtures only stipulate | 01, 02, 03, 04, 05, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27 |
| Observation vantage | a claim of independent observation from the observed party's own vantage is a processing failure of its own | 08 |

The same list also carries one premise the cases stipulate rather than an open item of the text, measured the same way:

| Stipulated premise | Settled the other way, for the measurement | Cases whose result changes |
| --- | --- | --- |
| Independence evidence | the checker appraises each `evidence_ref`, and these fixtures carry nothing it could appraise | IND-01, IND-02, IND-11 |

Case 10 depends on none of them: C3 settles it. Cases 22 and 23 depend on none either, because their records are refused or self-reported before any binding question arises. The claim-binding row is the dependency @aeoess measured on [#219](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/219#issuecomment-5937888670) for cases 01 to 05 and 16 to 18, now extended to the new cases and held by a test.

## Open questions for the rule text

- C5 binding: Which independent witness anchors the expected prior commitment to the evaluated invocation, before that invocation, and how is its provenance checked? Case 14 tests a mismatch with matching interval IDs; the synthetic context still assumes the witness rather than proving it.

- O2: A record the reference implementation's record verifier refuses as `invalid` (coherent, but its own rules reject its claim) is graded `not_established` with the obligation its refusal names (cases 08, 09). Should a refused claim of independence also be reported as its own finding?

## The reference implementation pinned for CI

The workflow grades the cases with [agent-evidence-verify](https://pypi.org/project/agent-evidence-verify/) 0.8.0 through `reference_verifier.py`, which keeps the contract above by calling the package's `evidence_sufficiency/v1` claim type. `requirements.txt` pins it and the [agent-evidence-vectors](https://pypi.org/project/agent-evidence-vectors/) 0.37.1 record corpus by hash, and Dependabot raises each new release as a pull request this workflow has already graded. `run.py` reads the records from that corpus for every verifier, and imports nothing from agent-evidence-verify.

### Why 0.8.0, not 0.7.0

The plan on [#357](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/357#issuecomment-7052380617) named 0.7.0. Its only adapter for these records, `observed_effect/v1`, answers whether a record is well formed, not what a verifier may conclude from it. Run over the 36 cases then on `feat/containment`, it agreed with 6, all of them cases where a well-formed record is the expected `pass` or `absent`. It returned supported for all three cases with an observed write (02, 05, 21) and for 19 of the 21 `not_established` cases, and it had no way to say `pending`, `present` or `absent`, or to report a processing failure. 0.8.0 adds `evidence_sufficiency/v1`, the `feat/containment` checker with the C7 sub-interval fix, and ships these 39 cases as its test vectors.

Graded with the 0.8.0 wheel from PyPI, all 39 cases match and the 17 harness tests pass. Two controls show the job can fail: flipping case 26's expectation to `pass` gives 38 of 39 with case 26 failing, and pointing `run.py` at `main`'s paper, which has no section 7.4, fails the text check. Two stand-in verifiers in `test_run.py` show the contract grades any command the same way: one that looks up each request in a table of the cases' expected answers, keyed by the record's bytes and the question rather than by case id, matches 39 of 39, and one that answers `pass` to everything matches 5 of 39 and fails the run.

## Where this runs, and what it replaces

The workflow sits on `main` because Dependabot reads only the default branch. Until the paper lands on `main`, it reads 7.4 from `feat/containment`, and the weekly run catches an edit to 7.4 that does not touch this directory. The workflow has its own file name, `conformance-containment-7.4.yml`, so it does not collide with `conformance.yml` on `feat/containment`.

This directory replaces [#303](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/303), the workflow and Dependabot entries for the earlier checker, and [#271](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/pull/271), whose three C7 coverage cases are cases 25, 27 and 28 here, with their records now in the published corpus. `conformance/RFC-189` on `feat/containment` duplicates this directory and can be removed when the paper merges.

## Running

```sh
cd conformance/containment-7.4
python -m pip install --require-hashes -r requirements.txt
agent-evidence-vectors --corpus vectors-observed-effect   # the pinned corpus behaves as its manifest declares
python run.py --verifier "COMMAND" # grades every case with COMMAND, read-only, non-zero on any mismatch or a moved 7.4
python run.py                      # the same with the reference implementation, as CI runs it
python run.py --paper PATH         # reads section 7.4 from PATH (a feat/containment checkout)
python -m unittest test_run        # harness regressions
```

`run.py` resolves each record by its identifier from the installed corpus, checks it against the SHA-256 digest the case pins, and sends the verifier only the record and the question. It writes nothing in the tree; `--summary FILE` appends a plain account of the run, naming the command graded, to FILE, which the workflow shows on the run's summary page. The reference implementation and every record come from the published releases that `requirements.txt` pins by hash; nothing is copied into this directory.

`run.py`, `reference_verifier.py` and `test_run.py` are source code under the Apache License 2.0, and the case files and this README are documentation and data under CC-BY 4.0, as the repository README's Governance and Licenses section sets out.

## Verifier and corpus bumps

A Dependabot bump of the reference implementation runs all 39 cases on the new release, so a change that moves any verdict fails the workflow before review. Each case pins its record by SHA-256, and `run.py` fails when an installed record misses that digest. A Dependabot bump of the corpus that moves no pinned digest cannot change what any case checks, so it merges once the conformance workflow is green. A bump that moves a pinned digest fails the workflow, and the fix edits the case files, which section 7.4 names as the reference, so that change goes to the editor before merge.
