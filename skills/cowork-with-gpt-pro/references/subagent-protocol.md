# GPT Pro Subagent Protocol

GPT Pro can be used as a slow, high-intelligence worker lane. It is not a local executor: it cannot run commands, inspect unprovided files, or verify the repo directly. Codex delegates a bounded artifact and then integrates it.

## Delegation shapes

Use `subagent` mode for:

- Independent architecture or migration lane.
- Root-cause analysis with ranked next probes.
- Implementation design that needs a stronger long-horizon pass.
- Patch synthesis when the relevant files are small enough to include.
- Verification matrix or adversarial completion audit.

Use `advisor` mode when the output is mainly a recommendation.
Use `implementer` mode when the output should be a patch plan or unified diff.
Use `verifier` mode when GPT Pro should try to falsify Codex's current claim.

## Required subagent packet

Every subagent packet must include:

- Role: `subagent`, `implementer`, `verifier`, or `research`.
- Mission: one bounded artifact, not an open-ended conversation.
- Authority: what GPT Pro may decide, and what remains with Codex.
- Inputs: relevant snippets, logs, constraints, and attempted hypotheses.
- Deliverable: exact format expected.
- Success criteria: what makes the artifact useful.
- Stop condition: when GPT Pro should stop instead of asking for more context.
- Guidance level: `minimal`, `balanced`, or `strict`.

Use `balanced` by default. Use `minimal` when GPT Pro's creative reframing or SOTA judgment is the main value. Use `strict` only when the answer must be easy to compare, parse, or use as an adversarial review artifact.

## Authority boundary

GPT Pro may:

- Propose designs, patches, diffs, tests, and commands.
- Rank hypotheses.
- Reject a plan with evidence.
- Ask one narrowly scoped blocking question.

GPT Pro must not:

- Claim it ran local commands.
- Claim it inspected files not in the packet.
- Invent repo facts.
- Ask for whole-repo dumps by default.
- Require secrets, credentials, cookies, or private account data.

Codex must:

- Save the prompt and response as run artifacts.
- Classify the result as `accepted`, `partially accepted`, `rejected`, or `needs follow-up`.
- Apply changes locally, not by pasting GPT Pro output blindly.
- Verify with tests, static checks, or source-backed reasoning.

## Parallelism

Do not run an unbounded tab farm. For autonomous use:

- One GPT Pro subagent per task phase by default.
- Parallel lanes are opt-in for independent work only. Good splits: architecture vs verifier, two competing designs, or independent root-cause hypotheses.
- Use 2 lanes normally; use 3 only when the user explicitly asks for broader parallelism or the lanes are clearly independent.
- Never split one conversational thread across tabs. Each tab is a fresh Temporary Chat with a self-contained packet.
- Give every lane a `lane-id`, `lane-title`, `tabKey`, run directory, and explicit sibling-lane summary.
- Capture and integrate each lane separately before synthesizing.
- Prefer Codex native subagents for cheap local lanes; reserve GPT Pro for the one lane where frontier reasoning matters most.

Parallel lane prompts should avoid forcing consensus. Ask each GPT Pro lane to produce its best independent artifact, including disagreement with Codex or sibling assumptions when warranted.

## Output contract

For subagent mode, request:

```text
1. Mission restatement
2. Deliverable
3. Key assumptions
4. Patch/design/test details
5. Local verification Codex must run
6. Blockers or missing context
7. Confidence
```

When `guidance-level` is `minimal`, do not require exact headings. Ask GPT Pro to choose the structure that best serves the mission while making the artifact, assumptions, verification needs, missing context, and confidence clear.

For implementer mode, add:

```text
If code is needed, return a unified diff or file-scoped snippets only.
No placeholders, ellipses, or "rest unchanged".
```

For verifier mode, lead with blocking concerns first:

```text
Return REQUEST CHANGES if any issue invalidates the current claim.
Return APPROVE only if no blocking or material watch concern remains.
```
