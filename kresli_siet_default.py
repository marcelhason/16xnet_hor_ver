SVG_W, SVG_H = 1800, 980
LX = [130, 560, 990, 1420]
LAYER_SIZES = [16, 8, 8, 1]
LAYER_NAMES = ['Vstup (16)', 'Skrytá 1 (8)', 'Skrytá 2 (8)', 'Výstup (1)']
R = 18

def neuron_y(layer_idx, neuron_idx):
    n = LAYER_SIZES[layer_idx]
    if n == 1:
        return SVG_H / 2
    margin = 60
    spacing = (SVG_H - 2 * margin) / (n - 1)
    return margin + neuron_idx * spacing

lines_svg = []
for li in range(3):
    n_from = LAYER_SIZES[li]
    n_to   = LAYER_SIZES[li + 1]
    for fi in range(n_from):
        for ti in range(n_to):
            x1 = LX[li] + R
            y1 = neuron_y(li, fi)
            x2 = LX[li + 1] - R
            y2 = neuron_y(li + 1, ti)
            lines_svg.append(
                f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" '
                f'stroke="#94a3b8" stroke-width="1.0" opacity="0.4" class="conn"/>'
            )

neurons_svg = []
for li, n in enumerate(LAYER_SIZES):
    for ni in range(n):
        x = LX[li]
        y = neuron_y(li, ni)
        neurons_svg.append(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{R}" class="neuron"/>'
            f'<text x="{x:.0f}" y="{y:.0f}" class="nlabel" dy="4">{ni + 1}</text>'
        )

layer_labels_svg = []
for li, name in enumerate(LAYER_NAMES):
    layer_labels_svg.append(
        f'<text x="{LX[li]:.0f}" y="28" class="llabel">{name}</text>'
    )

html = f"""<!DOCTYPE html>
<html lang="sk">
<head>
<meta charset="UTF-8">
<title>Neurónová sieť — architektúra</title>
<style>
  body {{ margin: 0; background: #0f172a; font-family: Arial, sans-serif; overflow-x: auto; }}
  h1 {{ color: #e2e8f0; text-align: center; padding: 16px 0 4px; font-size: 17px; margin: 0; }}
  .podtit {{ text-align: center; color: #64748b; font-size: 11px; padding: 4px 0 8px; }}
  svg {{ display: block; margin: 0 auto; }}
  .neuron {{ fill: #1e40af; stroke: #93c5fd; stroke-width: 1.8; }}
  .nlabel {{ fill: #e2e8f0; font-size: 10px; text-anchor: middle; font-weight: bold; pointer-events: none; }}
  .llabel {{ fill: #64748b; font-size: 12px; text-anchor: middle; }}
  .conn   {{ cursor: crosshair; transition: opacity 0.1s; }}
  .conn:hover {{ opacity: 1 !important; stroke: #ffffff !important; stroke-width: 2 !important; }}
</style>
</head>
<body>
<h1>Neurónová sieť — architektúra 16 / 8 / 8 / 1</h1>
<p class="podtit">každý neurón je spojený s každým — zobrazené bez váh</p>
<svg width="{SVG_W}" height="{SVG_H}">
  {''.join(layer_labels_svg)}
  {''.join(lines_svg)}
  {''.join(neurons_svg)}
</svg>
</body>
</html>"""

with open('vizualizacia_default.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Subor vizualizacia_default.html bol vytvoreny.")
