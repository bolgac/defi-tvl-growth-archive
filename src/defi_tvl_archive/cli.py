"""``defi-tvl`` — query the DeFi TVL archive from local disk or a remote URL."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"


def _load_local(entity: str) -> dict:
    path = DEFAULT_DATA_DIR / f"{entity}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _load_remote(base_url: str, entity: str) -> dict:
    url = base_url.rstrip("/") + f"/{entity}.json"
    req = urllib.request.Request(url, headers={"User-Agent": "defi-tvl-archive-cli/0.1.0"})
    with urllib.request.urlopen(req, timeout=30.0) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _filter_protocols(payload: dict, category: str | None) -> dict:
    if category is None:
        return payload
    cat = category.lower()
    rows = [p for p in payload["protocols"] if (p.get("category") or "").lower() == cat]
    return {**payload, "protocols": rows, "count": len(rows)}


def _sort_rows(payload: dict, entity: str, sort_by: str | None) -> dict:
    if sort_by is None or entity not in {"chains", "protocols"}:
        return payload
    rows = payload[entity]

    def key(row: dict) -> tuple[int, float]:
        value = row.get(sort_by)
        if value is None:
            return (1, 0.0)
        if isinstance(value, (int, float)):
            return (0, -float(value))
        return (0, 0.0)

    payload[entity] = sorted(rows, key=key)
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="defi-tvl",
        description="Query the DeFi TVL & protocol growth archive.",
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--local", action="store_true", help="Read from bundled data/ (default).")
    source.add_argument("--url", help="Base URL to read from (e.g. GitHub raw).")
    parser.add_argument("--entity", choices=["chains", "protocols", "summary"], required=True)
    parser.add_argument("--category", help="Filter protocols by category (case-insensitive).")
    parser.add_argument("--sort-by", help="Sort chain/protocol rows by a field.")
    args = parser.parse_args(argv)

    try:
        if args.url:
            payload = _load_remote(args.url, args.entity)
        else:
            payload = _load_local(args.entity)
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.entity == "protocols" and args.category:
        payload = _filter_protocols(payload, args.category)
    payload = _sort_rows(payload, args.entity, args.sort_by)

    json.dump(payload, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())