"""Draw the README policy and French claims charts from the replication outputs.

Run 'python docs/graphs.py' from the repository root. The standard library
suffices. Both charts use SVG text, a fixed viewBox and no external assets.
"""
import csv
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
REPLICATION = HERE.parent / "replication"
INK, MUTED, PAPER, RULE = "#172f46", "#405a69", "#fbfaf7", "#c9d6d6"
TEAL, OCHRE = "#00655e", "#984611"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(value, reference, tolerance=1e-12):
    if not math.isclose(value, reference, rel_tol=0, abs_tol=tolerance):
        raise ValueError(f"Chart data disagree with replication: {value} vs {reference}")


class Figure:
    """A small self-contained vector figure with a shared editorial style."""

    def __init__(self, height, title, description):
        self.elements = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{height}" '
            f'viewBox="0 0 760 {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="desc">{escape(description)}</desc>',
            f'<rect width="760" height="{height}" fill="{PAPER}"/>',
            '<g font-family="Arial,Helvetica,sans-serif">',
        ]
        self.text(28, 44, title, 31, bold=True)

    def text(self, x, y, label, size=21, color=INK, align="start", bold=False):
        weight = "bold" if bold else "normal"
        self.elements.append(
            f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" '
            f'text-anchor="{align}" font-weight="{weight}">{escape(str(label))}</text>'
        )

    def line(self, x1, y1, x2, y2, color=RULE, width=1.4, dashed=False):
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        self.elements.append(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{width}"{dash}/>'
        )

    def dot(self, x, y, stroke, fill, radius=8):
        self.elements.append(
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" stroke-width="3.5" '
            f'stroke="{stroke}" fill="{fill}"/>'
        )

    def area(self, points, color):
        coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        self.elements.append(f'<polygon points="{coords}" fill="{color}"/>')

    def write(self, name):
        data = "\n".join([*self.elements, "</g>", "</svg>", ""])
        (HERE / name).write_bytes(data.encode("utf-8"))


def welfare_bounds():
    """Recover both affine valuation bounds in ranking_bounds.py, group H."""
    root = REPLICATION / "model_checks"
    outputs = read_json(root / "ranking_bounds.json")
    dollars = read_json(root / "policy_incidence.json")["per_public_dollar"]
    reported = outputs["gaps"]["H"]

    def difference(metric):
        return dollars["capacity"][metric] - dollars["subsidy_H"][metric]

    # At the reference equilibrium both devices cost 0.50. The H subsidy
    # transfers one dollar to buyers. Adding this back to the surplus gap
    # isolates the incumbent benefit change S * Δh at uniform valuations.
    entry = 0.50 * (difference("adoption_L") + difference("adoption_H"))
    delta_h = (
        1 + difference("consumer_surplus_L") + difference("consumer_surplus_H")
    ) / outputs["uniform_S"]
    if delta_h <= 0:
        raise ValueError("The chart requires a positive intensity response gap")

    def bounds(eta):
        return tuple(eta * entry + (1 + eta) * delta_h * s - 1 for s in outputs["support_S"])

    for eta, key in [(0.4, "support_only_eta_040"), (0.5, "support_only")]:
        low, high = bounds(eta)
        check(low, reported[key][0])
        check(high, reported[key][1])
    check(difference("net_welfare"), reported["baseline_gap"])
    tie = reported["lower_bound_zero_eta"]
    check(bounds(tie)[0], 0)
    if not 0.4 < tie < 0.5:
        raise ValueError("Revisit the chart annotations for the new threshold")
    return bounds, tie


def policy():
    bounds, tie = welfare_bounds()
    fig = Figure(
        565, "When does more care beat a subsidy?",
        "At a unit cost of 0.25, the shaded range compares expanding care with "
        "subsidizing H devices across possible valuations by existing users. "
        f"The lower bound crosses zero at an external benefit weight of {tie:.5f}. "
        "Above the threshold, capacity expansion wins at every valuation considered.",
    )
    fig.text(28, 80, "Welfare per extra public dollar, capacity minus the H subsidy", 22, MUTED)
    fig.line(28, 102, 732, 102)

    def x(eta):
        return 96 + 614 * eta / 0.6

    def y(gap):
        return 351 - 200 * gap

    low0, high0 = bounds(0)
    low1, high1 = bounds(0.6)
    fig.area([(x(0), y(high0)), (x(0.6), y(high1)), (x(0.6), y(low1)),
              (x(tie), y(0)), (x(0), y(0))], "#d6ebe5")
    fig.area([(x(0), y(0)), (x(tie), y(0)), (x(0), y(low0))], "#f9dac0")
    for tick in (-0.25, 0, 0.25, 0.5, 0.75, 1):
        label = "0" if not tick else f"{tick:.2f}".replace("-", "−")
        fig.text(81, y(tick) + 7, label, 20, MUTED, "end", bold=(tick == 0))
        fig.line(x(0), y(tick), x(0.6), y(tick), RULE if tick else INK, 1.2 if tick else 2)
    for i in range(7):
        fig.line(x(i / 10), 401, x(i / 10), 408, MUTED, 1.5)
        fig.text(x(i / 10), 433, f"{i / 10:.1f}", 20, MUTED, "middle")
    fig.line(x(0), y(high0), x(0.6), y(high1), TEAL, 3.5)
    fig.line(x(0), y(low0), x(tie), y(0), OCHRE, 3.5)
    fig.line(x(tie), y(0), x(0.6), y(low1), TEAL, 3.5)
    fig.line(x(tie), y(bounds(tie)[1]), x(tie), y(0), MUTED, 1.8, dashed=True)
    fig.dot(x(tie), y(0), INK, PAPER, 6.5)
    fig.area([(108, 116), (430, 116), (430, 192), (108, 192)], PAPER)
    fig.text(118, 152, "Range across valuations", 22, INK, bold=True)
    fig.text(118, 182, "of care for existing patients", 21, MUTED)
    fig.line(212, 198, 212, y(bounds(0.113)[1]) - 5, MUTED, 1.8)
    fig.text(298, 310, "Either policy can lead", 22, INK, "middle", True)
    fig.text(611, 248, "Capacity", 23, TEAL, "middle", True)
    fig.text(611, 276, "always wins", 23, TEAL, "middle", True)
    fig.text(x(tie) + 12, 381, f"η ≈ {tie:.3f}", 21, INK, bold=True)
    fig.text(403, 467, "External benefit weight (η)", 23, INK, "middle", True)
    fig.line(28, 490, 732, 490)
    fig.text(28, 533, "Lower bound", 22, INK, bold=True)
    for eta, pos, color in [(0.40, 220, OCHRE), (0.50, 505, TEAL)]:
        value = f"{bounds(eta)[0]:+.4f}".replace("-", "−")
        fig.text(pos, 533, f"η = {eta:.2f}", 22, MUTED)
        fig.text(pos + 105, 533, value, 24, color, bold=True)
    fig.write("policy.svg")


def french_claims():
    """Split reported purchaser totals by eight-year claims history."""
    root = REPLICATION / "public_hearing_evidence" / "france"
    outputs = read_json(root / "results.json")["non-CSS"]
    with (root / "receipt_history.csv").open(encoding="utf-8", newline="") as source:
        records = {r["year"]: r for r in csv.DictReader(source) if r["coverage"] == "non-CSS"}
    without, prior = [], []
    for year in ("2018", "2021"):
        row = records[year]
        total = float(row["purchasers_thousands"])
        prior.append(total * float(row["prior_eight_year_claim_percent"]) / 100)
        without.append(total - prior[-1])
        check(without[-1], outputs[f"no_prior_{year}_thousands"]["central"])
    growth = outputs["fraction_net_growth_no_prior_percent"]
    change = without[1] - without[0]
    overall = change + prior[1] - prior[0]
    check(overall, outputs["total_increase_thousands"]["central"])
    check(100 * change / overall, growth["central"], tolerance=0.0005)
    return without, prior, growth


def evidence():
    without, prior, growth = french_claims()
    share = f"{growth['central']:.1f}%"
    low, high = growth["rounding_envelope"]
    fig = Figure(
        444, "Hearing-aid purchases in France",
        "People buying an aid outside the low-income CSS scheme, grouped by claims "
        f"in the previous eight years. Buyers without a recent claim account for {share} "
        "of net growth. This group can include repeat buyers.",
    )
    fig.text(28, 80, "Purchasers outside the low-income CSS scheme, in thousands", 22, MUTED)
    fig.line(28, 102, 732, 102)
    fig.text(28, 144, "Prior eight years", 21, INK, bold=True)
    fig.dot(270, 137, INK, PAPER)
    fig.text(289, 144, "2018", 21)
    fig.dot(389, 137, TEAL, TEAL)
    fig.text(408, 144, "2021", 21)
    fig.text(732, 144, "Change", 21, INK, "end", True)

    def x(value):
        return 211 + 390 * value / 400

    for tick in range(0, 401, 100):
        fig.line(x(tick), 170, x(tick), 302)
        fig.text(x(tick), 330, tick, 20, MUTED, "middle")
    for name, values, row in [("No claim", without, 202), ("Claim on file", prior, 275)]:
        first, last = values
        fig.text(28, row + 7, name, 21, INK, bold=True)
        fig.line(x(first), row, x(last), row, TEAL, 4.5)
        fig.dot(x(first), row, INK, PAPER)
        fig.dot(x(last), row, TEAL, TEAL)
        for start in (x(first) - 62, x(last) + 12):
            fig.area([(start, row-15), (start+50, row-15),
                      (start+50, row+15), (start, row+15)], PAPER)
        fig.text(x(first) - 17, row + 7, f"{first:.0f}", 22, INK, "end", True)
        fig.text(x(last) + 17, row + 7, f"{last:.0f}", 22, TEAL, bold=True)
        fig.text(732, row + 8, f"{last-first:+.0f}", 25, INK, "end", True)
    fig.line(28, 355, 732, 355)
    fig.text(28, 412, share, 40, TEAL, bold=True)
    fig.text(184, 389, "of net growth came from the no-claim group.", 22, INK)
    fig.text(184, 420, f"Rounding in the source allows {low:.1f}% to {high:.1f}%.", 21, MUTED)
    fig.write("evidence.svg")


if __name__ == "__main__":
    policy()
    evidence()
