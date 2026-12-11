"""Normalized data models and Decimal helpers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

PCT_QUANT = Decimal("0.000001")
USD_QUANT = Decimal("0.01")


def utc_now_iso() -> str:
    """Return current UTC time as ``YYYY-MM-DDTHH:MM:SSZ``."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def utc_today_str() -> str:
    """Return current UTC date as ``YYYY-MM-DD``."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def round_pct(value: Optional[Decimal]) -> Optional[Decimal]:
    """Quantize a percentage to 6 decimal places using ROUND_HALF_UP."""
    if value is None:
        return None
    return value.quantize(PCT_QUANT, rounding=ROUND_HALF_UP)


def round_usd(value: Optional[Decimal]) -> Optional[Decimal]:
    """Quantize a USD amount to 2 decimal places using ROUND_HALF_UP."""
    if value is None:
        return None
    return value.quantize(USD_QUANT, rounding=ROUND_HALF_UP)


def to_decimal(value: object) -> Optional[Decimal]:
    """Best-effort conversion to Decimal; ``None`` is preserved."""
    if value is None:
        return None
    return Decimal(str(value))


@dataclass(frozen=True)
class ChainTvl:
    """Normalized chain-level TVL snapshot row."""

    date: str
    chain: str
    name: str
    tvl_usd: Decimal
    delta_1d_usd: Optional[Decimal]
    delta_7d_usd: Optional[Decimal]
    change_1d_pct: Optional[Decimal]
    change_7d_pct: Optional[Decimal]
    dominance_pct: Decimal
    updated_at: str

    def to_dict(self) -> dict:
        return {
            "date": self.date,
            "chain": self.chain,
            "name": self.name,
            "tvl_usd": float(self.tvl_usd),
            "delta_1d_usd": float(self.delta_1d_usd) if self.delta_1d_usd is not None else None,
            "delta_7d_usd": float(self.delta_7d_usd) if self.delta_7d_usd is not None else None,
            "change_1d_pct": float(self.change_1d_pct) if self.change_1d_pct is not None else None,
            "change_7d_pct": float(self.change_7d_pct) if self.change_7d_pct is not None else None,
            "dominance_pct": float(self.dominance_pct),
            "updated_at": self.updated_at,
        }


@dataclass(frozen=True)
class ProtocolTvl:
    """Normalized protocol-level TVL snapshot row."""

    date: str
    protocol: str
    name: str
    category: str
    primary_chain: str
    chains: tuple[str, ...]
    tvl_usd: Decimal
    delta_1d_usd: Optional[Decimal]
    delta_7d_usd: Optional[Decimal]
    change_1d_pct: Optional[Decimal]
    change_7d_pct: Optional[Decimal]
    dominance_pct: Decimal
    updated_at: str

    def to_dict(self) -> dict:
        return {
            "date": self.date,
            "protocol": self.protocol,
            "name": self.name,
            "category": self.category,
            "primary_chain": self.primary_chain,
            "chains": list(self.chains),
            "tvl_usd": float(self.tvl_usd),
            "delta_1d_usd": float(self.delta_1d_usd) if self.delta_1d_usd is not None else None,
            "delta_7d_usd": float(self.delta_7d_usd) if self.delta_7d_usd is not None else None,
            "change_1d_pct": float(self.change_1d_pct) if self.change_1d_pct is not None else None,
            "change_7d_pct": float(self.change_7d_pct) if self.change_7d_pct is not None else None,
            "dominance_pct": float(self.dominance_pct),
            "updated_at": self.updated_at,
        }