"""Tests for the collector, analytics, and Decimal math (unittest)."""

from __future__ import annotations

import time
import unittest
from decimal import Decimal

from src.defi_tvl_archive.analytics import (
    compute_chain_metrics,
    compute_protocol_metrics,
    compute_total_tvl,
    slugify,
)


class TestSlugify(unittest.TestCase):
    def test_common_chains(self) -> None:
        self.assertEqual(slugify("Ethereum"), "ethereum")
        self.assertEqual(slugify("BSC"), "bsc")
        self.assertEqual(slugify("Polygon zkEVM"), "polygon-zkevm")
        self.assertEqual(slugify("  Optimism  "), "optimism")


class TestComputeTotalTvl(unittest.TestCase):
    def test_ignores_nulls_and_negatives(self) -> None:
        raw = [
            {"name": "Ethereum", "tvl": 100.5},
            {"name": "Solana", "tvl": 50.25},
            {"name": "Broken", "tvl": None},
            {"name": "Negative", "tvl": -5},
        ]
        self.assertEqual(compute_total_tvl(raw), Decimal("150.75"))


class TestComputeChainMetrics(unittest.TestCase):
    def test_with_recent_history(self) -> None:
        now = int(time.time())
        day = 86400
        raw = [{"name": "Ethereum", "tvl": 1000.0}]
        hist = [
            {"date": now - 8 * day, "tvl": 800.0},
            {"date": now - 7 * day, "tvl": 850.0},
            {"date": now - 1 * day, "tvl": 950.0},
        ]
        total = Decimal("1000")
        rows = compute_chain_metrics(raw, {"Ethereum": hist}, {"Ethereum"}, total)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row.chain, "ethereum")
        self.assertEqual(row.tvl_usd, Decimal("1000.00"))
        self.assertEqual(row.delta_1d_usd, Decimal("50.00"))
        self.assertEqual(row.delta_7d_usd, Decimal("150.00"))
        self.assertEqual(row.dominance_pct, Decimal("100.000000"))

    def test_skips_untracked(self) -> None:
        raw = [
            {"name": "Ethereum", "tvl": 100.0},
            {"name": "Dogechain", "tvl": 5.0},
        ]
        rows = compute_chain_metrics(raw, {}, {"Ethereum"}, Decimal("100"))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].chain, "ethereum")


class TestComputeProtocolMetrics(unittest.TestCase):
    def test_filters_cex_and_zero_tvl(self) -> None:
        raw = [
            {
                "slug": "aave",
                "name": "Aave",
                "category": "Lending",
                "tvl": 500.0,
                "chains": ["Ethereum", "Polygon"],
                "change_1d": 2.0,
                "change_7d": -3.0,
            },
            {"slug": "cex-1", "name": "CEX", "category": "CEX", "tvl": 999.0, "chains": ["Ethereum"]},
            {"slug": "zero", "name": "Zero", "category": "DEX", "tvl": 0.0, "chains": ["Ethereum"]},
        ]
        total = Decimal("1000")
        rows = compute_protocol_metrics(raw, total, top_n=10)
        self.assertEqual([r.protocol for r in rows], ["aave"])
        self.assertEqual(rows[0].primary_chain, "multi-chain")
        self.assertEqual(rows[0].category, "Lending")
        self.assertEqual(rows[0].tvl_usd, Decimal("500.00"))
        # delta_1d = 500 * 2 / (100 + 2)
        self.assertEqual(rows[0].delta_1d_usd, Decimal("9.80"))

    def test_derives_usd_delta(self) -> None:
        raw = [
            {
                "slug": "lido",
                "name": "Lido",
                "category": "Liquid Staking",
                "tvl": 100.0,
                "chains": ["Ethereum"],
                "change_1d": 10.0,
            }
        ]
        rows = compute_protocol_metrics(raw, Decimal("100"), top_n=5)
        # 100 * 10 / 110 ≈ 9.0909 → 9.09
        self.assertEqual(rows[0].delta_1d_usd, Decimal("9.09"))
        self.assertIsNone(rows[0].delta_7d_usd)
        self.assertEqual(rows[0].primary_chain, "ethereum")

    def test_respects_top_n(self) -> None:
        raw = [
            {"slug": f"p{i}", "name": f"P{i}", "category": "DEX",
             "tvl": float(100 - i), "chains": ["Ethereum"]}
            for i in range(10)
        ]
        rows = compute_protocol_metrics(raw, Decimal("1000"), top_n=3)
        self.assertEqual([r.protocol for r in rows], ["p0", "p1", "p2"])


if __name__ == "__main__":
    unittest.main()