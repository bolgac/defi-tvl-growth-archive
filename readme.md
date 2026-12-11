<h1 align="center">DeFi TVL &amp; Protocol Growth Archive</h1>

<p align="center">
  <strong>Open, normalized historical snapshots of DeFi total value locked (TVL) across chains and protocols — collected from DefiLlama's free public APIs.</strong><br/>
  Deterministic JSON / minified JSON / CSV datasets for <strong>12 major chains</strong> (Ethereum, Solana, Arbitrum, Base, Sui, BSC, Avalanche, Polygon, Optimism, Tron, Hyperliquid, Aptos) and the <strong>top 100 protocols by TVL</strong> — refreshed hourly, plus a <em>self-contained</em> zero-dependency CLI you can run yourself.
</p>

<p align="center">
  <a href="https://github.com/bolgac/defi-tvl-growth-archive/stargazers">
    <img alt="GitHub Stars" src="https://img.shields.io/github/stars/bolgac/defi-tvl-growth-archive?style=for-the-badge&logo=github">
  </a>
  <a href="https://github.com/bolgac/defi-tvl-growth-archive/commits/main">
    <img alt="Last Commit" src="https://img.shields.io/github/last-commit/bolgac/defi-tvl-growth-archive?style=for-the-badge&logo=git">
  </a>
  <img alt="Automated Sync" src="https://img.shields.io/badge/sync-hourly%20automated-brightgreen?style=for-the-badge&logo=githubactions">
  <img alt="Zero Runtime Dependencies" src="https://img.shields.io/badge/runtime%20deps-zero-blueviolet?style=for-the-badge&logo=python">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-blue?style=for-the-badge&logo=python">
  <img alt="Schema Version" src="https://img.shields.io/badge/schema-v1.0.0-informational?style=for-the-badge">
  <a href="./LICENSE">
    <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue?style=for-the-badge">
  </a>
</p>

<p align="center">
  <a href="#-why-this-project-exists">Why This Exists</a> ·
  <a href="#-three-layer-coverage">Coverage</a> ·
  <a href="#-datasets">Datasets</a> ·
  <a href="#-schema">Schema</a> ·
  <a href="#-quickstart">Quickstart</a> ·
  <a href="#-standalone-cli">Standalone CLI</a> ·
  <a href="#-support--donations">Donate</a> ·
  <a href="#-contributing">Contributing</a>
</p>

---

## ✨ Why This Project Exists

DeFi TVL is one of the most-watched growth metrics in the industry — yet the raw numbers are **fragmented, inconsistent, and manually aggregated** across every chain and protocol in existence. If you want to answer something as simple as *"which chain absorbed the most net capital over the past 24 hours?"* or *"what is Aave's share of global DeFi TVL?"*, you end up:

- Calling multiple endpoints with different shapes and rounding behaviors.
- Re-deriving **1d / 7d USD deltas** from percentage changes (`delta = tvl × pct / (100 + pct)`), a step where floating-point errors creep in silently.
- Recomputing **dominance** against a global total that must be pulled separately.
- Hand-rolling CSV exports and normalization code that drifts over time.

This repository publishes an **automated, diff-tracked archive** that solves all of the above once, so you can just download a file:

- **Consistent**: every decimal value is normalized with `Decimal` + `ROUND_HALF_UP`. Percentages are 6 dp; USD values are 2 dp. Deterministic byte-for-byte across runs.
- **Three-layer coverage**: **chains**, **protocols**, and a **capital-rotation summary** — all derived from one snapshot, all cross-consistent.
- **Broad yet focused**: **12 major chains** and the **top 100 protocols** by TVL. Configurable via the CLI.
- **Historical delta semantics**: `delta_1d_usd` and `delta_7d_usd` are *true net USD inflows/outflows*, not just percentages — computed from DefiLlama's per-chain historical time series.
- **Self-contained**: includes a zero-dependency CLI (`defi-tvl-sync`) using only the Python standard library so you can refresh your own copy in one command.

---

## 🔄 Three-Layer Coverage

The published datasets are maintained by an automated pipeline that queries DefiLlama's public TVL endpoints. Each layer answers a distinct research question:

- **`chains`** — *"How is capital distributed across the major L1s/L2s?"* Per-chain TVL with 1d/7d deltas and global dominance.
- **`protocols`** — *"Which protocols dominate, and by category?"* Top-100 protocols by TVL with category, chain footprint, and deltas.
- **`summary`** — *"Where did the money go this week?"* Pre-computed top inflows/outflows per chain and per protocol (1d and 7d), plus per-category aggregate breakdown.

Every layer is **derived from the same collection pass** — so a chain total in `summary.category_breakdown` reconciles exactly with the corresponding values in `chains.json` and `protocols.json`.

**Cadence:** hourly by default (`SCHEDULER_INTERVAL_MINUTES=60`, configurable in the private server worker). The public CLI (`defi-tvl-sync`) produces the same datasets on demand.

### Data Sources (DefiLlama)

| Layer | Endpoint | Purpose |
| :--- | :--- | :--- |
| Chains (spot) | `GET https://api.llama.fi/v2/chains` | Current TVL across all chains; used for dominance denominator. |
| Chain history | `GET https://api.llama.fi/v2/historicalChainTvl/{chain}` | Daily historical TVL per chain; used to compute true 1d/7d USD deltas. |
| Protocols | `GET https://api.llama.fi/protocols` | Protocol TVL, category, chain breakdown, `change_1d`, `change_7d`. |

No API key required. No rate limiting in practice for this cadence. Standard-library `urllib.request` with configurable timeouts and a descriptive `User-Agent`.

### Tracked Chains

Each snapshot of `chains.json` contains **12 rows**, one per configured chain:

| Asset | JSON `chain` slug | Data available |
| :--- | :--- | :--- |
| Ethereum | `ethereum` | TVL, 1d/7d USD deltas, 1d/7d %, dominance % |
| Solana | `solana` | same |
| Arbitrum | `arbitrum` | same |
| Base | `base` | same |
| Sui | `sui` | same |
| BSC | `bsc` | same |
| Avalanche | `avalanche` | same |
| Polygon | `polygon` | same |
| Optimism | `optimism` | same |
| Tron | `tron` | same |
| Hyperliquid | `hyperliquid` | same |
| Aptos | `aptos` | same |

> The **`total_defi_tvl_usd`** top-level field is the sum of TVL across **all chains returned by DefiLlama**, not just the 12 tracked ones — so `dominance_pct` always reflects the true global market share.

### Protocol Filtering

`protocols.json` contains the **top 100 protocols by TVL** (configurable via `--top-protocols` or `TOP_PROTOCOLS`), after excluding:

- `CEX` category (centralized exchanges — not DeFi).
- `Chain` category (chain-level placeholders — duplicated in `chains.json`).
- Rows with `tvl ≤ 0`.
- Rows missing a `slug`.

Every remaining row is tagged with a normalized `category` (e.g. `Lending`, `Liquid Staking`, `DEX`, `Restaking`, `Bridge`, `CDP`, `Yield`) and a `primary_chain` slug — set to `multi-chain` if the protocol is active on two or more chains.

---

## 📦 Datasets

### Direct Endpoints

| File | Format | Raw URL | Best For |
| :--- | :--- | :--- | :--- |
| `data/chains.json` | Pretty JSON | [`raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/chains.json`](https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/chains.json) | Humans, inspection, diffing |
| `data/chains.min.json` | Minified JSON | [`…/data/chains.min.json`](https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/chains.min.json) | Fast downloads, lightweight clients |
| `data/chains.csv` | CSV | [`…/data/chains.csv`](https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/chains.csv) | Spreadsheets, pandas, SQL/BI import |
| `data/protocols.json` | Pretty JSON | [`…/data/protocols.json`](https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/protocols.json) | Humans, inspection, diffing |
| `data/protocols.min.json` | Minified JSON | [`…/data/protocols.min.json`](https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/protocols.min.json) | Fast downloads, lightweight clients |
| `data/protocols.csv` | CSV | [`…/data/protocols.csv`](https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/protocols.csv) | Spreadsheets, pandas, SQL/BI import |
| `data/summary.json` | Pretty JSON | [`…/data/summary.json`](https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/summary.json) | Capital rotation digest |
| `data/summary.min.json` | Minified JSON | [`…/data/summary.min.json`](https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/summary.min.json) | Fast downloads |
| `schema/chains.schema.json` | JSON Schema (2020-12) | [`…/schema/chains.schema.json`](https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/schema/chains.schema.json) | Validation, type checking |
| `schema/protocols.schema.json` | JSON Schema (2020-12) | [`…/schema/protocols.schema.json`](https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/schema/protocols.schema.json) | Validation, type checking |
| `schema/summary.schema.json` | JSON Schema (2020-12) | [`…/schema/summary.schema.json`](https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/schema/summary.schema.json) | Validation, type checking |

### What's in Each File

- **`chains.json`** — 12 chain rows + global `total_defi_tvl_usd` denominator.
- **`protocols.json`** — up to 100 protocol rows, sorted by TVL descending.
- **`summary.json`** — 8 ranked top-10 lists (chains/protocols × 1d/7d × inflows/outflows) + category breakdown.

---

## 📐 Schema

The schema version is declared on every envelope as `schema_version: "1.0.0"` — independent of the package version (`pyproject.toml` → `0.1.0`).

### `chains.json` — Envelope

```json
{
  "updated_at": "2026-12-05T20:00:00Z",
  "date": "2026-12-05",
  "total_defi_tvl_usd": 201345678901.23,
  "count": 12,
  "chains": [
    /* ... */
  ]
}
```

| Field | Type | Nullable | Description | Example |
| :--- | :--- | :--- | :--- | :--- |
| `updated_at` | ISO-8601 UTC string (ends in `Z`) | no | Snapshot timestamp | `"2026-12-05T20:00:00Z"` |
| `date` | `YYYY-MM-DD` (UTC) | no | Snapshot day | `"2026-12-05"` |
| `total_defi_tvl_usd` | number ≥ 0 | no | Global DeFi TVL across **all** DefiLlama chains | `201345678901.23` |
| `count` | integer ≥ 0 | no | Number of tracked chains (always equals `len(chains)`) | `12` |
| `chains[]` | array of chain rows | no | See below | — |

### `chains.json` — Chain Row

| Field | Type | Nullable | Description | Example |
| :--- | :--- | :--- | :--- | :--- |
| `date` | `YYYY-MM-DD` | no | Snapshot day | `"2026-12-05"` |
| `chain` | string (slug) | no | Normalized chain slug | `"ethereum"` |
| `name` | string | no | Display name | `"Ethereum"` |
| `tvl_usd` | number ≥ 0 | no | Current TVL in USD (2 dp) | `65432109876.54` |
| `delta_1d_usd` | number \| null | yes | 24h net capital flow (2 dp) | `-1234567890.12` |
| `delta_7d_usd` | number \| null | yes | 7d net capital flow (2 dp) | `5012345678.90` |
| `change_1d_pct` | number \| null | yes | 24h % change (6 dp) | `-1.852340` |
| `change_7d_pct` | number \| null | yes | 7d % change (6 dp) | `8.147820` |
| `dominance_pct` | number ≥ 0 | no | % share of `total_defi_tvl_usd` (6 dp) | `32.504213` |
| `updated_at` | ISO-8601 UTC string | no | Row timestamp | `"2026-12-05T20:00:00Z"` |

### `protocols.json` — Envelope & Row

Envelope:

```json
{
  "updated_at": "2026-12-05T20:00:00Z",
  "date": "2026-12-05",
  "count": 100,
  "protocols": [
    /* ... */
  ]
}
```

| Field | Type | Nullable | Description | Example |
| :--- | :--- | :--- | :--- | :--- |
| `date` | `YYYY-MM-DD` | no | Snapshot day | `"2026-12-05"` |
| `protocol` | string (slug) | no | Normalized protocol slug | `"aave"` |
| `name` | string | no | Display name | `"Aave"` |
| `category` | string | no | Normalized category | `"Lending"` |
| `primary_chain` | string (slug) | no | Primary chain slug, or `"multi-chain"` | `"multi-chain"` |
| `chains` | array of slugs (JSON) / `\|`-joined (CSV) | no | Active chain slugs | `["ethereum", "polygon", "arbitrum"]` |
| `tvl_usd` | number ≥ 0 | no | Protocol TVL in USD (2 dp) | `12345678901.23` |
| `delta_1d_usd` | number \| null | yes | Derived 24h USD delta (2 dp) | `-45012345.67` |
| `delta_7d_usd` | number \| null | yes | Derived 7d USD delta (2 dp) | `190456789.01` |
| `change_1d_pct` | number \| null | yes | 24h % change (6 dp) | `-0.362400` |
| `change_7d_pct` | number \| null | yes | 7d % change (6 dp) | `1.567200` |
| `dominance_pct` | number ≥ 0 | no | % share of `total_defi_tvl_usd` (6 dp) | `6.134800` |
| `updated_at` | ISO-8601 UTC string | no | Row timestamp | `"2026-12-05T20:00:00Z"` |

### `summary.json` — Capital Rotation Digest

Envelope:

```json
{
  "updated_at": "2026-12-05T20:00:00Z",
  "date": "2026-12-05",
  "total_defi_tvl_usd": 201345678901.23,
  "top_inflows_1d_chains":      [ /* top-10 ranked */ ],
  "top_outflows_1d_chains":     [ /* top-10 ranked */ ],
  "top_inflows_7d_chains":      [ /* top-10 ranked */ ],
  "top_outflows_7d_chains":     [ /* top-10 ranked */ ],
  "top_inflows_1d_protocols":   [ /* top-10 ranked */ ],
  "top_outflows_1d_protocols":  [ /* top-10 ranked */ ],
  "top_inflows_7d_protocols":   [ /* top-10 ranked */ ],
  "top_outflows_7d_protocols":  [ /* top-10 ranked */ ],
  "category_breakdown":         [ /* per-category aggregate */ ]
}
```

Top-10 lists contain **full chain rows** (chains) or **full protocol rows** (protocols), filtered to strictly positive (`inflows`) or strictly negative (`outflows`) deltas on the relevant metric, sorted by magnitude descending.

`category_breakdown[]` fields:

| Field | Type | Nullable | Description |
| :--- | :--- | :--- | :--- |
| `category` | string | no | Normalized category |
| `tvl_usd` | number ≥ 0 | no | Aggregate TVL across protocols in this category |
| `dominance_pct` | number ≥ 0 | no | % share of `total_defi_tvl_usd` |
| `change_1d_pct` | number \| null | yes | Aggregate 1d % change (weighted by TVL) |

### Notes on Numbers

- **All decimal values in JSON are emitted as numbers** (not strings) — this dataset is intended for broad consumption (spreadsheets, JS, pandas). If you need *exact* precision, read the raw values from the CSV (which are strings) and re-parse with `Decimal` / `BigInt`.
- **`null`** in JSON is emitted as an empty string (`""`) in CSV.
- **`delta_1d_usd` and `delta_7d_usd`** for chains are computed from DefiLlama's `/v2/historicalChainTvl/{chain}` series — the closest point *at or before* `today − 1d` / `today − 7d` is treated as the baseline. If the history is unavailable for a chain, both delta fields are `null`.
- **Protocol deltas** are derived from the raw `change_1d` / `change_7d` percentages via `delta = tvl × pct / (100 + pct)` — mathematically exact and free of floating-point drift.

### Example Record (`chains.json`)

```json
{
  "date": "2026-12-05",
  "chain": "ethereum",
  "name": "Ethereum",
  "tvl_usd": 65432109876.54,
  "delta_1d_usd": -1234567890.12,
  "delta_7d_usd": 5012345678.90,
  "change_1d_pct": -1.852340,
  "change_7d_pct": 8.147820,
  "dominance_pct": 32.504213,
  "updated_at": "2026-12-05T20:00:00Z"
}
```

### Example Record (`protocols.json`)

```json
{
  "date": "2026-12-05",
  "protocol": "aave",
  "name": "Aave",
  "category": "Lending",
  "primary_chain": "multi-chain",
  "chains": ["ethereum", "polygon", "arbitrum", "base", "optimism"],
  "tvl_usd": 12345678901.23,
  "delta_1d_usd": -45012345.67,
  "delta_7d_usd": 190456789.01,
  "change_1d_pct": -0.362400,
  "change_7d_pct": 1.567200,
  "dominance_pct": 6.134800,
  "updated_at": "2026-12-05T20:00:00Z"
}
```

---

## 🚀 Quickstart

### Python (standard library only)

```python
import json
import urllib.request

BASE = "https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data"

def load(name: str) -> dict:
    with urllib.request.urlopen(f"{BASE}/{name}.json", timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

chains = load("chains")
print(f"Global DeFi TVL: ${chains['total_defi_tvl_usd']:,.2f}")

for row in chains["chains"]:
    d1 = row["delta_1d_usd"]
    arrow = "▲" if (d1 or 0) > 0 else "▼"
    print(
        f"{arrow} {row['name']:12s} "
        f"TVL=${row['tvl_usd']:>18,.2f}  "
        f"1d={d1 if d1 is not None else 'n/a'}  "
        f"dominance={row['dominance_pct']:.2f}%"
    )
```

### JavaScript / Node.js 18+ (`fetch`)

```javascript
const BASE = "https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data";

const res = await fetch(`${BASE}/summary.json`);
const summary = await res.json();

console.log(`24h chain inflows (top 5):`);
for (const row of summary.top_inflows_1d_chains.slice(0, 5)) {
  console.log(
    `  ${row.name.padEnd(12)} +$${row.delta_1d_usd.toLocaleString()}  (${row.change_1d_pct.toFixed(2)}%)`
  );
}
```

### cURL + jq

**Top 5 chains by TVL:**

```bash
curl -sS https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/chains.json \
  | jq -r '
      .chains[:5][]
      | [.chain, .tvl_usd, .dominance_pct, .delta_1d_usd]
      | @tsv
    ' \
  | column -t -s $'\t'
```

Sample output:

```text
ethereum    65432109876.54  32.504213  -1234567890.12
solana      34210987654.32  16.992017   501234567.89
arbitrum    18012345678.90   8.946234   123456789.01
base        12045678901.23   5.982340   -34567890.12
bsc         10234567890.12   5.082109   5678901.23
```

**Top 10 protocol inflows over 24h:**

```bash
curl -sS https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/summary.json \
  | jq -r '
      .top_inflows_1d_protocols[]
      | [.protocol, .category, .delta_1d_usd, .change_1d_pct]
      | @tsv
    ' \
  | column -t -s $'\t'
```

**Filter protocols by category (`Lending`):**

```bash
curl -sS https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/protocols.json \
  | jq -r '
      .protocols[]
      | select(.category == "Lending")
      | [.protocol, .tvl_usd, .dominance_pct]
      | @tsv
    ' \
  | column -t -s $'\t'
```

**Category dominance breakdown:**

```bash
curl -sS https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/summary.json \
  | jq -r '
      .category_breakdown[]
      | [.category, .tvl_usd, .dominance_pct]
      | @tsv
    ' \
  | column -t -s $'\t'
```

**One-liner — total DeFi TVL and top mover:**

```bash
curl -sS https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/summary.json \
  | jq -r '"Global DeFi TVL: $\(.total_defi_tvl_usd) | Top 24h inflow: \(.top_inflows_1d_chains[0].name) +$\(.top_inflows_1d_chains[0].delta_1d_usd)"'
```

---

## 🛠️ Standalone CLI

This repository contains **no server, no database, no `.env`, and no scheduler** — just a self-contained CLI built with the Python standard library so you can fetch and normalize snapshots on your own machine or in CI.

```bash
git clone https://github.com/bolgac/defi-tvl-growth-archive.git
cd defi-tvl-growth-archive
python -m venv .venv
source .venv/bin/activate
pip install -e .

# Refresh datasets in data/ (defaults: 12 chains, top 100 protocols)
defi-tvl-sync

# Custom chain subset and top 50 protocols
defi-tvl-sync --chains Ethereum,Solana,Arbitrum --top-protocols 50 --output-dir data/

# Preview the payloads without touching disk
defi-tvl-sync --json | jq '.chains.total_defi_tvl_usd'
```

Without installing:

```bash
PYTHONPATH=src python -m defi_tvl_archive.sync --output-dir data/
```

### Query Datasets Locally or Remotely

`defi-tvl` reads from the bundled `data/` directory by default, or from a remote URL:

```bash
# Local queries
defi-tvl --entity chains --sort-by tvl_usd
defi-tvl --entity protocols --category lending --sort-by delta_1d_usd

# Remote queries (any base URL, e.g. GitHub raw)
defi-tvl --entity summary \
  --url https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data
```

Options:

| Flag | Applies to | Description |
| :--- | :--- | :--- |
| `--local` | `defi-tvl` | Read from bundled `data/` (default). |
| `--url BASE` | `defi-tvl` | Read from a remote base URL. |
| `--entity {chains,protocols,summary}` | `defi-tvl` | Required — which dataset to emit. |
| `--category NAME` | `defi-tvl` | Filter protocols by category (case-insensitive). |
| `--sort-by FIELD` | `defi-tvl` | Sort chain/protocol rows descending by `FIELD`. |
| `--chains A,B,C` | `defi-tvl-sync` | Chain display names. Defaults to 12-chain set. |
| `--top-protocols N` | `defi-tvl-sync` | Keep top N protocols by TVL (`0` = all). |
| `--output-dir DIR` | `defi-tvl-sync` | Where to write datasets (default `data/`). |
| `--json` | `defi-tvl-sync` | Emit all payloads to stdout instead of writing. |
| `--timeout SECONDS` | `defi-tvl-sync` | HTTP timeout (default `30`). |

### What a Refresh Produces

Each `defi-tvl-sync` run produces **8 files** in the output directory:

| File | Family |
| :--- | :--- |
| `chains.json` / `chains.min.json` / `chains.csv` | Chains |
| `protocols.json` / `protocols.min.json` / `protocols.csv` | Protocols |
| `summary.json` / `summary.min.json` | Summary |

Every payload is validated against its JSON Schema before being written. If a payload fails validation, the write is aborted — no partial or corrupt datasets ever land on disk.

### Historical Behavior

If a `/v2/historicalChainTvl/{chain}` call fails or times out, the CLI logs a warning and continues with the remaining chains rather than aborting the whole run. The affected chain simply gets `delta_1d_usd: null` and `delta_7d_usd: null` for that snapshot.

### Running Tests

Tests use the standard-library `unittest` module — no third-party test runner required:

```bash
pip install -e .
python -m unittest discover -s tests -v
```

Or without installing:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

---

## 💖 Support & Donations

This project is open-source under the MIT license and supported by community contributions. Donations help cover infrastructure, bandwidth, and maintenance.

- ⭐ **[GitHub Sponsors](https://github.com/sponsors/bolgac)** — recurring support
- ☕ **[Buy Me a Coffee](https://www.buymeacoffee.com/bolgac)**

### Crypto (multi-network)

| Network / Asset | Address |
| :--- | :--- |
| **BTC (Bitcoin)** | `3FiGD5moqSctBY93h11H3TvPncWLCe5up5` |
| **USDT / USDC — BEP20 (BSC)** | `0xac25c934e64a95ba38a5ca2c8ca149c8bf13eaa3` |
| **USDT / USDC — ERC20 (Ethereum)** | `0xac25c934e64a95ba38a5ca2c8ca149c8bf13eaa3` |
| **USDT — TRC20 (Tron)** | `T9zmkRHR49PKNgi2GvFReWzoX6mxvXwCwQ` |
| **SOL (Solana)** | `E5ap3b8C8hDi8rssmnoosMLer3nRefzaEJQYRW4LdkgE` |

> ⚠️ Always double-check the network before sending. Sending funds on an unsupported network can result in permanent loss.

Sponsors (with permission) may be listed in project updates or release notes.

---

## 🤝 Contributing

Found a data discrepancy, a chain missing from `chains.json`, or a protocol misclassified in `protocols.json`?

1. **[Open an Issue](https://github.com/bolgac/defi-tvl-growth-archive/issues/new)** including `timestamp`, `entity` (chain/protocol), `slug`, and observed vs. expected values.
2. **Or [open a PR](https://github.com/bolgac/defi-tvl-growth-archive/pulls)** with clean, tested changes that pass schema validation and unit tests.
3. For **new tracked chains**, **new category mappings**, or **schema changes**, please **[open an Issue](https://github.com/bolgac/defi-tvl-growth-archive/issues/new)** first so we can discuss the format and source stability before code is written.

All contributors are expected to follow the **[Contributor Covenant](https://www.contributor-covenant.org/)**.

---

## 📄 License

**[MIT](LICENSE)** © [bolgac](https://github.com/bolgac).  
Published datasets and code in this repository are available under the MIT License.

---

<p align="center">
  <sub>Built by <strong>ByteArch</strong> · bolgac</sub>
</p>