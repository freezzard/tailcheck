"""TailCheck: a Solana token due-diligence agent.

Input: a Solana token mint address. Output: a short memo in which every
figure carries the endpoint it came from, plus rule-based risk flags.
No trading, no fund movement, read-only. Data by CoinGecko API.
"""
from . import client

NETWORK = "solana"


def _attrs(payload):
    data = payload.get("data") or {}
    return data.get("attributes") or {}


def _num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def fmt_usd(v):
    if v is None:
        return "n/a"
    if v >= 1_000_000:
        return f"${v/1_000_000:.2f}M"
    if v >= 1_000:
        return f"${v/1_000:.1f}K"
    if v >= 1:
        return f"${v:.2f}"
    if v > 0:
        if v >= 0.0001:
            return f"${v:.6g}"
        frac = f"{v:.18f}".split(".")[1]
        i = 0
        while i < len(frac) and frac[i] == "0":
            i += 1
        sig = frac[i:i + 6].rstrip("0")
        return f"$0.{frac[:i]}{sig}"
    return "$0"


def authority(value):
    """Normalize an authority field: GeckoTerminal answers the string
    'no' when there is no authority; the Pro API returns an address or
    null. Only a real address counts as a live authority."""
    if value is None:
        return None
    text = str(value).strip()
    if text.lower() in ("", "no", "none", "null", "false"):
        return None
    return text


def holder_stats(holders):
    """(top1_pct, top10_pct) from a top_holders payload, else (None, None).
    The Pro API returns a holders list with per-holder percentages; some
    response shapes instead carry a distribution_percentage summary."""
    attrs = (holders.get("data") or {}).get("attributes") or {}
    dist = attrs.get("distribution_percentage") or {}
    top10 = _num(dist.get("top_10"))
    if top10 is not None:
        return _num(dist.get("top_1")), top10
    pcts = []
    for h in attrs.get("holders") or []:
        p = _num(h.get("percentage"))
        if p is not None:
            pcts.append(p)
    if not pcts:
        return None, None
    pcts.sort(reverse=True)
    return pcts[0], sum(pcts[:10])


def risk_flags(info, holders, pools):
    """Deterministic, explainable rules. Each flag states its evidence."""
    flags = []
    a = _attrs(info)
    mint_auth = authority(a.get("mint_authority"))
    freeze_auth = authority(a.get("freeze_authority"))
    if mint_auth:
        flags.append(("HIGH", f"Mint authority is live ({mint_auth}); supply can be inflated."))
    if freeze_auth:
        flags.append(("HIGH", f"Freeze authority is live ({freeze_auth}); holder balances can be frozen."))
    top1, top10 = holder_stats(holders)
    if top10 is not None and top10 >= 50:
        flags.append(("MEDIUM", f"Top 10 holders control {top10:.1f}% of supply."))
    if top1 is not None and top1 >= 25:
        flags.append(("MEDIUM", f"Largest single holder controls {top1:.1f}% of supply."))
    pool_list = pools.get("data") or []
    total_liq = 0.0
    for p in pool_list:
        total_liq += _num((p.get("attributes") or {}).get("reserve_in_usd")) or 0.0
    if pool_list and total_liq < 50_000:
        flags.append(("MEDIUM", f"Total visible pool liquidity is thin ({fmt_usd(total_liq)} across {len(pool_list)} pools)."))
    if not flags:
        flags.append(("LOW", "No mint/freeze authority, concentration, or liquidity red flags triggered by the rule set."))
    return flags, total_liq


def build_memo(address, network=NETWORK):
    info, info_url = client.token_info(network, address)
    market, market_url = client.token_data(network, address)
    try:
        holders, holders_url = client.token_top_holders(network, address)
    except Exception:
        holders, holders_url = {"data": {"attributes": {}}}, "unavailable"
    try:
        pools, pools_url = client.token_pools(network, address)
    except Exception:
        pools, pools_url = {"data": []}, "unavailable"

    ia, ma = _attrs(info), _attrs(market)
    flags, total_liq = risk_flags(info, holders, pools)
    top1, top10 = holder_stats(holders)
    if holders_url == "unavailable":
        dist_line = "not available on the free API tier"
    elif top10 is not None:
        dist_line = f"top holder {top1:.1f}%, top 10 combined {top10:.1f}%"
    else:
        dist_line = "see source"
    name = ia.get("name") or ma.get("name") or address
    symbol = ia.get("symbol") or ma.get("symbol") or "?"
    lines = [
        f"# Due-diligence memo: {name} ({symbol})",
        "",
        f"Solana mint: `{address}`",
        "",
        "## Market snapshot",
        f"- Price: {fmt_usd(_num(ma.get('price_usd')))} ([source]({market_url}))",
        f"- Market cap: {fmt_usd(_num(ma.get('market_cap_usd')))} ([source]({market_url}))",
        f"- FDV: {fmt_usd(_num(ma.get('fdv_usd')))} ([source]({market_url}))",
        f"- 24h volume: {fmt_usd(_num((ma.get('volume_usd') or {}).get('h24')))} ([source]({market_url}))",
        f"- Total visible pool liquidity: {fmt_usd(total_liq)} ([source]({pools_url}))",
        "",
        "## Token facts",
        f"- Decimals: {ia.get('decimals', 'n/a')} ([source]({info_url}))",
        f"- Mint authority: {authority(ia.get('mint_authority')) or 'none'} ([source]({info_url}))",
        f"- Freeze authority: {authority(ia.get('freeze_authority')) or 'none'} ([source]({info_url}))",
        f"- Holder distribution: {dist_line} ([source]({holders_url}))",
        "",
        "## Risk flags (rule-based, evidence attached)",
    ]
    for level, text in flags:
        lines.append(f"- [{level}] {text}")
    lines += ["", "_Data by CoinGecko API. Read-only research memo; not financial advice._", ""]
    return "\n".join(lines)
