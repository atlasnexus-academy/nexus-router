#!/usr/bin/env python3
"""Atlas Nexus — Nexus-Router Interactive Demo

Runs 4 deterministic scenarios against nexus_router.py with zero dependencies:
1. SessionStart: Injects SPRINT.md context once.
2. PreInvocation (Match): Matches role + knowledge cards with priority ordering.
3. PreInvocation (Dedup): Skips already-injected cards in the same conversation.
4. PreInvocation (Anti-False-Trigger): Strips file paths so paths don't trigger cards.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ROUTER = BASE_DIR / "nexus_router.py"
STATE_FILE = BASE_DIR / "nexus_kb" / ".router_state.json"


def run_hook(payload: dict) -> dict:
    proc = subprocess.run(
        [sys.executable, str(ROUTER)],
        input=json.dumps(payload, ensure_ascii=False),
        text=True,
        capture_output=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"nexus_router.py failed ({proc.returncode}):\n{proc.stderr}")
    out = proc.stdout.strip()
    return json.loads(out) if out else {}


def summarize(title: str, result: dict) -> None:
    print(f"\n=== {title} ===")
    steps = result.get("injectSteps", [])
    if not steps:
        print("-> Injected: NONE (0 extra tokens)")
        return
    msg = steps[0].get("systemMessage", {}).get("systemMessage", "")
    headers = [line for line in msg.splitlines() if line.startswith("[Nexus-Router")]
    print(f"-> Injected ({len(msg)} chars):")
    for h in headers:
        print(f"   {h}")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    # Backup existing state if any
    backup = STATE_FILE.read_text(encoding="utf-8") if STATE_FILE.exists() else None
    try:
        if STATE_FILE.exists():
            STATE_FILE.unlink()

        # 1. SessionStart
        r1 = run_hook({"event": "SessionStart"})
        summarize("1. SessionStart (Auto-load SPRINT.md)", r1)

        # 2. Keyword Match
        r2 = run_hook({
            "event": "PreInvocation",
            "conversationId": "demo-conv-001",
            "lastUserInput": "Let's review the backend database schema and JWT auth flow.",
        })
        summarize("2. PreInvocation (Matches 'backend'/'schema' + 'jwt'/'auth')", r2)

        # 3. Same-Session Deduplication
        r3 = run_hook({
            "event": "PreInvocation",
            "conversationId": "demo-conv-001",
            "lastUserInput": "Any extra details on JWT auth?",
        })
        summarize("3. Same-Session Dedup (Should inject NOTHING)", r3)

        # 4. Path-Stripping Anti-False-Trigger
        r4 = run_hook({
            "event": "PreInvocation",
            "conversationId": "demo-conv-002",
            "lastUserInput": r"Please open C:\projects\backend\schema.sql for me.",
        })
        summarize("4. Path-Stripping Anti-False-Trigger (Should inject NOTHING)", r4)

        print("\nAll 4 demo scenarios completed cleanly!")
    finally:
        if backup is not None:
            STATE_FILE.write_text(backup, encoding="utf-8")
        elif STATE_FILE.exists():
            STATE_FILE.unlink()


if __name__ == "__main__":
    main()
