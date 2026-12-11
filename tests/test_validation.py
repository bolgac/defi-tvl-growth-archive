"""Tests for strict payload validation (unittest)."""

from __future__ import annotations

import unittest

from src.defi_tvl_archive.validation import (
    ValidationError,
    validate_chains_payload,
    validate_protocols_payload,
    validate_summary_payload,
)


def _valid_chain_row() -> dict:
    return {
        "date": "2024-01-15",
        "chain": "ethereum",
        "name": "Ethereum",
        "tvl_usd": 1000.0,
        "delta_1d_usd": None,
        "delta_7d_usd": None,
        "change_1d_pct": None,
        "change_7d_pct": None,
        "dominance_pct": 100.0,
        "updated_at": "2024-01-15T12:00:00Z",
    }


class TestChainsValidation(unittest.TestCase):
    def test_valid_payload(self) -> None:
        validate_chains_payload(
            {
                "updated_at": "2024-01-15T12:00:00Z",
                "date": "2024-01-15",
                "total_defi_tvl_usd": 1000.0,
                "count": 1,
                "chains": [_valid_chain_row()],
            }
        )

    def test_count_mismatch(self) -> None:
        with self.assertRaises(ValidationError):
            validate_chains_payload(
                {
                    "updated_at": "2024-01-15T12:00:00Z",
                    "date": "2024-01-15",
                    "total_defi_tvl_usd": 1000.0,
                    "count": 5,
                    "chains": [],
                }
            )

    def test_invalid_updated_at_format(self) -> None:
        with self.assertRaises(ValidationError):
            validate_chains_payload(
                {
                    "updated_at": "2024-01-15 12:00:00",
                    "date": "2024-01-15",
                    "total_defi_tvl_usd": 0,
                    "count": 0,
                    "chains": [],
                }
            )

    def test_negative_tvl_rejected(self) -> None:
        bad = _valid_chain_row()
        bad["tvl_usd"] = -1.0
        with self.assertRaises(ValidationError):
            validate_chains_payload(
                {
                    "updated_at": "2024-01-15T12:00:00Z",
                    "date": "2024-01-15",
                    "total_defi_tvl_usd": 1000.0,
                    "count": 1,
                    "chains": [bad],
                }
            )


class TestProtocolsValidation(unittest.TestCase):
    def test_valid_payload(self) -> None:
        validate_protocols_payload(
            {
                "updated_at": "2024-01-15T12:00:00Z",
                "date": "2024-01-15",
                "count": 1,
                "protocols": [
                    {
                        "date": "2024-01-15",
                        "protocol": "aave",
                        "name": "Aave",
                        "category": "Lending",
                        "primary_chain": "multi-chain",
                        "chains": ["ethereum", "polygon"],
                        "tvl_usd": 500.0,
                        "delta_1d_usd": 1.0,
                        "delta_7d_usd": None,
                        "change_1d_pct": 0.2,
                        "change_7d_pct": None,
                        "dominance_pct": 50.0,
                        "updated_at": "2024-01-15T12:00:00Z",
                    }
                ],
            }
        )


class TestSummaryValidation(unittest.TestCase):
    def _valid_summary(self) -> dict:
        return {
            "updated_at": "2024-01-15T12:00:00Z",
            "date": "2024-01-15",
            "total_defi_tvl_usd": 0.0,
            "top_inflows_1d_chains": [],
            "top_outflows_1d_chains": [],
            "top_inflows_7d_chains": [],
            "top_outflows_7d_chains": [],
            "top_inflows_1d_protocols": [],
            "top_outflows_1d_protocols": [],
            "top_inflows_7d_protocols": [],
            "top_outflows_7d_protocols": [],
            "category_breakdown": [],
        }

    def test_valid_payload(self) -> None:
        validate_summary_payload(self._valid_summary())

    def test_missing_key_rejected(self) -> None:
        payload = self._valid_summary()
        del payload["top_inflows_1d_chains"]
        with self.assertRaises(ValidationError):
            validate_summary_payload(payload)


if __name__ == "__main__":
    unittest.main()