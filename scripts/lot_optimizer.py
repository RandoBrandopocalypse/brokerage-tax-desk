#!/usr/bin/env python3
"""
Deterministic Brokerage Tax-Lot Optimizer & GAP-Aware Execution Engine.
Consumes an nbg.handoff/1 contract and a tax-lot JSON ledger, enforces
61-day wash-sale guards, ranks TLH + LTCG lots, and stages preview orders.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path


def parse_date(date_str: str) -> datetime:
    return datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)


def check_wash_sale_conflict(
    symbol: str,
    sale_date: datetime,
    recent_acquisitions: list[dict],
    window_days: int = 30,
) -> list[dict]:
    """Checks 30 days before and 30 days after sale_date across all linked accounts."""
    start = sale_date - timedelta(days=window_days)
    end = sale_date + timedelta(days=window_days)
    conflicts = []
    for acq in recent_acquisitions:
        if acq["symbol"].upper() != symbol.upper():
            continue
        acq_date = parse_date(acq["date"])
        if start <= acq_date <= end:
            conflicts.append(acq)
    return conflicts


def optimize_cash_raise(
    contract: dict,
    portfolio: dict,
    cash_needed: float,
    as_of_date: str | None = None,
) -> dict:
    now = parse_date(as_of_date) if as_of_date else datetime.now(timezone.utc)

    # 1. Verify contract freshness and grade
    expires_at = datetime.fromisoformat(contract["expires_at"].replace("Z", "+00:00"))
    if expires_at <= now:
        return {"status": "HALT", "reason": f"Contract expired at {contract['expires_at']}"}
    if contract["grade"] not in {"REAL", "REAL_TAXED", "CONDITIONAL"}:
        return {"status": "HALT", "reason": f"Non-executable grade {contract['grade']}"}

    # 2. Check GAP conditions (cross-account IRA / spousal visibility)
    gaps = []
    if not portfolio.get("external_ira_and_spousal_tx_verified", False):
        gaps.append({
            "field": "external_ira_and_spousal_tx_verified",
            "reason": "IRC Sec 1091 wash-sale rule spans Traditional/Roth IRAs and spousal accounts; unverified external purchases can permanently disallow losses.",
            "action_required": "Confirm no replacement purchases in external IRAs/spousal accounts within 30 days.",
        })

    lots = portfolio.get("lots", [])
    acquisitions = portfolio.get("recent_acquisitions", [])

    tlh_candidates = []
    ltcg_candidates = []
    quarantined = []

    for lot in lots:
        qty = float(lot["quantity"])
        basis = float(lot["cost_basis_per_share"])
        price = float(lot["current_price"])
        acq_dt = parse_date(lot["acquired_date"])
        holding_days = (now - acq_dt).days
        proceeds = round(qty * price, 2)
        gain_loss = round((price - basis) * qty, 2)

        entry = {
            "lot_id": lot["lot_id"],
            "symbol": lot["symbol"],
            "quantity": qty,
            "acquired_date": lot["acquired_date"],
            "holding_days": holding_days,
            "proceeds": proceeds,
            "unrealized_gain_loss": gain_loss,
            "drip_enabled": bool(lot.get("drip_enabled", False)),
        }

        if gain_loss < 0:
            conflicts = check_wash_sale_conflict(lot["symbol"], now, acquisitions)
            if conflicts or entry["drip_enabled"]:
                entry["quarantine_reason"] = (
                    "Wash-sale window purchase detected" if conflicts else "DRIP enabled (risk of auto-reinvest wash sale)"
                )
                entry["conflicts"] = conflicts
                quarantined.append(entry)
            else:
                tlh_candidates.append(entry)
        elif holding_days >= 366:
            ltcg_candidates.append(entry)
        else:
            entry["quarantine_reason"] = f"Short-term gain ({holding_days} days < 366 days LTCG threshold)"
            quarantined.append(entry)

    # Sort TLH by largest tax loss first; sort LTCG by lowest tax-gain ratio per dollar raised
    tlh_candidates.sort(key=lambda x: x["unrealized_gain_loss"])
    ltcg_candidates.sort(key=lambda x: (x["unrealized_gain_loss"] / x["proceeds"]) if x["proceeds"] else 0.0)

    staged_orders = []
    remaining = round(cash_needed, 2)
    total_estimated_gain_loss = 0.0

    for bucket_name, bucket in [("TLH_HARVEST", tlh_candidates), ("LTCG_HARVEST", ltcg_candidates)]:
        for item in bucket:
            if remaining <= 0:
                break
            sell_qty = item["quantity"]
            if item["proceeds"] > remaining:
                unit_price = item["proceeds"] / item["quantity"]
                sell_qty = round(remaining / unit_price, 4)
            est_proceeds = round(sell_qty * (item["proceeds"] / item["quantity"]), 2)
            est_gl = round(sell_qty * (item["unrealized_gain_loss"] / item["quantity"]), 2)
            staged_orders.append({
                "bucket": bucket_name,
                "symbol": item["symbol"],
                "lot_id": item["lot_id"],
                "sell_quantity": sell_qty,
                "estimated_proceeds": est_proceeds,
                "estimated_realized_gain_loss": est_gl,
                "tax_treatment": "Capital Loss Harvest" if est_gl < 0 else "Long-Term Capital Gain (366+ days)",
            })
            remaining = round(remaining - est_proceeds, 2)
            total_estimated_gain_loss = round(total_estimated_gain_loss + est_gl, 2)

    return {
        "contract_id": contract["verification_id"],
        "status": "GAP_REQUIRED_BEFORE_EXECUTION" if gaps else "STAGED_FOR_HUMAN_ACK",
        "requires_human_ack": contract["permissions"]["irreversible"],
        "gaps": gaps,
        "target_cash_needed": cash_needed,
        "cash_raised_staged": round(cash_needed - max(remaining, 0.0), 2),
        "unmet_cash_shortfall": max(remaining, 0.0),
        "net_estimated_realized_gain_loss": total_estimated_gain_loss,
        "staged_lot_orders": staged_orders,
        "quarantined_lots": quarantined,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Brokerage Tax-Lot Optimizer")
    parser.add_argument("--contract", default="contracts/active-handoff.json")
    parser.add_argument("--lots", default="data/sample-tax-lots.json")
    parser.add_argument("--cash-needed", type=float, default=5000.0)
    parser.add_argument("--as-of", default="2026-11-27")
    args = parser.parse_args()

    c = json.loads(Path(args.contract).read_text(encoding="utf-8"))
    p = json.loads(Path(args.lots).read_text(encoding="utf-8"))
    result = optimize_cash_raise(c, p, args.cash_needed, as_of_date=args.as_of)
    print(json.dumps(result, indent=2))
