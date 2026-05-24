# Trigger Policy

The default is not to consult GPT Pro. Invoke it only when it changes a decision, reduces meaningful risk, produces a useful independent artifact, or breaks a stuck loop.

## Auto-use

Use one GPT Pro consult when any of these are true:

- Blast radius is broad: architecture, migrations, cross-module refactors, auth, permissions, billing, data deletion, or irreversible user-visible behavior.
- The local agent has reproduced a hard bug and two plausible local hypotheses failed.
- The plan depends on nuanced tradeoffs where a stronger critic may change implementation order, test shape, or boundary selection.
- Security, privacy, compliance, account, or secret-handling risk is material.
- A final review is needed for a risky patch before commit or release.
- Test strategy is unclear and missing coverage could hide regressions.
- A bounded subagent lane can produce a concrete artifact Codex can integrate: a unified diff, migration plan, verification matrix, root-cause ranking, or design challenge.

## Do not auto-use

Do not spend GPT Pro on:

- Straightforward code edits, style cleanup, formatting, dependency bumps, or docs polish.
- Questions answerable by repo search, official docs, local tests, or ordinary web research.
- Large context dumps without a narrow question.
- Repeated debate loops. One consult per phase is the default ceiling.
- Work that would require sending secrets, credentials, customer data, unrelated personal data, or entire private repositories.
- Delegation where GPT Pro would need to run commands, access unavailable files, or maintain state across Temporary Chats.

## Escalation shape

Before invoking, Codex must have:

- A concrete question.
- The local evidence already gathered.
- Files/snippets/logs limited to the relevant surface.
- Known constraints and attempted hypotheses.
- The requested output format.
- For subagent mode, a concrete deliverable and stop condition.

After receiving advice:

- Codex must state what it accepts, rejects, or still needs to verify.
- Codex must not apply code blindly.
- If GPT Pro says the context is insufficient, either provide one bounded follow-up or continue locally.
