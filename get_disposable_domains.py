#!/usr/bin/env python3
"""
Disposable Email Domain Aggregator
====================================
Fetches and merges all 18 disposable email domain lists referenced by
UserCheck's guide, covering every accessible source.

Usage:
    pip install requests
    python3 get_disposable_domains.py

Output:
    disposable_email_domains.txt  — sorted, deduplicated domain list
"""

import re
import json
import datetime
import requests

OUTPUT_FILE = "disposable_email_domains.txt"

HEADERS = {
    "User-Agent": "disposable-domain-aggregator/2.0 (open-source)",
    "Accept": "text/plain, application/json, */*",
}

# ── All 18 sources ────────────────────────────────────────────────────────────
# Format:
#   name        — display label
#   url         — raw file URL
#   format      — "one_per_line" | "json_array"
#   note        — why a source was skipped (omit if included)

SOURCES = [
    {
        "name": "7c/fakefilter",
        "url": "https://raw.githubusercontent.com/7c/fakefilter/refs/heads/main/txt/data.txt",
        "format": "one_per_line",
    },
    {
        "name": "amieiro/disposable-email-domains",
        "url": "https://raw.githubusercontent.com/amieiro/disposable-email-domains/master/denyDomains.txt",
        "format": "one_per_line",
    },
    {
        "name": "Dahoom152/disposable-email",
        "url": "https://raw.githubusercontent.com/Dahoom152/disposable-email/main/blacklist.txt",
        "format": "one_per_line",
    },
    {
        "name": "disposable-email-domains/disposable-email-domains",
        "url": "https://raw.githubusercontent.com/disposable-email-domains/disposable-email-domains/refs/heads/main/disposable_email_blocklist.conf",
        "format": "one_per_line",
    },
    {
        "name": "disposable/disposable-email-domains (normal)",
        "url": "https://raw.githubusercontent.com/disposable/disposable-email-domains/master/domains.txt",
        "format": "one_per_line",
    },
    {
        "name": "disposable/disposable-email-domains (strict)",
        "url": "https://raw.githubusercontent.com/disposable/disposable-email-domains/master/domains_strict.txt",
        "format": "one_per_line",
    },
    {
        "name": "eser/sanitizer-svc",
        "url": "https://raw.githubusercontent.com/eser/sanitizer-svc/master/disposable_email_blocklist.conf",
        "format": "one_per_line",
    },
    {
        "name": "FGRibreau/mailchecker",
        "url": "https://raw.githubusercontent.com/FGRibreau/mailchecker/master/list.txt",
        "format": "one_per_line",
    },
    {
        "name": "gblmarquez/disposable-email-domains",
        "url": "https://raw.githubusercontent.com/gblmarquez/disposable-email-domains/master/disposable_email_domains_blocklist.txt",
        "format": "one_per_line",
    },
    {
        "name": "GeroldSetz/emailondeck.com-domains",
        "url": "https://raw.githubusercontent.com/GeroldSetz/emailondeck.com-domains/master/emailondeck.com_domains_from_bdea.cc.txt",
        "format": "one_per_line",
    },
    {
        "name": "groundcat/disposable-email-domain-list",
        "url": "https://raw.githubusercontent.com/groundcat/disposable-email-domain-list/master/domains.txt",
        "format": "one_per_line",
    },
    {
        "name": "IntegerAlex/disposable-email-detector",
        "url": "https://raw.githubusercontent.com/IntegerAlex/disposable-email-detector/main/index.json",
        "format": "json_array",
    },
    {
        "name": "jespernissen/disposable-maildomain-list",
        "url": "https://raw.githubusercontent.com/jespernissen/disposable-maildomain-list/master/disposable-maildomain-list.txt",
        "format": "one_per_line",
    },
    {
        "name": "kslr/disposable-email-domains",
        "url": "https://raw.githubusercontent.com/kslr/disposable-email-domains/master/list.txt",
        "format": "one_per_line",
    },
    {
        "name": "MattKetmo/EmailChecker",
        "url": "https://raw.githubusercontent.com/MattKetmo/EmailChecker/master/res/throwaway_domains.txt",
        "format": "one_per_line",
    },
    {
        "name": "sublime-security/static-files",
        "url": "https://raw.githubusercontent.com/sublime-security/static-files/master/free_email_providers.txt",
        "format": "one_per_line",
    },
    {
        "name": "unkn0w/disposable-email-domain-list",
        "url": "https://raw.githubusercontent.com/unkn0w/disposable-email-domain-list/main/domains.txt",
        "format": "one_per_line",
    },
    {
        "name": "wesbos/burner-email-providers",
        "url": "https://raw.githubusercontent.com/wesbos/burner-email-providers/refs/heads/master/emails.txt",
        "format": "one_per_line",
    },
    {
        "name": "willwhite/freemail",
        "url": "https://raw.githubusercontent.com/willwhite/freemail/master/data/disposable.txt",
        "format": "one_per_line",
    },
]

# ── Domain validation ─────────────────────────────────────────────────────────

DOMAIN_RE = re.compile(
    r"^(?!-)(?:[a-z0-9](?:[a-z0-9\-]{0,61}[a-z0-9])?\.)+[a-z]{2,}$"
)

def is_valid_domain(text: str) -> bool:
    t = text.strip().lower()
    return (
        2 < len(t) <= 253
        and " " not in t
        and bool(DOMAIN_RE.match(t))
    )

# ── Fetching ──────────────────────────────────────────────────────────────────

def fetch_source(source: dict) -> set[str]:
    name = source["name"]
    url  = source["url"]
    fmt  = source["format"]
    try:
        resp = requests.get(url, headers=HEADERS, timeout=30)
        resp.raise_for_status()

        domains: set[str] = set()

        if fmt == "json_array":
            items = resp.json()
            for item in items:
                if isinstance(item, str):
                    t = item.strip().lower()
                    if is_valid_domain(t):
                        domains.add(t)
        else:  # one_per_line
            for line in resp.text.splitlines():
                line = line.strip().lower()
                if not line or line.startswith("#") or line.startswith("//"):
                    continue
                if is_valid_domain(line):
                    domains.add(line)

        status = "✓"
        print(f"  {status}  {len(domains):>9,}  {name}")
        return domains

    except Exception as e:
        print(f"  ✗  {'ERROR':>9}  {name}  ({e})")
        return set()

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Disposable Email Domain Aggregator")
    print("=" * 55)
    print(f"Fetching {len(SOURCES)} sources ...\n")

    all_domains: set[str] = set()
    success_count = 0

    for source in SOURCES:
        domains = fetch_source(source)
        if domains:
            success_count += 1
        all_domains.update(domains)

    sorted_domains = sorted(all_domains)

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    header_lines = [
        f"# Disposable email domains — {len(sorted_domains):,} total",
        f"# Generated: {now}",
        f"# Sources: {success_count}/{len(SOURCES)} GitHub repositories",
        "#",
        "# Repos:",
        *[f"#   {s['name']}" for s in SOURCES],
        "",
    ]

    with open(OUTPUT_FILE, "w") as f:
        f.write("\n".join(header_lines))
        f.write("\n".join(sorted_domains) + "\n")

    print(f"\n{'=' * 55}")
    print(f"  Sources succeeded    : {success_count}/{len(SOURCES)}")
    print(f"  Total unique domains : {len(sorted_domains):,}")
    print(f"  Output file          : {OUTPUT_FILE}")
    print(f"  Generated            : {now}")


if __name__ == "__main__":
    main()
