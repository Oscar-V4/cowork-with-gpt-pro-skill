# GPT Pro Subagent Protocol

GPT Pro can be used as a slow, high-intelligence subagent or creative coworker. It is useful when an independent expert voice can reframe the task, challenge assumptions, or synthesize a plan. It is not a local executor: it cannot run commands, inspect unprovided repo/private files, or verify the repo directly.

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

## Subagent packet

For subagent work, include enough of the following for GPT Pro to act independently without guessing private repo facts:

- Role: `subagent`, `implementer`, `verifier`, or `research`.
- Inputs: relevant snippets, logs, and attempted hypotheses.
- Context policy: how GPT Pro should proceed when local/private evidence is missing.
- Session mode: `temporary` for isolated consults or `persistent` for an ongoing cowork lane.
- Pro effort: standard Pro or extended Pro.
- Guidance level: `minimal`, `balanced`, or `strict`.

Use `minimal` when GPT Pro's creative reframing or SOTA judgment is the main value. Use `balanced` for concrete implementation/debug/test planning. Use `strict` only when the answer must be easy to compare, parse, or use as an adversarial review.

## Parallelism

Parallel GPT Pro use is a collaboration pattern, not just a quota. It works best when each lane has a different job to do and can surprise Codex or sibling lanes.

Useful splits include:

- Architecture vs verifier.
- Two competing designs.
- Independent root-cause hypotheses.
- Product/UX critique vs implementation strategy.
- GPT Pro creative synthesis paired with Codex native subagents doing repo mapping, test drafting, or local verification.

Procedural care matters more than a fixed lane count:

- Keep each GPT Pro lane independent enough to justify a separate tab or chat.
- Use one session per lane: Temporary for throwaway lanes, or a dedicated persistent chat for an ongoing cowork lane.
- Give every lane a `lane-id`, `lane-title`, `tabKey`, run directory, and enough sibling-lane context to avoid accidental duplication.
- Capture and integrate each lane separately before synthesizing.
- Avoid unbounded tab farms, hidden cross-talk, and splitting one linear conversation across tabs.

Parallel lane prompts should avoid forcing consensus. Ask each GPT Pro lane to think independently, including disagreement with Codex or sibling assumptions when warranted.

## Output contract

For subagent mode, these are useful topics, not mandatory headings:

```text
1. Key assumptions
2. Patch/design/test details
3. Local verification Codex should run
4. Blockers or missing context
5. Confidence
```

When `guidance-level` is `minimal`, do not require exact headings.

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
