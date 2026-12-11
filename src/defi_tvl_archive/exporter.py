"""Deterministic writers for pretty JSON, compact JSON, and CSV."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable

from decimal import Decimal

from .models import ChainTvl, ProtocolTvl, round_usd, utc_now_iso, utc_today_str
from .validation import (
    validate_chains_payload,
    validate_protocols_payload,
    validate_summary_payload,
)

CHAIN_CSV_FIELDS = [
    "date", "chain", "name", "tvl_usd", "delta_1d_usd", "delta_7d_usd",
    "change_1d_pct", "change_7d_pct", "dominance_pct", "updated_at",
]

PROTOCOL_CSV_FIELDS = [
    "date", "protocol", "name", "category", "primary_chain", "chains",
    "tvl_usd", "delta_1d_usd", "delta_7d_usd", "change_1d_pct",
    "change_7d_pct", "dominance_pct", "updated_at",
]


def _write_pretty(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False)
    path.write_text(text + "\n", encoding="utf-8")


def _write_compact(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, separators=(",", ":"), sort_keys=True, ensure_ascii=False)
    path.write_text(text, encoding="utf-8")


def _write_csv_rows(path: Path, fieldnames: list[str], rows: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: ("" if row.get(k) is None else row.get(k)) for k in fieldnames})


def build_chains_payload(
    chains: list[ChainTvl], total_tvl: Decimal, updated_at: str | None = None
) -> dict:
    return {
        "updated_at": updated_at or utc_now_iso(),
        "date": utc_today_str(),
        "total_defi_tvl_usd": float(round_usd(total_tvl) or Decimal("0")),
        "count": len(chains),
        "chains": [c.to_dict() for c in chains],
    }


def build_protocols_payload(
    protocols: list[ProtocolTvl], updated_at: str | None = None
) -> dict:
    return {
        "updated_at": updated_at or utc_now_iso(),
        "date": utc_today_str(),
        "count": len(protocols),
        "protocols": [p.to_dict() for p in protocols],
    }


def export_chains(chains: list[ChainTvl], total_tvl: Decimal, output_dir: Path) -> dict:
    payload = build_chains_payload(chains, total_tvl)
    validate_chains_payload(payload)
    _write_pretty(output_dir / "chains.json", payload)
    _write_compact(output_dir / "chains.min.json", payload)
    csv_rows = [{k: c.to_dict()[k] for k in CHAIN_CSV_FIELDS} for c in chains]
    _write_csv_rows(output_dir / "chains.csv", CHAIN_CSV_FIELDS, csv_rows)
    return payload


def export_protocols(protocols: list[ProtocolTvl], output_dir: Path) -> dict:
    payload = build_protocols_payload(protocols)
    validate_protocols_payload(payload)
    _write_pretty(output_dir / "protocols.json", payload)
    _write_compact(output_dir / "protocols.min.json", payload)
    csv_rows = []
    for p in protocols:
        row = p.to_dict()
        csv_row = {k: row[k] for k in PROTOCOL_CSV_FIELDS if k != "chains"}
        csv_row["chains"] = "|".join(row["chains"])
        csv_rows.append(csv_row)
    _write_csv_rows(output_dir / "protocols.csv", PROTOCOL_CSV_FIELDS, csv_rows)
    return payload


def export_summary(summary: dict, output_dir: Path) -> dict:
    validate_summary_payload(summary)
    _write_pretty(output_dir / "summary.json", summary)
    _write_compact(output_dir / "summary.min.json", summary)
    return summary