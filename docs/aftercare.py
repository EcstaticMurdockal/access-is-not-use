"""Draw the marginal incidence of an H fitting from the paper's §§8.3–8.4."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "replication/model_checks/policy_incidence.json"


def render():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    time = data["lost_follow_up"]
    rule = data["reservation"]
    if time["recipient_groups"] != ["L", "H"]:
        raise ValueError("Expected the L, H order in the incidence calculation")
    low, high = time["minutes_lost_per_H_entrant"]
    total = low + high
    pooled, reserved = rule["pooled_loss"][1], rule["reserved_loss"][1]
    # With full reservation, H patients absorb the entire marginal loss of time.
    v_l, v_h = time["model_money_per_minute"]
    for cost, expected in [(pooled, low*v_l + high*v_h), (reserved, total*v_h)]:
        if not math.isclose(cost, expected, rel_tol=1e-10):
            raise ValueError("Displaced minutes and marginal values disagree")
    left, width = 244, 614
    split = width * low / total
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1110" height="365" viewBox="0 0 1110 365" role="img" aria-labelledby="title desc">
<title id="title">Who gives up {total:.2f} minutes of follow-up?</title>
<desc id="desc">Per additional H buyer, pooled scheduling costs L patients {low:.2f} minutes and H patients {high:.2f}. Reserving time by group puts all {total:.2f} minutes on H. Total private loss rises from {pooled:.4f} to {reserved:.4f} model units.</desc>
<rect width="1110" height="365" rx="10" fill="#fbfaf7"/>
<g font-family="Arial, Helvetica, sans-serif" fill="#172f46">
<text x="40" y="47" font-size="18" letter-spacing="2" font-weight="bold">FOLLOW-UP TIME LOST PER ADDITIONAL H BUYER</text>
<text x="1070" y="47" font-size="18" text-anchor="end">Model illustration  /  §§8.3–8.4</text>
<path stroke="#cdd6d5" d="M40 68H1070"/>
<g fill="#445d6a" font-size="19">
<text x="40" y="112">Booking rule</text>
<text x="{left}" y="112">Minutes lost by existing patients</text>
<text x="1070" y="112" text-anchor="end">Private loss¹</text>
</g>
<g font-size="22" font-weight="bold">
<text x="40" y="174">Shared pool</text>
<text x="40" y="257">Reserved slots</text>
</g>
<rect x="{left}" y="137" width="{split:.3f}" height="58" fill="#f1c69d"/>
<rect x="{left+split:.3f}" y="137" width="{width-split:.3f}" height="58" fill="#066861"/>
<rect x="{left}" y="220" width="{width}" height="58" fill="#066861"/>
<g font-size="21" text-anchor="middle" font-weight="bold">
<text x="{left+split/2:.3f}" y="173" fill="#5c321c">L · {low:.2f}</text>
<text x="{left+(width+split)/2:.3f}" y="173" fill="#ffffff">H  ·  {high:.2f} min</text>
<text x="{left+width/2:.3f}" y="256" fill="#ffffff">H  ·  {total:.2f} min</text>
</g>
<g font-family="Georgia, serif" text-anchor="end" font-size="32" font-weight="bold">
<text x="1070" y="176">{pooled:.4f}</text>
<text x="1070" y="259">{reserved:.4f}</text>
</g>
<path stroke="#cdd6d5" d="M40 303H1070"/>
<text x="40" y="339" font-size="18" fill="#445d6a">¹ Total value of lost care to existing patients, in model currency. One service unit represents {time["illustrative_minutes_per_service_unit"]:g} minutes.</text>
</g>
</svg>
"""


if __name__ == "__main__":
    Path(__file__).with_suffix(".svg").write_text(render(), encoding="utf-8")
