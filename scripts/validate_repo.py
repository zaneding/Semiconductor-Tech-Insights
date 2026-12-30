#!/usr/bin/env python3
"""Validate Semiconductor-Tech-Insights state files, schemas, and repo guardrails.

Works with Python 3 stdlib alone. If `jsonschema` is installed (as in CI),
files are also strictly validated against schemas/*.schema.json.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent.parent
HISTORY_PATH = ROOT / "newsletter" / "state" / "history.json"
BACKLOG_PATH = ROOT / "newsletter" / "state" / "backlog.json"
EXAMPLE_PATH = ROOT / "newsletter" / "example.json"
SCHEMAS = {
    HISTORY_PATH: ROOT / "schemas" / "history.schema.json",
    BACKLOG_PATH: ROOT / "schemas" / "backlog.schema.json",
    EXAMPLE_PATH: ROOT / "schemas" / "example.schema.json",
}

ALLOWED_CATEGORIES = {
    "AI Accelerators & Servers",
    "Data Center Infrastructure",
    "Robotics & Physical AI",
    "Industrial Automation",
    "MCU / MPU",
    "Automotive Electronics",
    "Power Semiconductors & Devices",
    "Energy Storage & BMS",
    "Sensors & Machine Vision",
    "Packaging & Chiplets",
    "Silicon Photonics & Interconnects",
    "Policy, Trade & Strategy",
    "Edge & Embedded Software",
    "Memory",
}

HISTORY_STATUSES = {
    "prior_social_draft",
    "reported_trial_draft",
    "published_user_confirmed",
    "pending_review",
    "approved",
    "published",
    "rejected",
    "skipped",
    "superseded",
}

FORBIDDEN_STATE_KEYS = {
    "body_markdown",
    "body",
    "article",
    "article_text",
    "share_caption",
    "images",
    "image_data",
    "content",
    "cookies",
    "password",
    "token",
}

TRACKING_QUERY_PREFIXES = ("utm_", "mc_")
TRACKING_QUERY_KEYS = {"fbclid", "gclid", "ref", "ref_src", "source", "igshid"}
KEY_RE = re.compile(r"^[a-z0-9]+( [a-z0-9]+)*$")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
SHA256_RE = re.compile(r"^[a-f0-9]{64}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def emit_warning(msg: str) -> None:
    if os.environ.get("GITHUB_ACTIONS") == "true":
        print(f"::warning::{msg}")
    else:
        print(f"WARNING: {msg}")


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: root must be a JSON object")
    return data


def parse_date(value: str, label: str, errors: list[str]) -> dt.date | None:
    if not isinstance(value, str) or not DATE_RE.match(value):
        errors.append(f"{label}: invalid YYYY-MM-DD date {value!r}")
        return None
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        errors.append(f"{label}: calendar-invalid date {value!r}")
        return None


def canonical_url(raw: str) -> str:
    parts = urlsplit(raw.strip())
    kept = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=False)
        if k.lower() not in TRACKING_QUERY_KEYS
        and not any(k.lower().startswith(p) for p in TRACKING_QUERY_PREFIXES)
    ]
    kept.sort()
    netloc = parts.netloc.lower()
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), netloc, path, urlencode(kept), ""))


def scan_forbidden_keys(obj: object, location: str, errors: list[str]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.lower() in FORBIDDEN_STATE_KEYS:
                errors.append(f"{location}.{k}: forbidden content/secret key in public state file")
            scan_forbidden_keys(v, f"{location}.{k}", errors)
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            scan_forbidden_keys(item, f"{location}[{idx}]", errors)


def validate_with_jsonschema(errors: list[str]) -> bool:
    try:
        import jsonschema  # type: ignore
    except ImportError:
        emit_warning("jsonschema not installed; running built-in stdlib validation only.")
        return False

    for data_path, schema_path in SCHEMAS.items():
        data = load_json(data_path)
        schema = load_json(schema_path)
        validator = jsonschema.Draft202012Validator(schema)
        for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
            loc = ".".join(str(p) for p in err.path) or "<root>"
            errors.append(f"{data_path.relative_to(ROOT)} [{loc}]: schema error: {err.message}")
    return True


def validate_history(history: dict, errors: list[str]) -> tuple[set[str], set[str], set[str]]:
    label = "history.json"
    scan_forbidden_keys(history, label, errors)

    if history.get("schema_version") != 1:
        errors.append(f"{label}: schema_version must be 1")

    coverage = history.get("coverage")
    cov_from = cov_through = None
    if not isinstance(coverage, dict):
        errors.append(f"{label}: missing coverage object")
    else:
        cov_from = parse_date(coverage.get("from"), f"{label}.coverage.from", errors)
        cov_through = parse_date(coverage.get("through"), f"{label}.coverage.through", errors)
        if cov_from and cov_through and cov_from > cov_through:
            errors.append(f"{label}: coverage.from ({cov_from}) > coverage.through ({cov_through})")
        if not isinstance(coverage.get("confirmed_complete"), bool):
            errors.append(f"{label}: coverage.confirmed_complete must be boolean")

    entries = history.get("entries")
    if not isinstance(entries, list):
        errors.append(f"{label}: entries must be a list")
        return set(), set(), set()

    seen_ids: dict[str, dict] = {}
    active_topics: dict[str, str] = {}
    active_events: dict[str, str] = {}
    active_urls: dict[str, str] = {}
    dated_values: list[dt.date] = []

    for idx, entry in enumerate(entries):
        loc = f"{label}.entries[{idx}]"
        if not isinstance(entry, dict):
            errors.append(f"{loc}: entry must be an object")
            continue

        eid = entry.get("id")
        if not isinstance(eid, str) or not ID_RE.match(eid):
            errors.append(f"{loc}.id: invalid id {eid!r}")
        elif eid in seen_ids:
            errors.append(f"{loc}.id: duplicate id {eid!r}")
        else:
            seen_ids[eid] = entry

        status = entry.get("status")
        if status not in HISTORY_STATUSES:
            errors.append(f"{loc}.status: invalid status {status!r}")

        category = entry.get("category")
        if category not in ALLOWED_CATEGORIES:
            errors.append(f"{loc}.category: unknown category {category!r}")

        date_val = entry.get("date")
        if date_val is not None:
            parsed = parse_date(date_val, f"{loc}.date", errors)
            if parsed:
                dated_values.append(parsed)

        tkey = entry.get("topic_key")
        if not isinstance(tkey, str) or not KEY_RE.match(tkey):
            errors.append(f"{loc}.topic_key: must be normalized lowercase words: {tkey!r}")

        ekey = entry.get("event_key")
        if not isinstance(ekey, str) or not KEY_RE.match(ekey):
            errors.append(f"{loc}.event_key: must be normalized lowercase words: {ekey!r}")

        sha = entry.get("body_sha256")
        if sha is not None and (not isinstance(sha, str) or not SHA256_RE.match(sha)):
            errors.append(f"{loc}.body_sha256: invalid SHA-256 hex string")

        pub_url = entry.get("published_url")
        if status in {"published", "published_user_confirmed"} and not pub_url:
            errors.append(f"{loc}.published_url: required when status is {status!r}")
        if pub_url is not None and (not isinstance(pub_url, str) or not pub_url.startswith(("http://", "https://"))):
            errors.append(f"{loc}.published_url: must be an http(s) URL")

        urls = entry.get("source_urls", [])
        if not isinstance(urls, list):
            errors.append(f"{loc}.source_urls: must be a list")
            urls = []

        local_canon: set[str] = set()
        for uidx, raw_url in enumerate(urls):
            if not isinstance(raw_url, str) or not raw_url.startswith(("http://", "https://")):
                errors.append(f"{loc}.source_urls[{uidx}]: invalid URL {raw_url!r}")
                continue
            cu = canonical_url(raw_url)
            if cu in local_canon:
                errors.append(f"{loc}.source_urls[{uidx}]: duplicate canonical URL {cu}")
            local_canon.add(cu)

        if status != "superseded":
            if isinstance(tkey, str) and KEY_RE.match(tkey):
                if tkey in active_topics:
                    errors.append(f"{loc}.topic_key: duplicate active topic_key {tkey!r} (already in {active_topics[tkey]})")
                elif isinstance(eid, str):
                    active_topics[tkey] = eid
            if isinstance(ekey, str) and KEY_RE.match(ekey):
                if ekey in active_events:
                    errors.append(f"{loc}.event_key: duplicate active event_key {ekey!r} (already in {active_events[ekey]})")
                elif isinstance(eid, str):
                    active_events[ekey] = eid
            for cu in local_canon:
                if cu in active_urls:
                    emit_warning(f"{loc}: canonical URL {cu} is also referenced by {active_urls[cu]}")
                elif isinstance(eid, str):
                    active_urls[cu] = eid

    # Check relational references (related_to, superseded_by)
    for idx, entry in enumerate(entries):
        if not isinstance(entry, dict):
            continue
        loc = f"{label}.entries[{idx}]"
        sup = entry.get("superseded_by")
        if entry.get("status") == "superseded" and not sup:
            errors.append(f"{loc}.superseded_by: required when status is 'superseded'")
        if sup is not None and sup not in seen_ids:
            errors.append(f"{loc}.superseded_by: references unknown id {sup!r}")
        for rel in entry.get("related_to", []) or []:
            if rel not in seen_ids:
                errors.append(f"{loc}.related_to: references unknown id {rel!r}")

    if cov_through and dated_values:
        max_date = max(dated_values)
        if cov_through < max_date:
            errors.append(
                f"{label}.coverage.through ({cov_through}) is older than latest entry date ({max_date})"
            )

    return set(active_topics.keys()), set(active_events.keys()), set(active_urls.keys())


def validate_backlog(
    backlog: dict,
    history_topics: set[str],
    history_urls: set[str],
    errors: list[str],
) -> None:
    label = "backlog.json"
    scan_forbidden_keys(backlog, label, errors)

    if backlog.get("schema_version") != 1:
        errors.append(f"{label}: schema_version must be 1")

    parse_date(backlog.get("updated_date"), f"{label}.updated_date", errors)
    min_standby = backlog.get("minimum_standby", 10)
    if not isinstance(min_standby, int) or min_standby < 1:
        errors.append(f"{label}.minimum_standby: must be positive integer")
        min_standby = 10

    target_fresh = backlog.get("target_fresh_candidates", 4)
    entries = backlog.get("entries")
    if not isinstance(entries, list):
        errors.append(f"{label}: entries must be a list")
        return

    if len(entries) < min_standby:
        errors.append(f"{label}: {len(entries)} entries < minimum_standby ({min_standby})")

    seen_topics: set[str] = set()
    fresh_count = 0

    for idx, entry in enumerate(entries):
        loc = f"{label}.entries[{idx}]"
        if not isinstance(entry, dict):
            errors.append(f"{loc}: entry must be an object")
            continue

        tkey = entry.get("topic_key")
        if not isinstance(tkey, str) or not KEY_RE.match(tkey):
            errors.append(f"{loc}.topic_key: must be normalized lowercase words: {tkey!r}")
        else:
            if tkey in seen_topics:
                errors.append(f"{loc}.topic_key: duplicate topic_key {tkey!r} inside backlog")
            seen_topics.add(tkey)
            if tkey in history_topics:
                errors.append(f"{loc}.topic_key: overlaps active history topic_key {tkey!r}")

        category = entry.get("category")
        if category not in ALLOWED_CATEGORIES:
            errors.append(f"{loc}.category: unknown category {category!r}")

        kind = entry.get("kind")
        if kind not in {"news", "timely", "evergreen"}:
            errors.append(f"{loc}.kind: invalid kind {kind!r}")
        elif kind in {"news", "timely"}:
            fresh_count += 1

        if entry.get("added_date") is not None:
            parse_date(entry["added_date"], f"{loc}.added_date", errors)
        parse_date(entry.get("checked_date"), f"{loc}.checked_date", errors)
        if entry.get("expires_after") is not None:
            parse_date(entry["expires_after"], f"{loc}.expires_after", errors)

        fails = entry.get("verification_failures", 0)
        if not isinstance(fails, int) or fails < 0:
            errors.append(f"{loc}.verification_failures: must be a non-negative integer")
        elif fails >= 3:
            emit_warning(f"{loc}: verification_failures={fails} (>=3); consider retiring candidate {tkey!r}")

        urls = entry.get("source_urls", [])
        if not isinstance(urls, list) or len(urls) < 1:
            errors.append(f"{loc}.source_urls: must contain at least 1 URL")
            urls = []
        local_canon: set[str] = set()
        for uidx, raw_url in enumerate(urls):
            if not isinstance(raw_url, str) or not raw_url.startswith(("http://", "https://")):
                errors.append(f"{loc}.source_urls[{uidx}]: invalid URL {raw_url!r}")
                continue
            cu = canonical_url(raw_url)
            if cu in local_canon:
                errors.append(f"{loc}.source_urls[{uidx}]: duplicate canonical URL {cu}")
            local_canon.add(cu)
            if cu in history_urls:
                errors.append(f"{loc}.source_urls[{uidx}]: canonical URL already exists in active history: {cu}")

    if isinstance(target_fresh, int) and fresh_count < target_fresh:
        emit_warning(
            f"{label}: {fresh_count} fresh (news/timely) candidates < target_fresh_candidates ({target_fresh})"
        )


def main() -> int:
    errors: list[str] = []

    if (ROOT / "LinkedIn_Newsletter_Codex_Instructions.md").exists():
        errors.append("Root LinkedIn_Newsletter_Codex_Instructions.md should remain archived under archive/.")

    validate_with_jsonschema(errors)

    history = load_json(HISTORY_PATH)
    backlog = load_json(BACKLOG_PATH)
    example = load_json(EXAMPLE_PATH)

    if example.get("review_required") is not True or example.get("auto_publish") is not False:
        errors.append("example.json: review_required must be true and auto_publish must be false")
    if example.get("delivery") != "inline_chat_only":
        errors.append("example.json: delivery must be 'inline_chat_only'")

    history_topics, _, history_urls = validate_history(history, errors)
    validate_backlog(backlog, history_topics, history_urls, errors)

    if errors:
        print("Validation FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"Validation PASSED: {len(history.get('entries', []))} history entries, "
        f"{len(backlog.get('entries', []))} backlog entries."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
