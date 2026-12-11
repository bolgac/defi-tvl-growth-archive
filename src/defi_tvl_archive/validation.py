"""Strict payload validators mirroring the JSON schemas in ``schema/``."""

from __future__ import annotations

import re
from typing import Any

ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class ValidationError(ValueError):
    """Raised when a payload does not conform to the required schema."""


def _require(condition: bool, msg: str) -> None:
    if not condition:
        raise ValidationError(msg)


def _require_dict(value: Any, ctx: str) -> None:
    _require(isinstance(value, dict), f"{ctx}: expected object")


def _require_list(value: Any, ctx: str) -> None:
    _require(isinstance(value, list), f"{ctx}: expected array")


def _require_str(value: Any, ctx: str) -> None:
    _require(isinstance(value, str), f"{ctx}: expected string")


def _require_number(value: Any, ctx: str, minimum: float | None = None) -> None:
    _require(
        isinstance(value, (int, float)) and not isinstance(value, bool),
        f"{ctx}: expected number",
    )
    if minimum is not None:
        _require(value >= minimum, f"{ctx}: must be >= {minimum}")


def _require_nullable_number(value: Any, ctx: str) -> None:
    if value is None:
        return
    _require_number(value, ctx)


def _require_keys(obj: dict, keys: list[str], ctx: str) -> None:
    for k in keys:
        _require(k in obj, f"{ctx}: missing required key '{k}'")


def _require_iso_utc(value: Any, ctx: str) -> None:
    _require_str(value, ctx)
    _require(ISO_UTC_RE.match(value) is not None, f"{ctx}: invalid ISO-8601 UTC timestamp")


def _require_date(value: Any, ctx: str) -> None:
    _require_str(value, ctx)
    _require(DATE_RE.match(value) is not None, f"{ctx}: invalid YYYY-MM-DD date")


_CHAIN_ROW_KEYS = [
    "date", "chain", "name", "tvl_usd", "delta_1d_usd", "delta_7d_usd",
    "change_1d_pct", "change_7d_pct", "dominance_pct", "updated_at",
]

_PROTOCOL_ROW_KEYS = [
    "date", "protocol", "name", "category", "primary_chain", "chains",
    "tvl_usd", "delta_1d_usd", "delta_7d_usd", "change_1d_pct",
    "change_7d_pct", "dominance_pct", "updated_at",
]


def validate_chains_payload(payload: dict) -> None:
    _require_dict(payload, "chains")
    _require_keys(payload, ["updated_at", "date", "total_defi_tvl_usd", "count", "chains"], "chains")
    _require_iso_utc(payload["updated_at"], "chains.updated_at")
    _require_date(payload["date"], "chains.date")
    _require_number(payload["total_defi_tvl_usd"], "chains.total_defi_tvl_usd", 0)
    _require(
        isinstance(payload["count"], int) and not isinstance(payload["count"], bool),
        "chains.count: expected integer",
    )
    _require_list(payload["chains"], "chains.chains")
    _require(len(payload["chains"]) == payload["count"], "chains.count: mismatch")

    for i, row in enumerate(payload["chains"]):
        ctx = f"chains.chains[{i}]"
        _require_dict(row, ctx)
        _require_keys(row, _CHAIN_ROW_KEYS, ctx)
        _require_date(row["date"], f"{ctx}.date")
        _require_str(row["chain"], f"{ctx}.chain")
        _require_str(row["name"], f"{ctx}.name")
        _require_number(row["tvl_usd"], f"{ctx}.tvl_usd", 0)
        _require_nullable_number(row["delta_1d_usd"], f"{ctx}.delta_1d_usd")
        _require_nullable_number(row["delta_7d_usd"], f"{ctx}.delta_7d_usd")
        _require_nullable_number(row["change_1d_pct"], f"{ctx}.change_1d_pct")
        _require_nullable_number(row["change_7d_pct"], f"{ctx}.change_7d_pct")
        _require_number(row["dominance_pct"], f"{ctx}.dominance_pct")
        _require_iso_utc(row["updated_at"], f"{ctx}.updated_at")


def validate_protocols_payload(payload: dict) -> None:
    _require_dict(payload, "protocols")
    _require_keys(payload, ["updated_at", "date", "count", "protocols"], "protocols")
    _require_iso_utc(payload["updated_at"], "protocols.updated_at")
    _require_date(payload["date"], "protocols.date")
    _require(
        isinstance(payload["count"], int) and not isinstance(payload["count"], bool),
        "protocols.count: expected integer",
    )
    _require_list(payload["protocols"], "protocols.protocols")
    _require(len(payload["protocols"]) == payload["count"], "protocols.count: mismatch")

    for i, row in enumerate(payload["protocols"]):
        ctx = f"protocols.protocols[{i}]"
        _require_dict(row, ctx)
        _require_keys(row, _PROTOCOL_ROW_KEYS, ctx)
        _require_date(row["date"], f"{ctx}.date")
        _require_str(row["protocol"], f"{ctx}.protocol")
        _require_str(row["name"], f"{ctx}.name")
        _require_str(row["category"], f"{ctx}.category")
        _require_str(row["primary_chain"], f"{ctx}.primary_chain")
        _require_list(row["chains"], f"{ctx}.chains")
        for j, item in enumerate(row["chains"]):
            _require_str(item, f"{ctx}.chains[{j}]")
        _require_number(row["tvl_usd"], f"{ctx}.tvl_usd", 0)
        _require_nullable_number(row["delta_1d_usd"], f"{ctx}.delta_1d_usd")
        _require_nullable_number(row["delta_7d_usd"], f"{ctx}.delta_7d_usd")
        _require_nullable_number(row["change_1d_pct"], f"{ctx}.change_1d_pct")
        _require_nullable_number(row["change_7d_pct"], f"{ctx}.change_7d_pct")
        _require_number(row["dominance_pct"], f"{ctx}.dominance_pct")
        _require_iso_utc(row["updated_at"], f"{ctx}.updated_at")


_SUMMARY_LIST_KEYS = [
    "top_inflows_1d_chains", "top_outflows_1d_chains",
    "top_inflows_7d_chains", "top_outflows_7d_chains",
    "top_inflows_1d_protocols", "top_outflows_1d_protocols",
    "top_inflows_7d_protocols", "top_outflows_7d_protocols",
]


def validate_summary_payload(payload: dict) -> None:
    _require_dict(payload, "summary")
    _require_keys(
        payload,
        ["updated_at", "date", "total_defi_tvl_usd", *_SUMMARY_LIST_KEYS, "category_breakdown"],
        "summary",
    )
    _require_iso_utc(payload["updated_at"], "summary.updated_at")
    _require_date(payload["date"], "summary.date")
    _require_number(payload["total_defi_tvl_usd"], "summary.total_defi_tvl_usd", 0)

    for key in _SUMMARY_LIST_KEYS:
        _require_list(payload[key], f"summary.{key}")

    _require_list(payload["category_breakdown"], "summary.category_breakdown")
    for i, row in enumerate(payload["category_breakdown"]):
        ctx = f"summary.category_breakdown[{i}]"
        _require_dict(row, ctx)
        _require_keys(row, ["category", "tvl_usd", "dominance_pct", "change_1d_pct"], ctx)
        _require_str(row["category"], f"{ctx}.category")
        _require_number(row["tvl_usd"], f"{ctx}.tvl_usd", 0)
        _require_number(row["dominance_pct"], f"{ctx}.dominance_pct")
        _require_nullable_number(row["change_1d_pct"], f"{ctx}.change_1d_pct")