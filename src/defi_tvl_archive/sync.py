"""``defi-tvl-sync`` — fetch DefiLlama data and write datasets to disk."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from .analytics import (
    build_summary,
    compute_chain_metrics,
    compute_protocol_metrics,
    compute_total_tvl,
)
from .collector import DefiLlamaCollector, DefiLlamaError
from .exporter import (
    build_chains_payload,
    build_protocols_payload,
    export_chains,
    export_protocols,
    export_summary,
)
from .models import utc_now_iso

DEFAULT_CHAINS = (
    "Ethereum", "Solana", "Arbitrum", "Base", "Sui", "BSC",
    "Avalanche", "Polygon", "Optimism", "Tron", "Hyperliquid", "Aptos",
)

logger = logging.getLogger(__name__)


def _collect(
    collector: DefiLlamaCollector,
    chains: list[str],
    top_protocols: int | None,
):
    raw_chains = collector.fetch_chains()
    total_tvl = compute_total_tvl(raw_chains)

    historical: dict[str, list[dict]] = {}
    for chain in chains:
        try:
            historical[chain] = collector.fetch_historical_chain_tvl(chain)
        except DefiLlamaError as exc:
            logger.warning("historical fetch failed for %s: %s", chain, exc)
            historical[chain] = []

    raw_protocols = collector.fetch_protocols()

    chain_rows = compute_chain_metrics(raw_chains, historical, set(chains), total_tvl)
    protocol_rows = compute_protocol_metrics(raw_protocols, total_tvl, top_protocols)
    summary = build_summary(chain_rows, protocol_rows, total_tvl)
    return total_tvl, chain_rows, protocol_rows, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="defi-tvl-sync",
        description="Fetch, normalize, and export DeFi TVL datasets from DefiLlama.",
    )
    parser.add_argument(
        "--chains",
        default=",".join(DEFAULT_CHAINS),
        help="Comma-separated chain display names to track.",
    )
    parser.add_argument(
        "--top-protocols",
        type=int,
        default=100,
        help="Number of top protocols to include (0 = all).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data"),
        help="Directory to write datasets into (ignored with --json).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print all payloads as a single JSON document to stdout.",
    )
    parser.add_argument("--timeout", type=float, default=30.0, help="HTTP timeout in seconds.")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    chains = [c.strip() for c in args.chains.split(",") if c.strip()]
    if not chains:
        print("error: no chains configured", file=sys.stderr)
        return 2

    collector = DefiLlamaCollector(timeout=args.timeout)
    try:
        total_tvl, chain_rows, protocol_rows, summary = _collect(
            collector, chains, args.top_protocols if args.top_protocols > 0 else None
        )
    except DefiLlamaError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        updated = utc_now_iso()
        payload = {
            "chains": build_chains_payload(chain_rows, total_tvl, updated),
            "protocols": build_protocols_payload(protocol_rows, updated),
            "summary": summary,
        }
        json.dump(payload, sys.stdout, indent=2, sort_keys=True)
        sys.stdout.write("\n")
        return 0

    export_chains(chain_rows, total_tvl, args.output_dir)
    export_protocols(protocol_rows, args.output_dir)
    export_summary(summary, args.output_dir)
    print(
        f"wrote {len(chain_rows)} chains and {len(protocol_rows)} protocols "
        f"to {args.output_dir}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())