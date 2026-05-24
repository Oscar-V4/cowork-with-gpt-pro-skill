# Safety

This skill uses a user-authenticated web UI. Keep it bounded, transparent, and low-volume.

## Never send

- API keys, tokens, session cookies, passwords, private keys, SSH keys, `.env` contents, auth headers, or credential stores.
- Browser cookies, local storage, profile data, passwords, or session stores.
- Customer data, medical/legal/financial personal data, or unrelated private user data unless the user explicitly scopes it and it is necessary.
- Entire repositories or large folders when targeted snippets suffice.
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
- Prefer snippets over full files.
- State any redactions in the packet.

## Local verification

GPT Pro advice is never the final authority. Codex must verify with local tests, builds, typechecks, static review, or source-backed reasoning before changing files or claiming completion.
