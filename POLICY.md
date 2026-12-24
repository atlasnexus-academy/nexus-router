# POLICY.md — Project Constitution (Layer 1 · Always-On)

> Keep this file concise (< 500 words) so it maximizes Prompt Cache hit rates.

## Core Principles
1. **Clarity over verbosity**: Prefer direct, actionable answers and clean diffs.
2. **Deterministic context**: Never dump entire knowledge bases into the prompt; rely on `nexus_router.py` (Scan Depth 2) to inject relevant cards on demand.
3. **Append-only logs**: When multiple agents or developers collaborate, append updates to `nexus_kb/WORK_LOG.md` instead of overwriting `SPRINT.md`.
4. **Safety first**: Never commit secrets, API keys, or PII into version-controlled Markdown files.
