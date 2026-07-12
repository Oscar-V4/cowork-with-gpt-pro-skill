# Safety

This skill uses a user-authenticated web UI. Keep it transparent and low-volume.

## Never send

- API keys, tokens, session cookies, passwords, private keys, SSH keys, `.env` contents, auth headers, or credential stores.
- Browser cookies, local storage, profile data, passwords, or session stores.
- Customer data, medical/legal/financial personal data, or unrelated private user data unless the user explicitly scopes it and it is necessary.
- Entire repositories or large folders when a curated source-complete packet suffices.
- Answer keys, hidden labels, private evaluator internals, solution tables, shadow/lockbox/holdout answers, or artifacts derived from them.
- Contest or employer material when official rules, licenses, or confidentiality terms prohibit external-model use or data sharing.
- CAPTCHA, anti-bot, paywall, or rate-limit circumvention instructions.

## Never do

- Use internal ChatGPT APIs or reverse-engineered endpoints.
- Scrape ChatGPT output at scale or run parallel tab farms.
- Share account credentials or make the account available to others.
- Resell or expose ChatGPT web access as a service.
- Continue through login, CAPTCHA, payment, or account warnings without user handoff.

## Required scrub

Before sending a packet:

- Search for `OPENAI_API_KEY`, `API_KEY`, `TOKEN`, `PASSWORD`, `SECRET`, `AUTHORIZATION`, `COOKIE`, `PRIVATE KEY`, and `BEGIN RSA`.
- Remove `.env`, `.npmrc`, `.pypirc`, SSH keys, keychains, and credential files.
- Prefer the complete semantic unit over a lossy snippet when an official problem, rule, schema, evaluator contract, or interface is required. Otherwise select the narrowest source-complete file or excerpt.
- Inspect PDFs, images, notebooks, archives, and other opaque/binary files manually; a text regex scan cannot clear them.
- For notebooks, inspect outputs as well as source cells. For screenshots, inspect the full frame and metadata for unrelated private content.
- Unpack archives locally and select individual reviewed files; do not upload opaque bundles.
- Confirm representative examples do not come from answer-bearing shadow/lockbox/holdout partitions.
- State any redactions in the packet.

## Contest and restricted-work gate

Before sending a contest problem, organizer baseline, private dataset sample, or workplace artifact, read the binding rules. Record whether external AI consultation and file sharing are allowed. If prohibited, do not consult GPT Pro. If ambiguous, stop and surface the ambiguity; do not treat a public problem statement as permission to send private evaluation artifacts.

## Local verification

GPT Pro advice is never the final authority. Codex must verify with local tests, builds, typechecks, static review, or source-backed reasoning before changing files or claiming completion.
