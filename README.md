# Process Blueprint: Requisition-to-PO (Indirect Procurement)

A current-state → future-state **process, tool, and people** redesign for a
synthetic indirect-procurement requisition workflow — built as a portfolio
piece to demonstrate process decomposition, future-state blueprinting, and
automation-impact modeling for business-process-analyst roles.

**This is a synthetic exercise.** The process, organization, and every figure
in this project are constructed to be directionally realistic, not measured
from a real company. The point is the *method* — swimlane decomposition,
root-cause analysis, and a tool/process/people future-state design, all
backed by a calculation engine rather than hand-typed numbers — which
transfers unchanged to a real process once real data is substituted in.

## What this demonstrates

- **Process decomposition** — breaking a multi-role workflow into
  swimlaned steps, separating *elapsed cycle time* from *active effort* and
  *failure mode* at each step (rather than one blended "time per step"
  number that would hide where the actual cost sits).
- **Current-state → future-state blueprinting** — a redesign that changes
  tool, process, and people together, not just "add a system."
- **Automation-opportunity / impact modeling** — the same before/after
  instrumentation (cycle time, effort-minutes, error rate) used here to
  project savings for one process is exactly what an automation-opportunity
  assessment uses to rank several candidate processes against each other.

## Structure

```
process-blueprint-procure-to-pay/
├── calculate_impact.py          # cycle-time, effort, and cost-savings model → impact_metrics.json
├── generate_diagrams.py         # renders the two swimlane process maps (PDF + PNG)
├── build_case_study_pdf.py      # assembles the polished, single-file case study PDF
├── impact_metrics.json          # generated — every number cited in the write-up comes from here
├── CASE_STUDY.md                # full written analysis (source of truth for the narrative)
├── Process_Blueprint_Case_Study.pdf   # generated — polished single-file deliverable
└── diagrams/
    ├── current_state_process_map.pdf / .png
    └── future_state_process_map.pdf / .png
```

## How to reproduce

```bash
pip install -r requirements.txt
python3 calculate_impact.py        # writes impact_metrics.json
python3 generate_diagrams.py       # writes diagrams/*.pdf and *.png
python3 build_case_study_pdf.py    # writes Process_Blueprint_Case_Study.pdf
```

Run them in that order — the diagrams and PDF both read `impact_metrics.json`
so the numbers in every deliverable stay in sync with the model.

## Start here

- [`Process_Blueprint_Case_Study.pdf`](Process_Blueprint_Case_Study.pdf) — the
  single polished deliverable (cover page, current/future-state maps,
  root-cause analysis, tool/process/people design, projected impact,
  implementation roadmap).
- [`CASE_STUDY.md`](CASE_STUDY.md) — the same narrative in Markdown, if a PDF
  viewer isn't convenient.
- [`diagrams/`](diagrams) — the two process maps as standalone vector PDFs,
  if you want the current-state / future-state maps on their own.
