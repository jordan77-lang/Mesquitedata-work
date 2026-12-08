"""Render figures for the Word export: jig-plan pages and take timelines.

Usage: python figs.py [path/to/MESQUITE_JIG_PLANS.pdf]   (needs pymupdf and ImageMagick `magick`)
"""
import subprocess
import sys
from pathlib import Path

import pymupdf

OUT = Path(__file__).parent / "figs"
OUT.mkdir(exist_ok=True)
JIG = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "MESQUITE_JIG_PLANS.pdf"

doc = pymupdf.open(JIG)
for i, page in enumerate(doc, 1):
    page.get_pixmap(dpi=200).save(OUT / f"jig-sheet-{i}.png")

C = dict(hold="#ebeaf0", mot="#dfe2fb", cue="#fbefd2", cuet="#9a6200", fit="#1d2bd8",
         ref="#1d2bd8", out="#c8331b", ink="#14110f", mute="#5a5764", rule="#d8d6e0")


def timeline(name, total, step, lanes, width=1400):
    left, right, lane_h, gap, top = 190, 30, 34, 10, 16
    track = width - left - right
    x = lambda t: left + t / total * track
    height = top + len(lanes) * (lane_h + gap) + 40
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
             f'font-family="Arial" font-size="17"><rect width="100%" height="100%" fill="#fff"/>']
    y = top
    for label, items in lanes:
        parts.append(f'<text x="{left - 14}" y="{y + 22}" text-anchor="end" fill="{C["mute"]}">{label}</text>')
        for it in items:
            if len(it) == 1:
                parts.append(f'<rect x="{x(it[0]) - 1.5}" y="{y - 3}" width="3" height="{lane_h + 6}" fill="{C["cuet"]}"/>')
                continue
            a, b, txt, kind = it
            w = x(b) - x(a)
            if kind == "gap":
                parts.append(f'<rect x="{x(a)}" y="{y}" width="{w}" height="{lane_h}" fill="#f3c9bf"/>')
                continue
            fill = {"ref": "#fff"}.get(kind, C[kind])
            stroke = f' stroke="{C["ref"]}" stroke-width="3"' if kind == "ref" else ""
            parts.append(f'<rect x="{x(a)}" y="{y}" width="{w}" height="{lane_h}" rx="3" fill="{fill}"{stroke}/>')
            color = {"fit": "#fff", "out": "#fff", "cue": C["cuet"], "ref": C["ref"], "hold": C["mute"]}.get(kind, C["ink"])
            if txt:
                anchor = "start"
                tx = x(b) + 6 if kind == "cue" else x(a) + 7
                weight = ' font-weight="bold"' if kind in ("cue", "fit", "out") else ""
                parts.append(f'<text x="{tx}" y="{y + 23}" text-anchor="{anchor}" fill="{color}"{weight}>{txt}</text>')
        y += lane_h + gap
    parts.append(f'<line x1="{left}" x2="{left + track}" y1="{y + 2}" y2="{y + 2}" stroke="{C["rule"]}"/>')
    t = 0
    while t <= total:
        anchor = "start" if t == 0 else "end" if t + step > total else "middle"
        unit = " s" if t + step > total else ""
        parts.append(f'<text x="{x(t)}" y="{y + 26}" text-anchor="{anchor}" fill="{C["mute"]}">{t}{unit}</text>')
        t += step
    parts.append("</svg>")
    svg = OUT / f"{name}.svg"
    svg.write_text("".join(parts), encoding="utf-8")
    subprocess.run(["magick", "-density", "144", str(svg), str(OUT / f"{name}.png")], check=True)


timeline("tl-calibration", 55, 5, [
    ("Motion", [(0, 3, "hold", "hold"), (6, 30, "X reversals, slow and brisk", "mot"), (34, 48, "mixed X/Y/Z", "mot"), (52, 55, "hold", "hold")]),
    ("Sync cues", [(3, 6, "A", "cue"), (30, 34, "B", "cue"), (48, 52, "C", "cue")]),
    ("6 s fit", [(6, 12, "6 s", "fit")]),
    ("12 s fit (lead)", [(6, 18, "12 s lead", "fit")]),
    ("24 s fit", [(6, 30, "24 s", "fit")]),
    ("Reference", [(34, 48, "fixed transform", "ref")]),
])
timeline("tl-evaluation", 110, 10, [
    ("Motion", [(0, 2, "", "hold"), (5, 8, "", "hold"), (8, 14, "steady", "mot"), (14, 18, "", "hold"),
                (18, 47, "Z reversals (timing)", "mot"), (47, 50, "", "hold"), (54, 58, "", "hold"),
                (58, 87, "multi-axis X/Y/Z", "mot"), (87, 91, "", "hold"), (91, 103, "speed checks", "mot"), (106, 110, "", "hold")]),
    ("Sync cues", [(2, 5, "A", "cue"), (50, 54, "B", "cue"), (103, 106, "C", "cue"),
                   (2.3,), (50.3,), (51.3,), (103.3,), (104.3,), (105.3,)]),
    ("6 s fits", [(18, 24, "", "fit"), (58, 64, "", "fit")]),
    ("12 s fits (lead)", [(18, 30, "timing", "fit"), (58, 70, "spatial", "fit")]),
    ("24 s fits", [(18, 42, "timing", "fit"), (58, 82, "spatial", "fit")]),
    ("Holdouts", [(42, 43, "", "gap"), (43, 47, "", "out"), (82, 83, "", "gap"), (83, 87, "", "out")]),
])
print(sorted(p.name for p in OUT.glob("*.png")))
