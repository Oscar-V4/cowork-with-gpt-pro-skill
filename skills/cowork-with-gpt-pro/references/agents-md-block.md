# Global AGENTS.md Block

Add this block to the global AGENTS.md when the skill is installed and tested:

```markdown
<!-- COWORK-WITH-GPT-PRO:START -->
## GPT Pro Web Subagent

Use `$cowork-with-gpt-pro` when a task has high reasoning value, high blast radius, or a bounded subagent lane that GPT Pro can handle better than the local model: architecture, migrations, difficult debugging after failed local hypotheses, security/privacy/data-loss risk, implementation patch synthesis, final adversarial review, or broad test strategy. The skill must always use a fresh ChatGPT Temporary Chat. Prefer the Codex Chrome plugin first; if unavailable, fall back through the browser-control ladder: already-authenticated Codex in-app Browser/browser-use, then headed Playwright/manual-login only as a last resort. Every provider must visibly verify Temporary Chat and GPT Pro before context is sent; fallback may change browser control, never the model or privacy mode.

Do not invoke GPT Pro for routine edits, formatting, simple bug fixes, ordinary docs lookup, local test execution, or grep-able facts. Limit autonomous use to one consult per task phase by default, with at most one follow-up for incomplete output or a specific blocking clarification. Parallel GPT Pro tabs are opt-in and should normally be capped at two independent lanes, each with its own Temporary Chat and run artifact.

Before delegating to GPT Pro, Codex must build a narrow prompt packet with the goal, mission, local evidence, relevant snippets/logs, constraints, deliverable, success criteria, and stop condition. Use balanced or minimal guidance when GPT Pro's creative SOTA reasoning is the value; use strict schemas only for review/verifier/parser needs. Never send secrets, credentials, cookies, session data, private keys, `.env` contents, unrelated personal data, or whole repositories. Do not use internal ChatGPT APIs, cookie scraping, CAPTCHA bypass, rate-limit circumvention, fake OpenAI-compatible gateways, or account sharing.

Treat GPT Pro as a web subagent, not a local executor. It may produce designs, diffs, test plans, root-cause rankings, or verification reports, but Codex remains responsible for applying judgment, implementing locally, verifying with tests or source evidence, and explaining which GPT Pro outputs were accepted or rejected.
<!-- COWORK-WITH-GPT-PRO:END -->
```
