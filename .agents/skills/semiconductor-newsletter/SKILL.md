---
name: semiconductor-newsletter
description: Research and prepare original English semiconductor industry newsletter issues for human review, delivering concise status, copyable article, short share commentary, two original editorial images, and a rolling standby topic list directly in chat.
---

# Semiconductor & Tech Insights

Read repository-root `spec.md`, `newsletter/example.json`, `newsletter/state/history.json`, and `newsletter/state/backlog.json` in full on every run. The GitHub default branch is authoritative; never access the user's local computer or LinkedIn session.

**`spec.md` is the single source of truth** for all thresholds, category taxonomy, source independence, paywall rules, word-count method, image consistency checks, state lifecycle, and metadata schemas. `archive/LinkedIn_Newsletter_Codex_Instructions.md` is deprecated historical background — do not follow it.

Hard guardrails: daily run at `08:00 Europe/Berlin` · chat-only delivery (no ZIP/HTML/MD/JSON packages) · two separate original English 16:9 images mandatory · no employer/company/role self-promotion · review-only (`AUTO_PUBLISH=false`) · public GitHub stores metadata only.

## Workflow

1. **Date, coverage, and duplicate check:** Check the `Europe/Berlin` calendar date, confirm `history.json` coverage is complete, and inspect active entries (non-`superseded`) by `event_key`, `topic_key`, canonical URL, and substantive theme. Follow `spec.md` §4 for same-day and lifecycle rules.
2. **Refresh standby pool and select topic:** Refresh `newsletter/state/backlog.json` per `spec.md` §5 (remove stale/expired/duplicate/consumed entries, replenish to ≥10 / target 12, keep fresh `news`/`timely` mix healthy, apply 3-failure backoff). Select one topic honoring category rotation (`spec.md` §1) and prioritize recent news (96 hours). Independently open and verify ≥3 credible publishers including ≥1 independent third-party source (`spec.md` §2); if the first candidate fails verification, record the failure and try other candidates before reporting a blocker.
3. **Draft original article and share caption:** Write the English Newsletter article (400–650 body words per `spec.md` §3 counting rule; target 450–600) with clickable source links and 5–8 hashtags, plus the separate English share caption (2–3 short paragraphs, 40–80 words). No copying, translation, invented data, or employer/company/role promotion.
4. **Generate and inspect two mandatory 16:9 English images:** Produce (A) editorial news cover and (B) technology-industry infographic (distinct styles, label conceptual diagrams as `conceptual`). Verify every number, unit, period, name, and trend matches verified `sources` verbatim, and inspect spelling, contrast, layout, and mobile readability. Retry defects if possible; do not claim completion if either image fails validation.
5. **Final inline delivery:** Run all checks (word count, caption length, source access/links, duplicates, category rotation, image checks) and deliver **only** the 6 inline chat items in the exact order defined in `spec.md` §3. Never claim unperformed checks or deliver downloadable packages.
6. **Persist minimal metadata:** After full validation (including both images), append metadata-only issue record to `newsletter/state/history.json` (updating `coverage.through` if newer) and update `newsletter/state/backlog.json` using latest blob SHAs (optimistic concurrency). When running with local shell access (e.g., Codex), run `python3 scripts/validate_repo.py` before/after updating state files — no GitHub Actions workflow is used. Even on a failed issue attempt, still persist valid standby-pool maintenance when possible and report failures honestly. Never publish or invent a `published_url`.
