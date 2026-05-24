#!/usr/bin/env python3
"""Record GPT Pro web-subagent run status, response, and integration artifacts."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path


STATUSES = {
    "packet-built",
    "submitted",
    "running",
    "captured",
    "integrated",
    "provider-unavailable",
    "provider-failed",
    "logged-out",
    "needs-login",
    "needs-captcha",
    "temporary-chat-unverified",
    "gpt-pro-unavailable",
    "model-ambiguous",
    "account-restricted",
    "packet-not-submitted",
    "tab-busy",
    "timeout-waiting-for-prompt",
    "timeout-waiting-for-response",
    "incomplete",
    "response-incomplete",
    "response-error",
    "stopped",
    "error",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--status", required=True, choices=sorted(STATUSES))
    parser.add_argument("--provider-status")
    parser.add_argument("--provider")
    parser.add_argument("--url")
    parser.add_argument("--conversation-url")
    parser.add_argument("--model-label")
    parser.add_argument(
        "--temporary-chat-verified",
        choices=["true", "false", "unknown"],
        help="Visible Temporary Chat verification result.",
    )
    parser.add_argument("--capture-method")
    parser.add_argument("--error")
    parser.add_argument("--response-file")
    parser.add_argument("--response-text")
    parser.add_argument("--integration-file")
    parser.add_argument("--integration-text")
    parser.add_argument("--note", action="append", default=[])
    return parser.parse_args()


def load_meta(run_dir: Path) -> tuple[Path, dict]:
    canonical = run_dir / "meta.json"
    if canonical.exists():
        return canonical, json.loads(canonical.read_text(encoding="utf-8"))
    legacy = run_dir / "prompt.md.meta.json"
    if legacy.exists():
        return canonical, json.loads(legacy.read_text(encoding="utf-8"))
    return canonical, {}


def read_text_arg(file_arg: str | None, text_arg: str | None) -> str | None:
    if file_arg:
        return Path(file_arg).expanduser().read_text(encoding="utf-8")
    if text_arg is not None:
        return text_arg
    return None


def as_bool(value: str | None) -> bool | None:
    if value == "true":
        return True
    if value == "false":
        return False
    return None


def append_event(run_dir: Path, event: dict) -> None:
    with (run_dir / "events.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=True, sort_keys=True) + "\n")


def update_session(run_dir: Path, event: dict) -> None:
    path = run_dir / "session.json"
    try:
        session = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        session = {"version": 1, "states": []}
    session["state"] = event["status"]
    session.setdefault("states", [])
    session["states"].append({"state": event["status"], "at": event["at"]})
    if event["status"] == "submitted":
        session["submittedAt"] = event["at"]
    if event["status"] == "running" and not session.get("submittedAt"):
        session["submittedAt"] = event["at"]
    if event["status"] == "captured":
        session["capturedAt"] = event["at"]
    if event["status"] == "integrated":
        session["integrationStatus"] = "integrated"
    if event["status"] in {
        "provider-failed",
        "provider-unavailable",
        "logged-out",
        "needs-login",
        "needs-captcha",
        "temporary-chat-unverified",
        "gpt-pro-unavailable",
        "model-ambiguous",
        "account-restricted",
        "packet-not-submitted",
        "timeout-waiting-for-prompt",
        "timeout-waiting-for-response",
        "response-incomplete",
        "response-error",
        "error",
    }:
        session["providerFailure"] = {
            "status": event["status"],
            "at": event["at"],
            "error": event.get("error"),
        }
    path.write_text(json.dumps(session, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    run_dir = Path(args.run_dir).expanduser()
    run_dir.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    meta_path, meta = load_meta(run_dir)
    event = {
        "at": now,
        "status": args.status,
        "providerStatus": args.provider_status or args.status,
    }
    for key, value in {
        "provider": args.provider,
        "url": args.url,
        "conversationUrl": args.conversation_url,
        "modelLabel": args.model_label,
        "captureMethod": args.capture_method,
        "error": args.error,
    }.items():
        if value:
            event[key] = value
    if args.temporary_chat_verified:
        event["temporaryChatVerified"] = as_bool(args.temporary_chat_verified)
    if args.note:
        event["notes"] = args.note

    response = read_text_arg(args.response_file, args.response_text)
    if response is not None:
        (run_dir / "response.md").write_text(response.rstrip() + "\n", encoding="utf-8")
        event["responsePath"] = "response.md"
        event["responseChars"] = len(response)

    integration = read_text_arg(args.integration_file, args.integration_text)
    if integration is not None:
        (run_dir / "integration.md").write_text(integration.rstrip() + "\n", encoding="utf-8")
        event["integrationPath"] = "integration.md"
        event["integrationChars"] = len(integration)

    meta.update(
        {
            "status": args.status,
            "providerStatus": args.provider_status or args.status,
            "updatedAt": now,
        }
    )
    if "createdAt" not in meta and "generatedAt" not in meta:
        meta["createdAt"] = now
    for key in (
        "provider",
        "url",
        "conversationUrl",
        "modelLabel",
        "captureMethod",
        "error",
    ):
        if key in event:
            meta[key] = event[key]
    if "temporaryChatVerified" in event:
        meta["temporaryChatVerified"] = event["temporaryChatVerified"]
    if args.note:
        meta.setdefault("notes", [])
        meta["notes"].extend(args.note)

    append_event(run_dir, event)
    update_session(run_dir, event)
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(str(meta_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
