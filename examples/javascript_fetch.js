const BASE = "https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data";

const res = await fetch(`${BASE}/summary.json`);
const summary = await res.json();

console.log(`24h chain inflows (top 5):`);
for (const row of summary.top_inflows_1d_chains.slice(0, 5)) {
  console.log(
    `  ${row.name.padEnd(12)} +$${row.delta_1d_usd.toLocaleString()}  (${row.change_1d_pct.toFixed(2)}%)`
  );
}