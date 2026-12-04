# /// script
# requires-python = ">=3.12"
# dependencies = ["reportlab==4.4.4"]
# ///
"""Write a printable, fill-in PDF of the HW-001 sheet (sheet.md).

usage: uv run research/experiments/EXP-0028/sheet_pdf.py [OUTPUT.pdf]

The default output is build/EXP-0028/HW-001-sheet.pdf. The page is black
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
DEFAULT_OUT = ROOT / "build/EXP-0028/HW-001-sheet.pdf"
TRACK1 = "775037cc1517d23402b4577e1511f7c65beb412768a90467a9e627673b7cc494"
ENTRY = "SFA2G-HW-001"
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
        f"HW-001 sheet - EXP-0027 build, Satiator entry {ENTRY} - "
        f"Track 1 SHA-256 {TRACK1[:8]}...{TRACK1[-4:]}",
    )
    canvas.drawRightString(letter[0] - 0.6 * inch, 0.4 * inch, f"Page {doc.page}")
    canvas.restoreState()


def story():
    out = [
        para("Street Fighter Alpha 2 Gold - HW-001 Saturn test sheet", H1),
        para(
            f"Build: EXP-0027 combined image. On the Satiator, choose "
            f"<b>{ENTRY}</b>, not the stock <i>Street Fighter Collection (USA) "
            f"(Disc 2)</i> entry. Track 1 SHA-256 <font size=7.5>{TRACK1}</font>."
        ),
        Spacer(1, 4),
        para(
            "Run H1 to H6 in one power-on session with <b>no cartridge</b>. "
            "Power off, insert the <b>4 MiB</b> cartridge, and run them again. "
            "H7 needs two Arcade clears for each cartridge. Tick one box per "
            "cartridge on every row. Write any difference from the expected "
            "result on the lines. Mark H4 <i>Not judged</i> if you cannot step "
            "through a video."
        ),
        para("Setup", H2),
        fields(
            "Tester, date",
            "Console model and region (e.g. HST-3220, NTSC-U)",
            "BIOS or region mod, if any",
            "Satiator firmware version",
            f"Entry chosen was {ENTRY} (yes/no)",
            "4 MiB cartridge make and label",
            "Video and audio path (e.g. S-Video, capture device)",
            "Backup RAM state (empty, or existing SF Collection saves)",
            "Recording (yes/no, where saved)",
        ),
        para("Controls", H2),
        para(
            "<b>Both pads</b> are needed for Versus. <b>A</b> confirms and "
            "<b>Start</b> pauses."
        ),
        *steps(
            "<b>Stage select:</b> after both fighters are chosen (MODE SELECT / "
            "SPEED SELECT), confirm every row with <b>A</b>: pad 1, pad 2, pad 1, "
            "pad 2, then pad 1 for speed. STAGE SELECT opens. Start on that "
            "screen skips it and gives a random stage. Pad 1 moves the 1P marker; "
            "A starts the match.",
            "<b>GEN:</b> Right, Right, Down x4 from AUTO. <b>ADON:</b> Down x6 "
            "from AUTO. <b>BIRDIE:</b> Right, Down x2 from AUTO.",
            "<b>Quit a match:</b> Start (1P PAUSED), <b>B</b>, Down twice to "
            "QUIT, A. The game returns to the title; Mode Select is back on "
            "ARCADE. <b>Resume a pause:</b> press Start again.",
            "<b>Versus list:</b> each pad moves its own cursor (Ryu at the top, "
            "Gen at the bottom). Pad 2 presses Up once from Ryu to reach Gen.",
        ),
        PageBreak(),
        case(
            "H1 - Cold boot and Gen Music default",
            steps(
                "Power on with the Satiator entry and cartridge in place. Wait "
                "for the title.",
                "Start, then Start again for Mode Select. Up twice to OPTION, A.",
                "Up twice from DIFFICULTY to <b>GEN MUSIC</b>.",
            ),
            para(
                "<b>Expected:</b> boots through the logos to the title. GEN "
                "MUSIC sits between BGM TEST and BUTTON CONFIG, set to "
                "<b>SATURN</b>. Leave it and press Start to exit."
            ),
            ["H1 cold boot, GEN MUSIC = SATURN"],
        ),
        case(
            "H2 - Gen Music, Saturn",
            steps(
                "From Mode Select (cursor on OPTION), Up four times to VERSUS, A.",
                "Pad 1 Ryu (A). Pad 2 Up once to Gen (A).",
                "Confirm with A as in Controls, choose <b>GEN</b>, A.",
                "Listen for at least 60 s of round one. Pause with Start for a "
                "few seconds, Start again to resume. Play into round two.",
                "Quit.",
            ),
            para(
                "<b>Expected:</b> Gen's alley, original Saturn arrangement. "
                "The body repeats about <b>52 s</b> (51.96 s) after it starts. "
                "Pause stops and resumes the music; it carries into round "
                "two. Hits, voices, announcer and timer unchanged."
            ),
            ["H2 Gen, Saturn music, loop, pause, round two"],
        ),
        case(
            "H3 - Gen Music, Arcade",
            steps(
                "Mode Select (cursor on ARCADE): Up twice to OPTION, A. Up twice "
                "to GEN MUSIC, <b>Right</b> for <b>ARCADE</b>, Start.",
                "Up four times to VERSUS, A. The list keeps Ryu and Gen. Confirm "
                "with A, choose <b>GEN</b>, A.",
                "Repeat H2 steps 4 and 5.",
            ),
            para(
                "<b>Expected:</b> the arcade (CPS-II) arrangement, body "
                "repeating about <b>50.5 s</b> (50.49 s) after it starts. "
                "Pause, resume, round two, effects and voices as in H2. GEN "
                "MUSIC stays ARCADE until power off; a cold boot shows SATURN."
            ),
            ["H3 Gen, Arcade music, loop, pause, round two"],
        ),
        PageBreak(),
        case(
            "H4 - Zangief standing jab (P1 Zangief, P2 Rose)",
            steps(
                "Mode Select (ARCADE): Down to VERSUS, A.",
                "Pad 1 <b>Zangief</b>, pad 2 <b>Rose</b>. Confirm with A, choose "
                "<b>ADON</b>, A.",
                "Round one starts. Pad 2 stays still. With pad 1 idle, press "
                "standing light punch (X) three times about 2 s apart.",
                "Quit.",
            ),
            para(
                "<b>Expected:</b> 4 MiB shows <b>6</b> distinct jab poses, "
                "no cart shows <b>5</b>; both last 18-19 displayed frames. "
                "The timer runs at the normal rate. Rose draws normally, no "
                "solid block or garbled sprite. Only visible frame by frame: "
                "step through video, or tick Not judged."
            ),
            ["H4 jab poses (6 with 4 MiB, 5 without)"],
            extra=[
                Spacer(1, 4),
                fields("Poses counted (no cart / 4 MiB)", "Frames counted"),
            ],
        ),
        case(
            "H5 - Rose's light Soul Spark, both orders, and Zangief's Lariat",
            steps(
                "Mode Select: VERSUS. Pad 1 <b>Rose</b>, pad 2 <b>Zangief</b>. "
                "Confirm with A, choose <b>BIRDIE</b>, A.",
                "Rose throws light Soul Spark (quarter-circle forward + X) "
                "twice, a few seconds apart. Zangief may Double Lariat (X+Y+Z) "
                "during the second one.",
                "Quit. VERSUS again: pad 1 <b>Zangief</b>, pad 2 <b>Rose</b>, "
                "BIRDIE. Repeat step 2 with Rose on pad 2 and the Lariat on "
                "pad 1.",
                "Quit.",
            ),
            para(
                "<b>Expected:</b> in both orders Rose's call and the "
                "projectile sound are the clearer, higher-rate mirror-match "
                "versions (like Rose vs Rose), panned to her side. Stage "
                "music and the Lariat continue under them. "
                "<b>Lariat:</b> in the second match, compare the Double "
                "Lariat sound between no cart and 4 MiB. No difference is "
                "expected; note any gap, dropout or level change."
            ),
            [
                "H5 Soul Spark, Rose P1",
                "H5 Soul Spark, Rose P2",
                "H5 Lariat with no cart and 4 MiB",
            ],
            notes=4,
        ),
        PageBreak(),
        case(
            "H6 - Reselect in the same session",
            steps(
                "After H5, Mode Select: VERSUS. Pad 1 <b>Rose</b>, pad 2 "
                "<b>Ryu</b> (pad 2 Down twice from Zangief). BIRDIE.",
                "Two light Soul Sparks. Quit.",
            ),
            para(
                "<b>Expected:</b> Rose vs Ryu uses the original mixed Soul "
                "Spark sounds, as on the stock disc. Nothing missing or "
                "garbled; the game loads and plays normally."
            ),
            ["H6 Rose vs Ryu reselect"],
        ),
        case(
            "H7 - Cammy's Arcade run (two clears per cartridge)",
            steps(
                "<b>Unlock.</b> Mode Select: ARCADE. From Ryu: Right, Right, "
                "Down, Down, Down to <b>M. Bison</b>. Do not press Start. Confirm "
                "with X, then Manual and Normal speed. Clear Arcade <b>without a "
                "continue</b>. At the first-place initials prompt enter <b>C A "
                "M</b> and End (Right twice for C, confirm; confirm A; Right "
                "twelve times for M, confirm; confirm End).",
                "<b>Select Cammy.</b> At the title, Start for Arcade. Move to M. "
                "Bison, press <b>Start twice</b>, check Cammy's portrait and "
                "name appear. Confirm with X, then Manual and Normal.",
                "Play the run. If you lose, continue and reselect Cammy with "
                "Start twice on the Bison cell.",
            ),
            para(
                "<b>Expected:</b> every fight loads and plays. After each win "
                "Cammy has her own WINNER screen (portrait, one of four "
                "quotes). Opponent 7 is Charlie, 8 is M. Bison. No Shin "
                "Akuma, rival, boss demo or ending story. Then stock credits, "
                "CONGRATULATIONS (not after a continue), initials, ranking, "
                "title. Optional: power off and on, check if Cammy is still "
                "selectable."
            ),
            [
                "H7 Bison clear and CAM unlock",
                "H7 Cammy selection and clear",
                "H7 unlock after power cycle (optional)",
            ],
            notes=3,
            extra=[
                Spacer(1, 4),
                fields("Lockup, reset or black screen: case, step, cartridge"),
            ],
        ),
        para("Anything else", H2),
        ruled(5),
    ]
    return out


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
        title="HW-001 Saturn test sheet",
        author="alpha-2-gold-ultimate-saturn",
    )
    doc.build(story(), onFirstPage=footer, onLaterPages=footer)
    print(out)


if __name__ == "__main__":
    main()
