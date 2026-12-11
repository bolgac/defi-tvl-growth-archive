curl -sS https://raw.githubusercontent.com/bolgac/defi-tvl-growth-archive/main/data/chains.json \
  | jq -r '
      .chains[:5][]
      | [.chain, .tvl_usd, .dominance_pct, .delta_1d_usd]
      | @tsv
    ' \
  | column -t -s $'\t'