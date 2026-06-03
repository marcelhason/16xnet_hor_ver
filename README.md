# 16xnet — Horizontal vs Vertical

A small neural network (16 → 8 → 8 → 1) trained to recognize horizontal and vertical lines drawn on a 4×4 pixel grid.

## Live demo

- [Try it yourself](https://marcelhason.github.io/16xnet_hor_ver/web/index.html) — draw a pattern and let the network classify it
- [Network visualization](https://marcelhason.github.io/16xnet_hor_ver/vizualizacia_interaktiv.html) — watch signal flow through neurons in real time, with full math breakdown
- [Weight visualization](https://marcelhason.github.io/16xnet_hor_ver/vizualizacia.html) — static view of all trained weights

## Architecture

16 inputs → Dense(8, relu) → Dense(8, relu) → Dense(1, sigmoid)

- Output > 0.65 → **VERTICAL**
- Output < 0.35 → **HORIZONTAL**
- In between → **UNCERTAIN**

## Files

| File | Description |
|---|---|
| `train.py` | trains the model, saves `model.keras` |
| `export_vahy.py` | exports weights to `vahy.json` |
| `app.py` | Flask API server |
| `data.json` | 94 training patterns |
| `web/index.html` | standalone classifier (no server needed) |
| `vizualizacia_interaktiv.html` | interactive network visualization |
| `vizualizacia.html` | static weight visualization |

## Run locally

```
python train.py
python export_vahy.py
python app.py
```
