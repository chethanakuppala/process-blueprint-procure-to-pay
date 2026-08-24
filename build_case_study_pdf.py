"""
Assembles the polished, single-file case study PDF from impact_metrics.json
and the generated diagrams. Run calculate_impact.py and generate_diagrams.py
first.

Run:
    python3 build_case_study_pdf.py
Writes:
    Process_Blueprint_Case_Study.pdf
"""

import json
import os

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
    PageBreak, HRFlowable, KeepTogether,
)

BASE = os.path.dirname(os.path.abspath(__file__))
DIAGRAMS = os.path.join(BASE, "diagrams")

with open(os.path.join(BASE, "impact_metrics.json")) as f:
    M = json.load(f)

INK = colors.HexColor("#1f2933")
MUTED = colors.HexColor("#52606d")
ACCENT = colors.HexColor("#1f7a5c")
MANUAL = colors.HexColor("#c0533f")
RULE = colors.HexColor("#cbd2d9")
HEAD_BG = colors.HexColor("#eef1f5")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle("CoverTitle", fontName="Helvetica-Bold", fontSize=24, leading=29,
                           textColor=INK, spaceAfter=6))
styles.add(ParagraphStyle("CoverSubtitle", fontName="Helvetica", fontSize=13.5, leading=18,
                           textColor=MUTED, spaceAfter=18))
styles.add(ParagraphStyle("CoverMeta", fontName="Helvetica", fontSize=9.5, leading=14,
                           textColor=MUTED))
styles.add(ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=15, leading=19,
                           textColor=INK, spaceBefore=18, spaceAfter=8))
styles.add(ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=11.5, leading=15,
                           textColor=INK, spaceBefore=12, spaceAfter=5))
styles.add(ParagraphStyle("Body", fontName="Helvetica", fontSize=9.7, leading=14.5,
                           textColor=INK, spaceAfter=8, alignment=0))
styles.add(ParagraphStyle("Caption", fontName="Helvetica-Oblique", fontSize=8.3, leading=11,
                           textColor=MUTED, spaceBefore=4, spaceAfter=10))
styles.add(ParagraphStyle("BulletP", fontName="Helvetica", fontSize=9.7, leading=14.5,
                           textColor=INK, leftIndent=14, bulletIndent=2, spaceAfter=5))
styles.add(ParagraphStyle("TableCell", fontName="Helvetica", fontSize=8.4, leading=11,
                           textColor=INK))
styles.add(ParagraphStyle("TableHead", fontName="Helvetica-Bold", fontSize=8.4, leading=11,
                           textColor=colors.white))
styles.add(ParagraphStyle("Metric", fontName="Helvetica-Bold", fontSize=8.6, leading=11,
                           textColor=ACCENT))


def P(text, style="Body"):
    return Paragraph(text, styles[style])


def rule():
    return HRFlowable(width="100%", thickness=0.7, color=RULE, spaceBefore=2, spaceAfter=10)


def bullets(items):
    return [P(f"&bull;&nbsp;&nbsp;{t}", "BulletP") for t in items]


def make_table(header, rows, col_widths, align_right_from=1):
    data = [[P(h, "TableHead") for h in header]] + [
        [P(str(c), "TableCell") for c in row] for row in rows
    ]
    t = Table(data, colWidths=col_widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), INK),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, HEAD_BG]),
        ("GRID", (0, 0), (-1, -1), 0.5, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    t.setStyle(TableStyle(style))
    return t


def diagram_image(filename, caption):
    path = os.path.join(DIAGRAMS, filename)
    img = Image(path)
    max_w = 6.9 * inch
    ratio = img.imageHeight / img.imageWidth
    img.drawWidth = max_w
    img.drawHeight = max_w * ratio
    return [img, P(caption, "Caption")]


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.5)
    canvas.line(0.75 * inch, 0.65 * inch, letter[0] - 0.75 * inch, 0.65 * inch)
    canvas.setFont("Helvetica", 7.7)
    canvas.setFillColor(MUTED)
    canvas.drawString(0.75 * inch, 0.48 * inch,
                       "Process Blueprint: Requisition-to-PO — synthetic portfolio case study")
    canvas.drawRightString(letter[0] - 0.75 * inch, 0.48 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build():
    doc = SimpleDocTemplate(
        os.path.join(BASE, "Process_Blueprint_Case_Study.pdf"),
        pagesize=letter,
        topMargin=0.85 * inch, bottomMargin=0.85 * inch,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        title="Process Blueprint: Requisition-to-PO",
        author="Chethana Kuppala",
    )
    S = []

    # ---- Cover ----
    S.append(Spacer(1, 1.6 * inch))
    S.append(P("Process Blueprint", "CoverTitle"))
    S.append(P("Requisition-to-PO (Indirect Procurement)", "CoverTitle"))
    S.append(P("A current-state &rarr; future-state process, tool, and people redesign", "CoverSubtitle"))
    S.append(rule())
    S.append(P(
        "<b>Synthetic case study.</b> The process, organization, and every figure in this "
        "document are constructed to demonstrate a process-decomposition and future-state-design "
        "methodology. They are not drawn from, and are not claimed to represent, any real "
        "employer's data.",
        "Body",
    ))
    S.append(Spacer(1, 0.5 * inch))
    S.append(P("Prepared by Chethana Kuppala &middot; chethsssk@gmail.com", "CoverMeta"))
    S.append(P("Portfolio case study &mdash; process decomposition, future-state design, automation impact modeling", "CoverMeta"))
    S.append(PageBreak())

    # ---- Executive Summary ----
    S.append(P("Executive Summary", "H1"))
    S.append(rule())
    S.append(P(
        "The indirect-procurement requisition-to-PO process at the modeled organization runs "
        "almost entirely on email and manual data entry: a requester emails a form, a manager "
        "approves by email reply, a procurement analyst re-keys the request into the ERP by hand, "
        "and budget availability is confirmed through an ad hoc email thread with Finance. "
        f"Decomposing the process step by step and timing each handoff shows a weighted average "
        f"cycle time of <b>~{M['cycle_time']['current_state_days']:.1f} business days</b>, with "
        f"<b>{M['quality']['missing_info_rework_rate']['current']*100:.0f}%</b> of requests bounced "
        f"back for missing information and <b>{M['quality']['manual_rekey_error_rate']['current']*100:.0f}%</b> "
        "of manually re-keyed requests containing an error caught downstream.",
        "Body",
    ))
    S.append(P(
        "This blueprint redesigns the process around a single e-procurement workflow tool with a "
        "guided intake form, a real-time budget-check API, rules-based routing, and a supplier "
        "confirmation portal. Holding the underlying policy constant and changing only the "
        f"process, tool, and people design, the future state is projected to cut cycle time to "
        f"<b>~{M['cycle_time']['future_state_days']:.1f} business days "
        f"(a {M['cycle_time']['reduction_pct']*100:.0f}% reduction)</b>, eliminate manual re-key "
        f"errors entirely, and free approximately <b>{M['procurement_analyst_effort']['fte_reallocated']:.2f} FTE</b> "
        "of procurement-analyst time per month for exception handling and strategic sourcing work. "
        "All figures are computed in <font face='Courier'>calculate_impact.py</font> from "
        "disclosed assumptions.",
        "Body",
    ))

    # ---- Section 1 ----
    S.append(P("1. Process Scope and Decomposition Method", "H1"))
    S.append(rule())
    S.append(P(
        "<b>Scope:</b> Non-catalog indirect-procurement requisitions under $50K, from the moment "
        "a requester identifies a need through supplier confirmation of the purchase order. "
        "Capital expenditures, sole-source contracts, and catalog punch-out purchases are out of "
        "scope &mdash; they already follow a separate, better-instrumented path.",
        "Body",
    ))
    S.append(P(
        "<b>Method:</b> The process was decomposed into a swimlane model &mdash; one lane per role "
        "(Requester, Manager, Procurement Analyst, Finance, Supplier) &mdash; with each step placed "
        "in the lane it's actually performed in, not the lane it's nominally “owned” by. "
        "For each step, three things were captured:",
        "Body",
    ))
    S += bullets([
        "<b>Elapsed cycle time</b> &mdash; calendar time from step start to handoff, including queueing and wait time, separate from",
        "<b>Active effort</b> &mdash; hands-on-keyboard minutes for the role executing the step, and",
        "<b>Failure mode</b> &mdash; what goes wrong at this step, how often, and what it costs when it does.",
    ])
    S.append(P(
        "Separating cycle time from active effort matters: a step can be slow without being "
        "expensive, or the reverse. Conflating the two hides where the automation opportunity "
        "actually is &mdash; here, the costly step for the Procurement Analyst role is the "
        "combination of manual re-key and budget-check chasing, which together account for the "
        "majority of that role's active effort on this process (Section 6).",
        "Body",
    ))

    # ---- Section 2: current state ----
    S.append(PageBreak())
    S.append(P("2. Current-State Process Map", "H1"))
    S.append(rule())
    S += diagram_image(
        "current_state_process_map.png",
        "Figure 1. Current-state swimlane process map. Vector source: diagrams/current_state_process_map.pdf",
    )
    S.append(P("Walkthrough", "H2"))
    header = ["#", "Step", "Owner", "Elapsed Time", "Failure Mode"]
    rows = [
        ["1", "Submit request (email/paper form)", "Requester", "~1.0 day", "15% bounced back for missing fields"],
        ["2", "Approve request (email reply)", "Manager", "~2.0 days", "No SLA — waits on inbox triage"],
        ["3", "Re-key request into ERP", "Procurement Analyst", "~1.5 days", "8% manual re-key error rate"],
        ["4", "Check budget (email thread w/ Finance)", "Procurement ↔ Finance", "~2.0 days", "Multi-round email, no system of record"],
        ["5", "Exception approval (~20% of requests)", "Finance Director", "+3.0 days", "Ad hoc — no defined criteria or SLA"],
        ["6", "Generate PO, email PDF to supplier", "Procurement Analyst", "~0.5 day", "—"],
        ["7", "Confirm receipt", "Supplier → Requester", "not tracked", "10% of POs have no confirmation on file"],
    ]
    S.append(make_table(header, rows, [0.28 * inch, 2.1 * inch, 1.25 * inch, 0.85 * inch, 2.02 * inch]))
    S.append(Spacer(1, 8))
    S.append(P(
        f"Weighting the exception branch at its observed 20% frequency and adding the expected "
        f"rework overhead from steps 1 and 3 gives a blended cycle time of "
        f"<b>{M['cycle_time']['current_state_days']:.2f} business days</b> "
        "(<font face='Courier'>impact_metrics.json &rarr; cycle_time.current_state_days</font>).",
        "Body",
    ))

    # ---- Section 3: root cause ----
    S.append(P("3. Root Cause Analysis", "H1"))
    S.append(rule())
    S.append(P("Four root causes recur across the pain points above, not one per step:", "Body"))
    S += bullets([
        "<b>No system of record.</b> The request exists first as an email/form, then again as an ERP line item, then again as a PDF sent to the supplier &mdash; every re-entry point is a place data can drift or an error can be introduced.",
        "<b>No real-time budget visibility.</b> Procurement has no API or shared view into Finance's budget data, so every request requires a manual conversation to find out whether it's fundable &mdash; the single largest contributor to elapsed cycle time.",
        "<b>No defined approval criteria for exceptions.</b> The ~20% of requests needing Finance Director sign-off have no documented threshold or rubric, so each is handled as a one-off, adding 3.0 days with high variance.",
        "<b>No confirmation loop.</b> Nothing requires the supplier's acknowledgment to be captured anywhere durable &mdash; why 10% of completed POs have no confirmation on file, an audit and dispute-resolution risk beyond just cycle time.",
    ])

    # ---- Section 4: future state design ----
    S.append(PageBreak())
    S.append(P("4. Future-State Design: Tool, Process, and People", "H1"))
    S.append(rule())
    S.append(P(
        "The redesign changes all three dimensions together &mdash; a new tool without a process "
        "and people redesign around it just digitizes the same delays.",
        "Body",
    ))
    S.append(P("Tool", "H2"))
    S += bullets([
        "<b>Guided intake form</b> with required-field validation at submission &mdash; the request cannot be routed until it's complete.",
        "<b>Real-time budget-check API</b> to the ERP/GL, replacing the manual email thread with an instant pass/fail and remaining-budget figure.",
        "<b>Rules-based routing engine</b> that auto-approves under a defined threshold and routes only genuine exceptions to Finance against a documented approval matrix.",
        "<b>Auto-generated PO</b>, eliminating the manual re-key step entirely.",
        "<b>Supplier confirmation portal</b> with a mandatory read-receipt, closing the loop the current process leaves open.",
    ])
    S.append(P("Process", "H2"))
    S += bullets([
        "Intake standardized to one digital form with enforced required fields (eliminates the 15% missing-info bounce-back).",
        "Budget checking moves from manual, asynchronous email to a synchronous, real-time check at submission.",
        "Approval SLAs are explicit and system-enforced (24-hour manager SLA with auto-escalation) rather than implicit and unbounded.",
        "The exception path is governed by a documented approval matrix, which also narrows the exception rate itself from ~20% to a projected ~10% &mdash; requesters see the real-time budget check before submitting, correcting many would-be exceptions upfront.",
        "PO generation and supplier notification become system actions, removing both the re-key error and the confirmation gap.",
    ])
    S.append(P("People", "H2"))
    S += bullets([
        "<b>Requesters</b> self-serve through the guided form; training shifts from form mechanics to a short tool walkthrough.",
        "<b>Managers</b> approve via mobile notification against a defined SLA, with auto-escalation removing the need to chase approvals manually.",
        "<b>Procurement Analysts</b> are the role most structurally changed: manual data entry and budget-chasing &mdash; the bulk of current hands-on time &mdash; are automated away. The role is redefined toward exception handling and strategic sourcing work the current process leaves no time for.",
        "<b>Finance</b> moves from ad hoc email threads on every request to owning a documented approval matrix, reviewing only the minority of requests that genuinely require judgment.",
    ])

    # ---- Section 5: future state map ----
    S.append(PageBreak())
    S.append(P("5. Future-State Process Map", "H1"))
    S.append(rule())
    S += diagram_image(
        "future_state_process_map.png",
        "Figure 2. Future-state swimlane process map. Vector source: diagrams/future_state_process_map.pdf",
    )
    S.append(P(
        f"Weighting the reduced exception rate (10%, down from 20%) at the new, SLA-governed "
        f"exception time (1.5 days, down from 3.0 ad hoc days) gives a blended future-state cycle "
        f"time of <b>{M['cycle_time']['future_state_days']:.2f} business days</b> "
        "(<font face='Courier'>impact_metrics.json &rarr; cycle_time.future_state_days</font>).",
        "Body",
    ))

    # ---- Section 6: impact ----
    S.append(P("6. Projected Impact", "H1"))
    S.append(rule())
    S.append(P(
        "All figures below are computed in <font face='Courier'>calculate_impact.py</font> from "
        "the disclosed assumptions in <font face='Courier'>impact_metrics.json &rarr; assumptions</font> "
        f"({M['assumptions']['monthly_po_volume']} requisitions/month, "
        f"${M['assumptions']['loaded_hourly_rate_usd']}/hr fully loaded procurement-analyst rate, "
        f"{M['assumptions']['fte_hours_per_month']} hours/month per FTE).",
        "Body",
    ))
    impact_header = ["Metric", "Current State", "Future State", "Change"]
    impact_rows = [
        ["Weighted cycle time",
         f"{M['cycle_time']['current_state_days']:.2f} days",
         f"{M['cycle_time']['future_state_days']:.2f} days",
         f"-{M['cycle_time']['reduction_days']:.2f} days (-{M['cycle_time']['reduction_pct']*100:.1f}%)"],
        ["Missing-info rework rate",
         f"{M['quality']['missing_info_rework_rate']['current']*100:.0f}%",
         f"{M['quality']['missing_info_rework_rate']['future']*100:.0f}%",
         f"-{(M['quality']['missing_info_rework_rate']['current']-M['quality']['missing_info_rework_rate']['future'])*100:.0f} pts"],
        ["Manual re-key error rate",
         f"{M['quality']['manual_rekey_error_rate']['current']*100:.0f}%",
         f"{M['quality']['manual_rekey_error_rate']['future']*100:.0f}%",
         f"-{(M['quality']['manual_rekey_error_rate']['current']-M['quality']['manual_rekey_error_rate']['future'])*100:.0f} pts"],
        ["Supplier confirmation gap",
         f"{M['quality']['supplier_confirmation_gap_rate']['current']*100:.0f}%",
         f"{M['quality']['supplier_confirmation_gap_rate']['future']*100:.0f}%",
         f"-{(M['quality']['supplier_confirmation_gap_rate']['current']-M['quality']['supplier_confirmation_gap_rate']['future'])*100:.0f} pts"],
        ["Procurement Analyst effort / request",
         f"{M['procurement_analyst_effort']['current_minutes_per_request']:.1f} min",
         f"{M['procurement_analyst_effort']['future_minutes_per_request']:.1f} min",
         f"-{M['procurement_analyst_effort']['reduction_pct']*100:.1f}%"],
        ["Procurement Analyst hours / month",
         f"{M['procurement_analyst_effort']['current_hours_per_month']:.1f} hrs",
         f"{M['procurement_analyst_effort']['future_hours_per_month']:.1f} hrs",
         f"-{M['procurement_analyst_effort']['hours_saved_per_month']:.1f} hrs"],
        ["FTE capacity reallocated", "—", "—", f"~{M['procurement_analyst_effort']['fte_reallocated']:.2f} FTE"],
        ["Estimated cost impact", "—", "—", f"~${M['cost_impact']['annual_savings_usd']:,.0f} / year"],
    ]
    S.append(make_table(impact_header, impact_rows,
                         [2.3 * inch, 1.4 * inch, 1.4 * inch, 1.4 * inch]))
    S.append(Spacer(1, 8))
    S.append(P(
        "The FTE and dollar figures are a <b>capacity-reallocation</b> estimate, not a "
        "headcount-reduction one: the freed hours are reframed in Section 4 as time redirected to "
        "exception handling and strategic sourcing, work the current process structurally has no "
        "time for. This same before/after instrumentation &mdash; step-level cycle time, effort, "
        "and error rate &mdash; is also exactly the data an automation-opportunity assessment would "
        "use to rank candidate processes; this blueprint's method extends directly into that kind "
        "of prioritization exercise.",
        "Body",
    ))

    # ---- Section 7: roadmap ----
    S.append(PageBreak())
    S.append(P("7. Implementation Roadmap", "H1"))
    S.append(rule())
    roadmap_header = ["Phase", "Focus", "Duration"]
    roadmap_rows = [
        ["1. Discovery & design confirmation", "Validate current-state timings with real process owners; finalize the approval matrix and dollar thresholds", "3–4 weeks"],
        ["2. Tool configuration", "Configure intake form, routing rules, and budget-check API integration in the chosen e-procurement platform", "4–6 weeks"],
        ["3. Pilot", "Run one business unit on the new process in parallel with the old one", "3–4 weeks"],
        ["4. UAT & sign-off", "Requesters, managers, and Procurement Analysts test end-to-end scenarios against defined acceptance criteria before cutover", "2 weeks"],
        ["5. Rollout & role transition", "Org-wide cutover; Procurement Analyst role transition plan takes effect", "2–3 weeks"],
        ["6. Stabilization", "Monitor cycle time, exception rate, and confirmation-gap metrics against projections; adjust routing rules", "60 days, ongoing"],
    ]
    S.append(make_table(roadmap_header, roadmap_rows, [1.7 * inch, 4.1 * inch, 1.7 * inch]))

    # ---- Section 8: limitations ----
    S.append(P("8. Limitations and Assumptions", "H1"))
    S.append(rule())
    S += bullets([
        "<b>Synthetic data.</b> Every timing, error rate, and dollar figure is a disclosed, hand-authored assumption chosen to be directionally realistic &mdash; not an empirical measurement. The value of this artifact is the decomposition and future-state-design method, which applies unchanged once real data is substituted in.",
        "<b>Single process family.</b> This blueprint covers non-catalog indirect requisitions only; capital expenditures, sole-source contracts, and catalog punch-out purchases would each need their own current-state timing data before extending this method to them.",
        "<b>Effort vs. cycle time.</b> The FTE and cost savings are driven by active-effort reduction, not elapsed cycle-time reduction &mdash; tracked separately throughout so the savings estimate isn't overstated by counting time the analyst was never actually working during.",
        "<b>Exception-rate reduction is a modeling assumption</b>, not a directly measured one. A real implementation would validate it against pilot data before use in a business case.",
    ])

    doc.build(S, onFirstPage=footer, onLaterPages=footer)
    print("Wrote", doc.filename)


if __name__ == "__main__":
    build()
