> [!WARNING]
> **ARCHIVED: early prototype. No longer maintained.**
> This repository is **not tax, investment, or financial advice** and has **not been reviewed by a CPA, EA, or attorney**.
> Its tax-lot logic is known to be wrong in several cases (holding periods across leap years, "substantially identical" securities, partial wash sales, ESPP/RSU lots), and it does not enforce its own contract.
> **Do not use it with real accounts or real money.**
> It is superseded by **`virgil-gate`** (new sibling repo), a domain-agnostic, stage-only safety gate. The history is kept here for reference only.

Disclaimer: Open-source software for educational and tax-lot modeling purposes only; not financial, investment, or tax advice.

# Brokerage Tax-Aware Portfolio Desk (`v1.0.0`)

**Contract-Bound Execution & Lot-Selection Engine for Long-Term Capital Gains (LTCG) Optimization and Tax-Loss Harvesting (TLH).**

---

## Architectural Role

This repository is the **downstream execution desk** designed to consume verified `nbg.handoff/1` contracts emitted by **source-check (formerly No Bullshit Goggles)** (`nbg.handoff/1` is the v1.0 name of today's `source-check.handoff/1`).

It enforces three hard safety boundaries:
1. **No Unverified Execution:** Every optimization run requires an unexpired, schema-validated `nbg.handoff/1` contract (`contracts/active-handoff.json`).
2. **Null-Fill Prohibition (`GAP` Back-Channel):** Whenever a contract parameter (such as live `lot_ids`, `account_scope`, or `target_cash_raise`) is `null`, the desk halts and emits a typed `GAP` request rather than guessing or defaulting to FIFO lot selection.
3. **Human-in-the-Loop Staging (`irreversible: true`):** Capabilities are intersected with `["read", "compute", "stage"]`. The desk outputs a deterministic trade-staging plan and a brokerage order-preview payload—never live autonomous order execution without explicit human confirmation.

---

## Repository Structure

```text
brokerage-tax-desk/
├── README.md                        # Desk architecture, tax rules, and GAP protocol
├── SKILL.md                         # Agent execution harness for brokerage lot optimization
├── contracts/
│   └── active-handoff.json          # Bound nbg.handoff/1 contract from source-check (formerly No Bullshit Goggles)
├── rules/
│   ├── ltcg-and-tlh-policy.md       # IRS Pub 550 / IRC Sec 1091 rules & lot-ranking hierarchy
│   └── brokerage-api-notes.md          # Brokerage API & Order Preview lot-ID requirements
├── scripts/
│   └── lot_optimizer.py             # Deterministic tax-lot ranker, wash-sale checker & GAP emitter
└── data/
    └── sample-tax-lots.json         # Sample lot ledger for offline dry-run simulation
```

---

## Quickstart (Dry-Run Simulation)

Run the deterministic lot optimizer against the sample lot ledger to inspect `GAP` detection, 61-day wash-sale filtering, and LTCG/TLH cash-raise ranking:

```bash
python3 scripts/lot_optimizer.py \
  --contract contracts/active-handoff.json \
  --lots data/sample-tax-lots.json \
  --cash-needed 5000
```

> **About the sample contract:** the handoff contract in `contracts/` is a reference sample fixture. Its `expires_at` (2026-12-04) is enforced on purpose: after that date the validator rejects it with "Contract expired", which is the system working as designed. To run the demo later, set `expires_at` to a future date. The provenance hash covers the rule, assumptions and sources, not the dates, so it stays valid.

