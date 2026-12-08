"""Build LAB_CUE_SHEET.pdf, the caller's read-aloud cue sheet for the rigid-plate pilot.

Page 1: T00 and E01-E03. Page 2: B01-B03, C01/C02, S01 and the optional H01-H04.
Timings follow LAB_CHECKLIST.md. Where the checklist gives only a cue window, each tilt
starts at the window start and the next tilt one second later (the cue recipe).

Usage: python make_cue_sheet.py [output.pdf]   (needs reportlab)
"""
import sys
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ACCENT, INK, MUTE = HexColor("#1F6F5F"), HexColor("#171717"), HexColor("#414746")
RULE, CUE_FILL = HexColor("#D0D6D3"), HexColor("#F0F5F3")
MARGIN, WIDTH = 38, letter[0] - 76

title = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=25, leading=29, textColor=INK, spaceAfter=6)
subtitle = ParagraphStyle("subtitle", parent=title, fontSize=19, leading=23)
blank = ParagraphStyle("blank", fontName="Helvetica", fontSize=10.5, leading=14, textColor=MUTE, spaceAfter=8)
section = ParagraphStyle("section", fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=INK, spaceBefore=6, spaceAfter=3)
label = ParagraphStyle("label", fontName="Helvetica-Bold", fontSize=10.3, leading=12.5, textColor=ACCENT)
note = ParagraphStyle("note", fontName="Helvetica", fontSize=10, leading=12.2, textColor=MUTE)
head = ParagraphStyle("head", fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=ACCENT)
cell_b = ParagraphStyle("cell_b", fontName="Helvetica-Bold", fontSize=10.8, leading=13, textColor=INK)
cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=10.5, leading=13, textColor=INK)
cue_b = ParagraphStyle("cue_b", parent=cell_b, textColor=ACCENT)


def info(rows, key=78):
    data = [[Paragraph(k, label), Paragraph(v, note)] for k, v in rows]
    t = Table(data, colWidths=[key, WIDTH - key])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
                           ("LINEABOVE", (0, 0), (-1, 0), 0.5, RULE)]))
    return t


def script(rows, pad=3.4):
    """rows: (timer, call, motion). A call starting with A., B. or C. is a sync cue."""
    data = [[Paragraph("Timer (s)", head), Paragraph("Call out", head), Paragraph("Plate motion", head)]]
    style = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 8),
             ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
             ("LINEBELOW", (0, 0), (-1, 0), 1, ACCENT), ("LINEBELOW", (0, 1), (-1, -1), 0.5, RULE)]
    for i, (timer, call, motion) in enumerate(rows, 1):
        cue = call[:2] in ("A.", "B.", "C.")
        data.append([Paragraph(timer, cue_b if cue else cell_b), Paragraph(call, cue_b if cue else cell_b), Paragraph(motion, cell)])
        if cue:
            style.append(("BACKGROUND", (0, i), (-1, i), CUE_FILL))
    t = Table(data, colWidths=[75, 133, WIDTH - 208], repeatRows=1)
    t.setStyle(TableStyle(style))
    return t


TILT = "From level, lift the right edge about Y to 10&deg; in 0.3 s. Lower in 0.3 s. Hold level for 0.4 s. Keep yaw and roll at zero."
HEADER = [Paragraph("Take ID __________________ &nbsp;&nbsp;&nbsp; Caller __________________", blank)]

page1 = [
    Paragraph("Mesquite rigid-plate cue sheet", title), *HEADER,
    info([("Before zero", "<font color='#171717'>Enter the same take ID. Confirm Motive and Mesquite are writing. Call zero.</font>"),
          ("Every tilt", TILT)]),
    Paragraph("T00 &middot; test capture (20 s)", section),
    script([
        ("0-2", "Hold home", "Hold the plate level."),
        ("2-5", "A. One tilt", "Start 2.0 s, peak 2.3 s, level by 2.6 s. Hold to 5 s."),
        ("5-11", "X turn and back", "Turn about X and return to home."),
        ("11-17", "Y turn and back", "Turn about Y and return to home."),
        ("17-20", "Hold. Then stop", "Hold level. At 20 s, stop and save both."),
    ]),
    Paragraph("E01-E03 &middot; use the same 110 s script for each take", section),
    script([
        ("0-2", "Hold home", "Hold the plate level."),
        ("2-5", "A. One tilt", "Start 2.0 s, peak 2.3 s, level by 2.6 s. Hold to 5 s."),
        ("5-8", "Settle", "Stay at home."),
        ("8-14", "Steady Z turn", "One smooth turn about Z in a single direction at a comfortable pace."),
        ("14-18", "Home and settle", "Return to home and hold."),
        ("18-42", "Z reversals", "About &plusmn;30&deg;. Repeat 2 s slow out-and-back, then 1 s brisk out-and-back."),
        ("42-47", "Keep reversing", "Continue Z. Gap 42-43 s. Timing holdout 43-47 s."),
        ("47-50", "Settle", "Stay at level home before B."),
        ("50-54", "B. Two tilts", "Start 50.0 and 51.0 s. Peaks 50.3 and 51.3 s. Level by 51.6 s. Hold to 54 s."),
        ("54-58", "Settle", "Stay at home."),
        ("58-82", "X, Y, Z. Repeat", "Block starts at 58, 64, 70, and 76 s. Use 2 s per axis. In blocks 1/3 turn slowly. In 2/4 turn and return in 1 s, then hold 1 s per axis."),
        ("82-87", "Keep going", "Continue X/Y/Z. Gap 82-83 s. Multi-axis holdout 83-87 s."),
        ("87-91", "Settle", "Stay at home."),
        ("91-103", "Brisk X, Y, Z", "X 91-95 s, Y 95-99 s, Z from 99 s. Finish Z by 102.5 s and hold level."),
        ("103-106", "C. Three tilts", "Start 103.0, 104.0, 105.0 s. Peaks 103.3, 104.3, 105.3 s. Level by 105.6 s."),
        ("106-110", "Hold. Then stop", "Hold level. At 110 s, stop and save both."),
    ]),
    Spacer(1, 8),
    info([("Preflight before scored takes", "Reopen T00. Check moving PLATE and markers, three pods, and A in both logs."),
          ("Sync landmarks", "Log the first tilt peaks in events.csv. Match A/C for alignment and check B.")], key=165),
]

page2 = [
    Paragraph("Cue sheet, page 2 &middot; boots, calibration, static, hinge", subtitle), *HEADER,
    info([("Order", "<font color='#171717'>B01-B03, then C01/C02 on the final boot, E01-E03 (page 1), S01. Hinge last.</font>"),
          ("Every tilt", "As on page 1. The first tilt starts at the start of the cue window, the next 1 s later.")]),
    Paragraph("B01-B03 &middot; cold boots (length varies)", section),
    script([
        ("0-5", "Pods off. Wait", "Plate seated at home. All pods off. Recording already running."),
        ("5", "Power P1", "Switch on P1. Log the power-on time and its first valid packet."),
        ("next", "Power P2, then P3", "In order. Log each power-on time and first valid packet."),
        ("+20", "Hold. Then stop", "Hold still 20 s after the last pod reports. Stop and save both."),
        ("60 s rule", "Pod silent? Stop", "No valid sample 60 s after power-on: stop, save, note the pod."),
    ], pad=2.2),
    Paragraph("C01, C02 &middot; calibration (55 s)", section),
    script([
        ("0-3", "Hold home", "Hold the plate level."),
        ("3-6", "A. One tilt", "Start 3.0 s, peak 3.3 s, level by 3.6 s. Hold to 6 s."),
        ("6-30", "X reversals", "About X, 8 pairs from 6 s: 2 s slow, then 1 s brisk out-and-back. Jig: chosen 30&deg; or 45&deg; stop. By hand: alternate sides, &plusmn;30&deg;."),
        ("30-34", "B. Two tilts", "Start 30.0 and 31.0 s. Level by 31.6 s. Hold to 34 s."),
        ("34-48", "Mixed X, Y, Z", "Turn about X, Y and Z and return home. Keep markers visible."),
        ("48-52", "C. Three tilts", "Start 48.0, 49.0, 50.0 s. Level by 50.6 s. Hold to 52 s."),
        ("52-55", "Hold. Then stop", "Hold home. At 55 s, stop and save both."),
    ], pad=2.2),
    Paragraph("S01 &middot; static drift (620 s)", section),
    script([
        ("0-5", "Hold home", "Hold the plate level."),
        ("5-10", "A. One tilt", "Start 5.0 s, level by 5.6 s. Settle to 10 s."),
        ("10-610", "Hands off", "No one touches the plate or bench. Log any disturbance and its time."),
        ("610-615", "C. Three tilts", "Start 610.0, 611.0, 612.0 s. Level by 612.6 s. Hold to 615 s."),
        ("615-620", "Hold. Then stop", "Hold level. At 620 s, stop and save both."),
    ], pad=2.2),
    Paragraph("H01-H04 &middot; hinge (44 s, optional) <font size=9.5 color='#414746' name='Helvetica'>&nbsp; H01/H02 base fixed, move hinge. H03/H04 hinge locked, move assembly.</font>", section),
    script([
        ("0-2", "Hold home", "Hold still."),
        ("2-5", "A. One tilt", "Start 2.0 s. Tilt only the part this condition allows to move."),
        ("5-20", "Slow motion", "Move slowly through the range."),
        ("20-24", "B. Two tilts", "Start 20.0 and 21.0 s. Level by 21.6 s."),
        ("24-36", "Brisk motion", "Move briskly through the range."),
        ("36-40", "C. Three tilts", "Start 36.0, 37.0, 38.0 s. Level by 38.6 s."),
        ("40-44", "Settle. Then stop", "Hold still. At 44 s, stop and save both."),
    ], pad=2.2),
]

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("LAB_CUE_SHEET.pdf")
doc = SimpleDocTemplate(str(out), pagesize=letter, leftMargin=MARGIN, rightMargin=MARGIN, topMargin=14, bottomMargin=24,
                        title="Mesquite rigid-plate pilot cue sheet",
                        subject="Read-aloud timing and plate-tilt sync cues for T00, E01-E03, B01-B03, C01/C02, S01 and H01-H04")
doc.build(page1 + [PageBreak()] + page2)
print("wrote", out)
