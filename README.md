# Semiconductor-Tech-Insights

GitHub-hosted editorial specification, Agent Skill definition, JSON schemas, and lightweight metadata state store for the **[Semiconductor & Tech Insights](https://www.linkedin.com/newsletters/semiconductor-tech-insights-7542895760393265152/)** LinkedIn Newsletter workflow.

> **中文简介：** 本仓库托管个人 LinkedIn 专栏 **Semiconductor & Tech Insights** 的编辑规范、Agent Skill 工作流、JSON Schema 静态校验与极简去重状态库。仓库**不包含**任何自动发文代码、LinkedIn 会话凭证、文章正文或生成图片；外部 ChatGPT 定时任务按**每天 `08:00 Europe/Berlin`**（自动处理夏令时）执行研究与校验，并在聊天内直接交付全部内容与两张独立英文 16:9 原图，由人工审核后手动发布（`REVIEW_REQUIRED=true`、`AUTO_PUBLISH=false`）。

---

## Target Newsletter & Editorial Scope

- **Newsletter:** [Semiconductor & Tech Insights](https://www.linkedin.com/newsletters/semiconductor-tech-insights-7542895760393265152/)
- **Focus:** Global semiconductor and technology developments (with natural Europe/DACH relevance where warranted), covering 14 controlled categories:
  - `AI Accelerators & Servers`, `Data Center Infrastructure`, `Robotics & Physical AI`, `Industrial Automation`, `MCU / MPU`, `Automotive Electronics`, `Power Semiconductors & Devices`, `Energy Storage & BMS`, `Sensors & Machine Vision`, `Packaging & Chiplets`, `Silicon Photonics & Interconnects`, `Policy, Trade & Strategy`, `Edge & Embedded Software`, `Memory` (material industry-wide impacts only).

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

## Key Guardrails（核心规则）

- **Cadence / 频率:** Daily at `08:00 Europe/Berlin` (managed by external ChatGPT automation; GitHub Actions only runs static validation on `push` / `pull_request`).
- **Delivery / 交付方式:** Inline in chat only — status, title, English article, share caption, **2 separate original English 16:9 images**, and rolling standby topic list (no ZIP / HTML / Markdown / JSON attachments).
- **Evidence / 证据与原创:** Prioritize news from the last 96 hours; verify **≥3 independent credible publishers** including **≥1 independent third-party source**; paywalled/snippet-only sources cannot serve as the sole basis for key figures; exact 400–650 word counting rule in [spec.md](spec.md).
- **Visuals / 配图:** Mandatory (A) editorial news cover + (B) technology-industry infographic in distinct styles; every number, unit, period, name, and trend must match verified sources verbatim; conceptual diagrams must be labeled `conceptual`.
- **Neutrality & privacy / 中立与脱敏:** Independent analysis with no employer, company, or role self-promotion; public GitHub stores metadata only (no article bodies, captions, images, or credentials).

## Repository Layout

| Path | Purpose |
| --- | --- |
| [spec.md](spec.md) | Authoritative editorial, evidence, image, deduplication, and lifecycle specification (SSOT) |
| [.agents/skills/semiconductor-newsletter/SKILL.md](.agents/skills/semiconductor-newsletter/SKILL.md) | 6-step Agent Skill orchestration referencing `spec.md` |
| [newsletter/README.md](newsletter/README.md) | Overview of the `newsletter/` directory |
| [newsletter/example.json](newsletter/example.json) | Internal evidence/validation reference structure (not a chat attachment) |
| [newsletter/state/history.json](newsletter/state/history.json) | Minimal history and deduplication index (`pending_review`, baseline drafts, user-confirmed publications) |
| [newsletter/state/backlog.json](newsletter/state/backlog.json) | Rolling pre-screened standby topic pool (`minimum_standby: 10`, `target_standby: 12`, `target_fresh_candidates: 4`) |
| [schemas/](schemas/) | Draft 2020-12 JSON Schemas for `history.json`, `backlog.json`, and `example.json` |
| [scripts/validate_repo.py](scripts/validate_repo.py) | Local & CI validator for schema compliance, duplicate/overlap checks, URL canonicalization, and metadata boundaries |
| [.github/workflows/validate-state.yml](.github/workflows/validate-state.yml) | Static CI check on `push` / `pull_request` (no scheduled GitHub job) |
| [archive/](archive/) | Deprecated historical docs (redacted, not active instructions) |

## Lifecycle & Maintenance

After manually publishing a reviewed issue on LinkedIn, update the corresponding entry in [newsletter/state/history.json](newsletter/state/history.json):

- Set `status` to `"published"` (or `"rejected"` / `"skipped"` if not used).
- Record the verified public issue URL in `published_url` (never invent URLs).
- Update `review_status_updated_at` and keep `coverage.through` aligned with the latest dated entry.

See [spec.md](spec.md) §4 for the full state machine, same-day rerun (`superseded`) rules, and cooldown guidelines.

## Local Validation

```bash
python3 scripts/validate_repo.py
```

The script works with Python 3 stdlib alone. When `jsonschema` is installed (as in GitHub Actions CI), it also validates all JSON files strictly against `schemas/*.schema.json`.

## License & Usage

**All Rights Reserved** — see [LICENSE](LICENSE). This repository is maintained solely for personal archival and workflow management; no permission is granted to copy, modify, or redistribute its contents without prior written permission.
