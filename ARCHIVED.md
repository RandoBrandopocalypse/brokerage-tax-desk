# ARCHIVED

**Status:** archived early prototype, no longer maintained (archived Sat Nov 28, 2026, US Central).

**Not tax, investment, or financial advice.** Not reviewed by a CPA, EA, or attorney. Do not use with real accounts or real money.

## Why it was archived

An outside review (Consultant Brief, Nov 28, 2026) found that:

- **F01:** the desk does not enforce its own contract (no schema or hash check, no halt on null parameters, orders staged while a GAP is open, `max_notional` / `max_actions` ignored, a frozen `--as-of` date that hides expiry).
- **F02:** the tax-lot logic can mislabel outcomes (leap-year holding periods, "substantially identical" securities, loss ordering, partial wash sales, DRIP on sibling lots, ESPP/RSU lots).
- **F05:** the "generic brokerage" API notes could identify one specific broker. They have been rewritten as broker-neutral requirements.
- **F13:** the disclaimer appeared only on one README line. It is now at the top of `README.md` and `SKILL.md`.

## What replaces it

`virgil-gate` (new sibling repo): a small, domain-agnostic, stage-only gate. It validates a signed contract first, halts with zero staged actions when anything required is missing or unverified, enforces `max_notional` and `max_actions` in code, and never executes anything. It does no tax math.

The code is left unchanged so the review stays reproducible. The git history was rewritten once, before the v1.1.0 release, only to remove tool co-author and session-link lines from two commit messages; no file contents changed. `nbg.handoff/1` in the code and sample contract is the v1.0 name of what is now `source-check.handoff/1`. This repo is part of the keymaker portfolio as an archived prototype.
