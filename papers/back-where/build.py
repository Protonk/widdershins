"""Typeset Back Where? from this text and the editable SVG masters."""

from argparse import ArgumentParser
from pathlib import Path

from reportlab.graphics import renderPDF
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph
from svglib.svglib import svg2rlg

from figures import FIRST, GRAY, GREEN, HERE, INK, LIGHT, RUST, private_trace
from experiments.closed_diagrams import compact, decoder_rows, departure, fixed_pairs


WIDTH, HEIGHT = letter
MARGIN = 48
MEASURE = WIDTH - 2 * MARGIN
HOME = {True: "home", False: "away"}


class Paper:
    def __init__(self, output):
        self.c = Canvas(str(output), pagesize=letter, pageCompression=0, invariant=1)
        self.c.setTitle("Back Where?")
        self.c.setAuthor("Widdershins")
        self.c.setSubject("Closing a walk and reading a covered dial in two laps")
        self.number = 0

    def text(self, x, top, string, font="Helvetica", size=11, ink=INK, align="left"):
        c = self.c
        c.setFont(font, size)
        c.setFillColor(colors.HexColor(ink))
        draw = {"left": c.drawString, "center": c.drawCentredString, "right": c.drawRightString}[align]
        draw(x, HEIGHT - top, str(string))

    def line(self, x1, y1, x2, y2, color=LIGHT, width=0.65):
        self.c.setStrokeColor(colors.HexColor(color))
        self.c.setLineWidth(width)
        self.c.line(x1, HEIGHT - y1, x2, HEIGHT - y2)

    def rect(self, x, top, w, h, fill):
        self.c.setFillColor(colors.HexColor(fill))
        self.c.rect(x, HEIGHT - top - h, w, h, fill=1, stroke=0)

    def begin(self, title, section, *, cover=False, folio=None):
        self.number += 1
        self.folio = folio if folio is not None else self.number
        self.text(MARGIN, 34, "WIDDERSHINS" if cover else "BACK WHERE?", "Helvetica-Bold", 9, GREEN)
        self.text(WIDTH - MARGIN, 34, section, "Helvetica", 10, GRAY, "right")
        self.line(MARGIN, 43, WIDTH - MARGIN, 43)
        if title is None:
            self.y = 66
            return
        self.text(MARGIN, 92 if cover else 96, title, "Times-Roman", 50 if cover else 34, INK)
        self.y = 103 if cover else 112

    def para(self, content, *, size=14, leading=18.4, space=10, font="Times-Roman", ink=INK):
        style = ParagraphStyle(
            "prose",
            fontName=font,
            fontSize=size,
            leading=leading,
            textColor=colors.HexColor(ink),
            allowWidows=0,
            allowOrphans=0,
            spaceBefore=0,
            spaceAfter=0,
        )
        p = Paragraph(content, style)
        _, h = p.wrap(MEASURE, HEIGHT)
        p.drawOn(self.c, MARGIN, HEIGHT - self.y - h)
        self.y += h + space

    def small(self, content, space=10):
        self.para(content, size=11.5, leading=15, space=space, font="Helvetica", ink=GRAY)

    def heading(self, content):
        self.y += 13
        self.text(MARGIN, self.y, content, "Helvetica-Bold", 12, GREEN)
        self.y += 8

    def figure(self, name, scale=1, space=7):
        drawing = svg2rlg(str(HERE / "figures" / (name + ".svg")))
        w, h = drawing.width * scale, drawing.height * scale
        self.c.saveState()
        self.c.translate((WIDTH - w) / 2, HEIGHT - self.y - h)
        self.c.scale(scale, scale)
        renderPDF.draw(drawing, self.c, 0, 0)
        self.c.restoreState()
        self.y += h + space

    def table(self, headers, rows, widths, *, row=21, body=11, header=10, highlight=None):
        x = MARGIN
        y = self.y
        self.rect(x, y, sum(widths), row, GREEN)
        for h, w in zip(headers, widths):
            self.text(x + w / 2, y + row * 0.69, h, "Helvetica-Bold", header, "#ffffff", "center")
            x += w
        for i, values in enumerate(rows):
            top = y + (i + 1) * row
            if i % 2 == 0:
                self.rect(MARGIN, top, sum(widths), row, "#f1f5f2")
            x = MARGIN
            for j, (v, w) in enumerate(zip(values, widths)):
                self.text(
                    x + w / 2,
                    top + row * 0.70,
                    v,
                    "Helvetica-Bold" if j == highlight else "Helvetica",
                    body,
                    GREEN if j == highlight else INK,
                    "center",
                )
                x += w
        self.y += row * (len(rows) + 1) + 8

    def end(self):
        if self.y > 740:
            raise ValueError(f"page {self.number} runs to {self.y:.1f} pt, beyond its text area")
        self.line(MARGIN, 752, WIDTH - MARGIN, 752)
        self.text(MARGIN, 771, "Widdershins", "Times-Italic", 10, GRAY)
        self.text(WIDTH - MARGIN, 771, str(self.folio), "Helvetica", 10, GRAY, "right")
        self.c.showPage()


def beginning(p):
    p.begin("Back Where?", "A game for two people", cover=True)
    p.para(
        '<para leftIndent="12"><i>“So what I told you was true… from a certain point of view.”</i><br/>'
        '<font size="10.5">— Obi-Wan Kenobi, <i>Return of the Jedi</i> &nbsp;'
        '<link href="https://clip.cafe/star-wars-episode-vi-return-of-the-jedi-1983/your-father/t/22?utm_source=chatgpt.com">'
        "<u>Clip Cafe</u></link></font></para>",
        size=12.5,
        leading=15,
        space=10,
        ink=GRAY,
    )
    p.para(
        "There are two ways round the torus in this game. Follow one circle and you make a circuit "
        "of a triangle, telling Alice how far to turn the hand of a covered dial. Hold your finger "
        "at one corner and trace the other circle. You’re passing through the journeys you might be "
        "making, for all you know. In one round of the game, three of those journeys sound exactly "
        "alike, down to Alice’s last reply. You know you’re back where you started. You gave every "
        "instruction and heard every answer. Which of the three journeys did you make?",
        size=13.5,
        leading=16.7,
        space=16,
    )
    p.para(
        "A walker leaves home, turns around at one of two stations, and comes back.<br/>"
        "You hear one tick. Did the walker visit station 2?",
        size=16.8,
        leading=21.5,
        space=6,
    )
    p.para(
        "Try answering before you uncover the walker's two possible routes.",
        size=13,
        leading=16.5,
        space=8,
    )
    p.figure("excursions", 0.88, space=6)
    p.para(
        "On either route the walker makes two moves and ends at station 0. The clock arms on departure, "
        "waits for a turn, and ticks once on return. Cover the walker's side of the picture. "
        "What could you say that would be right for both walks?",
        size=13.5,
        leading=16.7,
        space=4,
    )
    p.heading("Give the walker something to carry home")
    p.para(
        "Start a latch at 0. Visiting station 2 sets it to 1, and the return trip preserves it. "
        "Have the walker send its value with the tick. Now the two replies differ.",
        size=13.5,
        leading=16.7,
        space=4,
    )
    p.figure("latch", 0.94, space=4)
    p.para(
        "That little latch remembers a place the walker has left. What could a traveller learn about "
        "the place she comes <i>back to</i>?",
        size=14,
        leading=17,
        space=0,
    )
    p.end()


def wheel(p):
    p.begin("What has finished at a tick?", "The wheel")
    p.para(
        "Let one unit of credit pay for a complete outward and inward stroke. A hand shows the wheel's "
        "<i>phase</i>, its progress through the stroke. At zero the walker departs. At half a turn "
        "she reverses. At a full turn she reaches home, the hand returns to zero, and the wheel ticks once."
    )
    p.para(
        "Start the wheel at zero. Feed it 1, then 1/2, then 1/3 of a turn. It has travelled 11/6 turns. "
        "The hand stands at 5/6. Spend another 1/4. Follow that single instruction across the three pictures."
    )
    p.small("Alice's reveal of the fourth request", space=4)
    p.figure("wheel")
    p.para(
        "Only 1/6 of the fourth credit was needed to reach home. At the <b>second tick</b> there is "
        "still 1/4 - 1/6 = <b>1/12</b> owed. The wheel resumes, spends that last twelfth and acknowledges. "
        "The hand is already away from home when that acknowledgement arrives."
    )
    p.heading("Dido gets the controls")
    p.para(
        "She may submit a nonnegative rational credit, hear every tick, and hear when the instruction "
        "finishes. Then she may submit the next credit. Alice runs the wheel under a cover. On request "
        "she can also say <i>home</i> or <i>away</i> at each acknowledgement."
    )
    p.para(
        "For the next experiment the wheel starts between requests. Every balance and delivery queue "
        "is empty. The hand is at some rational phase <i>s</i> from zero up to, but short of, one. "
        "Dido knows every instruction. The covered hand is her one unknown."
    )
    p.end()


def close(p):
    p.begin("Close it with one more credit", "The two questions")
    p.para(
        "We can close every finite walk by arithmetic. The traveller can know she is back where she "
        "started and still be unable to say where that is.",
        size=18,
        leading=22,
        ink=GREEN,
        space=10,
    )
    p.para(
        "Add the credits to get <i>U</i>. Let <i>m</i> be the least whole number at least <i>U</i>. "
        "Send <i>m - U</i>. The total is now exactly <i>m</i> turns. From any start <i>s</i> the hand "
        "finishes at <i>s</i>, with <i>m</i> more cycles complete and the wheel ready again. "
        "Only one credit from zero up to one, excluding one, makes the total whole. "
        "An empty walk or a whole total takes a zero credit and still earns an acknowledgement."
    )
    p.figure("closure", 0.94, 5)
    p.small(
        "Here the hand starts at 1/12. On the unrolled scale 13/12 is one turn beyond that same mark.",
        9,
    )
    p.heading("Have you returned to your starting position?")
    p.para(
        "Yes. The schedule already tells Dido which instruction closes the walk. She can predict its reply. She has tallied <i>T</i> ticks, and the "
        "whole trip gives <i>m</i>. Alice must deliver <i>m - T</i> more ticks and then say <i>done</i>. "
        "Dido can append that word herself or remove it again."
    )
    p.heading("Which position is it?")
    p.para(
        "Unroll the dial. After each partial sum <i>V</i>, the tally is the whole-number part of "
        "<i>s + V</i>. Shift the start a little to the right. Choose a positive rational shift smaller "
        "than the distance to 1 from the start and to the next <i>strictly greater</i> integer from "
        "every endpoint, including the close. There are finitely many positive distances. "
        "Even an exact landing has room on its right. Every tally and every ordinary reply stays the same."
    )
    p.para(
        "A positive home report names the start. Subtract the credits so far from the tally at that "
        "instant. At the close, home says exactly that <i>s</i> was zero. If every measured answer is "
        "away, the small shift works again. Other credits can ask other equality questions."
    )
    p.end()


def plane(p):
    p.begin("Continue the route", "Two coordinates")
    p.para(
        "Take three named reversible steps <i>u, v, w</i>. Allow steps to commute. Let one of each "
        "cancel together, so <i>u + v + w = 0</i>. These rules and inverse cancellation give "
        "all the ways routes may be joined."
    )
    p.para(
        "Count the signed steps as <i>(a, b, c)</i>. Subtract <i>c</i> copies of the cancelling triple. "
        "Its normal address is <nobr><b>(a - c, b - c, 0)</b></nobr>. Both differences survive every allowed change. "
        "Every integer pair is reachable and two different pairs can never be joined."
    )
    p.figure("tiles", space=3)
    p.para(
        "From <i>x</i>, take <i>u</i> then <i>v</i>, or <i>v</i> then <i>u</i>. Both routes return "
        "along <i>w</i>. Fill the two triangles. In a square with local coordinates <i>(r, t)</i>, "
        "one triangle contains the points with <i>t</i> at most <i>r</i>, the other those with "
        "<i>r</i> at most <i>t</i>. They meet along the diagonal. Their interiors are disjoint. "
        "Every point lies in some translated square and the edges agree at its neighbours."
    )
    p.para(
        "Draw unit steps <i>u</i> and <i>v</i> at 120 degrees. Their sum is again a unit step, "
        "so the same filled circuits appear as equilateral tiles. An extra rule joining every sixth "
        "<i>u</i> would wrap the display into a cylinder. Joining every sixth <i>v</i> too would make a torus."
    )
    p.heading("Put a dial reading on each address")
    p.para(
        "Read <i>u, v, w</i> as 6, 4, 2 twelfths. Their sum is twelve. The same readings work on all "
        "three surfaces. Take two <i>u</i> steps from the origin. The dial reads zero again, "
        "while the address has changed from (0, 0) to (2, 0)."
    )
    p.end()


def assembly(p):
    p.begin("Join the spokes", "An interior place")
    p.para(
        "Cut out three separate triangles in imagination. Each piece has one outer edge to travel along. "
        "Its other two edges are spokes, one at the incoming outer endpoint and one at the outgoing endpoint."
    )
    p.figure("spokes", 0.94, space=3)
    p.para(
        "Match the two B ends and lay their entire spokes together. Do the same at C, then close the "
        "last join at A. Trace the inner tips with your finger. The first is joined to the second, "
        "the second to the third, and the third back to the first. The three outer letters remain "
        "distinct. There is now <b>one inner vertex</b>."
    )
    p.heading("Give the new vertex a reading")
    p.para(
        "Call its reading <i>h</i>. Start the outer rim at zero and add 6, 4, 2, wrapping at twelve. "
        "The corner readings <i>p</i> are 0, 6, 10, then 0 again. The incoming spoke reading <i>a</i> "
        "also adds the edge credit. At every corner <i>p - a</i> is therefore the same number. "
        "It is <i>h</i>, and every choice of <i>h</i> works. The covered wheel starts at "
        "<i>a = -h</i>, with all numbers taken around the dial."
    )
    p.para(
        "If Alice reports home at B, the spoke there reads zero and Dido learns <i>h = 6</i>. She "
        "gets 6 at A, 0 at B and 4 at C. Gluing earned a place to put a reference. "
        "The report supplied its value."
    )
    p.para(
        "Two neighbouring triangles may share the same outer edge while their inner values differ. "
        "Carry a spoke at an equally labelled endpoint into the next triangle and its value travels too. "
        "The shared <i>p</i> and <i>a</i> fix the difference. Alice can give Dido a second lap "
        "around the very same setting."
    )
    p.end()


def twelve(p):
    p.begin("Twelve ways around one triangle", "Home and away")
    p.para(
        "Give request number <i>n</i> a credit of <i>1/n</i>. Stop at request <i>N</i>. "
        "If their sum is <i>H</i>, the gap from <i>H</i> to its ceiling has two uses. It is the "
        "start that makes request <i>N</i> finish home, and it closes the walk from every start. "
        "Drop the opening unit. Its tick was certain, and its home bit reappears at the close. "
        "Either record can be recovered from the other. For <i>N</i> = 1 only the zero credit remains."
    )
    p.para(
        "At <i>N</i> = 3 the shortened lap is <b>1/2, 1/3, 1/6</b>. Count in twelfths and it becomes "
        "6, 4, 2. Try the twelve rows. Cover the last two columns of each half. Add on the dial, "
        "wrapping at twelve. On which leg do you cross zero? Does that leg finish home?",
        space=6,
    )
    p.small(
        "Alice's starting marks and private positions appear in the first three columns of each half. "
        "The third leg returns to the starting mark.",
        6,
    )
    data = []
    for a in range(12):
        trace, words = private_trace(a, FIRST)
        leg, bit = compact(tuple(words))
        data.append([a, trace[1], trace[2], leg, HOME[bit]])
    p.table(
        ["start", "+6", "+4", "tick leg", "ends"] * 2,
        [data[i] + data[i + 6] for i in range(6)],
        [48, 42, 42, 59, 67] * 2,
        row=19,
        body=11,
        highlight=None,
    )
    p.para(
        "On leg one, five settings tick away and one ticks home. On leg two the counts are three "
        "and one. On leg three they are one and one. That accounts for all twelve.",
        space=5,
    )
    p.figure("reveal", 0.87, 4)
    p.para(
        "The two starts 1/4 and 1/3 are marks 3 and 4. Both tick on leg two. All three acknowledgements "
        "say away. Even with home measured throughout, closing leaves their answers tied. Among rational starts, ambiguity "
        "persists from 1/3 at every finite harmonic horizon. It never hits a home cut, so its open interval "
        "always supplies a rival. That rival can change with the horizon. Across all starts, the closed harmonic walk has <i>N</i> ordinary report types and <i>2N</i> with home measured.",
        size=13,
        leading=16.8,
    )
    p.end()


def at_the_sound(p):
    p.begin("At the sound", "The covered lap", folio="6a")
    p.para(
        "Dido asks for six on Alice's covered dial. No tick. Alice says <i>Away.</i> Dido asks for four.",
        space=3,
    )
    p.para("<i>Tick.</i>", size=24, leading=28, space=7, ink=RUST)
    p.para(
        "Put your finger where the hand is on the dial.<br/>"
        "Now put your other finger where Dido has got to on the triangle.",
        size=16,
        leading=20,
        space=7,
    )
    p.figure("finger-marks", space=9)
    p.para(
        "Alice's hand is still. Your first finger goes straight to zero. Try the other finger one, "
        "two, three or four marks along the edge from six to ten. Each could be where the tick "
        "caught her. Only Alice knows how much of the four she still owes. Even if she owes zero, "
        "Dido is waiting for the acknowledgement.",
        space=7,
    )
    p.para(
        "Let Alice finish the four. <i>Away.</i> Place both fingers again. The triangle finger goes "
        "straight to ten. The dial finger could be on one, two or three.",
        space=7,
    )
    p.para(
        "Unfold the rim. The distance spent is <i>p</i>, which Dido knows at each acknowledgement. "
        "Draw a whole strip for each possible centre reading <i>h</i>. Read the spoke arrow from "
        "centre to rim. Its end minus its start gives the hand, <i>a = p - h</i> modulo twelve. "
        "At departure <i>p</i> is zero, so the hand reads <i>-h</i>.",
        space=5,
    )
    p.figure("pause-strips", space=5)
    p.small(
        "Follow the solid dots as Alice speaks. Cross off the rows she rules out. Open rings mark "
        "home, where p equals h around the dial. Row 12 starts at zero and earns its tick on returning.",
        space=0,
    )
    p.end()


def around_the_seam(p):
    p.begin("Follow one row", "The same corner", folio="6b")
    p.para(
        "After the six, rows seven through twelve fit. At the tick, your finger lay on the home "
        "diagonal at seven, eight, nine or ten. Row ten spent its last unit reaching zero. Only "
        "<i>Away</i> crossed it off. Give rows seven, eight and nine each a finger's turn.",
        space=7,
    )
    p.para(
        "Trace one row to the right edge. Spending twelve brings you around the rim to the left "
        "edge on the same row. Now hold a corner fixed. Move up one row. The hand reads one place "
        "back. Cross the top edge at zero and continue from the bottom. Twelve changes bring you "
        "back to your first row.",
        space=6,
    )
    p.figure("joined-strips", space=6)
    p.small(
        "Find the corner loops 0 / 12, 6 and 10. Trace each numbered green row through all three. "
        "The rust home rings cross the rows. Dashes continue on the far side.",
        space=8,
    )
    p.para(
        "Dido travels around one circle of this torus. The other runs through the journeys she "
        "might be making, for all she knows.",
        size=17,
        leading=20.5,
        space=8,
        ink=GREEN,
    )
    p.para(
        "The dial gives twelve marked rows. Fill the surface by letting both readings vary through "
        "whole circles. In turns, (<i>p</i>, <i>h</i>) ∈ (<b>R</b>/<b>Z</b>)<super>2</super>, "
        "<i>a = p - h</i> modulo one. Moving up tries another setting Alice might have chosen at the "
        "outset. Alice keeps one <i>h</i> throughout the lap.",
        space=7,
    )
    p.para(
        "Alice spends the final two. Take each surviving row across the join. At the seam the hand "
        "could read five, four or three. Each hand is exactly where it began.",
        space=6,
    )
    p.para(
        "When Dido first stood at this corner, how many rows could she have been on? How many now?",
        size=15.5,
        leading=18,
        space=6,
    )
    baseline = p.y + 12
    p.text(MARGIN, baseline, "Twelve going out.", "Helvetica-Bold", 12, GREEN)
    p.text(WIDTH - MARGIN, baseline, "Three coming back.", "Helvetica-Bold", 12, GREEN, "right")
    p.line(280, baseline - 2, 293, baseline - 11, GREEN, 1.3)
    p.line(280, baseline - 2, 297, baseline - 2, GREEN, 1.3)
    p.c.setFillColor(colors.HexColor(GREEN))
    p.c.circle(280, HEIGHT - baseline + 2, 2.8, stroke=0, fill=1)
    p.text(303, baseline, "0 / 12", "Helvetica", 11, INK)
    p.y += 22
    p.para(
        "The joined edges identify a place. Dido has brought a record back with her.",
        space=0,
    )
    p.end()


def discovery(p):
    p.begin("Change the departure", "Two questions of one setting", folio=7)
    p.para(
        "Dido has a second triangular card with 2, 2, 8 around its rim. She can start at the first "
        "two or at the eight. Her choice depends on the first tick. The chosen corner is the new rim zero. Alice carries the same wheel reading into that corner.",
        space=6,
    )
    groups = {}
    for a in range(12):
        _, words = private_trace(a, FIRST)
        groups.setdefault(compact(tuple(words)), []).append(a)
    rows = []
    for leg in range(1, 4):
        for bit in [True, False]:
            r = leg, bit
            rows.append(
                [
                    f"Leg {leg}, {HOME[bit]}",
                    ", ".join(map(str, groups[r])),
                    ", ".join(map(str, departure(r))),
                ]
            )
    p.table(
        ["First lap", "Possible starting marks", "Second lap"], rows, [147, 216, 153], row=18, body=11
    )
    p.para(
        "Marks 3 and 4 both send Dido to the eight. From 3 the first credit reaches 11. From 4 it "
        "reaches twelve, giving a tick exactly home. Follow both journeys to the end.",
        space=2,
    )
    p.figure("departures", 0.87, 4)
    p.heading("Why must she wait to choose?")
    p.para(
        "One fixed lap has three cut settings. Two starts land exactly home on an interior "
        "corner, and zero lands home at the last corner. Between cuts the tick leg stays constant and all bits "
        "are away. Two fixed laps share zero. At most five cut points and five gaps remain. Even "
        "telling a point from its gap gives at most <b>ten</b> records for twelve settings.",
        space=2,
    )
    p.figure("cuts", 0.86, 0)
    hist = fixed_pairs()
    p.para(
        f"The pictured pair attains ten. Checking all {sum(hist.values()):,} ordered pairs gives the "
        "same maximum. Without the home bit, two adaptive laps have at most 3 × 3 = 9 histories. "
        "With it, the two departures on the next page can name all twelve.",
        size=13,
        leading=16.6,
    )
    p.end()


def game(p):
    p.begin("Read a covered dial", "Play this page with a friend", folio=8)
    p.para(
        "<b>Alice</b>, set a pencil tip on one of the twelve marks behind a screen. You may use a "
        "clock with twelve as zero. <b>Dido</b>, cover the decoder and take both cards.",
        size=13.4,
        leading=17.2,
        space=5,
    )
    p.figure("cards", space=5)
    p.para(
        "<b>Play one edge at a time.</b> Dido reads its number. Alice advances that many marks clockwise. "
        "Say <b>tick</b> each time you move from 11 to 0. At the end of every edge say <b>done, home</b> "
        "if you are at zero, or <b>done, away</b> otherwise. Dido waits for done before reading the next edge.",
        size=13,
        leading=16.7,
        space=6,
    )
    p.para(
        "Finish all three edges of the first card. Write the leg number of its only tick and the home "
        "or away answer <i>on that leg</i>. Leave Alice's dial in place. If that tick was on leg two, "
        "start card two at the square marked EIGHT. Otherwise start at the dot marked TWO. Number the "
        "legs afresh from the chosen corner. Finish the second lap and write its pair.",
        size=13,
        leading=16.7,
        space=9,
    )
    p.line(MARGIN, p.y, WIDTH - MARGIN, p.y, RUST, 1.1)
    p.heading("Uncover the decoder after the second lap")
    p.small(
        "H = home, A = away on the ticked leg. Read the mark where lap one (left) meets lap two (top).",
        5,
    )
    labels = [(i, b) for i in (1, 2, 3) for b in (True, False)]
    label = lambda r: f"{r[0]}{'H' if r[1] else 'A'}"
    public = {(one, two): a for one, two, a in decoder_rows()}
    p.table(
        ["First / second"] + [label(r) for r in labels],
        [[label(r)] + [public.get((r, t), "·") for t in labels] for r in labels],
        [96] + [70] * 6,
        row=17,
        body=10.5,
        header=10,
        highlight=0,
    )
    p.para(
        "When you crossed off a row, you gave that journey a zero. Count one for each journey that "
        "fits every reply. In the round on page 6b this sum over histories was three. The first lap "
        "returned each hand to its own mark, so you could choose a second question about the same "
        "setting. Now the sum is one, and you can point to the journey it counts. Working back from "
        "Alice’s replies to her starting mark is an <i>inverse problem</i>. You name the mark. "
        "Alice lifts the cover.",
        size=13.2,
        leading=16,
        space=0,
    )
    p.end()


def ways_back(p):
    p.begin(None, "What counts as the same?", folio="8a")
    p.para(
        "Inverse problems are hard and the constellations of ways back through them is sometimes "
        "impossibly large. We built a dial small enough to lay every journey on the table. Did the "
        "hand come back on page 6b? You spent twelve, a whole turn. That answers for all three "
        "surviving journeys at once. The arithmetic works even for starts between marks. Did Alice "
        "start at four? Only one of the three says yes. To anyone listening to the first card, "
        "those journeys are equivalent. To hear which mark Alice chose, start the second card at eight.",
        space=13,
    )
    p.figure("three-starts", space=20)
    p.para(
        "A physicist can build the same pattern by balancing momentum at the corners of a Feynman "
        "diagram. Follow one component around the triangle below. Six units enter at A, four at B "
        "and ten leave at C. On our dial, ten back lands where two forward would. Choose the "
        "momentum on CA and the balance fixes the other two lines, just as one spoke reading fixed "
        "a whole row. Each internal line gets a weight from its momentum. Multiply the three weights "
        "for each choice and add up the products to get the diagram’s share of a prediction. The "
        "free momentum varies continuously, so this sum is an integral. Try 3 on CA in the left "
        "drawing and 9 on AB in the right. You have filled in the very same triangle twice. Every "
        "<i>q</i> pairs with exactly one <i>r</i> = <i>q</i> + 6, with the same weight on each "
        "line. Sliding the labels by six preserves their spacing, so both drawings give the same integral.",
        space=13,
    )
    p.figure("loop-momentum", space=5)
    source = "Ellis and Zanderighi, Scalar one-loop integrals for QCD, §2.1, Fig. 1."
    p.text(WIDTH - MARGIN, p.y + 9, source, "Times-Italic", 10, GRAY, "right")
    source_width = p.c.stringWidth(source, "Times-Italic", 10)
    p.c.linkURL(
        "https://arxiv.org/pdf/0712.1851#page=4",
        (WIDTH - MARGIN - source_width, HEIGHT - p.y - 12, WIDTH - MARGIN, HEIGHT - p.y),
    )
    p.y += 12
    p.end()


def coin(p):
    p.begin("What flipped the coin?", "Optional game", folio=9)
    p.para(
        "Alice puts a coin heads up beside the covered dial. She secretly picks a rule and keeps it.",
        space=5,
    )
    p.para(
        "<b>Rim.</b> Flip when your place on the triangular rim crosses between 11 and 0.<br/>"
        "<b>Hand.</b> Flip when the dial hand crosses between 11 and 0.",
        leading=17.5,
        space=6,
    )
    p.para(
        "Either direction counts. You hear every tick and acknowledgement. The flips are silent. "
        "Alice shows the coin only when you end a walk at its starting rim mark and row.",
        size=13.5,
        leading=16.8,
        space=8,
    )
    p.para(
        "You name Alice’s mark with the two cards. Can you also name her rule?",
        size=16,
        leading=19,
        space=6,
        ink=GREEN,
    )
    p.para(
        "Each lap takes you once round the rim and the hand once round the dial. Either rule flips "
        "the coin once. After two laps it shows heads. You know exactly which journey you made. "
        "Play as many laps as you like and both rules still give the same sounds and the same face.",
        size=13.5,
        leading=16.8,
        space=8,
    )
    p.para(
        "Turn to the unfolded torus on page 6b. Alice now lets you do what only the reader could do "
        "before. Hold your place <i>p</i> on the rim and ask her to move up one row. She adds one to "
        "the centre reading <i>h</i>. The hand reads <i>p - h</i>, so it moves back one mark. You may also go left on "
        "the rim or down a row.",
        size=13.5,
        leading=16.8,
        space=7,
    )
    p.para(
        "Try right, up, left, down around any little square. Now find a closed walk that gives the "
        "secret away.",
        size=16,
        leading=19,
        space=7,
        ink=GREEN,
    )
    p.figure("coin-square", space=10)
    p.line(MARGIN, p.y, WIDTH - MARGIN, p.y, RUST, 0.8)
    p.y += 8
    p.para(
        "On this square Rim flips along the bottom and top edges, Hand along the top and left. "
        "Both finish heads. On any little square the rim goes one step out and back. The hand "
        "retraces its first dial edge on the second move and its third on the fourth. Every flip has a partner.",
        size=13.5,
        leading=16.8,
        space=7,
    )
    p.para(
        "Start heads up. Go straight up twelve rows. The rim stays put. The hand goes backwards "
        "once around the dial, and you finish on your starting row. <b>Heads means Rim. Tails "
        "means Hand.</b> To find out what flipped the coin, you walked around the circle that once "
        "held the journeys you might have made.<super>1</super>",
        size=13.5,
        leading=16.8,
        space=8,
    )
    p.line(MARGIN, p.y, MARGIN + 68, p.y, GRAY, 0.6)
    p.y += 5
    p.para(
        "<super>1</super> Give each edge +1 for leaving the coin alone or −1 for a flip. Their product around "
        "a closed walk is the <i>Wilson loop</i> of a <b>Z</b><sub>2</sub> lattice gauge field. Both rules give "
        "+1 on every square. Their products differ around the circle through the rows. Adapted from "
        '<link href="https://www.thp.uni-koeln.de/~dbagrets/QFT3/Exercises/Blatt_10.pdf#page=1">'
        "<u>University of Cologne, <i>Quantum Field Theory III</i>, sheet 10, exercise 11(d–e)</u></link>.",
        size=10.8,
        leading=13.2,
        space=0,
        ink=GRAY,
    )
    p.end()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "back-where.pdf")
    args = parser.parse_args()
    p = Paper(args.output)
    for write in (
        beginning,
        wheel,
        close,
        plane,
        assembly,
        twelve,
        at_the_sound,
        around_the_seam,
        discovery,
        game,
        ways_back,
        coin,
    ):
        write(p)
    p.c.save()
    print(f"Built {p.number} pages at {args.output}")


if __name__ == "__main__":
    main()
