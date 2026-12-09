"""History of every link already posted to the portal, so the same job is never posted twice.

data/posted_links.csv holds one row per posted link (tab, url). A new link counts as already
posted when it matches an old one by its cleaned-up URL or by the job's ATS id, so the same job
reached through a slightly different address (tracking parameters, boards.greenhouse.io vs
job-boards.greenhouse.io, a company site's ?gh_jid=...) is still caught.
"""
from __future__ import annotations

import csv
import re
import urllib.parse
from pathlib import Path

HISTORY_CSV = Path(__file__).resolve().parent / "data" / "posted_links.csv"
FIELDS = ["tab_name", "url"]

# Query parameters that only track where a click came from; everything else is kept.
_TRACKING = re.compile(r"^(utm_.*|gh_src|source|src|ref|referrer|lever-.*|iis|iisn|_ga|_gl|fbclid|gclid|"
                       r"trk|trackingid|refid|jobboard)$", re.I)
_UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)


def clean_url(url: str) -> str:
    """Lower-cased host and path without www., trailing slash, fragment or tracking parameters."""
    p = urllib.parse.urlsplit((url or "").strip())
    host = p.netloc.lower().removeprefix("www.")
    path = p.path.rstrip("/").lower()
    query = sorted((k.lower(), v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True)
                   if not _TRACKING.match(k))
    q = urllib.parse.urlencode(query)
    return f"{host}{path}" + (f"?{q}" if q else "")


def link_keys(url: str) -> set[str]:
    """Every key the job behind this link can be recognised by."""
    keys = set()
    cleaned = clean_url(url)
    if cleaned:
        keys.add("url:" + cleaned)
    p = urllib.parse.urlsplit((url or "").strip())
    host, path = p.netloc.lower(), p.path
    params = {k.lower(): v for k, v in urllib.parse.parse_qsl(p.query)}

    gh = params.get("gh_jid")
    if not gh and "greenhouse.io" in host:
        m = re.search(r"/jobs/(\d+)", path)
        gh = m.group(1) if m else None
    if gh and gh.isdigit():
        keys.add("greenhouse:" + gh)

    if "myworkdayjobs.com" in host:
        m = re.search(r"_([A-Za-z0-9-]+)$", path.rstrip("/"))
        if m:
            keys.add(f"workday:{host.split('.')[0]}:{m.group(1).lower()}")

    m = _UUID.search(path)
    if m:  # Ashby, Lever and many other ATSs use a UUID per job
        keys.add("uuid:" + m.group(0).lower())
    return keys


def load_history(path: Path = HISTORY_CSV) -> set[str]:
    keys: set[str] = set()
    if path.exists():
        with path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                keys |= link_keys(row.get("url", ""))
    return keys


def split_new(urls: list[str], history: set[str]) -> tuple[list[str], list[str]]:
    """(links never posted before, links already posted), order kept; repeats within urls count once."""
    seen = set(history)
    new, old = [], []
    for u in urls:
        keys = link_keys(u)
        if keys & seen:
            old.append(u)
        else:
            new.append(u)
            seen |= keys
    return new, old


def record(urls: list[str], tab_name: str, path: Path = HISTORY_CSV) -> None:
    if not urls:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if write_header:
            w.writeheader()
        for u in urls:
            w.writerow({"tab_name": tab_name, "url": u})
