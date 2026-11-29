---
name: brokerage-tax-desk
description: "Contract-bound brokerage tax-lot optimization skill. Consumes nbg.handoff/1 contracts to rank tax lots for Tax-Loss Harvesting (TLH) and Long-Term Capital Gains (LTCG) cash raises while enforcing 61-day cross-account wash-sale checks and explicit lot-ID order staging."
disable-model-invocation: true
---

> [!WARNING]
> **ARCHIVED: early prototype. No longer maintained.**
> This repository is **not tax, investment, or financial advice** and has **not been reviewed by a CPA, EA, or attorney**.
> Its tax-lot logic is known to be wrong in several cases (holding periods across leap years, "substantially identical" securities, partial wash sales, ESPP/RSU lots), and it does not enforce its own contract.
> **Do not use it with real accounts or real money.**
> It is superseded by **`virgil-gate`** (new sibling repo), a domain-agnostic, stage-only safety gate. The history is kept here for reference only.

# Brokerage Tax-Aware Portfolio Desk (v1.0)

## Operating Mandate

1. **Contract First:** Load and validate `contracts/active-handoff.json` before
   inspecting portfolio state. If `expires_at` has passed or `grade` is not in
   `["REAL", "REAL_TAXED", "CONDITIONAL"]`, halt immediately.
2. **Emit `GAP` on `null` Fields:** Never invent `account_scope`, `lot_ids`, or
   external IRA transaction histories. Emit a structured `GAP_REQUEST` JSON
   payload when required live data is missing.
3. **Lot-Selection Priority Hierarchy (When Raising Cash or Rebalancing):**
   - **Priority 1 (TLH Losers — Short-Term First, Then Long-Term):** Harvest
     unrealized losses to offset realized gains (and up to $3,000 ordinary
     income), provided no substantially identical purchase occurred within the
     61-day wash-sale window (30 days before through 30 days after sale date)
     across taxable, IRA, Roth IRA, or spousal accounts.
   - **Priority 2 (Long-Term Gains — 366+ Days Held):** Sell appreciated lots
     held > 1 year (`holding_days >= 366`) to lock in preferential LTCG tax
     rates, prioritizing lowest tax-drag per dollar raised.
   - **Priority 3 (Hold / Quarantine Short-Term Gains):** Never sell appreciated
     lots held `<= 365` days unless explicitly overridden by user ack token.
4. **Explicit Lot Specification:** Every staged brokerage order payload must
   explicitly specify `lot_ids` and quantities so the brokerage does not fall back to
   default FIFO lot selection.
