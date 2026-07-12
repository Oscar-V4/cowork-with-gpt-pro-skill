#!/usr/bin/env python3
"""Record GPT Pro run lifecycle, epistemic phase, attachment state, and results."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from hashlib import sha256
from pathlib import Path


STATUSES = {
    "packet-built",
    "submitted",
    "running",
    "awaiting-recheck",
    "follow-up-submitted",
    "follow-up-running",
    "checkpointed",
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

PHASES = {"prior", "evidence", "delta", "verification", "single-pass"}

ATTACHMENT_STATUSES = {
    "selected",
    "embedded",
    "omitted",
    "uploaded",
    "visible",
    "readable",
    "unreadable",
    "rejected",
    "superseded",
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
    parser.add_argument("--effort-label")
    parser.add_argument("--lane-id")
    parser.add_argument("--checkpoint-id")
    parser.add_argument("--phase", choices=sorted(PHASES), help="Epistemic phase for this lifecycle event.")
    parser.add_argument(
        "--attachment-status",
        action="append",
        default=[],
        metavar="ID_OR_PATH=STATUS",
        help="Update an attachment by stable id, path, or display name; repeat as needed.",
    )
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


def parse_attachment_updates(values: list[str]) -> list[tuple[str, str]]:
    updates: list[tuple[str, str]] = []
    for value in values:
        target, separator, status = value.rpartition("=")
        target = target.strip()
        status = status.strip().lower()
        if not separator or not target or status not in ATTACHMENT_STATUSES:
            allowed = ", ".join(sorted(ATTACHMENT_STATUSES))
            raise ValueError(f"Invalid --attachment-status {value!r}; expected ID_OR_PATH=STATUS where STATUS is: {allowed}")
        updates.append((target, status))
    return updates


def attachment_matches(artifact: dict, target: str) -> bool:
    candidates = {
        str(artifact.get("id", "")),
        str(artifact.get("path", "")),
        str(artifact.get("displayPath", "")),
        str(artifact.get("displayName", "")),
    }
    if target in candidates:
        return True
    try:
        resolved = str(Path(target).expanduser().resolve())
    except OSError:
        return False
    return resolved in candidates


def update_attachment_manifest(
    run_dir: Path,
    meta: dict,
    updates: list[tuple[str, str]],
    now: str,
) -> tuple[dict | None, list[dict], list[str]]:
    path = run_dir / str(meta.get("attachmentManifestPath") or "attachments.json")
    manifest: dict | None = None
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        embedded = meta.get("attachmentManifest")
        if isinstance(embedded, dict):
            manifest = dict(embedded)
    if manifest is None:
        if updates:
            return None, [], ["attachment manifest not found"]
        return None, [], []

    artifacts = manifest.get("artifacts", [])
    if not isinstance(artifacts, list):
        artifacts = []
        manifest["artifacts"] = artifacts
    applied: list[dict] = []
    errors: list[str] = []
    for target, status in updates:
        matches = [artifact for artifact in artifacts if isinstance(artifact, dict) and attachment_matches(artifact, target)]
        if not matches:
            errors.append(f"attachment not found: {target}")
            continue
        if len(matches) > 1:
            errors.append(f"attachment target is ambiguous: {target}")
            continue
        artifact = matches[0]
        previous = str(artifact.get("status") or "unknown")
        artifact["status"] = status
        artifact.setdefault("statusHistory", [])
        artifact["statusHistory"].append({"status": status, "at": now})
        applied.append(
            {
                "id": artifact.get("id"),
                "displayName": artifact.get("displayName"),
                "previousStatus": previous,
                "status": status,
            }
        )

    manifest["updatedAt"] = now
    status_counts: dict[str, int] = {}
    for artifact in artifacts:
        if isinstance(artifact, dict):
            status = str(artifact.get("status") or "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
    manifest["statusSummary"] = status_counts
    state_payload = dict(manifest)
    state_payload.pop("stateSha256", None)
    canonical = json.dumps(state_payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    manifest["stateSha256"] = sha256(canonical.encode("utf-8")).hexdigest()
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest, applied, errors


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
    for key in (
        "conversationUrl",
        "modelLabel",
        "effortLabel",
        "laneId",
        "checkpointId",
        "phase",
        "attachmentManifestSha256",
        "attachmentManifestStateSha256",
    ):
        if key in event:
            session[key] = event[key]
    if "phase" in event:
        session.setdefault("phaseStates", [])
        session["phaseStates"].append({"phase": event["phase"], "status": event["status"], "at": event["at"]})
    if "attachmentUpdates" in event:
        session["lastAttachmentUpdates"] = event["attachmentUpdates"]
    if "attachmentStatusSummary" in event:
        session["attachmentStatusSummary"] = event["attachmentStatusSummary"]
    if event["status"] in {"submitted", "follow-up-submitted"}:
        session["submittedAt"] = event["at"]
        session["lastSubmittedAt"] = event["at"]
    if event["status"] in {"running", "follow-up-running"} and not session.get("submittedAt"):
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
    try:
        attachment_updates = parse_attachment_updates(args.attachment_status)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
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
        "effortLabel": args.effort_label,
        "laneId": args.lane_id,
        "checkpointId": args.checkpoint_id,
        "phase": args.phase,
        "captureMethod": args.capture_method,
        "error": args.error,
    }.items():
        if value:
            event[key] = value
    if args.temporary_chat_verified:
        event["temporaryChatVerified"] = as_bool(args.temporary_chat_verified)
    if args.note:
        event["notes"] = args.note

    attachment_manifest, applied_updates, attachment_errors = update_attachment_manifest(
        run_dir,
        meta,
        attachment_updates,
        now,
    )
    if attachment_manifest is not None:
        event["attachmentManifestSha256"] = attachment_manifest.get("manifestSha256")
        event["attachmentManifestStateSha256"] = attachment_manifest.get("stateSha256")
        event["attachmentStatusSummary"] = attachment_manifest.get("statusSummary", {})
    if applied_updates:
        event["attachmentUpdates"] = applied_updates
    if attachment_errors:
        event["attachmentUpdateErrors"] = attachment_errors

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
        "effortLabel",
        "laneId",
        "checkpointId",
        "phase",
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
    if attachment_manifest is not None:
        meta["attachmentManifest"] = attachment_manifest
        meta["attachmentManifestSha256"] = attachment_manifest.get("manifestSha256")
        meta["attachmentManifestStateSha256"] = attachment_manifest.get("stateSha256")
        meta["attachmentStatusSummary"] = attachment_manifest.get("statusSummary", {})
    if attachment_errors:
        meta.setdefault("warnings", [])
        meta["warnings"].extend(attachment_errors)

    append_event(run_dir, event)
    update_session(run_dir, event)
    rendered_meta = json.dumps(meta, indent=2, ensure_ascii=False) + "\n"
    meta_path.write_text(rendered_meta, encoding="utf-8")
    packet_manifest_path = run_dir / "manifest.json"
    if packet_manifest_path.exists():
        packet_manifest_path.write_text(rendered_meta, encoding="utf-8")
    print(str(meta_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
