# A namesake token holds 9× the holders of the real one

**Subject:** $SLEUTH / Sleuth Intel, Robinhood Chain
**Date:** 2026-08-18
**Status:** measured and reproducible

---

## What was measured

| | official | namesake |
|---|---|---|
| address | `0x193674b72B6aA1905FC47BdbC19b30A53b666666` | `0x4325fB15ea3b0C12aF4ae1beEfBCf5E68B8B3A92` |
| onchain name | `Sleuth` | **`Sleuth Intel`** |
| holders | **487** | **4,401** |
| total supply | 100,000,000 | 100,000,000 |
| top-10 in contracts | 99.6% | 15.4% |
| top-10 in wallets | 0.2% | **74.8%** |
| largest single holder | — | 56.66%, an EOA, and the address that deployed it |

**The namesake has roughly nine times the holders of the token the project
published.** It also carries the *fuller* name: the real token is called
`Sleuth`, the namesake is called `Sleuth Intel`. In a list of search results,
the impostor looks more official than the original.

## Provenance

The official address comes from the project's own account, stated as
unambiguously as it can be:

> "Our native token, $SLEUTH, is officially live and you can trade it on Uniswap
> on Robinhood Chain. Note: our token is paired with $STONKBROKER.
> **The only CA: 0x193674b72B6aA1905FC47BdbC19b30A53b666666**"
> — @sleuthintel, 2026-08-14

Nothing here rests on inference. If that post is not the project, this document
is wrong, and it says so in one place rather than throughout.

## Fair reading of the official token

The official token's 99.6% concentration in contracts is **not** a red flag. The
team announced on 2026-08-15 that it pulled all liquidity and paused trading,
and has publicly described the remaining supply as locked for four years. Near-
total contract custody is what that state should look like. Reported here so the
number is not read out of context by someone scanning the table.

## What this document does not say

It does not say who deployed the namesake or why. It does not say anyone was
defrauded. It says 4,401 addresses hold a token that is not the one the project
published, and that the naming makes the confusion easy to fall into.

## How we nearly published the opposite

The first pass of this check measured the namesake and found a 56.66% holder
that was also the deployer — an ~81 point divergence from the project's stated
tokenomics. Attached to the project's name, that would have been an accusation
against Sleuth Intel for a token that is not theirs.

It was not published, because the method caps any verdict at
`COULD_NOT_VERIFY` when the address has no source under the project's control —
and at that point it had none: the project site returned 403 and no reachable
page carried the address.

**The rule bound hardest exactly where the numbers were most interesting.** That
is the whole design, and this is the case that tested it.

## Reproduce

```
python3 method/baseline.py
```

Both addresses are in `method/sources.json`, the namesake under `known_impostors`.
