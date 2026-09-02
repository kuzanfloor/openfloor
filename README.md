# openfloor

Independent verification of onchain launches on Robinhood Chain.

Reads chain state and reports it against what a project stated. It does not judge
intent, and it never returns a verdict on anyone's character.

## Three outcomes, never two

| | |
|---|---|
| `VERIFIED` | measured, and it matches what was stated |
| `DISCREPANCY` | measured, and it does not match |
| `DISCREPANCY_DISCLOSED` | it does not match, **and the team said so first** |
| `COULD_NOT_VERIFY` | **not a hedge.** A check that cannot confirm what it asserts must not collapse into "fine" |

The last two are the ones that matter. Most tools in this space have two states
and quietly route uncertainty into the good one.

A team that announces a condition before anyone measures it has done the thing
this repository exists to encourage. Reporting that identically to a condition
someone had to discover would punish disclosure, which is the opposite of the
point. The number does not change; what is said next to it does.

## Source tiers

`project` › `incubator` › `unconfirmed`. An address published by the project
itself is not the same evidence as one linked by whoever incubated it, and
flattening the two into "confirmed" throws away the only thing separating them.
`unconfirmed` still caps the verdict at `COULD_NOT_VERIFY`.

## Provenance gates everything downstream

Every address carries the source it came from. An address without an authenticated
project source caps the verdict at `COULD_NOT_VERIFY` — no matter what the numbers
show, and **especially** when they look bad. Asserting a discrepancy about a project
from an address that may not be theirs is the failure that ends a verifier.

This is enforced in code, not by convention.

## Why the source list is hand-curated

On Robinhood Chain you cannot find a token by searching for it.

- Searching a **symbol** returns the API's full page of results — the true number of
  namesakes is at least that and is not measurable from this endpoint.
- Searching a **name** returns the same haystack.
- Searching an **address prefix** returns tokens whose *name field is the legitimate
  contract's full address* — squatting built to intercept anyone looking up the real one.

The only query with a single correct answer is the complete address, taken from a
channel the project controls. That is a property of the chain, not of any project,
and it is reported once at chain level rather than charged to each subject.

## Market data does not come from the explorer

The explorer's market fields return zero for every token here. A field that
fails on 100% of subjects is measuring the source, not the subjects. Prices,
liquidity and volume come from DexScreener, filtered to this chain.

From that, one derived measure: **liquidity as a share of market cap**. A
headline capitalisation with no depth behind it is not realisable, and the
distance between those two numbers is the whole difference between a quoted
price and an exit.

## Concentration is read in two parts

A raw top-10 percentage says nothing about a bonding-curve token, where the LP pool
and the locker hold most of the supply by construction. What matters is how much sits
in **wallets** rather than contracts. A token at 85% concentration with 2% in wallets
is not the same object as one at 90% with 75% in wallets, and a tool that reports one
number cannot tell them apart.

## Run it

```
python3 method/baseline.py     # stdlib only, no dependencies, no API key
```

Output: a dated JSON in `reports/`, and the same content on stdout.

Anyone can re-run this and get the same answer. That is the point — the credential is
the method, not the byline.

## Disclosure — the operator's own positions

This repository rewards a team that states a condition before anyone has to measure
it. `DISCREPANCY_DISCLOSED` exists for exactly that. Applying the same standard here,
to itself.

### 2026-09-02 — this has changed, and it is written before it happens

The previous version of this section said that on Robinhood Chain nothing would be
launched from here and no position would be taken while the reports continue. It carried
its own condition: *if either of those ever stops being true, it will be written here
before it happens, not after someone finds it.* This is that writing.

The operator is building an autonomous trading agent that operates **on Robinhood Chain**,
under the same public name. It takes positions in tokens launched on this chain, and a
token of its own is intended. At the time of writing nothing has been launched and no
position is open — which is why this notice comes first and not afterwards.

The sentence that made the old promise worth anything was: *a verifier holding a position
in what it verifies is not a verifier, and no amount of method survives it.* That is still
true. So the conclusion is not that the constraint has been loosened. It is that **this
repository stops verifying.**

- No further reports will be published here.
- The reports already published stand unaltered, with their dates, so anyone who read them
  can check what was claimed and when.
- The method and the source tiers remain readable. They were always meant to be run by
  someone else; that does not depend on who wrote them.

The operator also runs token projects on **Solana** under the same public name. That was
stated here before and remains true.

## Scope

This repository verifies **what a contract holds and what an explorer reports**.
It does not audit contract code, it does not price anything, and it does not tell
anyone what to buy.
