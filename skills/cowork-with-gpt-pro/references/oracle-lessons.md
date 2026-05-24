# Oracle And Agentify Lessons

Use these implementations as design evidence, not as code to copy blindly. See `oracle-agentify-port-map.md` for the current port matrix.

## Oracle mechanisms worth borrowing

Oracle browser mode demonstrates that web GPT Pro runs need a lifecycle, not a simple "send prompt and wait" wrapper:

- Build the prompt bundle first.
- Distinguish inline context from uploaded attachments.
- Use a dedicated browser tab.
- Support Temporary Chat URLs.
- Expect 20 minute default browser timeouts and longer Pro runs.
- Recheck or reattach after timeout because Pro may finish late.
- Save local session metadata and transcripts because Temporary Chat is not durable history.
- Capture visible Markdown from the final assistant turn.
- Avoid treating Deep Research as a replacement for Pro code review; use it only for source-heavy public research.
- Track lifecycle state: assigned, submitted, running, captured, integrated, or provider-failed.
- Defend against prompt echo and incomplete capture when reattaching or copying a final turn.

Relevant local reference if present: `/tmp/oracle-review/docs/browser-mode.md`.

## Oracle mechanisms to avoid in this skill

- Cookie extraction, cookie sync, inline cookie files, or Keychain/DPAPI cookie handling.
- Internal ChatGPT backend probes such as `/backend-api/me`.
- Owning Chrome profiles or launching separate automation profiles by default.
- Unbounded tab farms or cross-talk between tabs. Controlled parallel lanes are acceptable only when each lane is independent and captured separately.
- Treating a browser run as a stateless one-shot when it should have a local session record.

Those mechanisms make sense for Oracle as a standalone CLI, but this skill should stay light and rely on the Codex Chrome plugin.

## Agentify lessons

Agentify shows a clean MCP shape for web-AI consults:

- `prompt`
- `promptPrefix`
- `attachments`
- `contextPaths`
- context packing limits
- `timeoutMs`
- structured response with text, code blocks, metadata, and packed context summary
- stable tab keys, active query state, last outcomes, and explicit error taxonomy
- artifact and bundle stores that make web-AI work reusable without relying on chat history

Use that shape conceptually. This skill ports the run metadata, context summary, lane metadata, and result-artifact ideas without adopting Agentify as a dependency, because Agentify adds Electron, a local server, a bearer token, and separate browser session storage.

## Zoom-out checkpoint

Before building or invoking a consult, ask:

- Is this just Oracle's browser-mode lifecycle and should we use Oracle directly?
- Is this a multi-provider desktop use case better suited for Agentify?
- Is this a normal repo/test/docs task where GPT Pro adds latency but no decision quality?
- Are we about to reimplement fragile browser automation that the Codex Chrome plugin already provides?
- Would GPT Pro produce a better result if we loosen the output schema and give it more freedom to reframe?
