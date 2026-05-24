#!/usr/bin/env python3
"""Build a bounded GPT Pro consultation prompt packet."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from hashlib import sha256
from pathlib import Path


SECRET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|token|password|secret|authorization|cookie)\s*[:=]"),
    re.compile(r"(?i)\bbearer\s+[a-z0-9._\-]+"),
    re.compile(r"sk-[A-Za-z0-9_\-]{20,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"-----BEGIN RSA PRIVATE KEY-----"),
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

MODE_PROFILES = {
    "advisor": {
        "role": "You are GPT Pro acting as a senior adversarial engineering advisor for Codex.",
        "output": [
            "## Required Output",
            "Return exactly:",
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
            "## Required Output",
            "Return exactly:",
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
            "## Required Output",
            "Return exactly:",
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
            "## Required Output",
            "Return exactly:",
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
            "## Required Output",
            "Return exactly:",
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
            "## Required Output",
            "Return exactly:",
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
            "## Required Output",
            "Return exactly:",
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
            "## Required Output",
            "Return exactly:",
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
            "## Required Output",
            "Return exactly:",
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
        return (
            "Use this packet as context, not a script. Preserve your strategic and creative freedom: "
            "reframe the problem, reject Codex's assumptions, and propose a better artifact shape when useful."
        )
    if guidance_level == "strict":
        return "Follow the requested output contract exactly; this run values machine-ingestible structure over exploration."
    return (
        "Use the requested deliverable as the target, but do not overfit to Codex's wording. "
        "Reframe or add a stronger angle when it improves the result."
    )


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
    parser.add_argument("--mission", help="Bounded delegated mission. Defaults to --question.")
    parser.add_argument("--deliverable", help="Expected artifact from GPT Pro.")
    parser.add_argument("--success-criteria", help="What makes the artifact useful.")
    parser.add_argument("--stop-condition", help="When GPT Pro should stop instead of asking for more context.")
    parser.add_argument("--file", action="append", default=[], help="Text file to include.")
    parser.add_argument("--log", action="append", default=[], help="Log/test-output file to include.")
    parser.add_argument("--context-path", action="append", default=[], help="File or directory to pack with limits.")
    parser.add_argument("--attachment", action="append", default=[], help="Explicit local file attachment to list.")
    parser.add_argument("--constraint", action="append", default=[], help="Additional constraint.")
    parser.add_argument("--evidence", action="append", default=[], help="Inline evidence bullet.")
    parser.add_argument(
        "--guidance-level",
        default="balanced",
        choices=["minimal", "balanced", "strict"],
        help="How tightly to constrain GPT Pro's answer shape.",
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
    parser.add_argument(
        "--chatgpt-url",
        default="https://chatgpt.com/?temporary-chat=true",
        help="Target ChatGPT URL. Keep Temporary Chat enabled.",
    )
    parser.add_argument("--model-label", default="GPT Pro", help="Requested visible model label.")
    parser.add_argument(
        "--provider-status",
        default="packet-built",
        help="Initial provider status recorded in meta.json.",
    )
    return parser.parse_args()


def build_packet(args: argparse.Namespace) -> tuple[str, dict]:
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    warnings: list[str] = []
    goal = redact_text_block(args.goal, warnings, "goal")
    question = redact_text_block(args.question, warnings, "question")
    mission = redact_text_block(args.mission or args.question, warnings, "mission")
    deliverable = redact_text_block(args.deliverable or default_deliverable(args.mode), warnings, "deliverable")
    success_criteria = redact_text_block(
        args.success_criteria or "The artifact is concrete enough for Codex to integrate and verify locally.",
        warnings,
        "success criteria",
    )
    stop_condition = redact_text_block(
        args.stop_condition
        or "If required context is missing, state the smallest missing fact and provide the best partial artifact.",
        warnings,
        "stop condition",
    )
    profile = MODE_PROFILES[args.mode]
    output = output_contract(args.mode, args.guidance_level)
    sections: list[str] = [
        "# COWORK WITH GPT PRO Consultation Packet",
        "",
        profile["role"],
        "This is a fresh Temporary Chat. You have no useful memory from prior chats.",
        "Use only the context below unless I explicitly ask for web research.",
        "Do not claim to have run local commands or inspected files outside this packet.",
        "Codex is the orchestrator: it will apply changes locally and verify them.",
        guidance_text(args.guidance_level),
        "",
        "## Task",
        f"- Mode: {args.mode}",
        f"- Guidance level: {args.guidance_level}",
        f"- Generated: {now}",
        f"- Goal: {goal}",
        f"- Question: {question}",
        f"- Mission: {mission}",
        f"- Deliverable: {deliverable}",
        f"- Success criteria: {success_criteria}",
        f"- Stop condition: {stop_condition}",
        "",
        "## Constraints",
        "- Codex will implement and verify locally.",
        "- Do not ask for the full repo unless a narrow missing snippet is essential.",
        "- Do not include placeholders, ellipses, or 'rest unchanged' in code.",
        "- If your answer may be truncated, write INCOMPLETE at the top.",
    ]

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

    attachments = collect_explicit_attachments(args, warnings)
    packed_context = pack_context_paths(args, warnings)
    attachments.extend(packed_context["attachedFiles"])

    included_files: list[str] = []
    for label, paths in [("Relevant Files", args.file), ("Logs And Test Output", args.log)]:
        if not paths:
            continue
        sections.extend(["", f"## {label}"])
        for raw in paths:
            path = Path(raw).expanduser()
            content, file_warnings = read_text_file(path, args.max_file_chars)
            warnings.extend(file_warnings)
            if not content:
                continue
            included_files.append(str(path))
            sections.extend(["", f"### {path}", fence_for(path, content)])

    if packed_context["inlineBlocks"]:
        sections.extend(["", "## Packed Context From Context Paths"])
        sections.extend(packed_context["inlineBlocks"])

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

    submit_instruction = build_submit_instruction(args, mission, deliverable)
    meta = {
        "generatedAt": now,
        "status": "packet-built",
        "providerStatus": args.provider_status,
        "provider": args.provider,
        "chatgptUrl": args.chatgpt_url,
        "requestedModelLabel": args.model_label,
        "temporaryChatRequired": True,
        "temporaryChatVerified": None,
        "tabKey": args.tab_key,
        "bundleName": args.bundle_name,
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
        "attachments": attachments,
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
        },
    }
    return packet, meta


def collect_explicit_attachments(args: argparse.Namespace, warnings: list[str]) -> list[dict]:
    attachments: list[dict] = []
    seen: set[str] = set()
    for raw in args.attachment:
        path = Path(raw).expanduser()
        resolved = str(path.resolve())
        if resolved in seen:
            continue
        seen.add(resolved)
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
        attachments.append(
            {
                "path": resolved,
                "displayPath": str(path),
                "sizeBytes": stat.st_size,
                "reason": "explicit",
            }
        )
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


def attachment_record(path: Path, reason: str) -> dict:
    stat = path.stat()
    return {
        "path": str(path.resolve()),
        "displayPath": str(path),
        "sizeBytes": stat.st_size,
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
        if is_binary:
            if (
                args.attachment_mode != "inline"
                and len(attached_files) < args.max_context_attachments
                and size <= args.max_attachment_bytes
            ):
                attached_files.append(attachment_record(path, "context-binary"))
            else:
                omitted.append({"path": display, "reason": "binary_not_attached"})
            continue
        if args.attachment_mode == "upload":
            if len(attached_files) < args.max_context_attachments and size <= args.max_attachment_bytes:
                attached_files.append(attachment_record(path, "context-text-upload"))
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
            inline_files.append(
                {
                    "path": display,
                    "chunks": accepted_chunks,
                    "truncated": truncated or accepted_chunks < len(chunks),
                }
            )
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


def build_submit_instruction(args: argparse.Namespace, mission: str, deliverable: str) -> str:
    output = output_contract(args.mode, args.guidance_level)
    return "\n".join(
        [
            "The attached or pasted file is the full COWORK WITH GPT PRO consultation packet and local evidence.",
            "Treat that file as the active instruction packet, not as a document waiting for a new task.",
            f"Perform the delegated {args.mode} mission now: {mission}",
            f"Expected deliverable: {deliverable}",
            "Do not ask what to do. If you cannot read the attachment, write ATTACHMENT_UNREADABLE and name the smallest missing chunk.",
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
        return "A bounded engineering artifact Codex can integrate and verify."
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
        else:
            out = Path(args.output).expanduser()
            meta_path = out.with_suffix(out.suffix + ".meta.json")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(packet, encoding="utf-8")
        if args.run_dir:
            (out.parent / "submit.md").write_text(meta["submitInstruction"] + "\n", encoding="utf-8")
            meta["submitInstructionPath"] = "submit.md"
            (out.parent / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
            session = {
                "version": 1,
                "runId": meta["packetSha256"][:12],
                "state": "packet-built",
                "states": [{"state": "packet-built", "at": meta["generatedAt"]}],
                "temporaryChatUrl": meta["chatgptUrl"],
                "provider": meta["provider"],
                "submittedAt": None,
                "capturedAt": None,
                "providerFailure": None,
                "integrationStatus": None,
            }
            (out.parent / "session.json").write_text(json.dumps(session, indent=2) + "\n", encoding="utf-8")
        meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        print(str(out))
        return 0
    sys.stdout.write(packet)
    if not packet.endswith("\n"):
        sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
