# Evidence Attachment Packets

Use this reference for any complex, contest, research, debugging, architecture, or verification consult where a prose summary could omit decisive semantics. The objective is not maximal volume. It is the smallest **source-complete, role-relevant, auditable** packet that lets GPT Pro reason from the real problem.

## Table of contents

1. Selection rule
2. Source hierarchy
3. File-selection tiers
4. Role-specific packets
5. Official-source-first gate
6. Manifest and preflight checklist
7. Reasonable bundle budget
8. Format handling
9. Same-chat checkpoints

## 1. Selection rule

Score each candidate artifact on four questions:

1. **Semantic necessity:** Could omitting it change the problem, constraints, evaluator, interface, or conclusion?
2. **Authority:** Is it closer to the source of truth than a summary or derived note?
3. **Discrimination:** Does it distinguish live hypotheses or expose a failure mode?
4. **Cost/risk:** Does it add duplication, noise, secrets, personal data, restricted content, or answer-bearing holdout information?

Include high-necessity or high-discrimination sources after scrubbing. Exclude low-value/high-risk artifacts. Do not replace a short official source with a lossy summary merely to save tokens. Do not attach a directory because selecting files is inconvenient.

## 2. Source hierarchy

Declare the hierarchy inside every evidence-phase packet. Adapt names to the task, but normally use:

1. Official problem statement, binding rules, evaluator definition, and published errata.
2. Official schema, API/CLI contract, organizer baseline, starter code, and required interface.
3. Reproducible local measurements, test outputs, environment facts, and hashes.
4. Current candidate implementation/configuration and its exact diff from the incumbent.
5. Representative non-sensitive examples and manually verified annotations.
6. Codex summaries, hypotheses, interpretations, and unresolved guesses.

Tell GPT Pro to resolve conflicts in favor of the higher source unless a documented erratum or measured implementation mismatch proves otherwise. Label such mismatches instead of silently reconciling them.

## 3. File-selection tiers

### Tier 0 — source-of-truth core

Include whenever relevant:

- official problem/question text in its original form
- contest/project rules, allowed-resource policy, evaluation metric, tie-breaks, limits, and errata
- input/output schema, invariants, function signatures, protocol, and required runtime interface
- organizer baseline/starter code or the exact interface-bearing files

Missing Tier 0 is a stop condition when GPT Pro could otherwise reason about the wrong task. A summary may accompany Tier 0, but must not substitute for it.

### Tier 1 — decision evidence

Select the artifacts that explain the current frontier:

- a small, causally diverse set of representative **non-sensitive** examples
- verified measurements with command, environment, seed, sample size, timestamp, and uncertainty where applicable
- falsification ledger: failed hypothesis, decisive evidence, and artifact hash
- incumbent and current candidate, or a focused diff plus necessary surrounding interface
- explicit unknowns, disputed assumptions, and what evidence would resolve them

Negative results are first-class evidence. Do not send only the winning metric or cherry-picked examples.

### Tier 2 — targeted support

Add only for the lane's exact role: relevant implementation modules, narrow logs, stack traces, diagrams, papers, ablations, or data dictionaries. Prefer the complete semantic unit over arbitrary line snippets—for example, the full interface file rather than a signature detached from invariants.

### Tier 3 — omit or quarantine

Never send:

- whole repositories, bulk folders, caches, generated output, duplicated sources, or unrelated history
- credentials, environment secrets, browser/account data, private personal/customer data, or opaque archives
- answer keys, hidden labels, solution tables, private evaluator internals, shadow/lockbox/holdout answers, or artifacts derived from them
- files prohibited by contest, employer, license, confidentiality, or data-sharing rules

Do not use a Tier 3 artifact even if it would improve GPT Pro's apparent accuracy; it invalidates the consultation.

## 4. Role-specific packets

Every lane receives Tier 0, then only the Tier 1/2 evidence useful to its epistemic job.

- **Theorist / alternate formalizer:** official semantics, schema, diverse examples, known falsifications, and open uncertainty. Withhold the incumbent theory during the independent-prior stage when possible.
- **Adversarial critic:** candidate/claim, governing rules, interface, failure cases, full measurement protocol, negative results, and reversal conditions.
- **Counterexample inventor:** exact invariants, schema, representative boundary cases, competing hypotheses, and forbidden transformations; exclude answer-bearing heldout cases.
- **Experiment designer:** live hypotheses, measurement noise, budgets, environment, existing results, and allowable probes.
- **Architecture/debugging:** interface-bearing files, dependency/version facts, reproducer, traces, candidate change, and tests; avoid unrelated modules.
- **Verifier:** frozen claim/candidate hash, official criteria, complete relevant evidence, test commands/results, falsification ledger, and explicit acceptance gate.

Packet richness is role-relative. Giving every lane every file creates correlated overload rather than independent insight.

## 5. Official-source-first gate

Skip a source-light prior and attach the official core in the first message when any condition holds:

- exact wording, formulas, diagrams, tables, or definitions are part of the reasoning problem
- evaluator, schema, organizer baseline, protocol, or runtime interface determines correctness
- paraphrase could erase exceptions, quantifiers, tie-breaks, units, causal order, or object identity
- compliance, contest eligibility, safety, legal, medical, or financial constraints govern the advice
- the source is scanned, multilingual, visually structured, or already disputed
- a bad first frame is likely to anchor later reasoning and cannot be cheaply reset

Still seek an independent prior: give the authoritative problem definition but omit Codex's preferred hypothesis, candidate ranking, and sibling conclusions until the prior is captured.

## 6. Manifest and preflight checklist

Use a sidecar JSON with `scripts/build-prompt-packet.py --attachment-manifest <path>`. A practical input shape is:

```json
{
  "sourceHierarchy": [
    "official problem/rules/errata",
    "organizer schema/baseline/interface",
    "locally verified measurements",
    "candidate and hypotheses"
  ],
  "attachments": [
    {
      "path": "/absolute/local/path/problem.pdf",
      "id": "official-problem-v2",
      "displayName": "official-problem-v2.pdf",
      "role": "official-problem",
      "tier": "T0",
      "authority": 1,
      "purpose": "Binding task definition, pages 2-8",
      "phase": "evidence",
      "derivedFrom": null,
      "sensitivity": "public",
      "manualReview": true
    }
  ]
}
```

The builder computes size, media type, SHA-256, delivery mode, and initial status. Local metadata may keep absolute paths; the prompt-facing manifest should identify artifacts by stable id/display name.

Before submission, confirm:

- goal, lane role, exact deliverable, checkpoint, and phase are explicit
- Tier 0 is complete, authoritative, and not superseded by errata
- every file has id, tier, role, authority, purpose, hash, and delivery mode
- summaries and extracted companions identify their source and derivation
- examples are representative, non-sensitive, and not answer-bearing holdouts
- measurements include provenance and do not overstate uncertainty
- falsifications include failures, not only successes
- candidate/claim hash matches what Codex will test
- secrets/restricted data scan passed; opaque binary files received manual review
- omitted/truncated files and reasons were inspected
- visible uploads finish before submission and GPT Pro confirms unreadable files explicitly

Use `record-run-result.py --attachment-status '<id-or-path>=uploaded'` and then `...=readable` or `...=unreadable` to preserve browser-observed state.

## 7. Reasonable bundle budget

Treat these as workflow defaults, not ChatGPT product limits:

- independent prior: 0-3 short orientation artifacts, unless the official-source-first gate requires the core pack
- evidence revision: usually 5-12 carefully selected artifacts and roughly 25 MB or less in total
- soft ceiling: about 15 artifacts or 50 MB; above it, split by role/phase, remove duplication, or add verified companions and targeted sections

Never cut Tier 0 semantics to hit an arbitrary count. Conversely, do not fill a quota. If a single official PDF exceeds the soft budget, attach it only when necessary and narrow the other evidence. Re-check current official upload limits whenever exact caps matter.

## 8. Format handling

### PDF

- Prefer the original official PDF over screenshots or a prose recreation.
- For scans, math, multi-column text, diagrams, or tables, attach the original plus a verified text extraction/section map with page anchors.
- State which pages/sections matter. Record OCR uncertainty; do not present OCR as authoritative when it conflicts with the image.

### Images and diagrams

- Include only when visual structure carries evidence. Give each image a source, caption, page/figure reference, and the question it resolves.
- Add verified OCR/caption text for text-heavy images, but retain the original when layout matters.
- Manually inspect pixels/metadata for credentials, personal data, hidden answers, and unrelated screen content.

### Notebooks

- Do not inline raw notebook JSON or huge cell outputs.
- Prefer a sanitized export containing relevant code cells, chosen outputs, environment, seed, and execution order. Hash the original and export; declare `derivedFrom`.
- Attach the original only when cell order, rich output, widgets, or displayed figures are necessary. Remove/quarantine secret-bearing or answer-bearing outputs without mutating the canonical source.

### Code, logs, and tabular data

- Include complete interface-bearing semantic units; use snippets only when surrounding contracts are preserved.
- Trim repetitive logs while retaining the command, first causal error, relevant context, and end state. State that trimming occurred.
- Prefer a schema, data dictionary, sampled rows, and aggregate diagnostics over a bulk dataset. Never sample from hidden answer-bearing partitions for GPT Pro.

### Archives and executables

Do not attach opaque archives or executables. Unpack locally, inspect, select the necessary files, and manifest them individually.

## 9. Same-chat checkpoints

Capture the prior before adding the source pack. Then ask for a delta revision in the same chat:

- **retained:** prior claims still supported by sources
- **changed:** claims revised because of a named artifact/section
- **rejected:** prior claims falsified and why
- **new:** deductions enabled by the richer context
- **unreadable/missing:** artifacts GPT Pro could not use
- **uncertain:** remaining questions and the cheapest decisive evidence

On later turns, upload only changed/new artifacts and send their hashes plus the prior manifest hash. Do not silently replace a file under the same id.
