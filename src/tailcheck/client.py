"""CoinGecko / GeckoTerminal data client.

Every fetch returns (data, source_url) so the memo can link each figure
back to the exact endpoint it came from. Data by CoinGecko API.
"""
import os
import time
import urllib.request
import urllib.error
import json

PRO_BASE = os.environ.get("COINGECKO_PRO_BASE", "https://pro-api.coingecko.com/api/v3")
GT_BASE = os.environ.get("GECKOTERMINAL_BASE", "https://api.geckoterminal.com/api/v2")
API_KEY = os.environ.get("COINGECKO_API_KEY", "").strip()


def _get(url, headers=None):
    req = urllib.request.Request(url, headers={"accept": "application/json", **(headers or {})})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8")), url
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            raise
    raise RuntimeError("unreachable")


def onchain_base():
    """Pro onchain API when a key exists, else the free GeckoTerminal API.
    Both expose the same /onchain (GT: root) resource shapes for Solana."""
    if API_KEY:
        return PRO_BASE + "/onchain", {"x-cg-pro-api-key": API_KEY}
    return GT_BASE, {}


def token_info(network, address):
    base, headers = onchain_base()
    if API_KEY:
        return _get(f"{base}/networks/{network}/tokens/{address}/info", headers)
    return _get(f"{base}/networks/{network}/tokens/{address}/info", headers)


def token_top_holders(network, address):
    base, headers = onchain_base()
    return _get(f"{base}/networks/{network}/tokens/{address}/top_holders", headers)


def token_pools(network, address, page=1):
    base, headers = onchain_base()
    return _get(f"{base}/networks/{network}/tokens/{address}/pools?page={page}", headers)


def token_data(network, address):
    """Multi-endpoint bundle used for market figures (price, mcap, volume)."""
    base, headers = onchain_base()
    return _get(f"{base}/networks/{network}/tokens/{address}", headers)
