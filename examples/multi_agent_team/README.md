# Multi-Agent Team Demo: PM + Backend + QA

This example demonstrates how three specialized AI agents (**PM**, **Backend**, and **QA**) share **one single source of truth** (`shared_specs/`) via deterministic zero-vector routing while keeping their own isolated task notes (`agents/<role>/notes.md`).

> **Note:** `run_team_demo.py` is a zero-dependency standalone demonstration that implements the same deterministic whole-word keyword matching and session deduplication logic as `nexus_router.py` Core, so you can run it immediately without configuring hooks.

## Directory Layout

```text
multi_agent_team/
├── shared_specs/            # Single source of truth (read-only for agents)
│   ├── api_contract.md      # Keywords: api, endpoint, rate limit, jwt, auth
│   ├── db_schema.md         # Keywords: schema, postgres, migration, uuidv7
│   └── release_checklist.md # Keywords: release, deploy, canary, rollback, staging
├── agents/                  # Isolated per-agent working memory
│   ├── pm/notes.md
│   ├── backend/notes.md
│   └── qa/notes.md
└── run_team_demo.py         # Self-contained runnable demo (zero dependencies)
```

## Run the Demo

```bash
python run_team_demo.py
```

## Why This Matters
- **Zero Vector DB**: No embeddings, no chunking drift, no extra infrastructure.
- **Stable Prefix Cache**: Shared specs are injected on-demand with session deduplication.
- **Clean Separation**: Each agent writes only to its own `notes.md`, preventing cross-role context pollution.
