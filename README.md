# Semiconductor-Tech-Insights

GitHub-hosted editorial specification, Agent Skill definition, and lightweight state store for the **Semiconductor & Tech Insights** LinkedIn Newsletter workflow.

> No executable publishing automation, LinkedIn session, article body text, or generated images live in this repository. External scheduled execution runs daily at **08:00 `Europe/Berlin`** (DST-aware) and delivers everything directly in chat for human review (`REVIEW_REQUIRED=true`, `AUTO_PUBLISH=false`).

## Workflow Overview

```mermaid
flowchart LR
    A["Daily 08:00 Berlin Trigger"] --> B["Read spec, history & backlog"]
    B --> C["Refresh standby pool (10–12)"]
    C --> D["Verify >=3 independent sources (>=1 third-party)"]
    D --> E["Draft 400–650w article + 40–80w caption"]
    E --> F["Generate & inspect 2x 16:9 English images"]
    F --> G["Inline chat delivery for human review"]
    G --> H["Persist metadata-only update to GitHub"]
```

## Key Guardrails

- **Cadence:** Daily at `08:00 Europe/Berlin`.
- **Delivery:** Inline in chat only (no ZIP / HTML / Markdown / JSON packages).
- **Visuals:** Two separate original English 16:9 images mandatory per issue (editorial news cover + technology-industry infographic), cross-checked against verified sources.
- **Neutrality & privacy:** Independent analysis with no employer/company/role self-promotion; public repo stores metadata only.
- **Evidence:** ≥3 independent credible publishers per issue (including ≥1 independent third-party source), explicit paywall handling, and exact word-count rules defined in [spec.md](spec.md).

## Repository Layout

| Path | Purpose |
| --- | --- |
| [spec.md](spec.md) | Authoritative editorial, evidence, image, deduplication, and lifecycle specification (SSOT) |
| [.agents/skills/semiconductor-newsletter/SKILL.md](.agents/skills/semiconductor-newsletter/SKILL.md) | 6-step Agent Skill orchestration referencing `spec.md` |
| [newsletter/README.md](newsletter/README.md) | Overview of the `newsletter/` directory |
| [newsletter/example.json](newsletter/example.json) | Internal evidence/validation reference structure (not a chat attachment) |
| [newsletter/state/history.json](newsletter/state/history.json) | Minimal history and deduplication index (`pending_review`, baseline drafts, user-confirmed publications) |
| [newsletter/state/backlog.json](newsletter/state/backlog.json) | Rolling pre-screened standby topic pool (min 10, target 12) |
| [schemas/](schemas/) | JSON Schemas for `history.json`, `backlog.json`, and `example.json` |
| [scripts/validate_repo.py](scripts/validate_repo.py) | Local & CI validator for schema compliance, duplicates, URLs, and metadata boundaries |
| [.github/workflows/validate-state.yml](.github/workflows/validate-state.yml) | Static CI check on `push` / `pull_request` (no scheduled GitHub job) |
| [archive/](archive/) | Deprecated historical docs (redacted, not active instructions) |

## Local Validation

```bash
python3 scripts/validate_repo.py
```

If `jsonschema` is installed (as in GitHub Actions CI), the script also validates every JSON file directly against `schemas/*.schema.json`.
