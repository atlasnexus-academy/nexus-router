#!/usr/bin/env python3
"""Atlas Nexus — Nexus-Router (Core)
Zero-dependency deterministic Scan-Depth-2 context routing hook.

Events handled:
- SessionStart: Injects configured session-start file (e.g. SPRINT.md) once.
- PreInvocation: Scans (lastUserInput + last assistant reply) against index.json
  and injects newly matched knowledge/role cards once per conversationId.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdin, "reconfigure"):
    sys.stdin.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "nexus_config.json"

DEFAULT_CONFIG = {
    "data_dir": "nexus_kb",
    "index_file": "index.json",
    "session_start_file": "SPRINT.md",
    "state_file": ".router_state.json",
    "session_start_header": "[Nexus-Router | Session Context]",
    "injection_header": "[Nexus-Router | Matched: {keys}]",
    "max_cards_per_turn": 3,
    "max_chars_per_turn": 7500,
    "max_tracked_convs": 50,
    "min_key_length": 2,
    "skip_keys": [],
    "priority_categories": ["roles"],
    "priority_bonus": 5,
    "strip_patterns": [
        r"file:///\S+",
        r"""[A-Za-z]:\\[^\s"'<>|]+""",
    ],
}


def load_config() -> dict:
    cfg = dict(DEFAULT_CONFIG)
    if CONFIG_PATH.exists():
        try:
            user_cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(user_cfg, dict):
                cfg.update(user_cfg)
        except Exception:
            pass
    return cfg


CFG = load_config()
DATA_DIR = (BASE_DIR / CFG["data_dir"]).resolve()
INDEX_JSON = DATA_DIR / CFG["index_file"]
SESSION_START_MD = DATA_DIR / CFG["session_start_file"]
STATE_FILE = DATA_DIR / CFG["state_file"]
SKIP_KEYS = {str(k).strip().lower() for k in CFG.get("skip_keys", [])}
PRIORITY_CATEGORIES = {str(c).strip().lower() for c in CFG.get("priority_categories", [])}
STRIP_PATTERNS = [re.compile(p) for p in CFG.get("strip_patterns", [])]


def load_state() -> dict:
    if not STATE_FILE.exists():
        return {"conversations": {}}
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("conversations"), dict):
            return data
    except Exception:
        pass
    return {"conversations": {}}


def save_state(state: dict) -> None:
    convs = state.get("conversations", {})
    max_convs = int(CFG.get("max_tracked_convs", 50))
    if len(convs) > max_convs:
        keys = list(convs.keys())[-max_convs:]
        state["conversations"] = {k: convs[k] for k in keys}
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def get_last_assistant_reply(transcript_path_str: str) -> str:
    if not transcript_path_str:
        return ""
    tpath = Path(transcript_path_str)
    if not tpath.exists():
        return ""

    try:
        lines = tpath.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception:
        return ""

    for idx in range(len(lines) - 1, -1, -1):
        line = lines[idx].strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if obj.get("type") == "PLANNER_RESPONSE" and obj.get("content"):
            content = str(obj["content"])
            if "truncated_fields" in obj and "content" in obj.get("truncated_fields", []):
                full_path = tpath.with_name("transcript_full.jsonl")
                if full_path.exists():
                    try:
                        full_lines = full_path.read_text(encoding="utf-8", errors="replace").splitlines()
                        if idx < len(full_lines):
                            full_obj = json.loads(full_lines[idx])
                            if full_obj.get("content"):
                                content = str(full_obj["content"])
                    except Exception:
                        pass
            return content
    return ""


def handle_session_start() -> dict:
    if not SESSION_START_MD.exists():
        return {}
    text = SESSION_START_MD.read_text(encoding="utf-8").strip()
    if not text:
        return {}
    header = str(CFG.get("session_start_header", "[Nexus-Router | Session Context]"))
    return {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": f"{header}\n{text}"
                }
            }
        ]
    }


def is_valid_key(key: str) -> bool:
    k = key.strip()
    if len(k) < int(CFG.get("min_key_length", 2)):
        return False
    if k.lower() in SKIP_KEYS:
        return False
    return True


def sanitize_scan_text(text: str) -> str:
    cleaned = text
    for pat in STRIP_PATTERNS:
        cleaned = pat.sub(" ", cleaned)
    return cleaned.lower()


def key_matches(raw_key: str, text_low: str) -> bool:
    kl = raw_key.strip().lower()
    if raw_key.isascii():
        return bool(re.search(rf"(?<![a-z0-9_]){re.escape(kl)}(?![a-z0-9_])", text_low))
    return kl in text_low


def handle_pre_invocation(payload: dict) -> dict:
    if not INDEX_JSON.exists():
        return {}

    cid = str(payload.get("conversationId") or "default")
    last_user_input = str(payload.get("lastUserInput") or "")
    invocation_num = int(payload.get("invocationNum") or 1)

    input_hash = hashlib.sha256(last_user_input.encode("utf-8")).hexdigest()[:16]
    state = load_state()
    conv_state = state["conversations"].setdefault(
        cid, {"injected_uids": [], "last_input_hash": ""}
    )

    if invocation_num > 1 and conv_state.get("last_input_hash") == input_hash:
        return {}

    conv_state["last_input_hash"] = input_hash

    last_assistant = get_last_assistant_reply(str(payload.get("transcriptPath") or ""))
    user_low = sanitize_scan_text(last_user_input)
    prev_low = sanitize_scan_text(last_assistant)

    if not user_low and not prev_low:
        save_state(state)
        return {}

    index_data = json.loads(INDEX_JSON.read_text(encoding="utf-8"))
    already_injected = set(int(u) for u in conv_state.get("injected_uids", []))

    scored_candidates: list[tuple[int, dict, list[str]]] = []
    priority_bonus = int(CFG.get("priority_bonus", 5))

    for entry in index_data.get("entries", []):
        uid = int(entry.get("uid", -1))
        if uid in already_injected:
            continue

        matched_keys: list[str] = []
        score = 0
        for raw_key in entry.get("keys", []):
            if not is_valid_key(raw_key):
                continue
            in_user = key_matches(raw_key, user_low)
            in_prev = key_matches(raw_key, prev_low)
            if in_user or in_prev:
                matched_keys.append(raw_key)
                score += (10 if in_user else 3) + min(len(raw_key), 6)

        if matched_keys:
            if str(entry.get("category", "")).lower() in PRIORITY_CATEGORIES:
                score += priority_bonus
            scored_candidates.append((score, entry, matched_keys))

    if not scored_candidates:
        save_state(state)
        return {}

    scored_candidates.sort(key=lambda item: (-item[0], int(item[1]["uid"])))

    max_cards = int(CFG.get("max_cards_per_turn", 3))
    max_chars = int(CFG.get("max_chars_per_turn", 7500))
    header_tpl = str(CFG.get("injection_header", "[Nexus-Router | Matched: {keys}]"))

    injected_blocks: list[str] = []
    used_chars = 0
    newly_injected_uids: list[int] = []

    for _, entry, matched_keys in scored_candidates:
        if len(injected_blocks) >= max_cards:
            break
        card_path = DATA_DIR / entry["path"]
        if not card_path.exists():
            continue
        card_text = card_path.read_text(encoding="utf-8").strip()
        if injected_blocks and (used_chars + len(card_text) > max_chars):
            continue

        header = header_tpl.format(keys=", ".join(matched_keys[:4]))
        injected_blocks.append(f"{header}\n{card_text}")
        used_chars += len(card_text)
        newly_injected_uids.append(int(entry["uid"]))

    if not injected_blocks:
        save_state(state)
        return {}

    conv_state["injected_uids"] = list(already_injected | set(newly_injected_uids))
    save_state(state)

    combined = "\n\n========================================\n\n".join(injected_blocks)
    return {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": combined
                }
            }
        ]
    }


def main() -> None:
    try:
        raw = sys.stdin.read().strip()
        payload = json.loads(raw) if raw else {}
    except Exception:
        print("{}")
        return

    event = payload.get("event") or payload.get("hookEvent") or ""
    if event == "SessionStart":
        out = handle_session_start()
    elif event == "PreInvocation":
        out = handle_pre_invocation(payload)
    else:
        out = {}

    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
