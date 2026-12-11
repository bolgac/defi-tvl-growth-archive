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
