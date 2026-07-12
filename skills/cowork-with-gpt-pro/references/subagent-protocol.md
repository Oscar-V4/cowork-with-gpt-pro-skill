# GPT Pro Lane Protocol

GPT Pro is a slow, codebase-inaccessible reasoning lane. Use it to reframe, theorize, criticize, invent counterexamples, or design decisive experiments. Codex remains the executor and verifier.

## Lane roles

Prefer epistemically different roles:

- `theorist`: build a new explanatory model or ontology.
- `adversarial-critic`: falsify the incumbent and expose hidden assumptions.
- `counterexample-inventor`: construct cases that separate competing rules.
- `alternate-formalizer`: express the problem with a different typed/causal representation.
- `experiment-designer`: maximize information gain under the local query budget.
- `verifier`: challenge a frozen claim or candidate.

Use advisor/implementer roles only when the desired output is specifically a decision or patch plan. GPT Pro cannot verify repo state.

## Persistent identity

Create one ordinary persistent ChatGPT chat per lane and retain:

- lane id and role
- conversation URL/chat identity
- exact UI-observed model and effort
- checkpoint sequence
- packet and response hashes
- accepted/rejected claims and local verification

Reuse that chat for iterative evidence. Temporary Chat is reserved for explicit isolation/privacy or true one-off work.

## Independent parallelism

Parallel lanes should differ in assumptions or method, not merely wording. Keep their initial prompts and outputs independent until each proposal is fixed. Do not ask for consensus or share sibling conclusions prematurely.

Good splits:

- generative theorist vs adversarial critic
- causal modeler vs counterexample inventor
- architecture challenger vs experiment designer
- domain semantics vs evaluator-disagreement analysis

Avoid duplicate prompts, majority voting, tab farms, and letting one lane's answer anchor all others.

## Context contract

Give each lane a role-specific, source-complete evidence packet. Tier 0 normally includes the official problem/rules/evaluator plus the organizer schema, baseline, and interface. Tier 1 includes relevant representative non-sensitive examples, verified measurements, prior falsifications, the current candidate, and explicit uncertainty. Use Tier 2 implementation or log evidence only when the lane needs it. Never send Tier 3 secrets, whole-repo noise, or answer-bearing shadow/lockbox/holdout artifacts.

Use the two-stage funnel: first capture an independent prior from a compact but sufficient orientation, then add source-of-truth attachments in the same persistent chat and request a delta revision. If exact official semantics are necessary to form a valid prior, include the official core in Stage 1 and preserve independence by withholding Codex's conclusions instead. After the evidence turn, send delta checkpoints and changed hashes only. Preserve negative results.

`minimal` guidance controls answer structure, not evidence quantity. If local evidence is missing, GPT Pro should state assumptions and identify the exact missing artifact/section; it should never guess around an unreadable Tier 0 source.

## Asynchronous work

For high-difficulty serendipity tasks:

1. Submit the theory/falsification mission.
2. Record `running` and `awaiting-recheck` with URL/model/effort/checkpoint.
3. Continue local work instead of blocking.
4. Recheck at natural boundaries.
5. Capture and locally test the answer.
6. Return measured outcomes to the same chat as a delta checkpoint.

Long latency is expected. Do not spawn a duplicate lane merely because an answer is slow.

## Integration

Translate advice into falsifiable local hypotheses. Record:

- accepted claim and supporting local evidence
- rejected claim and counterevidence
- patch/test performed by Codex
- residual uncertainty
- next question for the same lane

For verifier work, lead with blocking evidence. For creative work, avoid rigid headings that suppress reframing.
