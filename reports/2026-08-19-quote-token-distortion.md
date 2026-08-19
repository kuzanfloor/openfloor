# The same token is worth $2M or $749M depending on which pool you read

**Date:** 2026-08-19 · **Correction to this repo's own market reading**

---

## What was found

The Card Wall (`0xB030…21B1`) trades in several pools. They do not agree:

| DEX | pair | liquidity | implied market cap |
|---|---|---|---|
| up | WALL/STONKBROKER | $9,663,898 | **$749,031,991** |
| uniswap | WALL/STONKBROKER | $2,933,233 | **$746,506,361** |
| up | WALL/WETH | $358,329 | **$2,031,804** |
| uniswap | WALL/USDG | $175 | $1,915,600 |

The pools quoted in $STONKBROKER price the token **390× higher** than the pools
quoted in WETH or USDG.

## Why this repo got it wrong first

The market reader selected *the pair with the deepest liquidity*. That is a
reasonable-sounding rule and it is wrong here: the deepest pool is quoted in an
ecosystem token whose own price is being derived on the same thin chain. On
2026-08-18 the rule happened to select the WETH pool and reported $356k of
liquidity. On 2026-08-19 it selected the STONKBROKER pool and reported $9.66M —
a 27× move overnight that reflected no trading at all.

The rule now requires a quote asset with an independently established price
(WETH, ETH, USDG, USDC, USDT) and falls back only with an explicit warning
attached to the number.

**An ecosystem token is not a reliable unit for measuring its own ecosystem.**

## Why it matters beyond this repo

The headline "market cap" for tokens on this chain is not one number. It depends
on which pool an aggregator reads, and for STONKBROKER-paired tokens — which is
most of the Special Projects, by design, since paired LP is the price of
admission — the difference is three orders of magnitude.

Anyone quoting a market cap for these tokens should say which pool it came from.
Most do not, including this repository until today.

## Sixth correction

Preceded by: the search page limit counted as a namesake count; a chain-wide
property charged to individual projects; empty explorer fields read as subject
failure; a permissionless factory treated as a credential; holder count treated
as adoption.

Every one is the same error — a measurement published before asking what else it
would return — and every one was caught by this repository rather than reported
to it. That record is the reason to trust the seventh finding, not a reason to
doubt it.
