"""
Impact model for the Procure-to-Pay (requisition-to-PO) process blueprint.

Every figure in the case study is derived here from explicit, disclosed
assumptions -- nothing is hand-typed into the write-up. This is a synthetic
process (no real company's data), built to demonstrate a process-decomposition
/ current-state-future-state / automation-savings methodology, not to report
an empirical finding.

Run:
    python3 calculate_impact.py
Writes:
    impact_metrics.json
"""

import json

# ---------------------------------------------------------------------------
# ASSUMPTIONS (synthetic, disclosed) -- indirect-procurement requisition flow
# at a mid-size manufacturing/tech org, non-catalog purchases under $50K.
# ---------------------------------------------------------------------------

MONTHLY_PO_VOLUME = 220          # requisitions/month routed through this process
EXCEPTION_RATE_CURRENT = 0.20    # share of requests that hit a budget exception
EXCEPTION_RATE_FUTURE = 0.10     # real-time budget check catches issues earlier
LOADED_HOURLY_RATE = 55          # fully loaded $/hr for a procurement analyst
FTE_HOURS_PER_MONTH = 166.7      # standard monthly hours for 1.0 FTE

# --- CURRENT STATE ----------------------------------------------------------
# Elapsed cycle time in business days per step (queueing/waiting time, not
# hands-on effort), and the active hands-on effort in minutes for the
# Procurement Analyst role specifically (the FTE this model reallocates).

current_cycle_days = {
    "requester_submits_request": 1.0,      # email/paper form, gathering info
    "manager_email_approval": 2.0,         # inbox backlog, no SLA
    "procurement_rekey_into_erp": 1.5,     # manual data entry queue
    "budget_check_email_thread": 2.0,      # manual back-and-forth with Finance
    "po_generation_and_supplier_email": 0.5,
}
current_exception_add_days = 3.0  # ad hoc Finance Director review, no defined SLA

current_rework = {
    "missing_info_rate": 0.15,      # request bounced back for missing fields
    "missing_info_delay_days": 1.0,
    "rekey_error_rate": 0.08,       # manual re-entry mistake caught downstream
    "rekey_error_delay_days": 1.0,
    "supplier_confirmation_gap_rate": 0.10,  # no confirmation on file at all
}

current_procurement_minutes = {
    "rekey_into_erp": 25,
    "budget_check_chase": 15,
    "po_generation": 10,
}
current_exception_procurement_minutes = 20  # extra analyst time when exception hits

# --- FUTURE STATE ------------------------------------------------------------
# Single e-procurement workflow tool: guided intake form with required-field
# validation, real-time budget-check API to the ERP/GL, rules-based auto
# routing and approval, auto-generated PO, supplier portal with mandatory
# read/confirm receipt.

future_cycle_days = {
    "requester_submits_request": 0.25,   # guided digital form, same-day
    "manager_mobile_approval": 1.0,      # push notification, 24h SLA + auto-escalation
    "po_generation_and_supplier_notice": 0.25,  # system-generated, portal notice
}
future_exception_add_days = 1.5  # defined approval matrix replaces ad hoc review

future_rework = {
    "missing_info_rate": 0.02,     # residual judgment-call cases only
    "missing_info_delay_days": 1.0,
    "rekey_error_rate": 0.0,       # no manual re-entry step exists
    "rekey_error_delay_days": 0.0,
    "supplier_confirmation_gap_rate": 0.0,  # portal enforces confirm-before-close
}

future_procurement_minutes = {
    "budget_check_chase": 0,   # automated API call
    "po_generation": 0,        # system-generated
}
future_exception_procurement_minutes = 15  # exceptions still need analyst judgment


def weighted_cycle_time(standard_days, exception_add_days, exception_rate, rework, rework_key=None):
    weighted = (1 - exception_rate) * standard_days + exception_rate * (standard_days + exception_add_days)
    rework_overhead = rework["missing_info_rate"] * rework["missing_info_delay_days"]
    rework_overhead += rework["rekey_error_rate"] * rework["rekey_error_delay_days"]
    return weighted, rework_overhead


def build_metrics():
    cur_standard = sum(current_cycle_days.values())
    cur_weighted, cur_rework_overhead = weighted_cycle_time(
        cur_standard, current_exception_add_days, EXCEPTION_RATE_CURRENT, current_rework
    )
    cur_total_cycle = cur_weighted + cur_rework_overhead

    fut_standard = sum(future_cycle_days.values())
    fut_weighted, fut_rework_overhead = weighted_cycle_time(
        fut_standard, future_exception_add_days, EXCEPTION_RATE_FUTURE, future_rework
    )
    fut_total_cycle = fut_weighted + fut_rework_overhead

    cycle_reduction_days = cur_total_cycle - fut_total_cycle
    cycle_reduction_pct = cycle_reduction_days / cur_total_cycle

    cur_proc_minutes = sum(current_procurement_minutes.values())
    cur_proc_minutes_weighted = cur_proc_minutes + EXCEPTION_RATE_CURRENT * current_exception_procurement_minutes

    fut_proc_minutes = sum(future_procurement_minutes.values())
    fut_proc_minutes_weighted = fut_proc_minutes + EXCEPTION_RATE_FUTURE * future_exception_procurement_minutes

    effort_reduction_pct = (cur_proc_minutes_weighted - fut_proc_minutes_weighted) / cur_proc_minutes_weighted

    cur_hours_month = MONTHLY_PO_VOLUME * cur_proc_minutes_weighted / 60
    fut_hours_month = MONTHLY_PO_VOLUME * fut_proc_minutes_weighted / 60
    hours_saved_month = cur_hours_month - fut_hours_month
    fte_reallocated = hours_saved_month / FTE_HOURS_PER_MONTH

    cost_savings_month = hours_saved_month * LOADED_HOURLY_RATE
    cost_savings_year = cost_savings_month * 12

    metrics = {
        "assumptions": {
            "monthly_po_volume": MONTHLY_PO_VOLUME,
            "exception_rate_current": EXCEPTION_RATE_CURRENT,
            "exception_rate_future": EXCEPTION_RATE_FUTURE,
            "loaded_hourly_rate_usd": LOADED_HOURLY_RATE,
            "fte_hours_per_month": FTE_HOURS_PER_MONTH,
            "note": "Synthetic assumptions for a demonstration process blueprint; not real company data.",
        },
        "cycle_time": {
            "current_state_days": round(cur_total_cycle, 2),
            "future_state_days": round(fut_total_cycle, 2),
            "reduction_days": round(cycle_reduction_days, 2),
            "reduction_pct": round(cycle_reduction_pct, 3),
        },
        "quality": {
            "missing_info_rework_rate": {
                "current": current_rework["missing_info_rate"],
                "future": future_rework["missing_info_rate"],
            },
            "manual_rekey_error_rate": {
                "current": current_rework["rekey_error_rate"],
                "future": future_rework["rekey_error_rate"],
            },
            "supplier_confirmation_gap_rate": {
                "current": current_rework["supplier_confirmation_gap_rate"],
                "future": future_rework["supplier_confirmation_gap_rate"],
            },
        },
        "procurement_analyst_effort": {
            "current_minutes_per_request": round(cur_proc_minutes_weighted, 1),
            "future_minutes_per_request": round(fut_proc_minutes_weighted, 1),
            "reduction_pct": round(effort_reduction_pct, 3),
            "current_hours_per_month": round(cur_hours_month, 1),
            "future_hours_per_month": round(fut_hours_month, 1),
            "hours_saved_per_month": round(hours_saved_month, 1),
            "fte_reallocated": round(fte_reallocated, 2),
        },
        "cost_impact": {
            "monthly_savings_usd": round(cost_savings_month, 0),
            "annual_savings_usd": round(cost_savings_year, 0),
        },
    }
    return metrics


if __name__ == "__main__":
    metrics = build_metrics()
    with open("impact_metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)
    print(json.dumps(metrics, indent=2))
