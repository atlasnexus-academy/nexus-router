"""
Atlas Nexus — Multi-Agent Team Demo (PM + Backend + QA)
Demonstrates 3 specialized agents sharing 1 technical spec library
with deterministic keyword routing, session dedup, and isolated notes.
"""

import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SPECS_DIR = BASE_DIR / "shared_specs"
AGENTS_DIR = BASE_DIR / "agents"

SPEC_INDEX = [
    {
        "uid": "SPEC-API",
        "file": "api_contract.md",
        "keywords": ["api", "endpoint", "rate limit", "jwt", "auth"],
    },
    {
        "uid": "SPEC-DB",
        "file": "db_schema.md",
        "keywords": ["schema", "postgres", "migration", "uuidv7"],
    },
    {
        "uid": "SPEC-REL",
        "file": "release_checklist.md",
        "keywords": ["release", "deploy", "canary", "rollback", "staging"],
    },
]


def match_specs(prompt: str, seen_uids: set) -> list:
    lowered = prompt.lower()
    injected = []
    for item in SPEC_INDEX:
        if item["uid"] in seen_uids:
            continue
        for kw in item["keywords"]:
            if re.search(rf"\b{re.escape(kw)}\b", lowered):
                content = (SPECS_DIR / item["file"]).read_text(encoding="utf-8").strip()
                injected.append((item["uid"], item["file"], content))
                seen_uids.add(item["uid"])
                break
    return injected


def run_agent_turn(role: str, prompt: str, session_seen: set):
    notes_path = AGENTS_DIR / role / "notes.md"
    notes = notes_path.read_text(encoding="utf-8").strip().splitlines()
    first_note = notes[1] if len(notes) > 1 else "(empty)"

    cards = match_specs(prompt, session_seen)
    print(f"[{role.upper()} AGENT] Prompt: {prompt}")
    print(f"  Private Note: {first_note}")
    if cards:
        for uid, fname, _ in cards:
            print(f"  -> Routed Shared Spec: [{uid}] shared_specs/{fname}")
    else:
        print("  -> Routed Shared Spec: (none / already cached in session)")
    print()


def main():
    print("=== Atlas Nexus: Multi-Agent Shared Specs Demo ===\n")
    sessions = {"pm": set(), "backend": set(), "qa": set()}

    run_agent_turn("pm", "Draft the Q1 timeline for our new API rate limit tier.", sessions["pm"])
    run_agent_turn("backend", "Check the postgres migration rule before adding UUIDv7.", sessions["backend"])
    run_agent_turn("qa", "Verify canary rollback steps on staging before release.", sessions["qa"])

    # Turn 2 for PM: mentions API again -> session dedup skips re-injection
    run_agent_turn("pm", "Update the stakeholder slide on API pricing.", sessions["pm"])

    print("Demo completed: 3 isolated agents, 1 shared spec source, 0 vector DBs.")


if __name__ == "__main__":
    main()
