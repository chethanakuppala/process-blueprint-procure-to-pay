# Process Blueprint: Requisition-to-PO (Indirect Procurement)

### A current-state → future-state process, tool, and people redesign

*Synthetic case study, prepared by Chethana Kuppala as a portfolio piece. The
process, organization, and all figures below are constructed to demonstrate a
process-decomposition and future-state-design methodology — they are not
drawn from, or claimed to represent, any real employer's data.*

---

## Executive Summary

The indirect-procurement requisition-to-PO process at the modeled organization
runs almost entirely on email and manual data entry: a requester emails a
form, a manager approves by email reply, a procurement analyst re-keys the
request into the ERP by hand, and budget availability is confirmed through an
ad hoc email thread with Finance. Decomposing the process step by step and
timing each handoff shows a weighted average cycle time of **~7.8 business
days**, with **15%** of requests bounced back for missing information and
**8%** of manually re-keyed requests containing an error caught downstream.

This blueprint redesigns the process around a single e-procurement workflow
tool with a guided intake form, a real-time budget-check API, rules-based
routing, and a supplier confirmation portal. Holding the underlying policy
(who's allowed to approve what, and at what dollar threshold) constant and
changing only the process, tool, and people design, the future state is
projected to cut cycle time to **~1.7 business days (a 79% reduction)**,
eliminate manual re-key errors entirely, and free approximately **1.15 FTE**
of procurement-analyst time per month — currently spent on data entry and
email chasing — for exception handling and strategic sourcing work. All
figures are computed in [`calculate_impact.py`](calculate_impact.py) from
disclosed assumptions and written to [`impact_metrics.json`](impact_metrics.json);
nothing in this document is a rounded guess.

---

## 1. Process Scope and Decomposition Method

**Scope:** Non-catalog indirect-procurement requisitions under $50K, from the
moment a requester identifies a need through supplier confirmation of the
purchase order. Capital expenditures, sole-source contracts, and catalog
punch-out purchases are out of scope — they already follow a separate,
better-instrumented path.

**Method:** The process was decomposed into a swimlane model — one lane per
role (Requester, Manager, Procurement Analyst, Finance, Supplier) — with each
step in the lane it's actually performed in, not the lane it's nominally
"owned" by. For each step, three things were captured:

1. **Elapsed cycle time** — calendar time from step start to handoff,
   including queueing and wait time (e.g., sitting in an inbox), separate from
2. **Active effort** — hands-on-keyboard minutes for the role executing the
   step, and
3. **Failure mode** — what goes wrong at this step, how often, and what it
   costs when it does.

Separating cycle time from active effort matters: a step can be slow (long
elapsed time) without being expensive (little hands-on effort), or the
reverse. Conflating the two — as a single "time per step" figure would —
hides where the automation opportunity actually is. Here, the costly step for
the Procurement Analyst role isn't the slowest one; it's the combination of
manual re-key and budget-check chasing, which together account for the
majority of that role's active effort on this process (see Section 6).

---

## 2. Current-State Process Map

![Current-state swimlane process map](diagrams/current_state_process_map.png)

*(Vector PDF: [diagrams/current_state_process_map.pdf](diagrams/current_state_process_map.pdf))*

**Walkthrough:**

| # | Step | Owner | Elapsed Time | Failure Mode |
|---|------|-------|-------------:|--------------|
| 1 | Submit request (email or paper form) | Requester | ~1.0 day | 15% bounced back for missing fields |
| 2 | Approve request (email reply) | Manager | ~2.0 days | No SLA — waits on inbox triage |
| 3 | Re-key request into ERP | Procurement Analyst | ~1.5 days | 8% manual re-key error rate |
| 4 | Check budget (email thread with Finance) | Procurement Analyst ↔ Finance | ~2.0 days | Multi-round email back-and-forth, no system of record |
| 5 | Exception approval (~20% of requests, when budget is tight) | Finance Director | +3.0 days | Ad hoc — no defined criteria or SLA |
| 6 | Generate PO, email PDF to supplier | Procurement Analyst | ~0.5 day | — |
| 7 | Confirm receipt | Supplier → Requester | not tracked | 10% of POs have no confirmation on file |

Weighting the exception branch at its observed 20% frequency and adding the
expected rework overhead from steps 1 and 3 gives a blended cycle time of
**7.83 business days** (`impact_metrics.json → cycle_time.current_state_days`).

---

## 3. Root Cause Analysis

Four root causes recur across the pain points above, not one per step:

- **No system of record.** The request exists first as an email/paper form,
  then again as an ERP line item, then again as a PDF sent to the supplier.
  Every re-entry point is a place data can drift or an error can be
  introduced (the 8% re-key error rate at step 3).
- **No real-time budget visibility.** Procurement has no API or shared view
  into Finance's budget data, so every request requires a manual
  conversation to find out whether it's fundable — this is the single
  largest contributor to elapsed cycle time (step 4, 2.0 days).
- **No defined approval criteria for exceptions.** The 20% of requests that
  need Finance Director sign-off have no documented threshold or rubric, so
  each one is handled as a one-off, adding 3.0 days with high variance.
  Undefined exception criteria are a common driver of long approval tails —
  a process with clear routing rules resolves the routine 80% quickly and
  isolates true judgment calls to a smaller minority.
- **No confirmation loop.** Nothing in the current process requires the
  supplier's acknowledgment to be captured anywhere durable, which is why
  10% of completed POs have no confirmation on file at all — a downstream
  audit and dispute-resolution risk, not just a cycle-time one.

---

## 4. Future-State Design: Tool, Process, and People

The redesign changes all three dimensions together — a new tool without a
process and people redesign around it just digitizes the same delays.

### Tool

A single e-procurement workflow platform becomes the system of record for
the entire request lifecycle:

- **Guided intake form** with required-field validation at submission —
  the request literally cannot be routed until it's complete.
- **Real-time budget-check API** to the ERP/GL, replacing the manual email
  thread with an instant pass/fail plus remaining-budget figure shown to the
  requester before submission.
- **Rules-based routing engine** that auto-approves under a defined
  threshold, routes standard approvals to the Manager via mobile push with a
  24-hour SLA and auto-escalation, and routes only genuine exceptions to
  Finance against a documented approval matrix.
- **Auto-generated PO**, eliminating the manual re-key step entirely — the
  same structured data captured at intake becomes the PO.
- **Supplier confirmation portal** with a mandatory read-receipt, closing
  the loop the current process leaves open.

### Process

- Intake is standardized to one digital form with enforced required fields
  (eliminates the 15% missing-info bounce-back).
- Budget checking moves from a manual, asynchronous email exchange to a
  synchronous, real-time check at the point of submission.
- Approval SLAs are explicit and enforced by the system (24-hour manager
  SLA with auto-escalation) rather than implicit and unbounded.
- The exception path is governed by a documented approval matrix (dollar
  threshold × cost-center rules) instead of ad hoc judgment, which is also
  what narrows the exception rate itself from ~20% to a projected ~10% —
  requesters see the real-time budget check before submitting, so many
  would-be exceptions are corrected upfront instead of discovered downstream.
- PO generation and supplier notification become system actions, not manual
  ones, removing both the re-key error and the confirmation gap.

### People

- **Requesters** self-serve through the guided form; the training need shifts
  from "how do I fill out the paper form correctly" to a single short
  walkthrough of the new tool.
- **Managers** approve via mobile notification against a defined SLA, with
  auto-escalation removing the need for requesters to chase approvals
  manually.
- **Procurement Analysts** are the role most structurally changed: manual
  data entry and budget-chasing — the bulk of their current hands-on time
  on this process — are automated away. Their role is redefined toward
  exception handling (the ~10% of requests the system routes to a human
  for judgment) and toward supplier relationship management and strategic
  sourcing work that the current process leaves no time for.
- **Finance** moves from being pulled into ad hoc email threads on every
  request to owning a documented approval matrix and only reviewing the
  minority of requests that actually require judgment.

---

## 5. Future-State Process Map

![Future-state swimlane process map](diagrams/future_state_process_map.png)

*(Vector PDF: [diagrams/future_state_process_map.pdf](diagrams/future_state_process_map.pdf))*

Weighting the reduced exception rate (10%, down from 20%) at the new,
SLA-governed exception time (1.5 days, down from 3.0 ad hoc days), and adding
the residual missing-info rework overhead, gives a blended future-state cycle
time of **1.67 business days**, rounded to **1.7 days** for presentation
(`impact_metrics.json → cycle_time.future_state_days`).

---

## 6. Projected Impact

All figures below are computed in `calculate_impact.py` from the disclosed
assumptions listed in `impact_metrics.json → assumptions` (220 requisitions/
month, $55/hr fully loaded procurement-analyst rate, 166.7 hours/month per
FTE). They are not independently re-typed anywhere else in this document.

| Metric | Current State | Future State | Change |
|---|---:|---:|---:|
| Weighted cycle time | 7.83 days | 1.67 days | **–6.16 days (–78.7%)** |
| Missing-info rework rate | 15% | 2% | –13 pts |
| Manual re-key error rate | 8% | 0% | –8 pts |
| Supplier confirmation gap | 10% | 0% | –10 pts |
| Procurement Analyst effort / request | 54.0 min | 1.5 min | **–97.2%** |
| Procurement Analyst hours / month | 198.0 hrs | 5.5 hrs | –192.5 hrs |
| FTE capacity reallocated | — | — | **~1.15 FTE** |
| Estimated cost impact | — | — | **~$127,050 / year** |

The FTE and dollar figures are a **capacity-reallocation** estimate, not a
headcount-reduction one: the freed hours are reframed in Section 4 as time
redirected to exception handling and strategic sourcing, work the current
process structurally has no time for.

This same before/after instrumentation — step-level cycle time, effort, and
error rate — is also exactly the data an automation-opportunity assessment
would use to rank candidate processes; this blueprint's method extends
directly into that kind of prioritization exercise.

---

## 7. Implementation Roadmap

| Phase | Focus | Rough Duration |
|---|---|---:|
| 1. Discovery & design confirmation | Validate current-state timings with real process owners; finalize the approval matrix and dollar thresholds | 3–4 weeks |
| 2. Tool configuration | Configure intake form, routing rules, and budget-check API integration in the chosen e-procurement platform | 4–6 weeks |
| 3. Pilot | Run one business unit or cost-center group on the new process in parallel with the old one | 3–4 weeks |
| 4. UAT & sign-off | Requesters, managers, and Procurement Analysts test end-to-end scenarios (standard approval, exception routing, supplier confirmation) against defined acceptance criteria before cutover | 2 weeks |
| 5. Rollout & role transition | Org-wide cutover; Procurement Analyst role transition plan (exception handling + sourcing) takes effect | 2–3 weeks |
| 6. Stabilization | Monitor cycle time, exception rate, and confirmation-gap metrics against the projections above; adjust routing rules | ongoing, 60 days |

---

## 8. Limitations and Assumptions

- **Synthetic data.** Every timing, error rate, and dollar figure in this
  document is a disclosed, hand-authored assumption chosen to be
  directionally realistic for a mid-size organization's indirect-procurement
  process — not an empirical measurement. The value of this artifact is the
  decomposition and future-state-design *method*, which applies unchanged to
  a real process once real timing and error data are substituted in.
- **Single process family.** This blueprint covers non-catalog indirect
  requisitions only; capital expenditures, sole-source contracts, and
  catalog punch-out purchases would each need their own current-state
  timing data before this method could be extended to them.
- **Effort vs. cycle time.** The FTE and cost savings in Section 6 are driven
  by *active effort* reduction, not elapsed cycle-time reduction — the two
  are tracked separately throughout precisely so the savings estimate isn't
  overstated by counting time the analyst was never actually working during.
- **Exception-rate reduction is a modeling assumption**, not a directly
  measured one: it assumes that surfacing the real-time budget check to
  requesters before submission causes some current exceptions to be
  self-corrected upfront. A real implementation would validate this against
  pilot data before it's used in a business case.

---

## Appendix: Reproducing This Analysis

```bash
python3 calculate_impact.py      # writes impact_metrics.json
python3 generate_diagrams.py     # writes diagrams/*.pdf and *.png
python3 build_case_study_pdf.py  # assembles Process_Blueprint_Case_Study.pdf
```

See [README.md](README.md) for the full project structure.
