"""Draw the normalized §8.1 benchmark with the same solver as the manuscript."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verify_models import baseline


def render():
    base = baseline()
    points = [(i / 1000, baseline(i / 1000)) for i in range(0, 491, 5)]
    navy, teal, clay = '#172f46', '#05665f', '#9e452b'

    def x(subsidy):
        return 97 + subsidy * 1430

    def y(value):
        return 276 - (value - 100) * 3.28

    rows = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1110 495" width="1110" height="495" role="img" aria-labelledby="title desc">',
        '<title id="title">Device adoption and support per adopter at fixed capacity</title>',
        '<desc id="desc">The model indexes both outcomes to 100 without a subsidy. With a subsidy of 0.49 on a price of 0.50, adoption rises to 152.02 and support per adopter falls to 65.78.</desc>',
        '<rect width="1110" height="495" rx="8" fill="#fbfaf7"/>',
        f'<g font-family="Arial, Helvetica, sans-serif" fill="{navy}">',
        '<text x="41" y="45" font-size="18" font-weight="bold" letter-spacing="2.2">FIXED AFTERCARE CAPACITY</text>',
        '<text x="1066" y="45" font-size="18" text-anchor="end">Model illustration  /  §8.1</text>',
        '<path stroke="#cdd6d5" d="M41 65H1069"/>',
        '<text x="97" y="94" font-size="17">Index (no subsidy = 100)</text>',
    ]
    for level in [60, 80, 100, 120, 140]:
        color = '#8a9a9e' if level == 100 else '#dae0df'
        rows.append(f'<path d="M97 {y(level):.2f}H798" stroke="{color}" stroke-width="1.4"/>')
        rows.append(f'<text x="77" y="{y(level)+6:.2f}" font-size="18" text-anchor="end">{level}</text>')
    for s in [0, .1, .2, .3, .4, .49]:
        rows.append(f'<path d="M{x(s):.2f} 407v7" stroke="#8a9a9e"/>')
        rows.append(f'<text x="{x(s):.2f}" y="437" font-size="18" text-anchor="middle">{s:.2f}</text>')
    rows.append('<text x="447" y="473" font-size="19" text-anchor="middle">Device subsidy in model units (price = 0.50)</text>')
    rows.append('<path d="M798 106V407" stroke="#9eaaaa" stroke-width="1.3" stroke-dasharray="4 6"/>')
    for key, color, title, dash in [('N', teal, 'Adoption', ''), ('h', clay, 'Support per adopter', 'stroke-dasharray="12 7"')]:
        ratios = [(x(s), 100 * z[key] / base[key]) for s, z in points]
        line = ' '.join(f'{u:.2f},{y(v):.2f}' for u, v in ratios)
        rows.append(f'<polyline points="{line}" stroke="{color}" stroke-width="5" {dash} fill="none"/>')
        u, v = ratios[-1]
        rows.append(f'<circle cx="{u:.2f}" cy="{y(v):.2f}" r="6" fill="{color}"/>')
        shift = 17 if key == 'N' else -16
        change = f'{v-100:+.2f}%'.replace('-', '−')
        rows.append(f'<text x="840" y="{y(v)+shift:.2f}" fill="{color}" font-family="Georgia, serif" font-size="40" font-weight="bold">{change}</text>')
        rows.append(f'<text x="840" y="{y(v)+shift+30:.2f}" font-size="21">{title}</text>')
    rows.extend([f'<circle cx="97" cy="276" r="6" fill="{navy}"/>', '</g></svg>'])
    return '\n'.join(rows) + '\n'


if __name__ == '__main__':
    Path(__file__).with_suffix('.svg').write_text(render(), encoding='utf-8')
