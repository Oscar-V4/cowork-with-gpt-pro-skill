#!/usr/bin/env python3
"""Build an auditable GPT Pro consultation packet and evidence manifest."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import mimetypes
import re
import sys
from hashlib import sha256
from pathlib import Path


SECRET_PATTERNS = [
    re.compile(r"(?i)\b(api[_-]?key|token|password|secret|authorization|cookie)\b\s*[:=]\s*['\"]?[A-Za-z0-9._+/=-]{8,}"),
    re.compile(r"(?i)\bbearer\s+[a-z0-9._\-]+"),
    re.compile(r"sk-[A-Za-z0-9_\-]{20,}"),
    re.compile("-----BEGIN " + r"[A-Z ]*PRIVATE KEY-----"),
    re.compile("-----BEGIN " + r"RSA PRIVATE KEY-----"),
]

SENSITIVE_NAMES = {
    ".env",
    ".env.local",
    ".env.production",
    ".npmrc",
    ".pypirc",
    ".netrc",
    "id_rsa",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
}

SENSITIVE_SUFFIXES = {".key", ".pem", ".p12", ".pfx"}

IGNORE_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    ".next",
    ".nuxt",
    "coverage",
    ".turbo",
    ".cache",
    ".venv",
    "venv",
    "__pycache__",
    "target",
    "out",
}

BINARY_EXTS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".ico",
    ".pdf",
    ".zip",
    ".gz",
    ".tar",
    ".tgz",
    ".bz2",
    ".7z",
    ".mp3",
    ".mp4",
    ".mov",
    ".wav",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
    ".exe",
    ".dylib",
    ".so",
    ".dll",
    ".bin",
}

NOTEBOOK_EXTS = {".ipynb"}

EPISTEMIC_PHASES = {"prior", "evidence", "delta", "verification", "single-pass"}

DEFAULT_SOURCE_HIERARCHY = [
    "Official problem statement, binding rules, evaluator, and published errata",
    "Official schema, organizer baseline/starter code, and required interface",
    "Reproducible local measurements, tests, environment facts, and artifact hashes",
    "Current candidate implementation/configuration and exact diff",
    "Representative non-sensitive examples and verified annotations",
    "Codex summaries, hypotheses, interpretations, and unresolved uncertainty",
]

DEFAULT_ATTACHMENT_AUTHORITY = 5
DEFAULT_ATTACHMENT_TIER = "T2"

MODE_PROFILES = {
    "advisor": {
        "role": "You are GPT Pro acting as a senior independent engineering advisor for Codex.",
        "output": [
            "## Suggested Coverage",
            "Cover these items when useful:",
            "1. Verdict",
            "2. Top risks",
            "3. Recommended approach",
            "4. Concrete patch/test guidance",
            "5. Local verification Codex should run",
            "6. Confidence",
            "7. What would change your mind",
            "",
        ],
    },
    "architecture": {
        "role": "You are GPT Pro acting as a senior architecture subagent for Codex.",
        "output": [
            "## Suggested Coverage",
            "Cover these items when useful:",
            "1. Mission restatement",
            "2. Recommended architecture",
            "3. Rejected alternatives",
            "4. Boundary and interface guidance",
            "5. Migration or implementation sequence",
            "6. Local verification Codex must run",
            "7. Confidence and reversal conditions",
            "",
        ],
    },
    "debug": {
        "role": "You are GPT Pro acting as a senior debugging subagent for Codex.",
        "output": [
            "## Suggested Coverage",
            "Cover these items when useful:",
            "1. Mission restatement",
            "2. Ranked root-cause hypotheses",
            "3. Next local probes in order",
            "4. Evidence that would confirm or reject each hypothesis",
            "5. Minimal patch direction if likely",
            "6. Blockers or missing context",
            "7. Confidence",
            "",
        ],
    },
    "review": {
        "role": "You are GPT Pro acting as an adversarial code-review subagent for Codex.",
        "output": [
            "## Suggested Coverage",
            "Cover these items when useful:",
            "1. Recommendation: APPROVE, COMMENT, or REQUEST CHANGES",
            "2. Blocking findings first",
            "3. Material watch concerns",
            "4. Patch/test guidance",
            "5. Local verification Codex must run",
            "6. Residual risk",
            "7. Confidence",
            "",
        ],
    },
    "test-strategy": {
        "role": "You are GPT Pro acting as a test-strategy subagent for Codex.",
        "output": [
            "## Suggested Coverage",
            "Cover these items when useful:",
            "1. Mission restatement",
            "2. Risk matrix",
            "3. Test cases by priority",
            "4. Fixtures/mocks/data needed",
            "5. Commands Codex should run",
            "6. Coverage gaps",
            "7. Confidence",
            "",
        ],
    },
    "research": {
        "role": "You are GPT Pro acting as a research subagent for Codex.",
        "output": [
            "## Suggested Coverage",
            "Cover these items when useful:",
            "1. Mission restatement",
            "2. Findings with sources or uncertainty labels",
            "3. Decision implications",
            "4. What Codex should verify independently",
            "5. Gaps or stale-risk",
            "6. Recommendation",
            "7. Confidence",
            "",
        ],
    },
    "subagent": {
        "role": "You are GPT Pro acting as a delegated senior engineering subagent for Codex.",
        "output": [
            "## Suggested Coverage",
            "Cover these items when useful:",
            "1. Mission restatement",
            "2. Deliverable",
            "3. Key assumptions",
            "4. Patch/design/test details",
            "5. Local verification Codex must run",
            "6. Blockers or missing context",
            "7. Confidence",
            "",
        ],
    },
    "implementer": {
        "role": "You are GPT Pro acting as a patch-synthesis subagent for Codex.",
        "output": [
            "## Suggested Coverage",
            "Cover these items when useful:",
            "1. Mission restatement",
            "2. Patch strategy",
            "3. Unified diff or file-scoped snippets",
            "4. Tests to add or update",
            "5. Local verification Codex must run",
            "6. Integration risks",
            "7. Confidence",
            "",
        ],
    },
    "verifier": {
        "role": "You are GPT Pro acting as a verification subagent trying to falsify Codex's current claim.",
        "output": [
            "## Suggested Coverage",
            "Cover these items when useful:",
            "1. Recommendation: APPROVE, COMMENT, or REQUEST CHANGES",
            "2. Claim under review",
            "3. Blocking counterevidence or missing proof",
            "4. Watch concerns",
            "5. Verification Codex must run",
            "6. Approval conditions",
            "7. Confidence",
            "",
        ],
    },
}

MODEL_SELECTION_PRIORITY = [
    "GPT-5.6 Sol Pro",
    "GPT-5.5 Pro Extended / Extended Pro",
]


def output_contract(mode: str, guidance_level: str) -> list[str]:
    """Return the prompt's output guidance without over-constraining GPT Pro by default."""
    profile = MODE_PROFILES[mode]
    strict_output = profile["output"]
    required_items = [line for line in strict_output if re.match(r"\d+\.", line)]
    if guidance_level == "strict":
        return strict_output
    if guidance_level == "minimal":
        return [
            "## Output Freedom",
            "Choose the structure that best serves the mission. Do not rubber-stamp Codex's framing if a better framing exists.",
            "Make the artifact directly usable by Codex, and make assumptions, local verification needs, missing context, and confidence clear.",
            "",
        ]
    return [
        "## Suggested Output Coverage",
        "Cover these topics, but adjust the structure if a stronger answer needs a different shape:",
        *required_items,
        "",
    ]


def guidance_text(guidance_level: str) -> str:
    if guidance_level == "minimal":
        return ""
    if guidance_level == "strict":
        return "Use the requested output order closely for reviewability, but do not hide important reframing or public-source evidence."
    return (
        "Use the requested deliverable as the target, but do not overfit to Codex's wording. "
        "Reframe or add a stronger angle when it improves the result."
    )


def default_guidance_level(mode: str) -> str:
    if mode in {"advisor", "architecture", "research"}:
        return "minimal"
    if mode in {"review", "verifier"}:
        return "strict"
    return "balanced"


def is_probably_binary(data: bytes) -> bool:
    if b"\x00" in data:
        return True
    if not data:
        return False
    text_chars = bytes(range(32, 127)) + b"\n\r\t\b"
    non_text = sum(1 for b in data[:4096] if b not in text_chars)
    return non_text / min(len(data), 4096) > 0.25


def redact_line(line: str) -> tuple[str, bool]:
    for pattern in SECRET_PATTERNS:
        if pattern.search(line):
            return "[REDACTED: possible secret-bearing line]\n", True
    return line, False


def redact_text_block(text: str, warnings: list[str], label: str) -> str:
    redacted_lines: list[str] = []
    redactions = 0
    for line in text.splitlines(keepends=True) or [text]:
        redacted, changed = redact_line(line)
        redacted_lines.append(redacted.rstrip("\n") if not line.endswith("\n") else redacted)
        redactions += int(changed)
    if redactions:
        warnings.append(f"Redacted {redactions} possible secret-bearing line(s) from {label}")
    return "".join(redacted_lines)


def read_text_file(path: Path, max_chars: int) -> tuple[str, list[str]]:
    warnings: list[str] = []
    if path.name.lower() in SENSITIVE_NAMES or path.suffix.lower() in SENSITIVE_SUFFIXES:
        return "", [f"Skipped sensitive filename: {path}"]
    try:
        data = path.read_bytes()
    except OSError as exc:
        return "", [f"Could not read {path}: {exc}"]
    if is_probably_binary(data):
        return "", [f"Skipped binary file: {path}"]
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        text = data.decode("utf-8", errors="replace")
        warnings.append(f"Decoded with replacement characters: {path}")

    redacted_lines: list[str] = []
    redactions = 0
    for line in text.splitlines(keepends=True):
        redacted, changed = redact_line(line)
        redacted_lines.append(redacted)
        redactions += int(changed)
    text = "".join(redacted_lines)
    if redactions:
        warnings.append(f"Redacted {redactions} possible secret-bearing line(s): {path}")
    if len(text) > max_chars:
        text = text[:max_chars] + "\n[TRUNCATED: file exceeded max chars]\n"
        warnings.append(f"Truncated {path} to {max_chars} chars")
    return text, warnings


def fence_for(path: Path, content: str) -> str:
    suffix = path.suffix.lstrip(".")
    lang = suffix if suffix and re.fullmatch(r"[A-Za-z0-9_+-]+", suffix) else ""
    return f"```{lang}\n{content.rstrip()}\n```"


def file_sha256(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def stable_artifact_id(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9._-]+", "-", value.strip()).strip("-._").lower()
    return cleaned or "artifact"


def load_attachment_manifest(args: argparse.Namespace, warnings: list[str]) -> dict:
    if not args.attachment_manifest:
        return {"sourceHierarchy": [], "attachments": [], "manifestInputPath": None}
    path = Path(args.attachment_manifest).expanduser()
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        warnings.append(f"Could not load attachment manifest {path}: {exc}")
        return {"sourceHierarchy": [], "attachments": [], "manifestInputPath": str(path)}
    if isinstance(payload, list):
        payload = {"attachments": payload}
    if not isinstance(payload, dict):
        warnings.append(f"Attachment manifest must be an object or list: {path}")
        return {"sourceHierarchy": [], "attachments": [], "manifestInputPath": str(path)}
    raw_attachments = payload.get("attachments", [])
    if not isinstance(raw_attachments, list):
        warnings.append(f"Attachment manifest 'attachments' must be a list: {path}")
        raw_attachments = []
    attachments: list[dict] = []
    for index, item in enumerate(raw_attachments, start=1):
        if not isinstance(item, dict) or not item.get("path"):
            warnings.append(f"Skipped invalid attachment manifest entry {index}: expected object with path")
            continue
        attachments.append(dict(item))
    hierarchy = payload.get("sourceHierarchy", [])
    if not isinstance(hierarchy, list):
        warnings.append(f"Attachment manifest 'sourceHierarchy' must be a list: {path}")
        hierarchy = []
    return {
        "sourceHierarchy": [str(item) for item in hierarchy if str(item).strip()],
        "attachments": attachments,
        "manifestInputPath": str(path.resolve()),
    }


def secret_hit_count(path: Path) -> int | None:
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if path.suffix.lower() in BINARY_EXTS or is_probably_binary(data):
        return None
    text = data.decode("utf-8", errors="replace")
    return sum(1 for line in text.splitlines() if any(pattern.search(line) for pattern in SECRET_PATTERNS))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--goal", required=True, help="Task goal for the consult.")
    parser.add_argument("--question", required=True, help="Exact GPT Pro question.")
    parser.add_argument(
        "--mode",
        default="advisor",
        choices=sorted(MODE_PROFILES),
        help="Consult mode.",
    )
    parser.add_argument("--mission", help="Delegated mission. Defaults to --question.")
    parser.add_argument("--deliverable", help="Expected artifact from GPT Pro.")
    parser.add_argument("--success-criteria", help="What makes the artifact useful.")
    parser.add_argument("--stop-condition", help="Optional stopping guidance.")
    parser.add_argument("--file", action="append", default=[], help="Text file to include.")
    parser.add_argument("--log", action="append", default=[], help="Log/test-output file to include.")
    parser.add_argument("--context-path", action="append", default=[], help="File or directory to pack with limits.")
    parser.add_argument("--attachment", action="append", default=[], help="Explicit local file attachment to list.")
    parser.add_argument(
        "--official-source",
        action="append",
        default=[],
        help="Official problem/rules/schema/interface file; recorded as a Tier 0 attachment.",
    )
    parser.add_argument(
        "--attachment-manifest",
        help="JSON sidecar describing attachment roles, tiers, authority, purpose, and source hierarchy.",
    )
    parser.add_argument(
        "--source-hierarchy",
        action="append",
        default=[],
        help="Authoritative source tier in descending order; repeat to override the default hierarchy.",
    )
    parser.add_argument("--constraint", action="append", default=[], help="Additional constraint.")
    parser.add_argument("--evidence", action="append", default=[], help="Inline evidence bullet.")
    parser.add_argument(
        "--guidance-level",
        choices=["minimal", "balanced", "strict"],
        help="How tightly to constrain GPT Pro's answer shape. Defaults by mode.",
    )
    parser.add_argument("--lane-id", help="Stable id for this delegated lane.")
    parser.add_argument("--lane-title", help="Human-readable title for this delegated lane.")
    parser.add_argument("--lane-group", help="Shared group id when several GPT Pro lanes run in parallel.")
    parser.add_argument("--parallel-total", type=int, default=1, help="Total sibling lanes planned for this consult group.")
    parser.add_argument(
        "--sibling-lane",
        action="append",
        default=[],
        help="Summary of a sibling parallel lane, so GPT Pro avoids duplicate work.",
    )
    parser.add_argument("--max-file-chars", type=int, default=12000)
    parser.add_argument("--max-total-chars", type=int, default=60000)
    parser.add_argument("--max-context-chars", type=int, default=110000)
    parser.add_argument("--max-context-files", type=int, default=80)
    parser.add_argument("--max-context-file-chars", type=int, default=18000)
    parser.add_argument("--max-context-chunk-chars", type=int, default=6000)
    parser.add_argument("--max-context-chunks-per-file", type=int, default=3)
    parser.add_argument("--max-context-inline-files", type=int, default=18)
    parser.add_argument("--max-context-attachments", type=int, default=10)
    parser.add_argument("--max-attachment-bytes", type=int, default=12 * 1024 * 1024)
    parser.add_argument(
        "--max-total-attachment-bytes",
        type=int,
        default=50 * 1024 * 1024,
        help="Preflight ceiling for all uploaded attachments combined.",
    )
    parser.add_argument(
        "--attachment-mode",
        default="auto",
        choices=["auto", "inline", "upload"],
        help="Context-path handling preference.",
    )
    parser.add_argument("--output", help="Write packet to this path instead of stdout.")
    parser.add_argument(
        "--run-dir",
        help="Create an Oracle/Agentify-style run directory with prompt.md and meta.json.",
    )
    parser.add_argument("--provider", default="codex-chrome-extension")
    parser.add_argument("--tab-key", help="Stable tab/subagent key for run metadata.")
    parser.add_argument("--bundle-name", help="Reusable context bundle name for run metadata.")
    parser.add_argument("--conversation-url", help="Existing persistent ChatGPT conversation URL to reuse.")
    parser.add_argument("--checkpoint-id", help="Stable checkpoint id within a persistent lane.")
    parser.add_argument(
        "--phase",
        default="single-pass",
        choices=sorted(EPISTEMIC_PHASES),
        help="Epistemic phase. Use prior, then evidence, then checkpointed delta/verification turns.",
    )
    parser.add_argument("--prior-response-hash", help="SHA-256 of the captured independent-prior response.")
    parser.add_argument("--previous-manifest-hash", help="Attachment-manifest SHA-256 from the prior checkpoint.")
    parser.add_argument(
        "--require-tier0",
        action="store_true",
        help="Mark preflight blocked unless at least one Tier 0 official source is selected.",
    )
    parser.add_argument("--known-fact", action="append", default=[], help="Distilled immutable fact for the checkpoint.")
    parser.add_argument("--artifact-hash", action="append", default=[], help="Artifact path/id and hash for the checkpoint.")
    parser.add_argument("--hypothesis", action="append", default=[], help="Current hypothesis under consideration.")
    parser.add_argument("--falsification", action="append", default=[], help="Failed hypothesis or counterevidence to preserve.")
    parser.add_argument("--follow-up", action="append", default=[], help="Open question or requested follow-up.")
    parser.add_argument(
        "--session-mode",
        default="persistent",
        choices=["temporary", "persistent"],
        help="Use persistent by default; temporary is for explicit isolation/privacy or true one-off work.",
    )
    parser.add_argument(
        "--chatgpt-url",
        help="Target ChatGPT URL. Defaults to Temporary Chat for temporary mode and normal ChatGPT for persistent mode.",
    )
    parser.add_argument("--model-label", help="Requested visible model label override.")
    parser.add_argument("--effort-label", help="Requested visible Pro effort label, if the UI exposes one.")
    parser.add_argument(
        "--provider-status",
        default="packet-built",
        help="Initial provider status recorded in meta.json.",
    )
    args = parser.parse_args()
    if args.guidance_level is None:
        args.guidance_level = default_guidance_level(args.mode)
    if args.chatgpt_url is None:
        args.chatgpt_url = (
            "https://chatgpt.com/?temporary-chat=true"
            if args.session_mode == "temporary"
            else args.conversation_url or "https://chatgpt.com/"
        )
    return args


def phase_instruction(phase: str) -> str:
    if phase == "prior":
        return (
            "Form an independent prior before seeing Codex's preferred conclusion. State assumptions, competing hypotheses, "
            "counterexamples, and discriminating evidence. Use any supplied official core as the binding problem definition."
        )
    if phase == "evidence":
        return (
            "Read the source-of-truth manifest and every usable Tier 0 artifact, then revise the captured prior. "
            "Report RETAINED, CHANGED, REJECTED, NEW, UNREADABLE_OR_MISSING, and REMAINING_UNCERTAINTY."
        )
    if phase == "delta":
        return "Revise only what new measured evidence or changed artifact hashes alter; preserve still-valid conclusions and reversal conditions."
    if phase == "verification":
        return "Treat the candidate and claim as frozen by hash; try to falsify them against the authoritative criteria and evidence."
    return "Reason from the supplied sources, distinguish authority levels, and state any unreadable or missing evidence."


def unique_artifacts(records: list[dict], warnings: list[str]) -> list[dict]:
    unique: list[dict] = []
    seen_keys: set[tuple[str, str]] = set()
    seen_ids: set[str] = set()
    deliveries_by_path: dict[str, set[str]] = {}
    for original in records:
        record = dict(original)
        key = (str(record.get("path", "")), str(record.get("delivery", "")))
        if key in seen_keys:
            continue
        seen_keys.add(key)
        path_deliveries = deliveries_by_path.setdefault(key[0], set())
        if path_deliveries and key[1] not in path_deliveries:
            warnings.append(f"Artifact selected with multiple delivery modes: {record.get('displayName') or key[0]}")
        path_deliveries.add(key[1])
        base_id = stable_artifact_id(str(record.get("id") or record.get("displayName") or "artifact"))
        unique_id = base_id
        suffix = 2
        while unique_id in seen_ids:
            unique_id = f"{base_id}-{suffix}"
            suffix += 1
        record["id"] = unique_id
        seen_ids.add(unique_id)
        unique.append(record)
    return unique


def build_evidence_manifest(
    args: argparse.Namespace,
    now: str,
    manifest_spec: dict,
    artifacts: list[dict],
    omitted: list[dict],
    warnings: list[str],
) -> dict:
    hierarchy = args.source_hierarchy or manifest_spec["sourceHierarchy"] or DEFAULT_SOURCE_HIERARCHY
    hierarchy = [str(item).strip() for item in hierarchy if str(item).strip()]
    upload_artifacts = [item for item in artifacts if item.get("delivery") == "upload"]
    total_upload_bytes = sum(int(item.get("sizeBytes", 0)) for item in upload_artifacts)
    tier0_count = sum(1 for item in artifacts if str(item.get("tier", "")).upper() == "T0")
    manual_review_ids = [
        str(item.get("id")) for item in upload_artifacts if item.get("safetyReview") == "manual-review-required"
    ]
    preflight_issues: list[str] = []
    if args.require_tier0 and tier0_count == 0:
        preflight_issues.append("required-tier0-source-missing")
    if total_upload_bytes > args.max_total_attachment_bytes:
        preflight_issues.append("attachment-total-byte-limit-exceeded")
    if manual_review_ids:
        preflight_issues.append("opaque-attachments-require-manual-review:" + ",".join(manual_review_ids))
    if args.phase in {"evidence", "verification"} and tier0_count == 0:
        warnings.append("Evidence/verification phase has no Tier 0 source; confirm that no official problem/rule/schema/interface is required")
    if len(upload_artifacts) > 15:
        warnings.append(f"Attachment count {len(upload_artifacts)} exceeds the 15-file soft workflow ceiling")
    if total_upload_bytes > 25 * 1024 * 1024:
        warnings.append(f"Attachment bundle {total_upload_bytes} bytes exceeds the 25 MB preferred working set")
    manifest_core = {
        "version": 1,
        "generatedAt": now,
        "phase": args.phase,
        "status": "blocked-preflight" if preflight_issues else "ready-for-review",
        "checkpointId": args.checkpoint_id,
        "priorResponseSha256": args.prior_response_hash,
        "previousManifestSha256": args.previous_manifest_hash,
        "manifestInputPath": manifest_spec["manifestInputPath"],
        "sourceHierarchy": hierarchy,
        "artifacts": artifacts,
        "omitted": omitted,
        "summary": {
            "artifactCount": len(artifacts),
            "uploadCount": len(upload_artifacts),
            "inlineCount": sum(1 for item in artifacts if item.get("delivery") == "inline"),
            "tier0Count": tier0_count,
            "totalUploadBytes": total_upload_bytes,
            "maxTotalUploadBytes": args.max_total_attachment_bytes,
            "manualReviewRequired": manual_review_ids,
            "omittedCount": len(omitted),
        },
        "preflightIssues": preflight_issues,
    }
    canonical = json.dumps(manifest_core, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    manifest_core["manifestSha256"] = sha256(canonical.encode("utf-8")).hexdigest()
    return manifest_core


def render_evidence_manifest(manifest: dict, warnings: list[str]) -> list[str]:
    lines = [
        "## Source Hierarchy And Evidence Manifest",
        f"- Phase: {manifest['phase']}",
        f"- Manifest SHA-256: {manifest['manifestSha256']}",
        f"- Preflight status: {manifest['status']}",
    ]
    if manifest.get("priorResponseSha256"):
        lines.append(f"- Prior response SHA-256: {manifest['priorResponseSha256']}")
    if manifest.get("previousManifestSha256"):
        lines.append(f"- Previous manifest SHA-256: {manifest['previousManifestSha256']}")
    lines.append("- Authority order (highest first):")
    for index, item in enumerate(manifest["sourceHierarchy"], start=1):
        clean = redact_text_block(str(item), warnings, f"source hierarchy {index}")
        lines.append(f"  {index}. {clean}")
    if manifest["artifacts"]:
        lines.append("- Artifacts:")
        for artifact in manifest["artifacts"]:
            purpose = redact_text_block(str(artifact.get("purpose", "")), warnings, f"artifact {artifact['id']} purpose")
            lines.append(
                "  - "
                f"[{artifact['id']}] {artifact.get('tier')} | {artifact.get('role')} | authority {artifact.get('authority')} | "
                f"{artifact.get('delivery')} | {artifact.get('displayName')} | "
                f"sha256({artifact.get('hashScope')}):{artifact.get('sha256')} | {purpose}"
            )
    else:
        lines.append("- Artifacts: none supplied in this phase.")
    if manifest["preflightIssues"]:
        lines.append("- PRE-SUBMIT BLOCKERS: " + "; ".join(manifest["preflightIssues"]))
    lines.append(
        "- If any expected artifact is inaccessible, list its id under UNREADABLE_OR_MISSING. Do not infer its contents."
    )
    return lines


def build_packet(args: argparse.Namespace) -> tuple[str, dict]:
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    warnings: list[str] = []
    manifest_spec = load_attachment_manifest(args, warnings)
    goal = redact_text_block(args.goal, warnings, "goal")
    question = redact_text_block(args.question, warnings, "question")
    mission = redact_text_block(args.mission or args.question, warnings, "mission")
    deliverable = redact_text_block(args.deliverable or default_deliverable(args.mode), warnings, "deliverable")
    success_criteria = redact_text_block(args.success_criteria, warnings, "success criteria") if args.success_criteria else ""
    stop_condition = redact_text_block(args.stop_condition, warnings, "stop condition") if args.stop_condition else ""
    profile = MODE_PROFILES[args.mode]
    output = output_contract(args.mode, args.guidance_level)
    task_lines = [
        f"- Mode: {args.mode}",
        f"- Guidance level: {args.guidance_level}",
        f"- Epistemic phase: {args.phase}",
        f"- Goal: {goal}",
        f"- Question: {question}",
        f"- Deliverable: {deliverable}",
    ]
    if mission != question:
        task_lines.insert(4, f"- Mission: {mission}")
    if success_criteria:
        task_lines.append(f"- Success criteria: {success_criteria}")
    if stop_condition:
        task_lines.append(f"- Stop condition: {stop_condition}")

    guidance = guidance_text(args.guidance_level)
    session_line = (
        "This is a fresh Temporary Chat. You have no useful memory from prior chats."
        if args.session_mode == "temporary"
        else "This is a dedicated persistent COWORK chat for this task/lane. Use prior messages in this chat only when they are part of the same cowork lane."
    )
    sections: list[str] = [
        "# COWORK WITH GPT PRO Consultation Packet",
        "",
        profile["role"],
        session_line,
        "Do not claim to have run local commands or inspected repo/private files you were not given.",
        "Codex is the orchestrator: it will apply changes locally and verify them.",
        *([guidance] if guidance else []),
        "",
        "## Task",
        *task_lines,
        "",
        "## Phase Instruction",
        phase_instruction(args.phase),
        "",
        "## Constraints",
        "- Codex will implement and verify locally.",
        "- Never ask for the whole repo. Name the exact missing artifact, section, interface, or measurement needed.",
        "- Resolve conflicts by the declared source hierarchy and distinguish supplied fact from interpretation.",
        "- Do not guess around an unreadable Tier 0 artifact; report its stable id under UNREADABLE_OR_MISSING.",
        "- Do not include placeholders, ellipses, or 'rest unchanged' in code.",
        "- If your answer may be truncated, write INCOMPLETE at the top.",
    ]

    checkpoint = {
        "checkpointId": args.checkpoint_id,
        "knownFacts": args.known_fact,
        "artifactHashes": args.artifact_hash,
        "hypotheses": args.hypothesis,
        "falsifications": args.falsification,
        "followUps": args.follow_up,
    }
    if any(checkpoint.values()):
        sections.extend(["", "## Context Checkpoint"])
        if args.checkpoint_id:
            sections.append(f"- Checkpoint id: {redact_text_block(args.checkpoint_id, warnings, 'checkpoint id')}")
        for heading, values, label in [
            ("Immutable facts", args.known_fact, "known fact"),
            ("Artifact hashes", args.artifact_hash, "artifact hash"),
            ("Current hypotheses", args.hypothesis, "hypothesis"),
            ("Falsifications and failed hypotheses", args.falsification, "falsification"),
            ("Open follow-ups", args.follow_up, "follow-up"),
        ]:
            if values:
                sections.append(f"- {heading}:")
                for index, value in enumerate(values, start=1):
                    clean = redact_text_block(value, warnings, f"{label} {index}")
                    sections.append(f"  - {clean}")

    for index, constraint in enumerate(args.constraint, start=1):
        clean_constraint = redact_text_block(constraint, warnings, f"constraint {index}")
        sections.append(f"- {clean_constraint}")

    if args.lane_id or args.lane_title or args.lane_group or args.parallel_total > 1 or args.sibling_lane:
        sections.extend(["", "## Parallel Lane Context"])
        if args.lane_id:
            sections.append(f"- Lane id: {redact_text_block(args.lane_id, warnings, 'lane id')}")
        if args.lane_title:
            sections.append(f"- Lane title: {redact_text_block(args.lane_title, warnings, 'lane title')}")
        if args.lane_group:
            sections.append(f"- Lane group: {redact_text_block(args.lane_group, warnings, 'lane group')}")
        sections.append(f"- Planned sibling lane count: {max(1, args.parallel_total)}")
        if args.sibling_lane:
            sections.append("- Sibling lanes:")
            for index, sibling in enumerate(args.sibling_lane, start=1):
                clean_sibling = redact_text_block(sibling, warnings, f"sibling lane {index}")
                sections.append(f"  - {clean_sibling}")
        sections.append("- Stay inside this lane and avoid duplicating sibling-lane work.")

    if args.evidence:
        sections.extend(["", "## Local Evidence"])
        for index, item in enumerate(args.evidence, start=1):
            clean_item = redact_text_block(item, warnings, f"evidence {index}")
            sections.append(f"- {clean_item}")

    attachments = collect_explicit_attachments(args, warnings, manifest_spec)
    packed_context = pack_context_paths(args, warnings)
    attachments.extend(packed_context["attachedFiles"])
    for attachment in attachments:
        if attachment.get("phase") in {None, "", "unspecified"}:
            attachment["phase"] = args.phase

    included_files: list[str] = []
    inline_artifacts: list[dict] = []
    inline_sections: list[str] = []
    for label, paths in [("Relevant Files", args.file), ("Logs And Test Output", args.log)]:
        if not paths:
            continue
        inline_sections.extend(["", f"## {label}"])
        for raw in paths:
            path = Path(raw).expanduser()
            content, file_warnings = read_text_file(path, args.max_file_chars)
            warnings.extend(file_warnings)
            if not content:
                continue
            included_files.append(str(path))
            inline_sections.extend(["", f"### {path}", fence_for(path, content)])
            is_log = label == "Logs And Test Output"
            record = attachment_record(
                path,
                "explicit-inline-log" if is_log else "explicit-inline-file",
                {
                    "role": "verified-measurement-or-log" if is_log else "relevant-source-file",
                    "tier": "T1" if is_log else DEFAULT_ATTACHMENT_TIER,
                    "authority": 3 if is_log else 4,
                    "purpose": "Inline measured evidence" if is_log else "Inline source evidence",
                    "phase": args.phase,
                },
                delivery="inline",
            )
            record["sourceSha256"] = record["sha256"]
            record["sha256"] = sha256(content.encode("utf-8")).hexdigest()
            record["hashScope"] = "delivered-inline-content"
            hits = secret_hit_count(path)
            if hits:
                record["safetyReview"] = "redacted-inline"
                record["redactedPossibleSecretLines"] = hits
            record["status"] = "embedded"
            inline_artifacts.append(record)

    if packed_context["inlineBlocks"]:
        inline_sections.extend(["", "## Packed Context From Context Paths"])
        inline_sections.extend(packed_context["inlineBlocks"])

    artifacts = unique_artifacts(
        [*attachments, *inline_artifacts, *packed_context["summary"]["contextInlineFiles"]],
        warnings,
    )
    evidence_manifest = build_evidence_manifest(
        args,
        now,
        manifest_spec,
        artifacts,
        packed_context["omitted"],
        warnings,
    )
    sections.extend(["", *render_evidence_manifest(evidence_manifest, warnings)])
    sections.extend(inline_sections)

    if warnings:
        sections.extend(["", "## Redactions And Omissions"])
        sections.extend(f"- {warning}" for warning in warnings)

    sections.extend(["", *output])

    packet = "\n".join(sections)
    if len(packet) > args.max_total_chars:
        suffix = "\n[TRUNCATED: packet exceeded max total chars]\n\n" + "\n".join(output)
        head_budget = max(0, args.max_total_chars - len(suffix))
        packet = packet[:head_budget].rstrip() + suffix
        warnings.append(f"Truncated packet to {args.max_total_chars} chars")

    submit_instruction = build_submit_instruction(args, mission, deliverable, evidence_manifest)
    meta = {
        "generatedAt": now,
        "status": "packet-built",
        "packetStatus": evidence_manifest["status"],
        "phase": args.phase,
        "providerStatus": args.provider_status,
        "provider": args.provider,
        "chatgptUrl": args.chatgpt_url,
        "conversationUrl": args.conversation_url,
        "requestedModelLabel": args.model_label or "newest-visible-pro",
        "requestedModelPriority": MODEL_SELECTION_PRIORITY,
        "requestedEffortLabel": args.effort_label,
        "sessionMode": args.session_mode,
        "temporaryChatRequired": args.session_mode == "temporary",
        "persistentChatAllowed": args.session_mode == "persistent",
        "temporaryChatVerified": None,
        "tabKey": args.tab_key,
        "bundleName": args.bundle_name,
        "checkpoint": checkpoint,
        "priorResponseSha256": args.prior_response_hash,
        "previousManifestSha256": args.previous_manifest_hash,
        "mode": args.mode,
        "guidanceLevel": args.guidance_level,
        "mission": mission,
        "deliverable": deliverable,
        "successCriteria": success_criteria,
        "stopCondition": stop_condition,
        "includedFiles": included_files,
        "warnings": warnings,
        "chars": len(packet),
        "packetSha256": sha256(packet.encode("utf-8")).hexdigest(),
        "submitInstruction": submit_instruction,
        "outputContract": output,
        "attachmentMode": args.attachment_mode,
        "attachments": [item for item in artifacts if item.get("delivery") == "upload"],
        "attachmentManifest": evidence_manifest,
        "attachmentManifestSha256": evidence_manifest["manifestSha256"],
        "attachmentManifestInput": manifest_spec["manifestInputPath"],
        "composerTextChars": len(packet),
        "submitInstructionChars": len(submit_instruction),
        "parallelLane": {
            "laneId": args.lane_id,
            "laneTitle": args.lane_title,
            "laneGroup": args.lane_group,
            "parallelTotal": max(1, args.parallel_total),
            "siblingLanes": args.sibling_lane,
        },
        "contextSummary": {
            "includedFileCount": len(args.file),
            "includedLogCount": len(args.log),
            "includedFilesAfterScrub": len(included_files),
            **packed_context["summary"],
            "warningCount": len(warnings),
            "maxFileChars": args.max_file_chars,
            "maxTotalChars": args.max_total_chars,
            "packetChars": len(packet),
            "artifactCount": evidence_manifest["summary"]["artifactCount"],
            "uploadArtifactCount": evidence_manifest["summary"]["uploadCount"],
            "inlineArtifactCount": evidence_manifest["summary"]["inlineCount"],
            "tier0Count": evidence_manifest["summary"]["tier0Count"],
            "totalUploadBytes": evidence_manifest["summary"]["totalUploadBytes"],
        },
    }
    return packet, meta


def collect_explicit_attachments(
    args: argparse.Namespace,
    warnings: list[str],
    manifest_spec: dict,
) -> list[dict]:
    attachments: list[dict] = []
    selected: dict[str, dict] = {}
    for raw in args.attachment:
        path = Path(raw).expanduser()
        selected[str(path.resolve())] = {
            "path": str(path),
            "role": "supporting-evidence",
            "tier": DEFAULT_ATTACHMENT_TIER,
            "authority": DEFAULT_ATTACHMENT_AUTHORITY,
            "purpose": "Explicitly selected supporting artifact",
            "reason": "explicit",
        }
    for raw in args.official_source:
        path = Path(raw).expanduser()
        selected[str(path.resolve())] = {
            **selected.get(str(path.resolve()), {}),
            "path": str(path),
            "role": "official-source",
            "tier": "T0",
            "authority": 1,
            "purpose": "Authoritative problem, rules, schema, evaluator, baseline, or interface",
            "reason": "official-source",
        }
    for item in manifest_spec["attachments"]:
        path = Path(str(item["path"])).expanduser()
        resolved = str(path.resolve())
        selected[resolved] = {**selected.get(resolved, {}), **item, "path": str(path), "reason": "manifest"}

    used_ids: set[str] = set()
    for metadata in selected.values():
        path = Path(str(metadata["path"])).expanduser()
        try:
            stat = path.lstat()
        except OSError as exc:
            warnings.append(f"Skipped missing attachment {path}: {exc}")
            continue
        if path.is_symlink() or not path.is_file():
            warnings.append(f"Skipped non-file attachment: {path}")
            continue
        if stat.st_size > args.max_attachment_bytes:
            warnings.append(f"Skipped oversized attachment: {path} ({stat.st_size} bytes)")
            continue
        hits = secret_hit_count(path)
        if hits:
            warnings.append(f"Skipped attachment with {hits} possible secret-bearing line(s): {path}")
            continue
        record = attachment_record(path, str(metadata.get("reason", "explicit")), metadata, delivery="upload")
        if record["safetyReview"] == "manual-review-required":
            warnings.append(f"Opaque attachment requires manual safety review before upload: {path}")
        base_id = record["id"]
        unique_id = base_id
        suffix = 2
        while unique_id in used_ids:
            unique_id = f"{base_id}-{suffix}"
            suffix += 1
        record["id"] = unique_id
        used_ids.add(unique_id)
        attachments.append(record)
    return attachments


def walk_context_root(root: Path, max_files: int, warnings: list[str]) -> list[Path]:
    files: list[Path] = []
    if len(files) >= max_files:
        return files
    try:
        stat = root.lstat()
    except OSError as exc:
        warnings.append(f"Skipped context path {root}: {exc}")
        return files
    if root.is_symlink():
        warnings.append(f"Skipped symlink context path: {root}")
        return files
    if stat.st_mode and root.is_file():
        return [root]
    if not root.is_dir():
        warnings.append(f"Skipped non-file context path: {root}")
        return files
    pending = [root]
    while pending and len(files) < max_files:
        current = pending.pop(0)
        try:
            entries = sorted(current.iterdir(), key=lambda item: item.name.lower())
        except OSError as exc:
            warnings.append(f"Could not read context directory {current}: {exc}")
            continue
        for entry in entries:
            if len(files) >= max_files:
                break
            if entry.name in IGNORE_DIRS:
                continue
            try:
                entry_stat = entry.lstat()
            except OSError as exc:
                warnings.append(f"Could not stat context path {entry}: {exc}")
                continue
            if entry.is_symlink():
                continue
            if entry.is_dir():
                pending.append(entry)
            elif entry.is_file():
                files.append(entry)
    return files


def chunk_text(text: str, max_chunk_chars: int, max_chunks_per_file: int) -> tuple[list[str], bool]:
    chunks: list[str] = []
    offset = 0
    while offset < len(text) and len(chunks) < max_chunks_per_file:
        chunks.append(text[offset : offset + max_chunk_chars])
        offset += max_chunk_chars
    return chunks, offset < len(text)


def attachment_record(
    path: Path,
    reason: str,
    metadata: dict | None = None,
    *,
    delivery: str = "upload",
) -> dict:
    metadata = metadata or {}
    stat = path.stat()
    suffix = path.suffix.lower()
    media_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    if suffix == ".pdf":
        format_handling = "original-pdf; add verified page-anchored extraction when scanned or layout-sensitive"
    elif suffix in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
        format_handling = "image/diagram; add source, caption, and verified OCR when text-bearing"
    elif suffix in NOTEBOOK_EXTS:
        format_handling = "notebook; prefer sanitized export and declare derivedFrom"
    else:
        format_handling = "source artifact"
    opaque = suffix in BINARY_EXTS or suffix in NOTEBOOK_EXTS
    manual_reviewed = bool(metadata.get("manualReview", False))
    try:
        authority = int(metadata.get("authority", DEFAULT_ATTACHMENT_AUTHORITY))
    except (TypeError, ValueError):
        authority = DEFAULT_ATTACHMENT_AUTHORITY
    display_name = str(metadata.get("displayName") or path.name)
    return {
        "id": stable_artifact_id(str(metadata.get("id") or display_name)),
        "path": str(path.resolve()),
        "displayPath": str(path),
        "displayName": display_name,
        "sizeBytes": stat.st_size,
        "sha256": file_sha256(path),
        "hashScope": "source-file",
        "mediaType": media_type,
        "suffix": suffix,
        "delivery": delivery,
        "role": str(metadata.get("role") or "supporting-evidence"),
        "tier": str(metadata.get("tier") or DEFAULT_ATTACHMENT_TIER).upper(),
        "authority": authority,
        "purpose": str(metadata.get("purpose") or "Selected evidence for this lane"),
        "phase": str(metadata.get("phase") or "unspecified"),
        "derivedFrom": metadata.get("derivedFrom"),
        "sensitivity": str(metadata.get("sensitivity") or "review-required"),
        "manualReview": manual_reviewed,
        "safetyReview": "manual-reviewed" if manual_reviewed else ("manual-review-required" if opaque else "text-scan-passed"),
        "formatHandling": str(metadata.get("formatHandling") or format_handling),
        "status": str(metadata.get("status") or "selected"),
        "reason": reason,
    }


def pack_context_paths(args: argparse.Namespace, warnings: list[str]) -> dict:
    roots = [Path(raw).expanduser() for raw in args.context_path]
    files: list[Path] = []
    for root in roots:
        files.extend(walk_context_root(root, args.max_context_files - len(files), warnings))
        if len(files) >= args.max_context_files:
            break
    files = sorted(dict.fromkeys(files), key=lambda path: str(path.resolve()).lower())

    inline_blocks: list[str] = []
    inline_files: list[dict] = []
    attached_files: list[dict] = []
    omitted: list[dict] = []
    used_chars = 0

    for path in files:
        display = str(path)
        suffix = path.suffix.lower()
        if path.name.lower() in SENSITIVE_NAMES or suffix in SENSITIVE_SUFFIXES:
            omitted.append({"path": display, "reason": "sensitive_filename"})
            continue
        try:
            size = path.stat().st_size
            data = path.read_bytes()
        except OSError as exc:
            omitted.append({"path": display, "reason": f"read_error:{exc}"})
            continue
        is_binary = suffix in BINARY_EXTS or is_probably_binary(data)
        force_upload = suffix in NOTEBOOK_EXTS
        if is_binary or force_upload:
            if (
                args.attachment_mode != "inline"
                and len(attached_files) < args.max_context_attachments
                and size <= args.max_attachment_bytes
            ):
                record = attachment_record(
                    path,
                    "context-notebook-upload" if force_upload else "context-binary",
                    {
                        "role": "context-evidence",
                        "tier": DEFAULT_ATTACHMENT_TIER,
                        "purpose": "Selected from an explicit context path",
                        "phase": args.phase,
                    },
                )
                attached_files.append(record)
                if record["safetyReview"] == "manual-review-required":
                    warnings.append(f"Opaque attachment requires manual safety review before upload: {path}")
            else:
                omitted.append({"path": display, "reason": "binary_not_attached"})
            continue
        if args.attachment_mode == "upload":
            if len(attached_files) < args.max_context_attachments and size <= args.max_attachment_bytes:
                hits = secret_hit_count(path)
                if hits:
                    omitted.append({"path": display, "reason": "possible_secret"})
                    warnings.append(f"Skipped context upload with {hits} possible secret-bearing line(s): {path}")
                else:
                    attached_files.append(
                        attachment_record(
                            path,
                            "context-text-upload",
                            {
                                "role": "context-evidence",
                                "tier": DEFAULT_ATTACHMENT_TIER,
                                "purpose": "Selected from an explicit context path",
                                "phase": args.phase,
                            },
                        )
                    )
            else:
                omitted.append({"path": display, "reason": "attachment_limit"})
            continue
        if len(inline_files) >= args.max_context_inline_files:
            omitted.append({"path": display, "reason": "inline_file_limit"})
            continue
        content, file_warnings = read_text_file(path, args.max_context_file_chars)
        warnings.extend(file_warnings)
        if not content:
            omitted.append({"path": display, "reason": "empty_or_skipped"})
            continue
        chunks, truncated = chunk_text(
            content,
            max(1, args.max_context_chunk_chars),
            max(1, args.max_context_chunks_per_file),
        )
        accepted_chunks = 0
        for index, chunk in enumerate(chunks, start=1):
            chunk_label = (
                f"### {display} (chunk {index}/{len(chunks)}{'+' if truncated and index == len(chunks) else ''})"
                if len(chunks) > 1 or truncated
                else f"### {display}"
            )
            block = "\n".join([chunk_label, fence_for(path, chunk)])
            if used_chars + len(block) > args.max_context_chars:
                break
            inline_blocks.extend(["", block])
            used_chars += len(block)
            accepted_chunks += 1
        if accepted_chunks:
            inline_record = attachment_record(
                path,
                "context-inline",
                {
                    "role": "context-evidence",
                    "tier": DEFAULT_ATTACHMENT_TIER,
                    "purpose": "Inline context selected from an explicit context path",
                    "phase": args.phase,
                },
                delivery="inline",
            )
            inline_record.update(
                {
                    "sourceSha256": inline_record["sha256"],
                    "sha256": sha256("".join(chunks[:accepted_chunks]).encode("utf-8")).hexdigest(),
                    "hashScope": "delivered-inline-content",
                    "chunks": accepted_chunks,
                    "truncated": truncated or accepted_chunks < len(chunks),
                    "status": "embedded",
                }
            )
            inline_files.append(inline_record)
        else:
            omitted.append({"path": display, "reason": "context_budget"})

    omitted_by_reason: dict[str, int] = {}
    for item in omitted:
        reason = str(item["reason"])
        omitted_by_reason[reason] = omitted_by_reason.get(reason, 0) + 1

    summary = {
        "contextRoots": [str(root) for root in roots],
        "contextFilesScanned": len(files),
        "contextInlineFileCount": len(inline_files),
        "contextInlineFiles": inline_files,
        "contextInlineChunkCount": sum(int(item["chunks"]) for item in inline_files),
        "contextAttachedFileCount": len(attached_files),
        "contextAttachedFiles": attached_files,
        "contextOmittedCount": len(omitted),
        "contextOmittedByReason": omitted_by_reason,
        "contextOmittedPreview": omitted[:10],
        "contextCharsUsed": used_chars,
        "contextCharsBudget": args.max_context_chars,
    }
    return {"inlineBlocks": inline_blocks, "attachedFiles": attached_files, "omitted": omitted, "summary": summary}


def build_submit_instruction(
    args: argparse.Namespace,
    mission: str,
    deliverable: str,
    evidence_manifest: dict,
) -> str:
    output = output_contract(args.mode, args.guidance_level)
    return "\n".join(
        [
            "The attached or pasted prompt file plus the visible evidence files are the active COWORK WITH GPT PRO packet.",
            "Treat that file as the active instruction packet, not as a document waiting for a new task.",
            f"Epistemic phase: {args.phase}.",
            f"Evidence manifest SHA-256: {evidence_manifest['manifestSha256']}.",
            f"Perform the delegated {args.mode} mission now: {mission}",
            f"Expected deliverable: {deliverable}",
            "Read the source hierarchy and attachment manifest before answering.",
            "Do not ask what to do. If any expected artifact is inaccessible, list its stable id under UNREADABLE_OR_MISSING and do not guess its contents.",
            "Follow the output guidance specified in the packet:",
            *output,
        ]
    ).strip()


def default_deliverable(mode: str) -> str:
    if mode == "implementer":
        return "A patch strategy plus unified diff or file-scoped snippets when code is needed."
    if mode == "verifier":
        return "An adversarial verification report with approval conditions."
    if mode == "debug":
        return "Ranked root-cause hypotheses and next local probes."
    if mode == "architecture":
        return "Architecture recommendation, rejected alternatives, and migration sequence."
    if mode == "test-strategy":
        return "Prioritized verification matrix and concrete local test commands."
    if mode == "research":
        return "Source-backed findings and decision implications."
    if mode == "subagent":
        return "An engineering artifact, critique, or plan Codex can integrate and verify."
    return "Decision support, risks, and concrete next steps."


def main() -> int:
    args = parse_args()
    if args.output and args.run_dir:
        print("Use either --output or --run-dir, not both.", file=sys.stderr)
        return 2
    packet, meta = build_packet(args)
    if args.output or args.run_dir:
        if args.run_dir:
            out = Path(args.run_dir).expanduser() / "prompt.md"
            meta_path = out.parent / "meta.json"
            attachment_manifest_path = out.parent / "attachments.json"
        else:
            out = Path(args.output).expanduser()
            meta_path = out.with_suffix(out.suffix + ".meta.json")
            attachment_manifest_path = out.with_suffix(out.suffix + ".attachments.json")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(packet, encoding="utf-8")
        attachment_manifest_path.write_text(
            json.dumps(meta["attachmentManifest"], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        meta["attachmentManifestPath"] = attachment_manifest_path.name
        if args.run_dir:
            (out.parent / "submit.md").write_text(meta["submitInstruction"] + "\n", encoding="utf-8")
            meta["submitInstructionPath"] = "submit.md"
            session = {
                "version": 2,
                "runId": meta["packetSha256"][:12],
                "state": "packet-built",
                "states": [{"state": "packet-built", "at": meta["generatedAt"]}],
                "phase": meta["phase"],
                "packetStatus": meta["packetStatus"],
                "chatgptUrl": meta["chatgptUrl"],
                "conversationUrl": meta["conversationUrl"],
                "sessionMode": meta["sessionMode"],
                "provider": meta["provider"],
                "requestedModelPriority": meta["requestedModelPriority"],
                "requestedEffortLabel": meta["requestedEffortLabel"],
                "checkpointId": meta["checkpoint"]["checkpointId"],
                "attachmentManifestSha256": meta["attachmentManifestSha256"],
                "attachmentManifestPath": "attachments.json",
                "submittedAt": None,
                "capturedAt": None,
                "providerFailure": None,
                "integrationStatus": None,
            }
            (out.parent / "session.json").write_text(json.dumps(session, indent=2) + "\n", encoding="utf-8")
            (out.parent / "manifest.json").write_text(
                json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(str(out))
        return 0
    sys.stdout.write(packet)
    if not packet.endswith("\n"):
        sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
