# TailCheck

TailCheck is a read-only due-diligence agent for Solana tokens, built for the CoinGecko Long Tail hackathon on Superteam Earn.

Give it one Solana token mint address and it produces a short Markdown memo: a market snapshot, the token facts that matter on Solana, and rule-based risk flags. Every figure in the memo carries a source link to the exact API endpoint it came from, so a reader can verify each number instead of trusting the memo.

TailCheck does not trade, does not move funds, does not connect a wallet, and does not give financial advice. It only reads public onchain market data and formats it for research.

Data by CoinGecko API

## What the memo contains

- Market snapshot: price, market cap, FDV, 24h volume, and total visible pool liquidity summed across the pools returned by the API.
- Token facts: decimals, mint authority, freeze authority, and holder distribution when that endpoint is available.
- Risk flags: deterministic rules with the evidence written next to each flag.
  - HIGH when the mint authority is live, because supply can be inflated.
  - HIGH when the freeze authority is live, because holder balances can be frozen.
  - MEDIUM when the top 10 holders control 50 percent or more of supply.
  - MEDIUM when total visible pool liquidity is below $50,000.
  - LOW when no rule in the set is triggered.

## Setup

Requirements:

- Python 3, standard library only. There are no third-party dependencies to install.
- Internet access to reach the CoinGecko Pro API or the free GeckoTerminal public API.
- Optional: a CoinGecko Analyst (Pro) API key. Without a key, TailCheck runs on the free GeckoTerminal API, with the limitation described below.

Steps:

1. Clone the repository and enter the project folder:

   ```bash
   git clone https://github.com/freezzard/tailcheck.git
   cd tailcheck
   ```

2. Copy the example environment file to `.env`:

   ```bash
   cp .env.example .env
   ```

   The file contains:

   ```text
   COINGECKO_API_KEY=
   COINGECKO_PRO_BASE=https://pro-api.coingecko.com/api/v3
   GECKOTERMINAL_BASE=https://api.geckoterminal.com/api/v2
   ```

   Leave `COINGECKO_API_KEY` empty to use the free GeckoTerminal API. If you have a CoinGecko Analyst (Pro) key, put it in your local `.env` or export it in your shell. Never commit a real key. The `.env` file is already excluded by `.gitignore`.

   Note: the program reads these values from environment variables. Copying `.env.example` to `.env` records your local configuration in one place; export the variables in your shell before running if your setup does not load `.env` files automatically, for example:

   ```bash
   export COINGECKO_API_KEY=""
   ```

3. Run the CLI from the `src` folder, or set `PYTHONPATH=src` from the project root.

   From the `src` folder:

   ```bash
   cd src
   python -m tailcheck DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263
   ```

   From the project root:

   ```bash
   PYTHONPATH=src python -m tailcheck DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263
   ```

   Replace the address with any Solana token mint address you want to check. The memo is printed to standard output as Markdown, so it can be piped into a file:

   ```bash
   PYTHONPATH=src python -m tailcheck DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 > memo.md
   ```

## Example output

Live run on the CoinGecko Pro (Analyst) tier, 8 December 2026, for BONK (mint `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`). The full memo from this run is saved in `examples/bonk-memo.md`. Numbers change as the market moves, so treat the values below as a snapshot, not as current prices.

```markdown
# Due-diligence memo: Bonk (Bonk)

Solana mint: `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`

## Market snapshot
- Price: $0.00000192506 ([source](https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263))
- Market cap: $169.39M ([source](https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263))
- FDV: $169.39M ([source](https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263))
- 24h volume: $922.5K ([source](https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263))
- Total visible pool liquidity: $725.1K ([source](https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/pools?page=1))

## Token facts
- Decimals: 5 ([source](https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/info))
- Mint authority: none ([source](https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/info))
- Freeze authority: none ([source](https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/info))
- Holder distribution: top holder 10.4%, top 10 combined 41.0% ([source](https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/top_holders))

## Risk flags (rule-based, evidence attached)
- [LOW] No mint/freeze authority, concentration, or liquidity red flags triggered by the rule set.

_Data by CoinGecko API. Read-only research memo; not financial advice._
```

Reading the example: the price prints as a plain decimal instead of rounding to $0.0000, both authorities read `none`, the top holder holds 10.4% and the top 10 combined hold 41.0%, and the only flag is LOW.

## How CoinGecko API is used

TailCheck uses the CoinGecko onchain API surface through two interchangeable bases that expose the same resource shapes:

- With a key: the CoinGecko Pro API at `https://pro-api.coingecko.com/api/v3`, with the key sent in the `x-cg-pro-api-key` header. The onchain base is the Pro base plus `/onchain`.
- Without a key: the free GeckoTerminal public API at `https://api.geckoterminal.com/api/v2`, which is the free tier of the same CoinGecko data family.

For each token, the client in `src/tailcheck/client.py` calls four onchain endpoints, all under `networks/solana/tokens/{address}`:

- Token info: `GET /networks/solana/tokens/{address}/info` for name, symbol, decimals, mint authority, and freeze authority.
- Token data: `GET /networks/solana/tokens/{address}` for price, market cap, FDV, and 24h volume.
- Token pools: `GET /networks/solana/tokens/{address}/pools?page=1` for the pool list; the memo sums `reserve_in_usd` across the returned pools as total visible pool liquidity.
- Top holders: `GET /networks/solana/tokens/{address}/top_holders` for holder distribution, used by the concentration risk rule when the endpoint is available.

Every fetch returns both the parsed data and its source URL. The memo builder in `src/tailcheck/agent.py` attaches that URL as a `[source]` link next to each figure, which is the per-figure source attribution described above. Failed holder or pool lookups degrade to an explicit note in the memo instead of a fabricated value. Requests retry up to three times on HTTP 429 responses.

Attribution: Data by CoinGecko API. Every generated memo also ends with the line "Data by CoinGecko API. Read-only research memo; not financial advice."

## How Solana is used

- Input: the only input is a Solana token mint address, for example the BONK mint `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`.
- Network: every API call is scoped to the `solana` network. The network name is a fixed constant in the agent, not a user option.
- Solana-specific checks: the memo reads the mint authority and freeze authority fields that are specific to Solana token mints. A live mint authority means new supply can still be created; a live freeze authority means holder balances can still be frozen. GeckoTerminal reports the string `no` when there is no authority, so the agent normalizes `no`, `none`, `null`, empty, and `false` values to `none` before applying the rules, and only a real address counts as a live authority.
- Read-only by design: TailCheck never builds, signs, or sends a Solana transaction, and it never asks for a wallet or a private key.

## Free tier limitation

On the free GeckoTerminal tier, the top holders endpoint is not available. In that case the memo prints "not available on the free API tier" for holder distribution, and the top 10 concentration rule simply has no input and does not fire. Nothing is estimated or filled in.

With a CoinGecko Analyst (Pro) key set as `COINGECKO_API_KEY`, the same code path, the same four endpoints, and the same memo format run against the CoinGecko Pro API, where the top holders data is expected to be available. The BONK demo in this repository was run on the CoinGecko Pro (Analyst) tier with a key, which is why its memo shows holder distribution.

## Tests

The test file `tests/test_agent.py` contains five plain function tests, with no pytest dependency:

- `test_mint_authority_flag`: a live mint authority produces a HIGH flag.
- `test_clean_token_low`: a token with no authorities, 12 percent top 10 concentration, and $250,000 of pool liquidity produces a LOW flag and the summed liquidity value.
- `test_fmt`: USD formatting for a large value and for a missing value.
- `test_holder_stats_from_list`: holder percentages from the API list sum to the top 1 and top 10 shares.
- `test_holder_concentration_flag`: a top 10 share of 50 percent or more produces a MEDIUM flag.

Run them with plain Python, for example:

```bash
python3 -c "import sys; sys.path.insert(0, 'tests'); import test_agent; test_agent.test_mint_authority_flag(); test_agent.test_clean_token_low(); test_agent.test_fmt(); test_agent.test_holder_stats_from_list(); test_agent.test_holder_concentration_flag(); print('all tests passed')"
```

Verified result on 10 December 2026: all five tests pass.

## Project layout

```text
src/tailcheck/client.py   CoinGecko Pro and GeckoTerminal client; each fetch returns data plus source URL
src/tailcheck/agent.py    Memo builder and rule-based risk flags
src/tailcheck/__main__.py CLI entry point: python -m tailcheck <solana-token-mint-address>
tests/test_agent.py       Three plain function tests
examples/bonk-memo.md     Full memo from the live BONK demo run on the free tier
.env.example              Configuration template; never commit a real key
```

## Future plans

The items below are plans, not features. They are not in the code today:

- Plan: run the same memo against the CoinGecko Pro API with an Analyst key so holder distribution and the concentration rule are exercised live.
- Plan: add more pool pages to the liquidity sum for tokens with many pools.
- Plan: add more risk rules only where an API field provides direct evidence for them.

## License and disclaimer

Research tool for the CoinGecko Long Tail hackathon. Read-only research memo; not financial advice.

Data by CoinGecko API
