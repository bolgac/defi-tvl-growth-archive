"""Dominance, delta derivation, and capital-rotation summary builders."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from typing import Optional

from .models import (
    ChainTvl,
    ProtocolTvl,
    round_pct,
    round_usd,
    to_decimal,
    utc_now_iso,
    utc_today_str,
)

EXCLUDED_PROTOCOL_CATEGORIES: frozenset[str] = frozenset({"CEX", "Chain"})
DEFAULT_SUMMARY_LIMIT = 10


def slugify(name: str) -> str:
    """Lowercase a display name into a stable slug."""
    s = name.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def _parse_point_date(raw: object) -> date:
    if isinstance(raw, (int, float)):
        return datetime.fromtimestamp(int(raw), tz=timezone.utc).date()
    if isinstance(raw, str):
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).date()
    raise ValueError(f"unknown date format: {raw!r}")


def _find_baseline_tvl(history: list[dict], target: date) -> Optional[Decimal]:
    """Return the TVL from the most recent point whose date is <= ``target``."""
    best_date: Optional[date] = None
    best_tvl: Optional[Decimal] = None
    for point in history:
        try:
            d = _parse_point_date(point.get("date"))
        except (TypeError, ValueError):
            continue
        if d <= target and (best_date is None or d > best_date):
            best_date = d
            best_tvl = to_decimal(point.get("tvl"))
    return best_tvl


def _compute_chain_deltas(
    history: list[dict], current_tvl: Decimal
) -> tuple[Optional[Decimal], Optional[Decimal], Optional[Decimal], Optional[Decimal]]:
    today = datetime.now(timezone.utc).date()
    base_1d = _find_baseline_tvl(history, today - timedelta(days=1))
    base_7d = _find_baseline_tvl(history, today - timedelta(days=7))

    if base_1d is not None and base_1d > 0:
        delta_1d = current_tvl - base_1d
        change_1d = (delta_1d / base_1d) * Decimal(100)
    else:
        delta_1d = change_1d = None

    if base_7d is not None and base_7d > 0:
        delta_7d = current_tvl - base_7d
        change_7d = (delta_7d / base_7d) * Decimal(100)
    else:
        delta_7d = change_7d = None

    return delta_1d, delta_7d, change_1d, change_7d


def compute_total_tvl(raw_chains: list[dict]) -> Decimal:
    total = Decimal(0)
    for c in raw_chains:
        tvl = to_decimal(c.get("tvl"))
        if tvl is not None and tvl > 0:
            total += tvl
    return total


def compute_chain_metrics(
    raw_chains: list[dict],
    historical_by_name: dict[str, list[dict]],
    tracked_names: set[str],
    total_defi_tvl: Decimal,
) -> list[ChainTvl]:
    updated_at = utc_now_iso()
    today = utc_today_str()
    lowered_tracked = {n.lower() for n in tracked_names}
    lowered_history = {k.lower(): v for k, v in historical_by_name.items()}

    rows: list[ChainTvl] = []
    for raw in raw_chains:
        name = raw.get("name")
        if not name or name.lower() not in lowered_tracked:
            continue
        tvl = to_decimal(raw.get("tvl"))
        if tvl is None:
            continue
        hist = lowered_history.get(name.lower(), [])
        delta_1d, delta_7d, change_1d, change_7d = _compute_chain_deltas(hist, tvl)
        dominance = (tvl / total_defi_tvl) * Decimal(100) if total_defi_tvl > 0 else Decimal(0)
        rows.append(
            ChainTvl(
                date=today,
                chain=slugify(name),
                name=name,
                tvl_usd=round_usd(tvl) or Decimal("0"),
                delta_1d_usd=round_usd(delta_1d),
                delta_7d_usd=round_usd(delta_7d),
                change_1d_pct=round_pct(change_1d),
                change_7d_pct=round_pct(change_7d),
                dominance_pct=round_pct(dominance) or Decimal("0"),
                updated_at=updated_at,
            )
        )
    rows.sort(key=lambda r: r.tvl_usd, reverse=True)
    return rows


def _derive_delta_from_pct(tvl: Decimal, pct: Optional[Decimal]) -> Optional[Decimal]:
    """Given a current TVL and a % change, derive the raw USD delta."""
    if pct is None:
        return None
    denom = Decimal(100) + pct
    if denom == 0:
        return None
    return tvl * pct / denom


def compute_protocol_metrics(
    raw_protocols: list[dict],
    total_defi_tvl: Decimal,
    top_n: Optional[int] = 100,
    slug_allowlist: Optional[set[str]] = None,
) -> list[ProtocolTvl]:
    updated_at = utc_now_iso()
    today = utc_today_str()

    candidates: list[tuple[str, dict, Decimal, str]] = []
    for raw in raw_protocols:
        category = (raw.get("category") or "Unknown").strip() or "Unknown"
        if category in EXCLUDED_PROTOCOL_CATEGORIES:
            continue
        tvl = to_decimal(raw.get("tvl"))
        if tvl is None or tvl <= 0:
            continue
        slug = (raw.get("slug") or slugify(raw.get("name") or "")).strip()
        if not slug:
            continue
        if slug_allowlist is not None and slug not in slug_allowlist:
            continue
        candidates.append((slug, raw, tvl, category))

    candidates.sort(key=lambda item: item[2], reverse=True)
    if top_n is not None:
        candidates = candidates[:top_n]

    rows: list[ProtocolTvl] = []
    for slug, raw, tvl, category in candidates:
        change_1d = to_decimal(raw.get("change_1d"))
        change_7d = to_decimal(raw.get("change_7d"))
        delta_1d = _derive_delta_from_pct(tvl, change_1d)
        delta_7d = _derive_delta_from_pct(tvl, change_7d)
        dominance = (tvl / total_defi_tvl) * Decimal(100) if total_defi_tvl > 0 else Decimal(0)

        chains_raw = raw.get("chains") or []
        if not chains_raw:
            primary_chain = "multi-chain"
            chains_slugs: tuple[str, ...] = ()
        elif len(chains_raw) == 1:
            primary_chain = slugify(chains_raw[0])
            chains_slugs = (primary_chain,)
        else:
            primary_chain = "multi-chain"
            chains_slugs = tuple(slugify(c) for c in chains_raw)

        rows.append(
            ProtocolTvl(
                date=today,
                protocol=slug,
                name=raw.get("name") or slug,
                category=category,
                primary_chain=primary_chain,
                chains=chains_slugs,
                tvl_usd=round_usd(tvl) or Decimal("0"),
                delta_1d_usd=round_usd(delta_1d),
                delta_7d_usd=round_usd(delta_7d),
                change_1d_pct=round_pct(change_1d),
                change_7d_pct=round_pct(change_7d),
                dominance_pct=round_pct(dominance) or Decimal("0"),
                updated_at=updated_at,
            )
        )
    rows.sort(key=lambda r: r.tvl_usd, reverse=True)
    return rows


def _rank_entities(
    entities: list[ChainTvl] | list[ProtocolTvl],
    attr: str,
    positive: bool,
    limit: int,
) -> list[dict]:
    filtered: list = []
    for entity in entities:
        value = getattr(entity, attr)
        if value is None:
            continue
        if positive and value <= 0:
            continue
        if not positive and value >= 0:
            continue
        filtered.append(entity)
    filtered.sort(key=lambda e: getattr(e, attr), reverse=positive)
    return [e.to_dict() for e in filtered[:limit]]


def build_summary(
    chains: list[ChainTvl],
    protocols: list[ProtocolTvl],
    total_defi_tvl: Decimal,
    limit: int = DEFAULT_SUMMARY_LIMIT,
) -> dict:
    category_agg: dict[str, dict] = {}
    for p in protocols:
        agg = category_agg.setdefault(
            p.category, {"tvl": Decimal(0), "delta_1d": Decimal(0), "has_delta": True}
        )
        agg["tvl"] += p.tvl_usd
        if p.delta_1d_usd is None:
            agg["has_delta"] = False
        else:
            agg["delta_1d"] += p.delta_1d_usd

    category_breakdown: list[dict] = []
    for cat, agg in category_agg.items():
        dominance = (
            (agg["tvl"] / total_defi_tvl) * Decimal(100) if total_defi_tvl > 0 else Decimal(0)
        )
        change_1d: Optional[Decimal] = None
        if agg["has_delta"] and agg["tvl"] > 0:
            prev = agg["tvl"] - agg["delta_1d"]
            if prev > 0:
                change_1d = (agg["delta_1d"] / prev) * Decimal(100)
        category_breakdown.append(
            {
                "category": cat,
                "tvl_usd": float(round_usd(agg["tvl"]) or Decimal("0")),
                "dominance_pct": float(round_pct(dominance) or Decimal("0")),
                "change_1d_pct": (
                    float(round_pct(change_1d)) if change_1d is not None else None
                ),
            }
        )
    category_breakdown.sort(key=lambda r: r["tvl_usd"], reverse=True)

    return {
        "updated_at": utc_now_iso(),
        "date": utc_today_str(),
        "total_defi_tvl_usd": float(round_usd(total_defi_tvl) or Decimal("0")),
        "top_inflows_1d_chains": _rank_entities(chains, "delta_1d_usd", True, limit),
        "top_outflows_1d_chains": _rank_entities(chains, "delta_1d_usd", False, limit),
        "top_inflows_7d_chains": _rank_entities(chains, "delta_7d_usd", True, limit),
        "top_outflows_7d_chains": _rank_entities(chains, "delta_7d_usd", False, limit),
        "top_inflows_1d_protocols": _rank_entities(protocols, "delta_1d_usd", True, limit),
        "top_outflows_1d_protocols": _rank_entities(protocols, "delta_1d_usd", False, limit),
        "top_inflows_7d_protocols": _rank_entities(protocols, "delta_7d_usd", True, limit),
        "top_outflows_7d_protocols": _rank_entities(protocols, "delta_7d_usd", False, limit),
        "category_breakdown": category_breakdown,
    }