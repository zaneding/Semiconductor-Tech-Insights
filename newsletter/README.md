# Newsletter Workflow Directory

Authoritative specification: [../spec.md](../spec.md) and [../.agents/skills/semiconductor-newsletter/SKILL.md](../.agents/skills/semiconductor-newsletter/SKILL.md).

The existing external ChatGPT schedule (`08:00 Europe/Berlin`, daily) researches and validates articles, then delivers directly in chat: concise Chinese status, English title, full copyable English article, 2–3 short paragraphs of English share commentary, two mandatory separate English 16:9 original images (editorial news cover and technology-industry infographic), and a Chinese rolling standby-topic list (≥10 candidates). No ZIP, HTML, Markdown, or JSON attachments are delivered.

## Files

- `example.json` — internal evidence and validation reference structure (not a chat deliverable).
- `state/history.json` — minimal deduplication and lifecycle metadata (baseline drafts, user-confirmed published URLs, and `pending_review` records). No article text, captions, or images are stored here.
- `state/backlog.json` — rolling standby topic pool (`minimum_standby: 10`, `target_standby: 12`, `target_fresh_candidates: 4`). Pre-screened candidates still require full 3-publisher verification before drafting.

Keep `published_url` as `null` until a verified public issue URL is supplied by a human. No executable publishing automation or LinkedIn session is included.

To validate state files locally:

```bash
python3 scripts/validate_repo.py
```
