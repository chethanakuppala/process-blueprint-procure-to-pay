"""
Current-state / future-state swimlane process maps for the Procure-to-Pay
(requisition-to-PO) process blueprint. Renders directly to vector PDF and
PNG with matplotlib -- no external diagramming tool required.

Run:
    python3 generate_diagrams.py
Writes (into diagrams/):
    current_state_process_map.pdf / .png
    future_state_process_map.pdf / .png
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diagrams")
os.makedirs(OUT_DIR, exist_ok=True)

# ---- palette ----------------------------------------------------------------
INK = "#1f2933"
MUTED = "#52606d"
LANE_BG_A = "#f5f7fa"
LANE_BG_B = "#eef1f5"
LANE_LINE = "#cbd2d9"

MANUAL_FILL = "#fbe9e7"
MANUAL_EDGE = "#c0533f"
NEUTRAL_FILL = "#ffffff"
NEUTRAL_EDGE = "#3e4c59"
AUTO_FILL = "#e3f6f0"
AUTO_EDGE = "#1f7a5c"
BRANCH_EDGE = "#9aa5b1"

LANE_LABEL_X = -0.35  # left edge of the lane band, in axes data coords


def draw_lanes(ax, lanes, x0, x1):
    n = len(lanes)
    for i, name in enumerate(lanes):
        y = n - 1 - i
        bg = LANE_BG_A if i % 2 == 0 else LANE_BG_B
        ax.axhspan(y - 0.5, y + 0.5, xmin=0, xmax=1, color=bg, zorder=0)
        ax.text(
            LANE_LABEL_X - 0.15, y, name, ha="right", va="center",
            fontsize=10.5, fontweight="bold", color=INK,
        )
        ax.plot([LANE_LABEL_X, x1 + 0.5], [y - 0.5, y - 0.5], color=LANE_LINE, lw=0.8, zorder=1)
    ax.plot([LANE_LABEL_X, x1 + 0.5], [n - 0.5, n - 0.5], color=LANE_LINE, lw=0.8, zorder=1)
    ax.plot([LANE_LABEL_X, LANE_LABEL_X], [-0.5, n - 0.5], color=LANE_LINE, lw=0.8, zorder=1)


def lane_y(lanes, name):
    n = len(lanes)
    return n - 1 - lanes.index(name)


class Box:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    @property
    def left(self):
        return (self.x - self.w / 2, self.y)

    @property
    def right(self):
        return (self.x + self.w / 2, self.y)

    @property
    def top(self):
        return (self.x, self.y + self.h / 2)

    @property
    def bottom(self):
        return (self.x, self.y - self.h / 2)


def box(ax, x, lane_y_val, title, subtitle, time_label, kind="neutral", w=1.72, h=0.86):
    fill, edge = {
        "manual": (MANUAL_FILL, MANUAL_EDGE),
        "auto": (AUTO_FILL, AUTO_EDGE),
        "neutral": (NEUTRAL_FILL, NEUTRAL_EDGE),
    }[kind]
    patch = FancyBboxPatch(
        (x - w / 2, lane_y_val - h / 2), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.07",
        linewidth=1.5, edgecolor=edge, facecolor=fill, zorder=3,
    )
    ax.add_patch(patch)
    ax.text(x, lane_y_val + h / 2 - 0.20, title, ha="center", va="center",
             fontsize=9.6, fontweight="bold", color=INK, zorder=4)
    ax.text(x, lane_y_val, subtitle, ha="center", va="center",
             fontsize=7.7, color=MUTED, zorder=4, linespacing=1.5)
    if time_label:
        ax.text(x, lane_y_val - h / 2 + 0.16, time_label, ha="center", va="center",
                 fontsize=7.9, color=edge, fontweight="bold", zorder=4)
    return Box(x, lane_y_val, w, h)


def elbow(ax, b1, b2, dashed=False, color=None, label=None, via="right-left"):
    """Connector between two box edges. `via` picks the exit/entry sides."""
    color = color or MUTED
    side1, side2 = via.split("-")
    p1 = getattr(b1, side1)
    p2 = getattr(b2, side2)
    same_x = abs(p1[0] - p2[0]) < 0.03
    same_y = abs(p1[1] - p2[1]) < 0.03

    if same_x or same_y:
        conn = "arc3,rad=0"
    elif via == "right-left":
        rad = 0.28 if p2[1] > p1[1] else -0.28
        conn = f"arc3,rad={rad}"
    elif via in ("bottom-top", "top-bottom"):
        rad = 0.28 if p2[0] > p1[0] else -0.28
        conn = f"arc3,rad={rad}"
    else:
        conn = "arc3,rad=0"

    a = FancyArrowPatch(
        p1, p2, arrowstyle="-|>", mutation_scale=13,
        linewidth=1.3, color=color,
        linestyle="--" if dashed else "-",
        connectionstyle=conn,
        zorder=2, shrinkA=3, shrinkB=3,
    )
    ax.add_patch(a)
    if label:
        if via in ("bottom-top", "top-bottom"):
            mx = min(p1[0], p2[0]) - 0.58
            my = p1[1] + 0.18 * (p2[1] - p1[1])
        else:
            mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + 0.22
        ax.text(mx, my, label, ha="center", va="center", fontsize=7.3,
                 color=color, style="italic", zorder=5,
                 bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9))


def finalize(fig, ax, x0, x1, lanes, title, footer):
    ax.set_xlim(LANE_LABEL_X - 3.05, x1 + 1.0)
    ax.set_ylim(-1.05, len(lanes) - 0.5 + 0.55)
    ax.axis("off")
    ax.set_title(title, fontsize=15, fontweight="bold", color=INK, loc="left", pad=14)
    fig.text(0.5, 0.015, footer, ha="center", fontsize=7.8, color=MUTED)


def legend(ax, x, y, items, dx=2.55):
    for i, (label, kind) in enumerate(items):
        fill, edge = {
            "manual": (MANUAL_FILL, MANUAL_EDGE),
            "auto": (AUTO_FILL, AUTO_EDGE),
            "neutral": (NEUTRAL_FILL, NEUTRAL_EDGE),
        }[kind]
        xx = x + i * dx
        ax.add_patch(FancyBboxPatch((xx, y - 0.1), 0.28, 0.2, boxstyle="round,pad=0.01,rounding_size=0.03",
                                     linewidth=1.2, edgecolor=edge, facecolor=fill, zorder=5))
        ax.text(xx + 0.4, y, label, fontsize=8.0, va="center", color=INK, zorder=5)


# ============================================================================
# CURRENT STATE
# ============================================================================

def build_current_state():
    lanes = ["Requester", "Manager", "Procurement Analyst", "Finance"]
    fig, ax = plt.subplots(figsize=(13.5, 6.6))
    x0, x1 = 0.5, 10.9
    draw_lanes(ax, lanes, x0, x1)

    b1 = box(ax, 1.1, lane_y(lanes, "Requester"), "Submit Request",
              "email or paper form", "~1.0 day", "manual")
    b2 = box(ax, 3.1, lane_y(lanes, "Manager"), "Approve Request",
              "email reply · no SLA", "~2.0 days", "manual")
    b3 = box(ax, 5.1, lane_y(lanes, "Procurement Analyst"), "Re-key into ERP",
              "manual entry", "~1.5 d · 8% error", "manual")
    b4 = box(ax, 7.1, lane_y(lanes, "Procurement Analyst"), "Check Budget",
              "email thread w/ Finance", "~2.0 days", "manual")
    b5 = box(ax, 7.1, lane_y(lanes, "Finance"), "Exception Approval",
              "ad hoc, Finance Director\n(~20% of requests)", "~3.0 days", "manual", h=1.0)
    b6 = box(ax, 9.3, lane_y(lanes, "Procurement Analyst"), "Generate PO",
              "email PDF to supplier", "~0.5 day", "manual")
    b7 = box(ax, 9.3, lane_y(lanes, "Requester"), "Confirm Receipt",
              "email · 10% untracked", "not tracked", "manual")

    elbow(ax, b1, b2, via="right-left")
    elbow(ax, b2, b3, via="right-left")
    elbow(ax, b3, b4, via="right-left")
    elbow(ax, b4, b5, via="bottom-top", dashed=True, color=BRANCH_EDGE, label="~20%")
    elbow(ax, b5, b6, via="top-bottom", dashed=True, color=BRANCH_EDGE)
    elbow(ax, b4, b6, via="right-left")
    elbow(ax, b6, b7, via="top-bottom")

    ax.text(1.1, lane_y(lanes, "Requester") + 0.62, "~15% bounced back for missing info",
             fontsize=7.4, color=MANUAL_EDGE, ha="center", style="italic")

    legend(ax, 0.5, -0.85, [("Manual, email-based, or disconnected-system step", "manual")], dx=0)
    finalize(
        fig, ax, x0, x1, lanes,
        "Current State — Requisition-to-PO (Indirect Procurement)",
        "Weighted average cycle time ≈ 7.8 business days · synthetic data — see impact_metrics.json for the calculation",
    )
    fig.tight_layout(rect=[0, 0.035, 1, 1])
    fig.savefig(os.path.join(OUT_DIR, "current_state_process_map.pdf"))
    fig.savefig(os.path.join(OUT_DIR, "current_state_process_map.png"), dpi=220)
    plt.close(fig)


# ============================================================================
# FUTURE STATE
# ============================================================================

def build_future_state():
    lanes = ["Requester", "e-Procurement Platform", "Manager", "Procurement Analyst", "Finance"]
    fig, ax = plt.subplots(figsize=(13.5, 7.4))
    x0, x1 = 0.5, 10.9
    draw_lanes(ax, lanes, x0, x1)

    b1 = box(ax, 1.1, lane_y(lanes, "Requester"), "Submit Request",
              "guided digital form,\nrequired fields enforced", "~0.25 day", "auto")
    b2 = box(ax, 3.3, lane_y(lanes, "e-Procurement Platform"), "Auto Budget Check",
              "real-time API to ERP/GL", "instant", "auto")
    b3 = box(ax, 5.5, lane_y(lanes, "Manager"), "Approve Request",
              "mobile push · 24h SLA,\nauto-escalation", "~1.0 day", "auto")
    b4 = box(ax, 5.5, lane_y(lanes, "Finance"), "Exception Approval",
              "defined approval matrix\n(~10% of requests)", "~1.5 days", "neutral", h=1.0)
    b5 = box(ax, 7.7, lane_y(lanes, "e-Procurement Platform"), "Auto-Generate PO",
              "system-generated, no re-key", "instant", "auto")
    b6 = box(ax, 9.9, lane_y(lanes, "Requester"), "Confirm via Portal",
              "mandatory read-receipt", "~0.25 day", "auto")

    elbow(ax, b1, b2, via="right-left")
    elbow(ax, b2, b3, via="right-left")
    elbow(ax, b3, b4, via="bottom-top", dashed=True, color=BRANCH_EDGE, label="~10%")
    elbow(ax, b4, b5, via="top-bottom", dashed=True, color=BRANCH_EDGE)
    elbow(ax, b3, b5, via="right-left")
    elbow(ax, b5, b6, via="right-left")

    callout = box(ax, 3.3, lane_y(lanes, "Procurement Analyst"), "Role redefined",
                   "Exception handling +\nstrategic sourcing —\nno manual data entry",
                   "", "neutral", w=3.1, h=1.05)
    callout_patch = ax.patches[-1]
    callout_patch.set_linestyle((0, (3, 2)))

    legend(ax, 0.5, -0.9,
           [("Automated / self-service step", "auto"), ("Human review, defined SLA", "neutral")], dx=3.4)
    finalize(
        fig, ax, x0, x1, lanes,
        "Future State — Requisition-to-PO (Indirect Procurement)",
        "Projected weighted average cycle time ≈ 1.7 business days (–79%) · see impact_metrics.json for the calculation",
    )
    fig.tight_layout(rect=[0, 0.035, 1, 1])
    fig.savefig(os.path.join(OUT_DIR, "future_state_process_map.pdf"))
    fig.savefig(os.path.join(OUT_DIR, "future_state_process_map.png"), dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    build_current_state()
    build_future_state()
    print("Wrote diagrams to", OUT_DIR)
