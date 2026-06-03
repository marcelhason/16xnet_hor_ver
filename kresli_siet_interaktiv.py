import json

with open('vahy.json', encoding='utf-8') as f:
    vrstvy = json.load(f)

W1 = vrstvy[0]['weights']
b1 = vrstvy[0]['biases']
W2 = vrstvy[1]['weights']
b2 = vrstvy[1]['biases']
W3 = vrstvy[2]['weights']
b3 = vrstvy[2]['biases']

SVG_W, SVG_H = 2200, 980
BOX = 36
GAP = 5
GRID_W = 4 * BOX + 3 * GAP   # 159px
GRID_X = 20
GRID_Y = (SVG_H - GRID_W) / 2
LX = [380, 790, 1190, 1610]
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

# Čiary sa kreslia tenko/sivé — JS ich neskôr aktualizuje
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
            cid = f'conn_{li}_{fi}_{ti}'
            lid = f'wlab_{li}_{fi}_{ti}'
            lines_svg.append(
                f'<line id="{cid}" x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" '
                f'stroke="#334155" stroke-width="0.8" opacity="0.3" class="conn">'
                f'<title>w[{fi}][{ti}] = {w:.4f}</title></line>'
                f'<text id="{lid}" x="{mx:.0f}" y="{my:.0f}" class="wlabel" dy="-3"></text>'
            )

neurons_svg = []
for li, n in enumerate(LAYER_SIZES):
    for ni in range(n):
        x = LX[li]
        y = neuron_y(li, ni)
        neurons_svg.append(
            f'<circle id="n_{li}_{ni}" cx="{x:.0f}" cy="{y:.0f}" r="{R}" class="neuron"/>'
            f'<text x="{x:.0f}" y="{y:.0f}" class="nlabel" dy="4">{ni+1}</text>'
        )

layer_labels_svg = []
for li, name in enumerate(LAYER_NAMES):
    layer_labels_svg.append(
        f'<text x="{LX[li]:.0f}" y="28" class="llabel">{name}</text>'
    )

input_boxes_svg = []
for ni in range(16):
    col = ni % 4
    row = ni // 4
    bx = GRID_X + col * (BOX + GAP)
    by = GRID_Y + row * (BOX + GAP)
    cx = bx + BOX / 2
    cy = by + BOX / 2
    ny = neuron_y(0, ni)
    input_boxes_svg.append(
        f'<rect id="box_{ni}" x="{bx:.0f}" y="{by:.0f}" width="{BOX}" height="{BOX}" '
        f'class="ibox" onclick="togglePixel({ni})" rx="5"/>'
        f'<text id="bval_{ni}" x="{cx:.0f}" y="{cy:.0f}" class="bval" dy="5" '
        f'onclick="togglePixel({ni})">0</text>'
    )
    input_boxes_svg.append(
        f'<line x1="{bx+BOX:.0f}" y1="{cy:.0f}" x2="{LX[0]-R:.0f}" y2="{ny:.0f}" '
        f'class="iconn" id="iconn_{ni}"/>'
    )

out_x = LX[3] + R + 30
out_y = neuron_y(3, 0)

layer_sizes_js = ', '.join(str(s) for s in LAYER_SIZES)
all_w_js = f"[{json.dumps(W1)}, {json.dumps(W2)}, {json.dumps(W3)}]"
all_b_js = f"[{json.dumps(b1)}, {json.dumps(b2)}, {json.dumps(b3)}]"

# ── Math sekcia ─────────────────────────────────────────────────────────────
# Revert: nastav SHOW_MATH = False a spusti skript znova
SHOW_MATH = True

if SHOW_MATH:
    math_css = """
  #math-sekcia {
    width: 2160px; margin: 18px auto 30px; padding: 16px 24px;
    background: #1e293b; border-radius: 10px;
    font-family: 'Courier New', monospace; font-size: 12px;
    color: #94a3b8; line-height: 2.1;
  }
  .mv   { color: #e2e8f0; margin-top: 10px; font-weight: bold; }
  .mn   { padding-left: 20px; white-space: nowrap; }
  .mpos  { color: #4ade80; font-weight: bold; }
  .mzero { color: #475569; }
  .msum  { color: #94a3b8; }
  .mlbl  { color: #60a5fa; font-weight: bold; }"""
    math_html = '<div id="math-sekcia" style="color:#475569;text-align:center;font-family:monospace;font-size:12px;width:2160px;margin:18px auto">— klikni na vstup —</div>'
    math_js = """
function updateMath() {
  const acts = forwardPass(pixely);
  const T = 0.001;
  const lNames = ['Skrytá 1 (relu)', 'Skrytá 2 (relu)', 'Výstup (sigmoid)'];
  const fNames = ['relu', 'relu', 'sigmoid'];
  let h = '<div><span class="mlbl">Vstup:</span>  [ ' + pixely.join('  ') + ' ]</div>';
  for (let li = 0; li < 3; li++) {
    const fa = acts[li], W = ALL_W[li], B = ALL_B[li];
    const nTo = LAYER_SIZES[li+1], nFrom = LAYER_SIZES[li];
    h += '<div class="mv">' + lNames[li] + ':</div>';
    for (let ti = 0; ti < nTo; ti++) {
      const terms = [];
      let raw = B[ti];
      for (let fi = 0; fi < nFrom; fi++) {
        raw += fa[fi] * W[fi][ti];
        if (Math.abs(fa[fi]) > T) {
          const a = fa[fi].toFixed(3);
          const w = W[fi][ti];
          const ws = w >= 0 ? w.toFixed(3) : '(' + w.toFixed(3) + ')';
          terms.push(a + '×' + ws);
        }
      }
      const bias = B[ti];
      const bs = bias >= 0
        ? '+ bias ' + bias.toFixed(3)
        : '− bias ' + Math.abs(bias).toFixed(3);
      const res = acts[li+1][ti];
      const fn = fNames[li];
      const lbl = li === 2 ? 'out' : 'n' + (ti+1);
      const ts = terms.length > 0 ? terms.join(' + ') : '—';
      const cls = res > T ? 'mpos' : 'mzero';
      h += '<div class="mn">  ' + lbl + ' = ' + fn
        + '( ' + ts + ' ' + bs + ' )'
        + ' = ' + fn + '(<span class="msum">' + raw.toFixed(3) + '</span>)'
        + ' = <span class="' + cls + '">' + res.toFixed(3) + '</span></div>';
    }
  }
  document.getElementById('math-sekcia').innerHTML = h;
}"""
    math_call = "  updateMath();"
else:
    math_css  = ""
    math_html = ""
    math_js   = "function updateMath() {}"
    math_call = ""
# ────────────────────────────────────────────────────────────────────────────

html = f"""<!DOCTYPE html>
<html lang="sk">
<head>
<meta charset="UTF-8">
<title>Interaktívna neurónová sieť</title>
<style>
  body {{ margin: 0; background: #0f172a; font-family: Arial, sans-serif; overflow-x: auto; }}
  h1 {{ color: #e2e8f0; text-align: center; padding: 14px 0 2px; font-size: 17px; margin: 0; }}
  .legenda {{ display: flex; justify-content: center; gap: 24px; padding: 6px 0 2px; font-size: 11px; color: #94a3b8; }}
  .leg {{ display: flex; align-items: center; gap: 6px; }}
  .lbox {{ width: 26px; height: 3px; border-radius: 2px; }}
  svg {{ display: block; margin: 0 auto; }}
  .neuron {{ fill: #1e3a5f; stroke: #60a5fa; stroke-width: 1.8; transition: fill 0.15s; }}
  .nlabel {{ fill: #e2e8f0; font-size: 10px; text-anchor: middle; font-weight: bold; pointer-events: none; }}
  .llabel {{ fill: #64748b; font-size: 12px; text-anchor: middle; }}
  .wlabel {{ fill: #fbbf24; font-size: 10px; text-anchor: middle; pointer-events: none; }}
  .conn {{ cursor: crosshair; }}
  .ibox {{ fill: #1e293b; stroke: #475569; stroke-width: 1.5; cursor: pointer; transition: fill 0.15s; }}
  .ibox.on {{ fill: #f8fafc; stroke: #f8fafc; }}
  .bval {{ fill: #64748b; font-size: 14px; font-weight: bold; text-anchor: middle; cursor: pointer; pointer-events: none; }}
  .bval.on {{ fill: #0f172a; }}
  .iconn {{ stroke: #334155; stroke-width: 1; stroke-dasharray: 4 3; }}
  .iconn.on {{ stroke: #94a3b8; stroke-dasharray: none; }}
  #btnReset {{ position: fixed; bottom: 20px; right: 20px; background: #1e293b; color: #94a3b8;
               border: 1px solid #334155; padding: 8px 18px; border-radius: 8px; cursor: pointer; font-size: 13px; }}
  #btnReset:hover {{ background: #334155; }}
{math_css}
</style>
</head>
<body>
<h1>Interaktívna neurónová sieť — čiary = tok signálu (aktivácia × váha)</h1>
<div class="legenda">
  <div class="leg"><div class="lbox" style="background:rgb(0,210,80)"></div> kladný tok</div>
  <div class="leg"><div class="lbox" style="background:rgb(220,0,60)"></div> záporný tok</div>
  <div class="leg">hrúbka &amp; jas = veľkosť toku &nbsp;|&nbsp; číslo na čiare = hodnota toku &nbsp;|&nbsp; hover = statická váha</div>
</div>
<svg width="{SVG_W}" height="{SVG_H}">
  {''.join(layer_labels_svg)}
  {''.join(lines_svg)}
  {''.join(input_boxes_svg)}
  {''.join(neurons_svg)}
  <rect x="{out_x}" y="{out_y - 60:.0f}" width="250" height="120" rx="12"
        fill="#0f172a" stroke="#334155" stroke-width="2"/>
  <text id="outText" x="{out_x + 125:.0f}" y="{out_y - 12:.0f}"
        font-size="20" font-weight="bold" text-anchor="middle" fill="#64748b">?</text>
  <text id="outPct" x="{out_x + 125:.0f}" y="{out_y + 24:.0f}"
        font-size="13" text-anchor="middle" fill="#64748b">klikni na vstup</text>
</svg>
<button id="btnReset" onclick="resetAll()">Reset</button>
{math_html}

<script>
const LAYER_SIZES = [{layer_sizes_js}];
const ALL_W = {all_w_js};
const ALL_B = {all_b_js};

const pixely = new Array(16).fill(0);

function relu(x) {{ return Math.max(0, x); }}
function sigmoid(x) {{ return 1 / (1 + Math.exp(-x)); }}

function forwardPass(vstup) {{
  const acts = [vstup];
  const W = ALL_W, B = ALL_B;
  const fns = [relu, relu, sigmoid];
  for (let li = 0; li < 3; li++) {{
    const prev = acts[li];
    const next = B[li].map((bias, j) =>
      fns[li](prev.reduce((s, xi, i) => s + xi * W[li][i][j], bias))
    );
    acts.push(next);
  }}
  return acts;
}}

function flowColor(f) {{
  if (f >= 0) {{
    const v = Math.min(f / 1.5, 1);
    return `rgb(0,${{Math.round(80 + v*130)}},60)`;
  }} else {{
    const v = Math.min(Math.abs(f) / 1.5, 1);
    return `rgb(${{Math.round(80 + v*140)}},0,50)`;
  }}
}}
function flowWidth(f) {{ return Math.max(0.8, Math.min(Math.abs(f) * 4.0, 7.0)); }}
function flowOpacity(f) {{ return Math.max(0.04, Math.min(Math.abs(f) * 0.8, 0.92)); }}

function aktivaciaFarba(a) {{
  const v = Math.min(Math.max(a, 0), 1);
  return `rgb(${{Math.round(30+v*20)}},${{Math.round(58+v*140)}},${{Math.round(95+v*100)}})`;
}}

function aktualizuj() {{
  const acts = forwardPass(pixely);

  // Neuróny — farba podľa aktivácie
  for (let li = 0; li < 4; li++) {{
    for (let ni = 0; ni < LAYER_SIZES[li]; ni++) {{
      const el = document.getElementById(`n_${{li}}_${{ni}}`);
      if (el) el.style.fill = aktivaciaFarba(acts[li][ni]);
    }}
  }}

  // Čiary — tok = aktivácia × váha
  for (let li = 0; li < 3; li++) {{
    const fromActs = acts[li];
    const W = ALL_W[li];
    const nFrom = LAYER_SIZES[li];
    const nTo = LAYER_SIZES[li + 1];
    for (let fi = 0; fi < nFrom; fi++) {{
      for (let ti = 0; ti < nTo; ti++) {{
        const flow = fromActs[fi] * W[fi][ti];
        const line = document.getElementById(`conn_${{li}}_${{fi}}_${{ti}}`);
        if (line) {{
          line.setAttribute('stroke', flowColor(flow));
          line.setAttribute('stroke-width', flowWidth(flow));
          line.setAttribute('opacity', flowOpacity(flow));
        }}
        const lab = document.getElementById(`wlab_${{li}}_${{fi}}_${{ti}}`);
        if (lab) {{
          const show = (li === 2) || Math.abs(flow) > 0.25;
          lab.textContent = show ? flow.toFixed(2) : '';
        }}
      }}
    }}
  }}

  // Výsledok
  const p = acts[3][0] * 100;
  const outText = document.getElementById('outText');
  const outPct  = document.getElementById('outPct');
  if (p > 65) {{
    outText.textContent = 'VERTIKÁLNA';  outText.setAttribute('fill', '#4ade80');
    outPct.textContent  = `${{p.toFixed(1)}} %`;
  }} else if (p < 35) {{
    outText.textContent = 'HORIZONTÁLNA'; outText.setAttribute('fill', '#60a5fa');
    outPct.textContent  = `${{(100-p).toFixed(1)}} %`;
  }} else {{
    outText.textContent = 'NEISTÉ';  outText.setAttribute('fill', '#fbbf24');
    outPct.textContent  = `ver ${{p.toFixed(1)}}% / hor ${{(100-p).toFixed(1)}}%`;
  }}
{math_call}
}}

function togglePixel(i) {{
  pixely[i] ^= 1;
  document.getElementById(`box_${{i}}`).classList.toggle('on', pixely[i]===1);
  const val = document.getElementById(`bval_${{i}}`);
  val.classList.toggle('on', pixely[i]===1);
  val.textContent = pixely[i] ? '1' : '0';
  document.getElementById(`iconn_${{i}}`).classList.toggle('on', pixely[i]===1);
  aktualizuj();
}}

function resetAll() {{
  for (let i = 0; i < 16; i++) {{
    if (pixely[i]) togglePixel(i);
  }}
  document.getElementById('outText').textContent = '?';
  document.getElementById('outText').setAttribute('fill','#64748b');
  document.getElementById('outPct').textContent  = 'klikni na vstup';
}}

{math_js}

// Inicializácia — ukáž stav pri prázdnom vstupe
aktualizuj();
</script>
</body>
</html>"""

with open('vizualizacia_interaktiv.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Subor vizualizacia_interaktiv.html bol vytvoreny.")
