import json

with open('vahy.json', encoding='utf-8') as f:
    vrstvy = json.load(f)

W1 = vrstvy[0]['weights']  # 16x8
b1 = vrstvy[0]['biases']
W2 = vrstvy[1]['weights']  # 8x8
b2 = vrstvy[1]['biases']
W3 = vrstvy[2]['weights']  # 8x1
b3 = vrstvy[2]['biases']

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

def weight_color(w):
    if w >= 0:
        intensity = min(int(w / 1.5 * 200) + 55, 255)
        return f'rgb(0,{intensity},80)'
    else:
        intensity = min(int(abs(w) / 1.5 * 200) + 55, 255)
        return f'rgb({intensity},0,60)'

def weight_width(w):
    return max(0.8, min(abs(w) * 4.0, 7.0))

def weight_opacity(w):
    return max(0.15, min(abs(w) * 0.7, 0.85))

lines_svg = []
all_weights = [W1, W2, W3]

for li in range(3):
    W = all_weights[li]
    n_from = LAYER_SIZES[li]
    n_to = LAYER_SIZES[li + 1]
    for fi in range(n_from):
        for ti in range(n_to):
            w = W[fi][ti]
            x1 = LX[li] + R
            y1 = neuron_y(li, fi)
            x2 = LX[li + 1] - R
            y2 = neuron_y(li + 1, ti)
            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2
            col = weight_color(w)
            wd = weight_width(w)
            op = weight_opacity(w)
            show_label = (li == 2) or (abs(w) > 0.8)
            label_html = ''
            if show_label:
                label_html = f'<text x="{mx:.0f}" y="{my:.0f}" class="wlabel" dy="-3">{w:.2f}</text>'
            lines_svg.append(
                f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" '
                f'stroke="{col}" stroke-width="{wd:.1f}" opacity="{op:.2f}" class="conn">'
                f'<title>vrstva {li+1}: w[{fi}][{ti}] = {w:.4f}</title></line>'
                + label_html
            )

neurons_svg = []
for li, n in enumerate(LAYER_SIZES):
    for ni in range(n):
        x = LX[li]
        y = neuron_y(li, ni)
        label = str(ni + 1)
        neurons_svg.append(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{R}" class="neuron"/>'
            f'<text x="{x:.0f}" y="{y:.0f}" class="nlabel" dy="4">{label}</text>'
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
<title>Vizualizácia neurónovej siete</title>
<style>
  body {{ margin: 0; background: #0f172a; font-family: Arial, sans-serif; overflow-x: auto; }}
  h1 {{ color: #e2e8f0; text-align: center; padding: 16px 0 4px; font-size: 17px; margin: 0; }}
  .legenda {{ display: flex; justify-content: center; gap: 28px; padding: 8px 0 4px; font-size: 11px; color: #94a3b8; }}
  .leg {{ display: flex; align-items: center; gap: 6px; }}
  .lbox {{ width: 28px; height: 3px; border-radius: 2px; }}
  svg {{ display: block; margin: 0 auto; }}
  .neuron {{ fill: #1e40af; stroke: #93c5fd; stroke-width: 1.8; }}
  .nlabel {{ fill: #e2e8f0; font-size: 10px; text-anchor: middle; font-weight: bold; pointer-events: none; }}
  .llabel {{ fill: #64748b; font-size: 12px; text-anchor: middle; }}
  .wlabel {{ fill: #fbbf24; font-size: 10px; text-anchor: middle; pointer-events: none; }}
  .conn {{ cursor: crosshair; transition: opacity 0.1s; }}
  .conn:hover {{ opacity: 1 !important; stroke-width: 3 !important; }}
</style>
</head>
<body>
<h1>Neurónová sieť — vizualizácia váh</h1>
<div class="legenda">
  <div class="leg"><div class="lbox" style="background:rgb(0,200,80)"></div> kladná váha</div>
  <div class="leg"><div class="lbox" style="background:rgb(200,0,60)"></div> záporná váha</div>
  <div class="leg" style="color:#fbbf24">■ hodnota váhy (zobrazená pre |w|&gt;0.8 a poslednú vrstvu)</div>
  <div class="leg">hrúbka &amp; jas = veľkosť váhy &nbsp;|&nbsp; hover = presná hodnota</div>
</div>
<svg width="{SVG_W}" height="{SVG_H}">
  {''.join(layer_labels_svg)}
  {''.join(lines_svg)}
  {''.join(neurons_svg)}
</svg>
</body>
</html>"""

with open('vizualizacia.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Subor vizualizacia.html bol vytvoreny.")
