# Open questions

Items that could not be closed. Each records what was attempted, so anyone can
re-run it and either close it or show the attempt was wrong.

---

## SLEUTH — no authenticated contract address could be found

**Status:** `COULD_NOT_VERIFY` · opened 2026-08-18

### What was attempted

| Source | Result |
|---|---|
| `sleuthintel.io` (project site) | HTTP 403 / fetch failed, twice, via two different clients |
| `stonkbrokers.cash/launcher/special-projects` (live HTML) | 46,611 bytes, 9 contract addresses present, **0 occurrences of "sleuth"** |
| `stonkbrokers.io/launcher/special-projects` (live HTML) | byte-identical to the above |
| Cached copy of the same page | lists Sleuth Intel, **without a contract address** — only links to the site and X |
| Blockscout symbol search | returns a full page of namesakes; not usable for identification |

Reproduce:
```
curl -sL -A "Mozilla/5.0" https://www.stonkbrokers.cash/launcher/special-projects | grep -oic sleuth
```

The live page server-renders the other projects and their addresses, so absence
there is meaningful — but it is a marketing page, not a registry, and its
contents are not evidence of anything about the project.

### What this does and does not mean

**It means:** as of this date, there is no channel reachable from here that
publishes a SLEUTH contract address under the project's control. Anyone buying
SLEUTH today is copying an address from an unauthenticated source, on a chain
where symbol search returns a page of namesakes and address-prefix search
returns tokens named after the legitimate contract.

**It does not mean** anything about Sleuth Intel, its team, or its conduct.
Absence from a third party's marketing page has many explanations and none of
them are established here.

### The candidate address, and why it is not published as a finding

A token at `0x4325fB15ea3b0C12aF4ae1beEfBCf5E68B8B3A92` carries symbol `SLEUTH`,
name `Sleuth Intel`, 4,401 holders, and verified source. Measured on it:

- top-10 holders: **15.4% in contracts, 74.8% in wallets**
- the largest holder (**56.66%**) is an externally-owned account, not a contract,
  and is the same address that deployed the token
- publicly stated tokenomics for the project describe 71.5% of supply vesting in
  the Safety Deposit Box plus ~25% seeding liquidity — i.e. the great majority in
  contracts

That is a divergence of roughly 81 percentage points from the stated structure.

**It is not published as a finding, and will not be, until the address is
confirmed by a channel the project controls.** The measurement may be describing
a token that is not theirs. Publishing it would assert something about a named
project on the basis of an address nobody has confirmed is theirs — which is the
single failure this method exists to prevent, and it applies with most force
exactly when the numbers look most interesting.

### What would close this

A SLEUTH contract address from `sleuthintel.io`, the project's X account, or a
Clutch channel. If it matches the candidate, the measurement above becomes
reportable. If it does not, this entry becomes a warning about a namesake.
