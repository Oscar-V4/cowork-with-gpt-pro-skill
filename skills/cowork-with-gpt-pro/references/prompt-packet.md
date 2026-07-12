# Prompt Packets And Epistemic Checkpoints

Default to a dedicated persistent ChatGPT chat for each task/lane. Separate answer-shape guidance from evidence sufficiency: `minimal` guidance gives GPT Pro freedom to reframe, but does not justify omitting sources needed to understand the problem.

## Stage 1 — independent prior

```text
You are GPT Pro acting as an independent <theorist | critic | counterexample inventor | alternate formalizer> for Codex.
This is the persistent chat for lane <lane-id>, checkpoint <id>, phase PRIOR.

Goal and problem class:
<compact but sufficient orientation>

Independent-prior request:
Build your own framing before seeing Codex's preferred answer. State assumptions, plausible hypotheses, counterexamples, and the cheapest evidence that would discriminate them.

Authoritative material already supplied:
<none, or list official core artifacts required by the official-source-first gate>

Deliberately withheld until evidence phase:
<incumbent hypothesis, candidate ranking, sibling conclusions, or measurements that would anchor the prior>

Deliverable:
<theory, falsification plan, competing models, or ranked probes>

Local-access boundary:
You cannot inspect the repo or run commands. Distinguish supplied facts from assumptions.
```

Capture and hash the prior response before Stage 2. If exact official semantics are necessary, attach the official source pack now and preserve independence by withholding conclusions rather than the problem definition.

## Stage 2 — source-grounded delta revision

```text
Checkpoint: <lane-id>/<id>
Phase: EVIDENCE
Prior response hash: <sha256>
Attachment manifest hash: <sha256>

Read the attached source-of-truth packet before revising your answer. Use the declared source hierarchy. Do not treat Codex's summary or hypothesis as equal authority to official sources or verified measurements.

Task:
Re-evaluate your prior against the supplied official problem/rules, evaluator and schema, organizer baseline/interface, representative non-sensitive examples, verified measurements, falsification ledger, current candidate, and explicit uncertainties.

Return a delta revision:
- RETAINED: prior claims still supported
- CHANGED: revisions, each tied to an artifact/section
- REJECTED: falsified prior claims and evidence
- NEW: deductions enabled by the sources
- UNREADABLE_OR_MISSING: files/sections you could not use
- REMAINING_UNCERTAINTY: decisive next evidence or test

Do not claim to have read an attachment you could not access. Do not guess around a missing Tier 0 source.
Codex will execute and verify all proposed tests or patches locally.
```

## Evidence manifest block

The generated packet should expose a compact manifest rather than raw local paths:

```text
Source hierarchy:
1. official problem, rules, evaluator, errata
2. organizer schema, baseline, interface
3. reproducible local measurements
4. candidate and interpretations

Artifacts:
- [official-problem-v2] T0 | official-problem | authority 1 | upload | sha256:... | binding pages 2-8
- [schema-v1] T0 | schema-interface | authority 2 | inline | sha256:... | required I/O contract
- [falsification-ledger-c7] T1 | falsification-ledger | authority 3 | upload | sha256:... | prevents repeated dead ends
```

Every artifact should have a purpose. Read `evidence-attachment-packet.md` for selection and format rules.

## Later delta checkpoint

Continue in the same persistent chat and do not resend unchanged history.

```text
Checkpoint: <lane-id>/<n>
Phase: DELTA
Previous checkpoint / manifest hash: ...

Since the prior answer:
- New measured facts with provenance: ...
- New/changed artifact ids and hashes: ...
- Locally falsified claims: ...
- Accepted claims and verification: ...
- Candidate change and exact diff/hash: ...

Remaining uncertainty:
...

Next request:
Revise only what the new evidence changes; preserve still-valid conclusions and identify reversal conditions.
```

If a summary is uncertain, label it as interpretation rather than immutable fact. Never replace a source silently under the same artifact id.

## Role prompts

### Theorist

```text
Search for a new explanatory model, not another parameter tweak. Challenge the ontology and propose discriminating evidence. Do not optimize for agreement with Codex.
```

### Adversarial critic

```text
Try to falsify the incumbent explanation. Identify hidden assumptions, counterexamples, and the cheapest decisive local tests. Cite the governing artifact for each blocking claim.
```

### Counterexample inventor

```text
Generate meaning-preserving and causally distinct cases that separate the competing rules. Respect the official schema and forbidden transformations. Do not use hidden/holdout answers.
```

### Architecture or debugging

```text
Rank viable explanations or designs by expected information gain. Name rejected alternatives, evidence that would reverse the recommendation, and the exact local probes Codex should run.
```

### Verifier

```text
Treat the candidate and claim as frozen by hash. Lead with blocking counterevidence, distinguish absent proof from proof of absence, and state precise acceptance conditions.
```

## Code and evidence rules

- Prefer complete interface-bearing files or file-scoped diffs over arbitrary fragments; use narrow snippets when they preserve all necessary contracts.
- Require no placeholders, elided blocks, or unexplained dependencies in code.
- Preserve hashes, failed hypotheses, measurement provenance, and uncertainty exactly.
- Do not send an entire repository, credentials, restricted data, or answer-bearing holdout/shadow/lockbox artifacts.
- Codex must apply and verify all changes locally.
