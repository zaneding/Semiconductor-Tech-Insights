# Newsletter Editorial and Operational Specification

- **Target:** Semiconductor & Tech Insights — https://www.linkedin.com/newsletters/semiconductor-tech-insights-7542895760393265152/
- **Review & publishing mode:** `REVIEW_REQUIRED=true`; `AUTO_PUBLISH=false` (human review and manual publication only; never access LinkedIn session or auto-publish).
- **Schedule:** Every calendar day at `08:00 Europe/Berlin` (DST-aware), managed by the existing external ChatGPT automation. No GitHub Actions scheduled job is used; GitHub Actions runs **only** static schema/state validation on `push` and `pull_request`.
- **Single source of truth:** This document is the authoritative editorial and operational specification. `.agents/skills/semiconductor-newsletter/SKILL.md` orchestrates the run steps and defers all detailed thresholds here. `archive/LinkedIn_Newsletter_Codex_Instructions.md` is deprecated historical background only.

## 1. Editorial Scope and Category Taxonomy

Global technology, with emphasis on Europe/DACH where naturally relevant (never forced). Memory is covered only for material industry-wide impacts.

Use one controlled `category` value from the taxonomy below for both `history.json` and `backlog.json`:

- `AI Accelerators & Servers`
- `Data Center Infrastructure`
- `Robotics & Physical AI`
- `Industrial Automation`
- `MCU / MPU`
- `Automotive Electronics`
- `Power Semiconductors & Devices`
- `Energy Storage & BMS`
- `Sensors & Machine Vision`
- `Packaging & Chiplets`
- `Silicon Photonics & Interconnects`
- `Policy, Trade & Strategy`
- `Edge & Embedded Software`
- `Memory`

**Category rotation (soft rule):** Avoid selecting the same `category` as the immediately preceding dated issue unless it is a major breaking event; if an exception is made, disclose the rationale in the execution status.

## 2. Evidence, Independence, and Originality

- **Freshness:** Prioritize authoritative news from the last 96 hours; supporting context/evidence has no hard age limit.
- **Minimum independent sources:** Verify at least **3 genuinely independent credible publishers** per single topic (no syndicated reprints counting twice). At least **1 of the 3 must be an independent third-party source** (authoritative news outlet, government/regulatory body, official statistics, industry association, or standards/research institution). Three vendor press releases from the same ecosystem or partnership alone do **not** qualify.
- **Paywalls and partial access:** Record access status internally (`open`, `paywalled`, or `snippet_only`). If a source is paywalled and full text cannot be verified, **never** rely on it alone for specific figures — core claims and numbers must be backed by an open primary or independently verifiable source.
- **Non-English sources:** Verify units, periods, and nuances carefully and disclose the original language when citing.
- **Direct verification:** Open original URLs and verify exact title, publisher, publication date, direct URL, value, unit, period, scope, and whether a figure is actual or forecast. When citing a specific page in a PDF/report, keep the clean base URL in `url` (no tracking params or `#page=` fragment) and record the page in an optional `locator` field (e.g., `"page=8"`).
- **Originality and neutrality:** Place references near factual claims and include clickable source links in the article. Write independent analysis — no copied/translated passages or imitation of a source's structure. Do not invent customers, orders, device capabilities, or strategic commitments. Verify official product specs if named. Clearly distinguish fact, forecast, and judgment. Avoid `From my perspective` / `In my opinion`, personal job-title/employer/company self-promotion, or forced Europe references.

## 3. Deliverables and Formatting (Chat-Only)

Deliver directly in chat in this exact order — **never** create or deliver ZIP, HTML, Markdown files, JSON attachments, manifests, or other downloadable packages by default:

1. **Concise Chinese execution status:** Berlin date, duplicate check, category rotation check, evidence verification (including any paywall/non-English notes), word-count check, image-check status, and GitHub history/backlog persistence status (report real blockers honestly).
2. **English article title:** Original headline.
3. **Complete copyable English newsletter article:**
   - **Word count:** **400–650 English words** for the article body (target **450–600** as a safety buffer).
   - **Counting rule:** Count whitespace-separated prose words in body paragraphs (hyphenated compounds such as `die-to-die` count as 1 word; inline link anchor text counts once). Exclude title, section subheadings, raw URLs, standalone citation tags, the sources list, and hashtags.
   - **Structure:** Lead, background, evidence/data analysis, technical and commercial implications, conclusion. Direct, analytical prose. End with clickable original source links and **5–8 relevant English hashtags**.
4. **Separate copyable English share caption:** 2–3 short paragraphs, **40–80 words total**, presenting a personal industry judgment and its technical/commercial implications. No generic first-person introduction, job title, employer/company promotion, or unnecessary recap. Intended for manually sharing the Newsletter, not a separate scheduled Feed post.
5. **Two mandatory original English 16:9 landscape images:**
   - **(A) Editorial news cover:** Headline and verified factual core.
   - **(B) Technology-industry infographic:** Industry trends, conceptual technical architecture (explicitly labeled `conceptual`), and commercial opportunities.
   - **Constraints:** Distinct visual styles, mobile-readable high-contrast typography, no brand logos, no fabricated screenshots, no unlicensed assets, and no invented charts/arbitrary axis ticks.
   - **Image-to-evidence consistency:** Every number, unit, period, product/standard name, or directional trend rendered inside either image must match the article's verified `sources` verbatim.
   - **Delivery & inspection:** Deliver both actual images directly inline in chat (prompts/descriptions are not substitutes). Visually inspect both for spelling, factual accuracy, consistency with sources, contrast, composition, and readability. Retry defects if possible; report failure honestly if either image is missing or cannot be checked. Do **not** mark the issue complete or append new successful history until both image checks pass.
6. **Concise Chinese rolling standby-topic list:** At least 10 qualified pre-screened candidates (target 12), showing `news` / `timely` / `evergreen`, category, and a credible original anchor URL. Clearly note that pre-screening is distinct from full 3-publisher verification.

## 4. Deduplication, Cooldown, and History Lifecycle

Read `newsletter/state/history.json` (and any pending review records) in full on every run.

- **Key normalization:** Both `topic_key` and `event_key` must be lowercase ASCII/alphanumeric words separated by single spaces (no uppercase acronyms, leading/trailing spaces, or punctuation).
  - **`event_key` (specific event/announcement):** Permanently deduplicated across active (non-superseded) history entries.
  - **`topic_key` (specific angle/topic):** Deduplicated across active history entries and within `backlog.json`, with zero overlap between active `history.json` and `backlog.json`.
  - **Broad theme / `category`:** 14–30 day cooldown as a soft rule. Material new developments may be published as follow-ups by assigning a new `event_key`/`topic_key` and linking `related_to` to prior entry `id`(s).
- **Canonical URL comparison:** Strip tracking query parameters (`utm_*`, `fbclid`, `gclid`, `mc_*`, `ref`, etc.) and URL `#fragment` when comparing URLs.
- **Coverage confirmation:** Confirm `history.json` `coverage.confirmed_complete` is `true` before drafting new issues (do not infer completeness from commit history alone). Update `coverage.through` whenever a newer dated entry is appended. Undated user-confirmed historical publications are permitted only when explicitly noted in `coverage.basis`.
- **Same-day rule:** Stop if today's `Europe/Berlin` calendar date already has an active `pending_review`, `approved`, or `published` entry — unless the user explicitly asks to rerun/replace it (mark the prior entry `superseded` and set `superseded_by` to the new entry's `id`).
- **Status lifecycle:**
  - Historical baseline entries: `prior_social_draft`, `reported_trial_draft`, `published_user_confirmed` (blocked topics, not assumed Newsletter publications unless `published_user_confirmed`).
  - Workflow entries: `pending_review` → `approved` → `published` | `rejected` | `skipped` | `superseded`.
  - `published` / `published_user_confirmed` require a verified public issue URL supplied by the user; keep `published_url: null` until confirmed.
  - `rejected` / `skipped`: update `review_status_updated_at`; keep blocked by `event_key` unless the user explicitly re-opens the topic.
  - Failed runs never become completed entries in `history.json`.

### Public GitHub Metadata Boundary

Never upload article body text, share captions, generated images, private review drafts, or credentials to public GitHub without separate approval. Append only minimal metadata to `newsletter/state/history.json`:

- Required/standard fields: `id`, `date`, `title`, `topic_key`, `event_key`, `category`, `source_urls`, `body_sha256` (SHA-256 of exact UTF-8 article text, or `null` disclosed if uncomputed), `timestamp`, `status`, `published_url`, `selected_from_backlog`, `related_to`, `superseded_by`, `review_status_updated_at`.
- Optional fields: `source_details` (array of `{url, locator?, access_status?, language?}`) and `note`.
- Write using the latest blob SHA (optimistic concurrency). On conflict, re-read, re-check duplicates, and retry.

## 5. Rolling Standby Topic Pool (`newsletter/state/backlog.json`)

On every daily run, read `newsletter/state/backlog.json` in full alongside `history.json`:

- **Pool size & mix:** Minimum **10** usable pre-screened candidates (`minimum_standby: 10`), target **12** (`target_standby: 12`), soft target of at least **4** combined `news` + `timely` entries (`target_fresh_candidates: 4`) to sustain a daily cadence.
- **Candidate metadata:** `topic_key` (lowercase), `title`, `category` (from Section 1 taxonomy), `kind` (`news` | `timely` | `evergreen`), `source_urls` (≥1 original credible source opened and checked; clean URLs), `angle` (specific research angle; include explicit **year** for any referenced date!), `added_date`, `checked_date`, `expires_after` (recommended for `news`/`timely`, nullable for `evergreen`), `verification_failures` (integer, default `0`), `last_failure_reason` (nullable string), and `status` (`standby_pre_screened` | `needs_recheck`).
- **Maintenance & replenishment:** Remove stale, expired, duplicate, or consumed entries and replenish on **every** run — including after a failed issue attempt. Diversify across the taxonomy; retain well-supported evergreen items as fallback.
- **Selection & backoff:** A standby item is pre-screened only, not validated. Before drafting, independently verify ≥3 publishers (≥1 third-party). If the first candidate fails verification, increment `verification_failures`, record `last_failure_reason`, and try other candidates rather than aborting immediately. After **3 consecutive failed full-verification attempts**, demote or retire the candidate with an explanation instead of retrying indefinitely.
- **Persistence:** Update `backlog.json` using its latest blob SHA with public-source metadata only. Report any shortfall or persistence failure without fabricating entries.

## 6. Repository Validation

Run `python3 scripts/validate_repo.py` locally (and automatically via `.github/workflows/validate-state.yml` on `push` and `pull_request`) to enforce JSON Schema compliance, no forbidden content fields, key normalization, duplicate/overlap checks, `coverage.through` consistency, and standby pool minimums.
