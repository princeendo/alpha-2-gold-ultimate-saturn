# /// script
# requires-python = ">=3.12"
# dependencies = ["reportlab==4.4.4"]
# ///
"""Write a printable, fill-in PDF of the HW-002 sheet (sheet.md).

usage: uv run research/experiments/EXP-0034/sheet_pdf.py [OUTPUT.pdf]

The default output is build/EXP-0034/HW-002-sheet.pdf. The page is black
lines on white with no fills, so it prints with little toner. Each case
has tick boxes for no cart and 4 MiB, and ruled lines for notes. The
text follows sheet.md; edit both together.
"""

import sys
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    Flowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_OUT = ROOT / "build/EXP-0034/HW-002-sheet.pdf"
TRACK1 = "7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136"
ENTRY = "SFA2G-HW-002"
WIDTH = letter[0] - 1.2 * inch
LINE = 0.5

BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=9.5, leading=12.5)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=8, leading=10)
STEP = ParagraphStyle("step", parent=BODY, leftIndent=14, bulletIndent=2)
H1 = ParagraphStyle(
    "h1", fontName="Helvetica-Bold", fontSize=15, leading=19, spaceAfter=2
)
H2 = ParagraphStyle(
    "h2",
    fontName="Helvetica-Bold",
    fontSize=11.5,
    leading=15,
    spaceBefore=10,
    spaceAfter=4,
)
LABEL = ParagraphStyle("label", parent=BODY, fontName="Helvetica-Bold")


class Choices(Flowable):
    """A row of empty tick boxes with labels."""

    def __init__(self, labels=("Pass", "Fail", "Not run", "Not judged")):
        super().__init__()
        self.labels = labels
        self.box = 9
        self.size = 8.5

    def wrap(self, avail_width, avail_height):
        return avail_width, self.box + 2

    def draw(self):
        canvas = self.canv
        canvas.setLineWidth(0.8)
        canvas.setFont("Helvetica", self.size)
        x = 0.0
        for label in self.labels:
            canvas.rect(x, 1, self.box, self.box, stroke=1, fill=0)
            x += self.box + 3
            canvas.drawString(x, 2.5, label)
            x += canvas.stringWidth(label, "Helvetica", self.size) + 10


def para(text, style=BODY):
    return Paragraph(text, style)


def steps(*items):
    return [
        Paragraph(text, STEP, bulletText=f"{number}.")
        for number, text in enumerate(items, 1)
    ]


def ruled(count, label=None):
    """Ruled write-in lines across the page."""
    rows = [[para(label, SMALL) if label and i == 0 else ""] for i in range(count)]
    table = Table(rows, colWidths=[WIDTH], rowHeights=[20] * count)
    table.setStyle(
        TableStyle(
            [
                ("LINEBELOW", (0, 0), (-1, -1), LINE, "black"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    return table


def results(*checks):
    """One row per check, with tick boxes for each cartridge."""
    rows = [[para("Check", LABEL), para("No cart", LABEL), para("4 MiB", LABEL)]]
    rows += [[para(check), Choices(), Choices()] for check in checks]
    table = Table(
        rows,
        colWidths=[WIDTH - 2 * 2.75 * inch, 2.75 * inch, 2.75 * inch],
        rowHeights=[16] + [26] * len(checks),
    )
    table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), LINE, "black"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def fields(*labels):
    """Label and blank pairs for the setup record."""
    rows = [[para(label), ""] for label in labels]
    table = Table(rows, colWidths=[2.6 * inch, WIDTH - 2.6 * inch])
    table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), LINE, "black"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def case(title, body, expected, checks, notes=3, extra=()):
    parts = [para(title, H2), *body, expected, Spacer(1, 4), results(*checks), *extra]
    parts.append(ruled(notes, "Differences, notes:"))
    return KeepTogether(parts)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(
        0.6 * inch,
        0.4 * inch,
        f"HW-002 sheet - default build, Satiator entry {ENTRY} - "
        f"Track 1 SHA-256 {TRACK1[:8]}...{TRACK1[-4:]}",
    )
    canvas.drawRightString(letter[0] - 0.6 * inch, 0.4 * inch, f"Page {doc.page}")
    canvas.restoreState()


def story():
    return [
        para("Street Fighter Alpha 2 Gold - HW-002 Saturn test sheet", H1),
        para(
            f"Build: the builder's default image. On the Satiator, choose "
            f"<b>{ENTRY}</b>, not SFA2G-HW-001 or the stock <i>Street Fighter "
            f"Collection (USA) (Disc 2)</i> entry. Track 1 SHA-256 "
            f"<font size=7.5>{TRACK1}</font>."
        ),
        Spacer(1, 4),
        para(
            "Run the cases in order in one power-on session with <b>no "
            "cartridge</b>. Power off, insert the <b>4 MiB</b> cartridge, and "
            "run them again. Tick one box per cartridge on every row. Write "
            "any difference from the expected result on the lines. "
            "<b>Please record the session with sound</b> (a capture device or "
            "a phone video): it settles the Gen level, the H4 jab poses and "
            "the H5 Rose samples."
        ),
        para("Setup", H2),
        fields(
            "Tester, date",
            "Console model and region",
            "BIOS or region mod, if any",
            "Satiator firmware version",
            f"Entry chosen was {ENTRY} (yes/no)",
            "4 MiB cartridge make, label, 1M/4M switch position",
            "Video and audio path (e.g. RAD2X, capture device)",
            "Backup RAM state (empty, or existing SF Collection saves)",
            "Recording (yes/no, where saved)",
        ),
        para("Controls", H2),
        para(
            "<b>Both pads</b> are needed for Versus. <b>A</b> confirms and "
            "<b>Start</b> pauses."
        ),
        *steps(
            "<b>Versus list:</b> each pad moves its own cursor. Ryu is at the "
            "top; the list now ends GEN, then <b>CAMMY</b>. On the first "
            "Versus visit both cursors start on Ryu: <b>Up once</b> is Cammy, "
            "<b>Up twice</b> is Gen. Later visits keep the last fighters: move "
            "each cursor to the named fighter.",
            "<b>Stage select:</b> after both fighters are chosen (MODE SELECT / "
            "SPEED SELECT), confirm every row with <b>A</b>: pad 1, pad 2, pad 1, "
            "pad 2, then pad 1 for speed. STAGE SELECT opens. Pad 1 moves the "
            "1P marker; A starts the match. <b>RYU:</b> Down once from AUTO. "
            "<b>GEN:</b> Right, Right, Down x4. <b>ADON:</b> Down x6. "
            "<b>BIRDIE:</b> Right, Down x2.",
            "<b>Quit a match</b> (Arcade or Versus): Start (1P PAUSED), "
            "<b>B</b>, Down twice to QUIT, A. The game returns to the title. "
            "<b>Resume a pause:</b> press Start again.",
            "<b>Arcade and Training roster:</b> move to <b>M. Bison</b> and "
            "press <b>Start twice</b> for Cammy. Move by the portrait; the "
            "cursor does not always start on Ryu.",
        ),
        PageBreak(),
        case(
            "C1 - Cold boot",
            steps(
                "Power on with the Satiator entry and cartridge in place. Wait "
                "for the title. Do not load or earn anything.",
                "Start, then Start again for Mode Select. Up twice to OPTION, A.",
                "Up twice from DIFFICULTY to <b>GEN MUSIC</b>. Check it, Start.",
            ),
            para(
                "<b>Expected:</b> boots through the logos to the title. GEN "
                "MUSIC sits between BGM TEST and BUTTON CONFIG, set to "
                "<b>SATURN</b>."
            ),
            ["C1 cold boot, GEN MUSIC = SATURN"],
            notes=2,
        ),
        case(
            "C2 - Cammy in Arcade, her stage music",
            steps(
                "Mode Select: ARCADE, A. Move to <b>M. Bison</b>, press <b>Start "
                "twice</b>: Cammy's portrait and name appear. X, Manual, Normal.",
                "Play the first <b>three fights</b> (win or lose; continue with "
                "Start twice on the Bison cell if needed). Write each opponent "
                "and whether the music is <b>that stage's own music</b>, not "
                "Cammy's theme.",
                "Quit during the third fight.",
            ),
            para(
                "<b>Expected:</b> Cammy is offered with no clear and no "
                "initials. Each fight plays the opponent's stage music, as a "
                "stock fighter hears it there (HW-001 played her theme "
                "everywhere). Voices and hits normal. Opponents are random."
            ),
            [
                "C2 Cammy selected in Arcade from a cold boot",
                "C2 fight 1 stage music",
                "C2 fight 2 stage music",
                "C2 fight 3 stage music, Quit",
            ],
            notes=2,
            extra=[
                Spacer(1, 4),
                fields("Opponents, no cart (1, 2, 3)", "Opponents, 4 MiB (1, 2, 3)"),
            ],
        ),
        PageBreak(),
        case(
            "C3 - Cammy in Versus and Training",
            steps(
                "Mode Select: VERSUS (first visit). Pad 1 <b>Up once</b> to "
                "<b>CAMMY</b>, A. Pad 2 keeps Ryu, A. Confirm with A, choose "
                "<b>RYU</b>, A. Play about 20 s. Quit.",
                "Mode Select: Down twice to TRAINING, A. M. Bison, Start twice, "
                "Cammy. X, Manual, Normal. Any dummy (X, Manual, Normal). NORMAL "
                "MODE.",
                "Play about 20 s. In Training, Start opens the menu at once: "
                "Down x3 to QUIT, A.",
            ),
            para(
                "<b>Expected:</b> Cammy is in the Versus list and on the "
                "Training roster. Both modes play <b>her own theme</b> on any "
                "stage, as the stock game does there."
            ),
            ["C3 Cammy in Versus, her theme", "C3 Cammy in Training, her theme"],
            notes=2,
        ),
        case(
            "G - Gen Music levels (BGM-003)",
            steps(
                "Mode Select: VERSUS. Pad 1 to <b>Ryu</b>, pad 2 to <b>Gen</b> "
                "(just above Cammy at the bottom). Confirm with A, choose "
                "<b>GEN</b>, A.",
                "<b>SATURN</b> music: listen about 60 s and note the level. "
                "Pause a few seconds, resume. Let round one end (time over or "
                "KO) and play 20 s of round two. Quit.",
                "OPTION: GEN MUSIC, <b>Right</b> for <b>ARCADE</b>, Start.",
                "Repeat steps 1 and 2 with <b>ARCADE</b> music. From the moment "
                "it starts, listen for: the <b>level</b> against Saturn; any "
                "click, crackle or dip about <b>44 s</b> and <b>50-51 s</b> in; "
                "the repeat about <b>54 s</b> in; the pause, resume and cut "
                "into round two; whether hits, voices and announcer stay as "
                "clear as with Saturn.",
                "Quit. GEN MUSIC stays ARCADE until power off.",
            ),
            para(
                "<b>Expected:</b> the arcade arrangement is now about as loud "
                "as the Saturn one (HW-001: 'a little quieter'; measured 10.4 "
                "LU quieter before the fix, within 0.1 LU after). No click or "
                "pumping at 44 s and 50-51 s. Pause stops and resumes it; "
                "round two continues with no new intro. Effects and voices "
                "unchanged and not covered."
            ),
            [
                "G Saturn: level, pause, round 2",
                "G Arcade: level vs Saturn",
                "G Arcade: 44 s, 50-51 s, 54 s loop",
                "G Arcade: pause, round 2, effects",
            ],
            notes=3,
        ),
        PageBreak(),
        case(
            "H4 - Zangief standing jab (P1 Zangief, P2 Rose)",
            steps(
                "Mode Select: VERSUS. Pad 1 <b>Zangief</b>, pad 2 <b>Rose</b>. "
                "Confirm with A, choose <b>ADON</b>, A.",
                "Pad 2 stays still. With pad 1 idle, press standing light punch "
                "(X) three times about 2 s apart. Quit.",
            ),
            para(
                "<b>Expected:</b> 4 MiB shows <b>6</b> distinct jab poses, no "
                "cart shows <b>5</b>; both last 18-19 displayed frames. Rose "
                "draws normally. Step through the recording, or tick Not judged."
            ),
            ["H4 jab poses (6 with 4 MiB, 5 without)"],
            notes=2,
            extra=[
                Spacer(1, 4),
                fields("Poses counted (no cart / 4 MiB)", "Frames counted"),
            ],
        ),
        case(
            "H5 - Rose's light Soul Spark, both orders, and Zangief's Lariat",
            steps(
                "Mode Select: VERSUS. Pad 1 <b>Rose</b>, pad 2 <b>Zangief</b>, "
                "<b>BIRDIE</b>. Rose throws light Soul Spark (quarter-circle "
                "forward + X) twice; Zangief may Double Lariat (X+Y+Z) during "
                "the second. Quit.",
                "VERSUS again: pad 1 <b>Zangief</b>, pad 2 <b>Rose</b>, BIRDIE. "
                "Repeat with Rose on pad 2. Quit.",
            ),
            para(
                "<b>Expected:</b> in both orders Rose's call and projectile "
                "sound are the clearer mirror-match versions (like Rose vs "
                "Rose), panned to her side. Music and Lariat continue under "
                "them. The recording settles this."
            ),
            ["H5 Soul Spark, Rose P1", "H5 Soul Spark, Rose P2, Lariat"],
            notes=2,
        ),
        case(
            "H6 - Reselect in the same session",
            steps(
                "Mode Select: VERSUS. Pad 1 <b>Rose</b>, pad 2 <b>Ryu</b>, "
                "BIRDIE. Two light Soul Sparks. Quit.",
            ),
            para(
                "<b>Expected:</b> Rose vs Ryu uses the original mixed Soul "
                "Spark sounds. The game loads and plays normally."
            ),
            ["H6 Rose vs Ryu reselect"],
            notes=2,
        ),
        case(
            "C4 - Cammy after a power cycle (optional)",
            steps("Power off and on. ARCADE, M. Bison, Start twice."),
            para("<b>Expected:</b> Cammy is offered again."),
            ["C4 Cammy after power cycle"],
            notes=1,
        ),
        para("Anything else", H2),
        ruled(14),
    ]


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(out),
        pagesize=letter,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.65 * inch,
        title="HW-002 Saturn test sheet",
        author="alpha-2-gold-ultimate-saturn",
    )
    doc.build(story(), onFirstPage=footer, onLaterPages=footer)
    print(out)


if __name__ == "__main__":
    main()
