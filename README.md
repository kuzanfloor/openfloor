# openfloor

Independent verification of onchain launches on Robinhood Chain.

Reads chain state and reports it against what a project stated. It does not judge
intent, and it never returns a verdict on anyone's character.

## Three outcomes, never two

| | |
|---|---|
| `VERIFIED` | measured, and it matches what was stated |
| `DISCREPANCY` | measured, and it does not match |
| `COULD_NOT_VERIFY` | **not a hedge.** A check that cannot confirm what it asserts must not collapse into "fine" |

The third is the one that matters. Most tools in this space have two states and
quietly route uncertainty into the good one.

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

## Scope

This repository verifies **what a contract holds and what an explorer reports**.
It does not audit contract code, it does not price anything, and it does not tell
anyone what to buy.
