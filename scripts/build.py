#!/usr/bin/env python3
"""Build Curated Indago and Indago Full blocklists in plain, ABP, and hosts formats."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import gzip
from pathlib import Path
import re
import sys

LABEL_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
REPO_URL = "https://github.com/helscape/indago-blocklist"


def normalize_domain(raw: str) -> str | None:
    s = raw.strip().lower()
    if not s or s.startswith("#") or s.startswith("!") or s.startswith("//"):
        return None
    if s.startswith("||"):
        s = s[2:]
    if "$" in s:
        s = s.split("$", 1)[0]
    if s.endswith("^"):
        s = s[:-1]
    if s.startswith("*."):
        s = s[2:]
    if "://" in s:
        s = s.split("://", 1)[1]
    parts = s.split()
    if len(parts) >= 2 and parts[0] in {"0.0.0.0", "127.0.0.1", "::1"}:
        s = parts[1]
    authority = re.split(r"[/?#]", s, maxsplit=1)[0]
    host_port = authority.rsplit("@", 1)[-1]
    host = host_port.split(":", 1)[0].strip(".")
    if not host or len(host) > 253 or "." not in host or any(c.isspace() for c in host):
        return None
    labels = host.split(".")
    if any(not LABEL_RE.match(lbl) for lbl in labels):
        return None
    if all(lbl.isdigit() for lbl in labels):
        return None
    return host


def load_domains(path: Path) -> set[str]:
    domains: set[str] = set()
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            domain = normalize_domain(line)
            if domain is not None:
                domains.add(domain)
    return domains


def format_header(
    comment: str,
    title: str,
    tier: str,
    description: str,
    count: int,
    updated: str,
    warning: str | None = None,
) -> list[str]:
    lines = [
        f"{comment} Title: {title}",
        f"{comment} Tier: {tier}",
        f"{comment} Description: {description}",
        f"{comment} Count: {count}",
        f"{comment} Last updated: {updated}",
        f"{comment} Homepage: {REPO_URL}",
    ]
    if warning:
        lines.append(f"{comment} Warning: {warning}")
    return lines


def write_gzip_sidecar(path: Path) -> None:
    gz_path = path.with_name(path.name + ".gz")
    tmp_path = path.with_name(path.name + ".gz.tmp")
    with path.open("rb") as src, gzip.open(tmp_path, "wb", compresslevel=6) as dst:
        while True:
            chunk = src.read(64 * 1024)
            if not chunk:
                break
            dst.write(chunk)
    tmp_path.replace(gz_path)


def write_tier(
    out_dir: Path,
    domains: list[str],
    title_prefix: str,
    tier: str,
    description: str,
    updated: str,
    warning: str | None = None,
    write_gzip: bool = False,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    count = len(domains)

    plain_path = out_dir / "domains.txt"
    with plain_path.open("w", encoding="utf-8", newline="\n") as f:
        for line in format_header(
            "#", f"{title_prefix} (Domains)", tier, description, count, updated, warning
        ):
            f.write(line + "\n")
        for d in domains:
            f.write(d + "\n")

    abp_path = out_dir / "abp.txt"
    with abp_path.open("w", encoding="utf-8", newline="\n") as f:
        for line in format_header(
            "!", f"{title_prefix} (ABP)", tier, description, count, updated, warning
        ):
            f.write(line + "\n")
        for d in domains:
            f.write(f"||{d}^\n")

    hosts_path = out_dir / "hosts.txt"
    with hosts_path.open("w", encoding="utf-8", newline="\n") as f:
        for line in format_header(
            "#", f"{title_prefix} (Hosts)", tier, description, count, updated, warning
        ):
            f.write(line + "\n")
        for d in domains:
            f.write(f"0.0.0.0 {d}\n")

    if write_gzip:
        for path in (plain_path, abp_path, hosts_path):
            write_gzip_sidecar(path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--curated-source",
        type=Path,
        required=True,
        help="Path to Indago curated live.txt domain list.",
    )
    parser.add_argument(
        "--base-source",
        type=Path,
        required=True,
        help="Path to aggregated base betting domains.txt list.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Output repository root directory.",
    )
    parser.add_argument(
        "--gzip",
        action="store_true",
        help="Also write pre-compressed .gz sidecars for full/ (for native backend Content-Encoding: gzip).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.curated_source.is_file():
        print(f"error: curated source not found: {args.curated_source}", file=sys.stderr)
        return 1
    if not args.base_source.is_file():
        print(f"error: base source not found: {args.base_source}", file=sys.stderr)
        return 1

    updated = datetime.now(timezone.utc).strftime("%d%m%y %H:%M:%S UTC")

    curated_set = load_domains(args.curated_source)
    base_set = load_domains(args.base_source)
    full_set = base_set | curated_set

    curated_list = sorted(curated_set)
    full_list = sorted(full_set)

    write_tier(
        out_dir=args.out_dir / "curated",
        domains=curated_list,
        title_prefix="Curated Indago",
        tier="curated",
        description=(
            "Domains verified and promoted by Indago. Safe to combine with "
            "HaGeZi, TrustPositif, BlockListProject, or other gambling blocklists."
        ),
        updated=updated,
    )

    write_tier(
        out_dir=args.out_dir / "full",
        domains=full_list,
        title_prefix="Indago Full",
        tier="full",
        description=(
            "Aggregated gambling blocklist combining upstream public lists with "
            "Indago curated domains."
        ),
        updated=updated,
        warning=(
            "May contain duplicates with HaGeZi, TrustPositif, BlockListProject, "
            "and other upstream blocklists."
        ),
        write_gzip=args.gzip,
    )

    overlap = len(curated_set & base_set)
    print(f"updated={updated}")
    print(f"curated={len(curated_list)}")
    print(f"base={len(base_set)}")
    print(f"full={len(full_list)}")
    print(f"curated_in_base_overlap={overlap}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
