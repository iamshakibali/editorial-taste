#!/usr/bin/env python3
"""Editorial Taste isometric hairline illustrations.

Generates a crisp, responsive SVG in true isometric projection. The default "line" style
is outline-only: rounded slabs and drums drawn in 1px grey hairlines, filled with the paper
colour so they hide what's behind, dotted plates and connectors, small top details (insets,
text rows, cell grids, slots), Geist Mono labels, and one optional signal dot with a pulse.
"style": "faces" gives the older shaded look (grey side faces, vertex dots, ground grid).

Every illustration is composed for its section. Presets are vocabulary examples to
read, never drawings to ship: rendering one directly stamps data-iso-preset, which
lint.py rejects. Each SVG carries data-iso-sig, a hash of its geometry, so lint.py
can catch the same drawing used twice.

Usage:
  python3 iso.py spec.json > illustration.svg   # render your own spec (warnings go to stderr)
  python3 iso.py --check spec.json              # validate only
  python3 iso.py --list                         # list vocabulary examples
  python3 iso.py --example storage              # print an example's JSON to study
  python3 iso.py --preset storage > x.svg       # render an example (marked as a preset)

Spec (units are grid cells; x runs down-right, y runs down-left, z runs up):
{
  "id": "iso-orders",                     # unique per page (prefixes internal ids)
  "title": "Orders flow from the shop into one ledger, ledger active",   # accessible name
  "unit": 40, "aspect": 1.4,              # px per cell; optional min width/height ratio
  "style": "line",                        # line (default) | faces;  "grid": false to hide/show the ground grid
  "blocks": [
    {"x": 0, "y": 0, "z": 0, "w": 4, "d": 4, "h": 1,
     "shape": "box",                      # box (default) | cylinder (w = diameter)
     "label": "Ledger", "leds": 5, "active": true, "signal": true,
     "top": "cells", "cells": [4, 3],     # top-face detail: cells [cols, rows] | rows (n lines) | inset | slots (n pills) | sign (document)
     "roof": 0.9, "ridge": "x",           # pitched roof on a box (a house); ridge along x or y
     "windows": [2, 4],                   # window grid on both visible walls (a building)
     "r": 0.35, "base": true,             # corner radius (line style); dotted plate under the object
     "dotted": false,                     # draw the whole object in dots (secondary, supporting)
     "rows": 3,
     "ghost": false}                      # dashed outline only: planned, empty, future
  ],
  "paths": [{"points": [[4, 2, 0], [6, 2, 0]], "dashed": true, "arrow": true, "above": false}],
  "notes": [{"at": [6.2, 2.6, 0], "text": "Sync · 5 min"}]   # mono text lying on the ground
}
Keep solids either side by side on the ground (no overlapping footprints) or stacked
exactly on top of each other; drawing order is back-to-front by x + y, then z.
"""
import hashlib
import json
import math
import sys
from html import escape

C30 = math.cos(math.pi / 6)
S30 = 0.5
SQ2 = math.sqrt(2)

# Vocabulary examples. Read them for how a metaphor is built, then write a new spec from
# the section's own content: different object count, arrangement, labels, and details.
PRESETS = {
    "modules": {
        "id": "iso-modules", "title": "Four modules on a grid, one active",
        "blocks": [
            {"x": 0, "y": 0, "w": 4, "d": 4, "h": 1.1, "label": "Module #1", "active": True, "signal": True, "base": True},
            {"x": 4.6, "y": 0, "w": 4, "d": 4, "h": 1.1, "label": "Module #2", "leds": 5},
            {"x": 0, "y": 4.6, "w": 4, "d": 4, "h": 1.1, "label": "Module #3", "leds": 5},
            {"x": 4.6, "y": 4.6, "w": 4, "d": 4, "h": 1.1, "label": "Module #4", "ghost": True},
        ],
    },
    "stack": {
        "id": "iso-stack", "title": "Three platform layers stacked",
        "blocks": [
            {"x": 0, "y": 0, "z": 0, "w": 6, "d": 6, "h": 0.7, "label": "Layer 01 · Hardware", "leds": 6},
            {"x": 0, "y": 0, "z": 1.6, "w": 6, "d": 6, "h": 0.7, "label": "Layer 02 · Control", "top": "cells", "cells": [6, 6]},
            {"x": 0, "y": 0, "z": 3.2, "w": 6, "d": 6, "h": 0.7, "label": "Layer 03 · Software", "active": True, "signal": True, "base": True},
        ],
        "paths": [
            {"points": [[0, 6, 0.7], [0, 6, 1.6]]}, {"points": [[6, 6, 0.7], [6, 6, 1.6]]},
            {"points": [[6, 0, 0.7], [6, 0, 1.6]]}, {"points": [[0, 6, 2.3], [0, 6, 3.2]]},
            {"points": [[6, 6, 2.3], [6, 6, 3.2]]}, {"points": [[6, 0, 2.3], [6, 0, 3.2]]},
        ],
    },
    "flow": {
        "id": "iso-flow", "title": "Three steps in sequence, running from front to back, last step active",
        "blocks": [
            {"x": 10, "y": 0, "w": 3, "d": 3, "h": 1, "label": "Step 01", "leds": 3},
            {"x": 5, "y": 0, "w": 3, "d": 3, "h": 1, "label": "Step 02", "leds": 3},
            {"x": 0, "y": 0, "w": 3, "d": 3, "h": 1.6, "label": "Step 03", "active": True, "signal": True, "base": True},
        ],
        "paths": [
            {"points": [[10, 1.5, 0], [8, 1.5, 0]], "arrow": True},
            {"points": [[5, 1.5, 0], [3, 1.5, 0]], "arrow": True},
        ],
    },
    "single": {
        "id": "iso-single", "title": "One unit with its status",
        "blocks": [{"x": 0, "y": 0, "w": 5, "d": 5, "h": 1.6, "label": "Unit 01", "leds": 6, "active": True, "signal": True, "base": True, "top": "inset"}],
    },
    "storage": {
        "id": "iso-storage", "title": "Three storage drums feeding one index, index active",
        "blocks": [
            {"x": 0, "y": 2.4, "w": 3.6, "d": 3.6, "h": 1.2, "label": "Index", "active": True, "signal": True, "base": True, "top": "rows", "rows": 4},
            {"shape": "cylinder", "x": 6, "y": 0, "w": 2.4, "h": 1.4, "label": "Raw"},
            {"shape": "cylinder", "x": 6, "y": 3.2, "w": 2.4, "h": 1.4, "label": "Clean"},
            {"shape": "cylinder", "x": 6, "y": 6.4, "w": 2.4, "h": 1.4, "label": "Archive", "ghost": True},
        ],
        "paths": [
            {"points": [[6, 1.2, 0], [4.8, 1.2, 0], [4.8, 3.4, 0], [3.6, 3.4, 0]], "arrow": True},
            {"points": [[6, 4.4, 0], [3.6, 4.4, 0]], "arrow": True},
        ],
        "notes": [{"at": [4, 5.4, 0], "text": "Nightly"}],
    },
    "network": {
        "id": "iso-network", "title": "A hub connected to four sites",
        "blocks": [
            {"shape": "cylinder", "x": 3.5, "y": 3.5, "w": 3, "h": 1.6, "label": "Hub", "active": True, "signal": True, "base": True},
            {"x": 0, "y": 0, "w": 2, "d": 2, "h": 0.6},
            {"x": 8, "y": 0, "w": 2, "d": 2, "h": 0.6},
            {"x": 0, "y": 8, "w": 2, "d": 2, "h": 0.6},
            {"x": 8, "y": 8, "w": 2, "d": 2, "h": 0.6, "ghost": True},
        ],
        "paths": [
            {"points": [[2, 2, 0], [3.9, 3.9, 0]]}, {"points": [[8, 2, 0], [6.1, 3.9, 0]]},
            {"points": [[2, 8, 0], [3.9, 6.1, 0]]}, {"points": [[8, 8, 0], [6.1, 6.1, 0]]},
        ],
    },
    "documents": {
        "id": "iso-documents", "title": "A stack of signed documents moving into a review tray",
        "blocks": [
            {"x": 0, "y": 0.5, "w": 4, "d": 4, "h": 0.8, "label": "Review", "top": "inset"},
            {"x": 6, "y": 0, "z": 0, "w": 4, "d": 5, "h": 0.15},
            {"x": 6, "y": 0, "z": 0.35, "w": 4, "d": 5, "h": 0.15},
            {"x": 6, "y": 0, "z": 0.7, "w": 4, "d": 5, "h": 0.15, "top": "rows", "rows": 5, "active": True, "signal": True, "base": True},
        ],
        "paths": [{"points": [[6, 2.5, 0], [4, 2.5, 0]], "arrow": True}],
    },
    "field": {
        "id": "iso-field", "title": "Rows of panels on a site feeding a store, one row live",
        "blocks": [
            {"shape": "cylinder", "x": 0, "y": 2.8, "w": 2, "h": 2, "label": "Store"},
            {"x": 3.4, "y": 0, "w": 7, "d": 2, "h": 0.4, "top": "cells", "cells": [7, 2]},
            {"x": 3.4, "y": 2.8, "w": 7, "d": 2, "h": 0.4, "top": "cells", "cells": [7, 2], "active": True, "signal": True, "base": True},
            {"x": 3.4, "y": 5.6, "w": 7, "d": 2, "h": 0.4, "top": "cells", "cells": [7, 2]},
        ],
        "paths": [{"points": [[3.4, 3.8, 0], [2, 3.8, 0]], "arrow": True}],
        "notes": [{"at": [3.6, 8.4, 0], "text": "Rows A-C"}],
    },
}

STYLE = """
.iso-grid line { stroke: #D4D4D4; stroke-width: .75; }
.iso-face { stroke: #A3A3A3; stroke-width: 1; stroke-linejoin: round; vector-effect: non-scaling-stroke; }
.iso-top { fill: #FFFFFF; } .iso-left { fill: #F5F5F5; } .iso-right { fill: #E5E5E5; }
.is-active .iso-face { stroke: #151515; } .is-active .iso-top { fill: #F5F5F5; }
.is-ghost .iso-face { fill: none; stroke: #A3A3A3; stroke-dasharray: 3 4; }
.iso-detail { fill: none; stroke: #D4D4D4; stroke-width: 1; vector-effect: non-scaling-stroke; }
.is-active .iso-detail { stroke: #A3A3A3; }
.iso-vertex { fill: #151515; }
.iso-label, .iso-note { font: 400 11px "Geist Mono", ui-monospace, SFMono-Regular, monospace; letter-spacing: 1.6px; fill: #404040; }
.iso-note { fill: #737373; }
.iso-led { fill: #D4D4D4; } .is-active .iso-led { fill: #737373; }
.iso-path { fill: none; stroke: #737373; stroke-width: 1; vector-effect: non-scaling-stroke; }
.iso-path.is-dashed { stroke-dasharray: 3 4; }
.iso-arrow { fill: none; stroke: #737373; stroke-width: 1; stroke-linecap: round; stroke-linejoin: round; vector-effect: non-scaling-stroke; }
.iso-signal { fill: #FF4D2E; }
.iso-ring { fill: none; stroke: #FF4D2E; stroke-opacity: .5; stroke-width: 1; stroke-dasharray: 2 3; vector-effect: non-scaling-stroke; }
.iso-pulse { fill: none; stroke: #FF4D2E; stroke-width: 1; vector-effect: non-scaling-stroke; transform-box: fill-box; transform-origin: center; opacity: 0; }
@media (prefers-reduced-motion: no-preference) {
  .iso-pulse { animation: isoPulse 2.4s cubic-bezier(.16, 1, .3, 1) infinite; }
}
@keyframes isoPulse { 0% { opacity: .6; transform: scale(.5); } 100% { opacity: 0; transform: scale(1.6); } }
/* line style (default): outline-only hairlines, paper fills that hide what's behind, dotted secondaries */
.iso--line .iso-face { fill: var(--iso-paper, #FFFFFF); stroke: var(--iso-ink, #737373); stroke-width: 1; }
.iso--line .iso-top, .iso--line .iso-left, .iso--line .iso-right { fill: var(--iso-paper, #FFFFFF); }
.iso--line .iso-edge { fill: none; stroke: var(--iso-ink, #737373); stroke-width: 1; stroke-linecap: round; vector-effect: non-scaling-stroke; }
.iso--line .iso-detail { stroke: var(--iso-ink-faint, #A3A3A3); stroke-linecap: round; }
.iso--line .is-dotted .iso-face, .iso--line .is-dotted .iso-edge, .iso--line .is-dotted .iso-detail,
.iso--line .is-ghost .iso-face, .iso--line .is-ghost .iso-edge { fill: var(--iso-paper, #FFFFFF); stroke: var(--iso-ink-faint, #A3A3A3); stroke-width: 1.4; stroke-dasharray: 0 3.6; stroke-linecap: round; }
.iso--line .is-ghost .iso-face { fill: none; }
.iso--line .is-active .iso-face, .iso--line .is-active .iso-edge { stroke: var(--iso-ink-strong, #151515); }
.iso--line .is-active .iso-top { fill: var(--iso-paper, #FFFFFF); }
.iso--line .is-active .iso-detail { stroke: var(--iso-ink, #737373); }
.iso--line .iso-path { stroke: var(--iso-ink-faint, #A3A3A3); stroke-width: 1.4; stroke-dasharray: 0 3.6; stroke-linecap: round; }
.iso--line .iso-path:not(.is-dashed) { stroke-dasharray: none; stroke-width: 1; }
.iso--line .iso-arrow { stroke: var(--iso-ink, #737373); }
.iso--line .iso-label { fill: var(--iso-ink, #737373); }
.iso--line .iso-note { fill: var(--iso-ink-faint, #A3A3A3); }
.iso-ink { fill: none; stroke: var(--iso-ink-strong, #151515); stroke-width: 1; stroke-linecap: round; stroke-linejoin: round; vector-effect: non-scaling-stroke; }
.iso-base { fill: none; stroke: var(--iso-ink-faint, #A3A3A3); stroke-width: 1.4; stroke-dasharray: 0 3.6; stroke-linecap: round; vector-effect: non-scaling-stroke; }
.iso--line .iso-led { fill: none; stroke: var(--iso-ink-faint, #A3A3A3); stroke-width: 1; }
.iso--line .is-active .iso-led { fill: var(--iso-ink, #737373); stroke: none; }
"""

MODE = {"style": "line"}


def is_line():
    return MODE["style"] == "line"


def hull2d(points):
    pts = sorted(set((round(a, 3), round(c, 3)) for a, c in points))
    if len(pts) < 3:
        return pts

    def cross(o, a, c):
        return (a[0] - o[0]) * (c[1] - o[1]) - (a[1] - o[1]) * (c[0] - o[0])
    lower, upper = [], []
    for q in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    for q in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    return lower[:-1] + upper[:-1]


def rrect(x, y, w, d, r, steps=6):
    """Plan-view outline of a rounded rectangle, as a list of (x, y) points."""
    r = max(0.0, min(r, w / 2, d / 2))
    if r == 0:
        return [(x, y), (x + w, y), (x + w, y + d), (x, y + d)]
    out = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + d - r, 0), (x + r, y + d - r, 90), (x + r, y + r, 180)):
        for k in range(steps + 1):
            a = math.radians(a0 + 90 * k / steps)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def path_d(points2d, close=True):
    d = "M" + " L".join(f"{fmt(a)},{fmt(c)}" for a, c in points2d)
    return d + (" Z" if close else "")


def proj(x, y, z, u):
    return ((x - y) * C30 * u, (x + y) * S30 * u - z * u)


def fmt(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pts_attr(points, u):
    return " ".join(f"{fmt(px)},{fmt(py)}" for px, py in (proj(*p, u) for p in points))


def poly(points, u, cls):
    return f'<polygon class="iso-face {cls}" points="{pts_attr(points, u)}"/>'


def dims(b):
    w = b.get("w", 4)
    d = w if b.get("shape") == "cylinder" else b.get("d", 4)
    return b.get("x", 0), b.get("y", 0), b.get("z", 0), w, d, b.get("h", 1)


def label_group(b, ox, oy, face_h, u, out):
    """Label and LEDs lie on a face whose text x follows the block's x axis."""
    if not b.get("label") or face_h < 18:
        return
    out.append(f'<g transform="matrix({fmt(C30)} {fmt(S30)} 0 1 {fmt(ox)} {fmt(oy)})">')
    base = min(18, face_h * 0.5 + 4)
    out.append(f'<text class="iso-label" x="{fmt(0.35 * u)}" y="{fmt(base)}">{escape(b["label"].upper())}</text>')
    leds = int(b.get("leds", 0))
    if leds and face_h >= 34:
        for k in range(leds):
            out.append(f'<circle class="iso-led" cx="{fmt(0.35 * u + 3 + k * 9)}" cy="{fmt(base + 11)}" r="2.4"/>')
    out.append("</g>")


def top_details(b, u, out):
    x, y, z, w, d, h = dims(b)
    t = z + h
    kind = b.get("top")
    if not kind and b.get("cells"):
        kind = "cells"
    if not kind and b.get("rows"):
        kind = "rows"
    i = min(0.35, w / 6, d / 6)
    if kind == "inset" and is_line():
        r = max(b.get("r", 0.35) - i, 0.12)
        ring = [proj(px, py, t, u) for px, py in rrect(x + i, y + i, w - 2 * i, d - 2 * i, r)]
        out.append(f'<path class="iso-detail" fill="none" d="{path_d(ring)}"/>')
    elif kind == "slots":
        n = int(b.get("slots", 4))
        sw = (w - 2 * i) / n
        for k in range(n):
            pill = rrect(x + i + k * sw + sw * .15, y + d - i - 0.5, sw * .7, 0.32, 0.16, 4)
            out.append(f'<path class="iso-detail" fill="none" d="{path_d([proj(px, py, t, u) for px, py in pill])}"/>')
    elif kind == "inset":
        out.append(f'<polygon class="iso-detail" points="{pts_attr([(x + i, y + i, t), (x + w - i, y + i, t), (x + w - i, y + d - i, t), (x + i, y + d - i, t)], u)}"/>')
    elif kind == "cells":
        cols, rows = (b.get("cells") or [3, 3])[:2]
        x0, x1, y0, y1 = x + i, x + w - i, y + i, y + d - i
        segs = [((x0 + (x1 - x0) * k / cols, y0), (x0 + (x1 - x0) * k / cols, y1)) for k in range(cols + 1)]
        segs += [((x0, y0 + (y1 - y0) * k / rows), (x1, y0 + (y1 - y0) * k / rows)) for k in range(rows + 1)]
        for (ax, ay), (bx, by) in segs:
            (p1, q1), (p2, q2) = proj(ax, ay, t, u), proj(bx, by, t, u)
            out.append(f'<line class="iso-detail" x1="{fmt(p1)}" y1="{fmt(q1)}" x2="{fmt(p2)}" y2="{fmt(q2)}"/>')
    elif kind == "sign":
        # a document: text lines on the upper part, a signature and its line near the bottom edge
        n = int(b.get("rows", 3))
        for k in range(n):
            yy = y + i * 2 + (d * .5 - i * 2) * (k + 0.5) / n
            length = (w - i * 4) * (0.6 if k == n - 1 else 1)
            (p1, q1), (p2, q2) = proj(x + i * 2, yy, t, u), proj(x + i * 2 + length, yy, t, u)
            out.append(f'<line class="iso-detail" x1="{fmt(p1)}" y1="{fmt(q1)}" x2="{fmt(p2)}" y2="{fmt(q2)}"/>')
        y0, x0, x1 = y + d * .8, x + i * 2, x + w * .62
        out.append(f'<path class="iso-detail" fill="none" d="{path_d([proj(x0, y0, t, u), proj(x1, y0, t, u)], False)}"/>')
        squiggle = [(x0 + .1 + (x1 - x0 - .2) * k / 40, y0 - .32 - .26 * math.sin(k * .55) * (1 - k / 60)) for k in range(41)]
        out.append(f'<path class="iso-ink" fill="none" d="{path_d([proj(a, c, t, u) for a, c in squiggle], False)}"/>')
    elif kind == "rows":
        n = int(b.get("rows", 3))
        for k in range(n):
            yy = y + i * 2 + (d - i * 4) * (k + 0.5) / n
            length = (w - i * 4) * (0.55 if k == n - 1 else 1)  # last line shorter, like text
            (p1, q1), (p2, q2) = proj(x + i * 2, yy, t, u), proj(x + i * 2 + length, yy, t, u)
            out.append(f'<line class="iso-detail" x1="{fmt(p1)}" y1="{fmt(q1)}" x2="{fmt(p2)}" y2="{fmt(q2)}"/>')


def signal_svg(cx, cy, size, u, out):
    ring = size * 0.18
    rx, ry = fmt(SQ2 * ring * C30 * u), fmt(SQ2 * ring * S30 * u)
    out.append(f'<ellipse class="iso-ring" cx="{fmt(cx)}" cy="{fmt(cy)}" rx="{rx}" ry="{ry}"/>')
    out.append(f'<ellipse class="iso-pulse" cx="{fmt(cx)}" cy="{fmt(cy)}" rx="{rx}" ry="{ry}"/>')
    out.append(f'<ellipse class="iso-signal" cx="{fmt(cx)}" cy="{fmt(cy)}" rx="5.6" ry="3.4"/>')


def box_line_svg(b, u, out):
    """Rounded slab: silhouette = hull of the top and bottom outlines; top outline drawn on it."""
    x, y, z, w, d, h = dims(b)
    top = z + h
    r = b.get("r", 0.35)
    plan = rrect(x, y, w, d, r)
    tops = [proj(px, py, top, u) for px, py in plan]
    bots = [proj(px, py, z, u) for px, py in plan]
    rh = b.get("roof", 0)
    if rh:  # gable roof, ridge along x (or y with "ridge": "y")
        if b.get("ridge") == "y":
            ra, rb = (x + w / 2, y, top + rh), (x + w / 2, y + d, top + rh)
        else:
            ra, rb = (x, y + d / 2, top + rh), (x + w, y + d / 2, top + rh)
        extra = [proj(*ra, u), proj(*rb, u)]
    else:
        extra = []
    out.append(f'<path class="iso-face iso-left" d="{path_d(hull2d(tops + bots + extra))}"/>')
    if not rh:
        out.append(f'<path class="iso-face iso-top" d="{path_d(tops)}"/>')
    if r < 0.05:  # sharp front corner gets its vertical edge
        (a, c), (e, f) = proj(x + w, y + d, top, u), proj(x + w, y + d, z, u)
        out.append(f'<line class="iso-edge" x1="{fmt(a)}" y1="{fmt(c)}" x2="{fmt(e)}" y2="{fmt(f)}"/>')
    if b.get("windows") and not b.get("ghost"):
        cols, rows_ = b["windows"][:2]
        mz, mw = h * .18, .22
        for face in ("left", "right"):
            span = w if face == "left" else d
            cw = (span - 2 * mw) / cols
            rhh = (h - 2 * mz) / rows_
            for c in range(cols):
                for rr in range(rows_):
                    a0, a1 = mw + c * cw + cw * .22, mw + (c + 1) * cw - cw * .22
                    z0, z1 = z + mz + rr * rhh + rhh * .25, z + mz + (rr + 1) * rhh - rhh * .25
                    if face == "left":
                        q = [(x + a0, y + d, z0), (x + a1, y + d, z0), (x + a1, y + d, z1), (x + a0, y + d, z1)]
                    else:
                        q = [(x + w, y + a0, z0), (x + w, y + a1, z0), (x + w, y + a1, z1), (x + w, y + a0, z1)]
                    out.append(f'<path class="iso-detail" fill="none" d="{path_d([proj(*pt, u) for pt in q])}"/>')
    if rh:
        if b.get("ridge") == "y":
            faces = [[(x, y, top), (x, y + d, top), rb, ra],                       # back slope
                     [(x + w, y, top), (x + w, y + d, top), rb, ra],               # front-right slope
                     [(x, y + d, top), (x + w, y + d, top), rb]]                   # front gable
        else:
            faces = [[(x, y, top), (x + w, y, top), rb, ra],                       # back slope
                     [(x, y + d, top), (x + w, y + d, top), rb, ra],               # front-left slope
                     [(x + w, y, top), (x + w, y + d, top), rb]]                   # right gable
        for q in faces:
            out.append(f'<path class="iso-face iso-top" d="{path_d([proj(*pt, u) for pt in q])}"/>')
    if b.get("ghost"):
        return
    if not rh:
        top_details(b, u, out)
    ox, oy = proj(x + min(r, w / 4), y + d, top, u)
    label_group(b, ox, oy, h * u, u, out)
    if b.get("signal"):
        signal_svg(*proj(x + w / 2, y + d / 2, top, u), min(w, d), u, out)


def box_svg(b, u, out):
    if is_line():
        return box_line_svg(b, u, out)
    x, y, z, w, d, h = dims(b)
    top = z + h
    out.append(poly([(x, y + d, top), (x + w, y + d, top), (x + w, y + d, z), (x, y + d, z)], u, "iso-left"))
    out.append(poly([(x + w, y, top), (x + w, y + d, top), (x + w, y + d, z), (x + w, y, z)], u, "iso-right"))
    out.append(poly([(x, y, top), (x + w, y, top), (x + w, y + d, top), (x, y + d, top)], u, "iso-top"))
    if b.get("ghost"):
        return
    top_details(b, u, out)
    i = min(0.3, w / 6, d / 6)
    for cx, cy in ((x + i, y + i), (x + w - i, y + i), (x + w - i, y + d - i), (x + i, y + d - i)):
        px, py = proj(cx, cy, top, u)
        out.append(f'<circle class="iso-vertex" cx="{fmt(px)}" cy="{fmt(py)}" r="2"/>')
    ox, oy = proj(x, y + d, top, u)
    label_group(b, ox, oy, h * u, u, out)
    if b.get("signal"):
        signal_svg(*proj(x + w / 2, y + d / 2, top, u), min(w, d), u, out)


def cylinder_svg(b, u, out):
    x, y, z, w, _, h = dims(b)
    r = w / 2
    cxg, cyg = x + r, y + r
    rx, ry = SQ2 * r * C30 * u, SQ2 * r * S30 * u
    tx, ty = proj(cxg, cyg, z + h, u)
    _, by = proj(cxg, cyg, z, u)
    side = (f"M{fmt(tx - rx)},{fmt(ty)} L{fmt(tx - rx)},{fmt(by)} "
            f"A{fmt(rx)},{fmt(ry)} 0 0 0 {fmt(tx + rx)},{fmt(by)} L{fmt(tx + rx)},{fmt(ty)} Z")
    out.append(f'<path class="iso-face iso-left" d="{side}"/>')
    out.append(f'<ellipse class="iso-face iso-top" cx="{fmt(tx)}" cy="{fmt(ty)}" rx="{fmt(rx)}" ry="{fmt(ry)}"/>')
    if b.get("ghost"):
        return
    if b.get("top") == "inset" or b.get("rings") or (is_line() and h > 0.6):
        out.append(f'<ellipse class="iso-detail" cx="{fmt(tx)}" cy="{fmt(ty)}" rx="{fmt(rx * .62)}" ry="{fmt(ry * .62)}"/>')
    # vertex dots: the four cardinal points of the top rim, inset (solid style only)
    for dx, dy in [] if is_line() else ((rx * .82, 0), (-rx * .82, 0), (0, ry * .82), (0, -ry * .82)):
        out.append(f'<circle class="iso-vertex" cx="{fmt(tx + dx)}" cy="{fmt(ty + dy)}" r="2"/>')
    # label on the front-left of the drum, sheared like a left face
    ox, oy = proj(cxg - r * .7, cyg + r * .7, z + h, u)
    label_group(b, ox, oy + ry * .25, h * u, u, out)
    if b.get("signal"):
        signal_svg(tx, ty, w, u, out)


def solid_svg(b, u, index):
    cls = ["iso-block"]
    if b.get("active"):
        cls.append("is-active")
    if b.get("ghost"):
        cls.append("is-ghost")
    if b.get("dotted"):
        cls.append("is-dotted")
    out = [f'<g class="{" ".join(cls)}" style="--d: {index * 120}ms">']
    if b.get("base"):  # dotted plate the object sits on
        x, y, z, w, d, _ = dims(b)
        m = 0.45 if b.get("base") is True else float(b["base"])
        r = (w / 2 if b.get("shape") == "cylinder" else b.get("r", 0.35)) + m
        plate = [proj(px, py, z, u) for px, py in rrect(x - m, y - m, w + 2 * m, d + 2 * m, r)]
        out.append(f'<path class="iso-base" d="{path_d(plate)}"/>')
    (cylinder_svg if b.get("shape") == "cylinder" else box_svg)(b, u, out)
    out.append("</g>")
    return "\n".join(out)


def path_svg(p, u):
    pts3 = [list(pt) for pt in p["points"]]
    if p.get("arrow") and len(pts3) >= 2:
        # stop the tip short of the target so it isn't hidden behind the block it points at
        a, b = pts3[-2], pts3[-1]
        seg = math.dist(a, b)
        gap = min(p.get("gap", 0.35), seg * 0.4)
        if seg:
            pts3[-1] = [b[k] - (b[k] - a[k]) * gap / seg for k in range(3)]
    pts = [proj(*pt, u) for pt in pts3]
    cls = "iso-path is-dashed" if p.get("dashed", True) else "iso-path"
    s = f'<polyline class="{cls}" points="{" ".join(f"{fmt(a)},{fmt(b)}" for a, b in pts)}"/>'
    if p.get("arrow") and len(pts) >= 2:
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        ang = math.atan2(by - ay, bx - ax)
        k = 7
        l1 = (bx - k * math.cos(ang - .5), by - k * math.sin(ang - .5))
        l2 = (bx - k * math.cos(ang + .5), by - k * math.sin(ang + .5))
        s += f'\n<polyline class="iso-arrow" points="{fmt(l1[0])},{fmt(l1[1])} {fmt(bx)},{fmt(by)} {fmt(l2[0])},{fmt(l2[1])}"/>'
    return s


def note_svg(n, u):
    ox, oy = proj(*n["at"], u)
    # text lying on the ground plane, running along x
    return (f'<g transform="matrix({fmt(C30)} {fmt(S30)} {fmt(-C30)} {fmt(S30)} {fmt(ox)} {fmt(oy)})">'
            f'<text class="iso-note" x="0" y="0">{escape(n["text"].upper())}</text></g>')


def signature(spec):
    geo = {
        "b": [[b.get("shape", "box"), *[round(v, 2) for v in dims(b)], b.get("top"), b.get("ghost", False)]
              for b in spec.get("blocks", [])],
        "p": [[[round(c, 2) for c in pt] for pt in p["points"]] for p in spec.get("paths", [])],
    }
    return hashlib.sha1(json.dumps(geo, sort_keys=True).encode()).hexdigest()[:10]


PRESET_SIGS = {}  # filled below


def hidden_behind(pt, b, u=40):
    """True if a 3D point sits behind solid b from the viewer's side (its back faces cover it)."""
    x, y, z, w, d, h = dims(b)
    px, py, pz = pt
    if not (px <= x + w and py <= y + d and (px < x + 1e-6 or py < y + 1e-6) and pz < z + h):
        return False
    sx, sy = proj(px, py, pz, u)
    corners = [proj(cx, cy, cz, u) for cx in (x, x + w) for cy in (y, y + d) for cz in (z, z + h)]
    # point in the convex hull of the projected corners (silhouette)
    hull = sorted(set((round(a, 3), round(c, 3)) for a, c in corners))

    def cross(o, a, c):
        return (a[0] - o[0]) * (c[1] - o[1]) - (a[1] - o[1]) * (c[0] - o[0])
    lower, upper = [], []
    for q in hull:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    for q in reversed(hull):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    poly_ = lower[:-1] + upper[:-1]
    return all(cross(poly_[i], poly_[(i + 1) % len(poly_)], (sx, sy)) >= -1e-6 for i in range(len(poly_)))


def check(spec):
    """Return warnings for a spec. Empty list means it follows the rules."""
    warn = []
    blocks = spec.get("blocks", [])
    if not blocks:
        warn.append("spec needs at least one block")
        return warn
    if not spec.get("title") or "{{" in spec.get("title", ""):
        warn.append("title missing: write the accessible description of what this drawing shows")
    if sum(bool(b.get("active")) for b in blocks) > 1:
        warn.append("more than one active object; pick the one the section is about")
    if sum(bool(b.get("signal")) for b in blocks) > 1:
        warn.append("more than one signal dot; the limit is one per illustration")
    footprints = {(round(dims(b)[0], 2), round(dims(b)[1], 2)) for b in blocks}
    if len(footprints) > 12:
        warn.append(f"{len(footprints)} objects; keep it to 3-12 with generous negative space (a stack counts once)")
    for b in blocks:
        if b.get("label") and len(b["label"]) > 24:
            warn.append(f"label '{b['label']}' is long; use a short noun plus a number")
        if b.get("ghost") and (b.get("active") or b.get("signal")):
            warn.append("a ghost (planned/empty) object cannot be active or carry the signal")
    for i, a in enumerate(blocks):
        ax, ay, az, aw, ad, ah = dims(a)
        for b in blocks[i + 1:]:
            bx, by, bz, bw, bd, bh = dims(b)
            overlap = ax < bx + bw and bx < ax + aw and ay < by + bd and by < ay + ad
            same = (ax, ay, aw, ad) == (bx, by, bw, bd)
            rests = (bz >= az + ah - 1e-6 and ax <= bx and bx + bw <= ax + aw and ay <= by and by + bd <= ay + ad) or \
                    (az >= bz + bh - 1e-6 and bx <= ax and ax + aw <= bx + bw and by <= ay and ay + ad <= by + bd)
            if rests:
                continue
            if overlap and not same and az < bz + bh and bz < az + ah:
                warn.append(f"solids at ({ax},{ay}) and ({bx},{by}) intersect")
            elif overlap and not same:
                warn.append(f"solids at ({ax},{ay}) and ({bx},{by}) overlap at different heights and will sort wrong; stack exactly or separate")
    for p in spec.get("paths", []):
        if not p.get("arrow") or len(p["points"]) < 2:
            continue
        tip = p["points"][-1]
        for b in blocks:
            if hidden_behind(tip, b):
                bx, by = dims(b)[:2]
                warn.append(f"arrow ending at {tip} is hidden behind the solid at ({bx},{by}). Flows run front to back: "
                            "put the target at smaller x/y than the source so the head lands on its visible right (x+w) or left (y+d) face")
                break
    sig = signature(spec)
    if sig in PRESET_SIGS and spec.get("id") not in PRESETS and not spec.get("_preset"):
        warn.append(f"geometry is identical to the '{PRESET_SIGS[sig]}' example; compose this section's own drawing")
    return warn


def render(spec):
    MODE["style"] = spec.get("style", "line")
    u = spec.get("unit", 40)
    uid = spec.get("id", "iso")
    blocks = spec.get("blocks", [])
    paths = spec.get("paths", [])
    notes = spec.get("notes", [])
    if not blocks:
        raise SystemExit("spec needs at least one block")

    pts = []
    for b in blocks:
        x, y, z, w, d, h = dims(b)
        if b.get("base"):
            m = 0.45 if b.get("base") is True else float(b["base"])
            x, y, w, d = x - m, y - m, w + 2 * m, d + 2 * m
        for cx in (x, x + w):
            for cy in (y, y + d):
                for cz in (z, z + h):
                    pts.append(proj(cx, cy, cz, u))
    for p in paths:
        pts += [proj(*pt, u) for pt in p["points"]]
    for n in notes:
        px, py = proj(*n["at"], u)
        pts += [(px, py), (px + len(n["text"]) * 8 * C30, py + len(n["text"]) * 8 * S30)]
    pad = spec.get("padding", 1.2 * u)
    minx = min(p[0] for p in pts) - pad
    maxx = max(p[0] for p in pts) + pad
    miny = min(p[1] for p in pts) - pad
    maxy = max(p[1] for p in pts) + pad
    vw, vh = maxx - minx, maxy - miny
    aspect = spec.get("aspect")
    if aspect and vw / vh < aspect:
        extra = vh * aspect - vw
        minx -= extra / 2
        vw += extra
    elif aspect and vw / vh > aspect:
        extra = vw / aspect - vh
        miny -= extra / 2
        vh += extra

    # ground grid covering the view, faded towards the edges
    span = int(max(vw, vh) / (u * S30)) + 4
    gx = sum(dims(b)[0] + dims(b)[3] / 2 for b in blocks) / len(blocks)
    gy = sum(dims(b)[1] + dims(b)[4] / 2 for b in blocks) / len(blocks)
    lines = []
    for i in range(-span, span + 1):
        a = proj(math.floor(gx) + i, gy - span, 0, u)
        b2 = proj(math.floor(gx) + i, gy + span, 0, u)
        lines.append(f'<line x1="{fmt(a[0])}" y1="{fmt(a[1])}" x2="{fmt(b2[0])}" y2="{fmt(b2[1])}"/>')
        a = proj(gx - span, math.floor(gy) + i, 0, u)
        b2 = proj(gx + span, math.floor(gy) + i, 0, u)
        lines.append(f'<line x1="{fmt(a[0])}" y1="{fmt(a[1])}" x2="{fmt(b2[0])}" y2="{fmt(b2[1])}"/>')

    ordered = sorted(blocks, key=lambda b: (dims(b)[0] + dims(b)[1], dims(b)[2]))

    def on(a, b):  # a rests on b
        ax, ay, az, aw, ad, _ = dims(a)
        bx, by, bz, bw, bd, bh = dims(b)
        return az >= bz + bh - 1e-6 and bx <= ax and ax + aw <= bx + bw and by <= ay and ay + ad <= by + bd and a is not b
    changed = True
    while changed:
        changed = False
        for i, a in enumerate(ordered):
            for j in range(i + 1, len(ordered)):
                if on(a, ordered[j]):
                    ordered.insert(j, ordered.pop(i))
                    changed = True
                    break
            if changed:
                break
    title = escape(spec.get("title", "Isometric illustration"))
    vb = f"{fmt(minx)} {fmt(miny)} {fmt(vw)} {fmt(vh)}"
    preset = f' data-iso-preset="{escape(spec["_preset"])}"' if spec.get("_preset") else ""
    parts = [
        f'<svg class="iso{" iso--line" if is_line() else ""}" xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-labelledby="{uid}-title" data-iso-sig="{signature(spec)}"{preset}>',
        f'<title id="{uid}-title">{title}</title>',
        f"<style>{STYLE.strip()}</style>",
        "<defs>",
        f'<radialGradient id="{uid}-fade" cx="50%" cy="50%" r="55%">'
        '<stop offset="0" stop-color="#FFFFFF"/><stop offset=".65" stop-color="#FFFFFF" stop-opacity=".9"/>'
        '<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>',
        f'<mask id="{uid}-mask"><rect x="{fmt(minx)}" y="{fmt(miny)}" width="{fmt(vw)}" height="{fmt(vh)}" fill="url(#{uid}-fade)"/></mask>',
        "</defs>",
    ]
    if spec.get("grid", not is_line()):
        parts.append(f'<g class="iso-grid" mask="url(#{uid}-mask)">' + "".join(lines) + "</g>")
    parts += [note_svg(n, u) for n in notes]
    parts += [path_svg(p, u) for p in paths if not p.get("above")]
    parts += [solid_svg(b, u, i) for i, b in enumerate(ordered)]
    parts += [path_svg(p, u) for p in paths if p.get("above")]
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


for _name, _spec in PRESETS.items():
    PRESET_SIGS[signature(_spec)] = _name


def main(argv):
    if "--list" in argv:
        for name, s in PRESETS.items():
            print(f"{name:10} {s['title']}")
        print("\nThese are vocabulary examples. Compose each section's drawing from its own content.")
        return 0
    if "--example" in argv or ("--preset" in argv and "--spec" in argv):
        flag = "--example" if "--example" in argv else "--preset"
        name = argv[argv.index(flag) + 1]
        if name not in PRESETS:
            print(f"unknown example '{name}'. Try --list", file=sys.stderr)
            return 2
        print(json.dumps(PRESETS[name], indent=2))
        return 0
    if "--preset" in argv:
        name = argv[argv.index("--preset") + 1]
        if name not in PRESETS:
            print(f"unknown preset '{name}'. Try --list", file=sys.stderr)
            return 2
        spec = dict(PRESETS[name], _preset=name)
        print(f"note: '{name}' is an example and is marked data-iso-preset; lint.py rejects it in a page.",
              file=sys.stderr)
    else:
        files = [a for a in argv if not a.startswith("--")]
        if not files:
            print(__doc__)
            return 2
        with open(files[0], encoding="utf-8") as f:
            spec = json.load(f)
        spec.pop("_preset", None)
    warnings = check(spec)
    for w in warnings:
        print(f"iso.py: WARN: {w}", file=sys.stderr)
    if "--check" in argv:
        print("OK" if not warnings else f"{len(warnings)} warning(s)", file=sys.stderr)
        return 1 if warnings else 0
    sys.stdout.write(render(spec))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
