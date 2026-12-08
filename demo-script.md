# TailCheck Demo Script

Total runtime: under 3 minutes.
Format: each scene lists what is on screen, then the narration line to read.
All footage is a terminal and the memo it prints. There is no web UI.

## Scene 1: The problem (0:00 to 0:25)

On screen: A blank terminal in the project folder. The file list shows `src`, `tests`, and `README.md`.

Narration: "Long tail Solana tokens are easy to find and hard to check. Before anyone trusts a token, three questions matter. Can the supply still be inflated? Can balances be frozen? And is there real liquidity? TailCheck answers those questions in one short memo, with a source link on every number."

## Scene 2: Run the agent (0:25 to 0:55)

On screen: Type the command and press Enter.

```bash
PYTHONPATH=src python -m tailcheck DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263
```

The memo starts printing. The title reads "Due-diligence memo: Bonk (Bonk)" and the Solana mint address appears below it.

Narration: "One command, one input: a Solana token mint address. This is BONK. There is no wallet, no signing, and nothing to install beyond Python itself. TailCheck only reads data."

## Scene 3: Market snapshot (0:55 to 1:30)

On screen: Scroll to the Market snapshot section. Highlight each line in turn: price, market cap, FDV, 24h volume, and total visible pool liquidity. Pause on one source link and show the GeckoTerminal endpoint URL it points to.

Narration: "The market snapshot shows price, market cap, FDV, 24h volume, and total visible pool liquidity, summed across the pools the API returns. Every figure carries its own source link, so anyone can open the exact endpoint and check the number. Small prices print with six significant digits, so a token like BONK does not collapse into zero dollars."

## Scene 4: Token facts and Solana authorities (1:30 to 2:05)

On screen: Scroll to Token facts. Highlight decimals, then mint authority, then freeze authority. Both authorities read "none". The holder distribution line reads "not available on the free API tier".

Narration: "Token facts are the Solana specific part. Decimals are five. Mint authority is none, so no one can print new supply. Freeze authority is none, so no one can freeze holder balances. Holder distribution is not available on the free API tier, and the memo says so plainly instead of guessing."

## Scene 5: Risk flags (2:05 to 2:35)

On screen: Scroll to Risk flags. One line is visible: "[LOW] No mint/freeze authority, concentration, or liquidity red flags triggered by the rule set."

Narration: "The risk flags are simple rules, not a black box. A live mint or freeze authority is a high flag. Top 10 holders above fifty percent, or visible liquidity under fifty thousand dollars, is a medium flag. For BONK, no rule fires, so the memo reports low, and it shows the evidence behind that verdict in the sections above."

## Scene 6: Close (2:35 to 3:00)

On screen: Scroll to the last line of the memo: "Data by CoinGecko API. Read-only research memo; not financial advice." Then show the same command with a different mint address ready to type, but do not run it.

Narration: "That is TailCheck. One mint address in, one sourced memo out. It runs on the free GeckoTerminal API today, and the same code path uses the CoinGecko Pro API when an Analyst key is set. Data by CoinGecko API. Read-only research, not financial advice."

## Recording notes

- Run the BONK command once before recording so the output shape is familiar. Live numbers will differ from the saved example in `examples/bonk-memo.md`, and that is expected.
- If the free API rate limits during recording, wait a few seconds and run the command again. The client retries on HTTP 429 responses.
- Do not show any `.env` file or API key on screen.
