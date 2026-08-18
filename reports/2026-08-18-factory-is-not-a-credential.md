# The launchpad factory is not a credential

**Date:** 2026-08-18 · **Correction to a rule this repo published earlier the same day**

---

## What was claimed, and why it was wrong

An earlier commit added an on-chain provenance check reading:

> deployed by CollectionTokenDeployer (Clutch) — came out of a known launchpad,
> which a namesake cannot fake

That is false. Clutch's `CollectionTokenDeployer`
(`0x662003BF6049e36b4E887D47b8df8718fFBbc6C2`) is **permissionless**. Anyone can
deploy through it, and by the time the claim was written, several people already had.

## What the factory actually contains

Enumerated from its internal transactions, 2026-08-05 to 2026-08-13 (partial —
the crawl was cut short, so the real numbers are higher):

**198 contracts deployed.** Within them:

| symbol | deployed from the factory | holder counts |
|---|---|---|
| `MANCER` | 4 times | 7 · **5,490** · 3 · 3 |
| `SLEUTH` | 2 times | 4 · 7 — **neither is the project's token** |
| `CLOCKIN` | ~15 times | 458 · 121 · 12 · 11 · 10 · … |
| `OAKMONT` | 2 times | 5 · 1 |
| `TICKERYARD` | 1, distinct from the live YARD | 12 |

Plus dozens of `TEST`, `TSTDNB`, `tst`, `SUSHITEST` and similar.

Widening from the factory to the whole chain, counting only exact symbol matches
on the first page of explorer search:

| symbol | tokens carrying it |
|---|---|
| `MANCER` | 22 |
| `SLEUTH` | 42 |
| `CLOCKIN` | **47** |

`CLOCKIN` is notable: research indicates it is an *announced but not yet launched*
Special Project. Forty-seven tokens already carry the ticker, one of them with 458
holders. The impostor surface forms **before** the project does.

## What the factory does tell you

It narrows the candidate set and nothing more. Within a symbol group the real token
is separated by orders of magnitude in holders and liquidity — 5,490 against 7, 3
and 3 — and confirmed only by a channel the project controls.

The rule has been corrected in `method/baseline.py`: deployment by a permissionless
factory now returns `COULD_NOT_VERIFY` with the reason stated, not `VERIFIED`.

## Why this is recorded rather than quietly patched

This is the fourth time in this repository's first two days that a signal was
asserted before it was tested for whether it discriminates. The previous three:

1. counting the explorer's search page limit as a namesake count
2. charging a chain-wide property to each project as an individual discrepancy
3. treating the explorer's empty market fields as a failure of the subjects

All four share one shape: **a measurement was published before anyone asked what
else it would return.** For the factory the test cost one query — *how many things
has it deployed?* — and it was not run, because the answer was assumed.

A verification tool that hides its own corrections is asking for a trust it has not
earned. The corrections are the evidence that the method works.
