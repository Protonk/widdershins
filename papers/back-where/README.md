# Back Where?

A twelve-page illustrated paper. Pages 6a and 6b pause the first lap at its tick and follow the journeys Dido could still be making. Sheet 8 is a complete two-person game with a twelve-mark dial, two triangular cards, and a coverable decoder. Its conclusion counts the journeys that fit the replies. On sheet 8a the reader can compare three starts that sound alike and trace one momentum assignment through two drawings of a Feynman diagram. The optional final sheet, *What flipped the coin?*, lets Dido request a change of row. Print at actual size on US Letter, or fit the whole page to A4. Alice needs a pencil tip or small counter and something to screen the dial. [Read or print the paper](back-where.pdf) · [Theorem-to-paper guide](theorem-to-paper.md)

## Build from the checkout root

Use Python 3.11 or 3.12 for the paper environment. Install Poppler for its text, vector, raster and font inspection commands.

```sh
python3 -m venv .build/paper
.build/paper/bin/python -m pip install -r papers/back-where/requirements.txt
python3 papers/back-where/figures.py
.build/paper/bin/python papers/back-where/build.py
python3 papers/back-where/verify.py
.build/paper/bin/python papers/back-where/test_print.py
mkdir -p .build/pages
pdftoppm -r 108 -png papers/back-where/back-where.pdf .build/pages/back-where
```

[Paper text and layout](build.py) use the checked-in [SVG masters](figures). They are editable in a vector editor. [Figure source](figures.py) regenerates them with `--write` and compares them with exact traces by default. The wheel, latch and lap labels come from their executors. Only drawing coordinates use floating point. The paper follows Landfall’s Letter article measure, 0.85-inch margins, 11-point Roman text, centered title and folios. The font outlines and math signs are embedded. Adam signs the note on sheet 8a as he signs the book’s opening note. For a second build, pass `--output .build/reprint.pdf` to the typesetter and compare the two files with `cmp`. [Landfall print source](../../upstream/landfall/papers/reading_copy.py) · [Signature](../../upstream/landfall/papers/book/three-questions.md) · [Fonts and provenance](fonts/README.md)

The print check reads the supplied PDF. On sheets 6a–6b it locates the axes from the printed number positions, measures the dots and home rings in Poppler’s vector rendering and samples the raster ink at each surviving mark. It matches these against the executor’s delivered prefixes. The fold has its own home rings and row labels. The regression moves a dot from row seven to row three, prints the altered sheet and requires rejection. It tries both sheets while the original masters remain available. On sheet 8 the verifier finds all six ruled pencil spaces under their leg and lap labels and checks for room to write. It also reads the trace rows, six second-card choices, all 36 decoder cells, the report branches, the two momentum assignments and the coin square. [Print check](verify.py) · [Printed geometry](printed_strips.py) · [Displaced-dot regression](test_print.py) · [Delivered traces](../../experiments/dial_pauses.py)

## Reader tests

The playable sheet now has three pencil spaces for each lap. In a follow-up tryout, all four readers playing both parts from the final card named the right second departure. Two recorded both reports correctly before seeing the key. In a separate game the reader playing Dido named EIGHT and submitted the three credits for TWO. The report follows both kinds of play, the closing reply and the two-finger pause. [Follow-up reading report](reading-followup.md) · [Questions, crops and responses](reader-followup.jsonl)

After the Landfall-style edition was published, twelve Sol readers worked from its complete plain text and eighteen Luna readers tried individual puzzles. Both readers playing sheet 8 restored Alice's mark and used the lookup correctly on a separate example, yet chose the wrong second departure in their own play. The report traces each mistake to the first lap and records the other passages readers had to reread. [Reading trial](reading-trial.md) · [Questions and answers as published](https://github.com/Protonk/widdershins/blob/fd9ccebd394c7da3961d588c2c3044ad25b4fb60/papers/back-where/reader-evidence.jsonl)

In an earlier trial, one fresh AI reader saw only the reading-size image of the playable sheet. It recovered all twelve marks and verified both returns in all twelve games. Its print suggestion was to enlarge the card arrowheads, which the final cards incorporate.

A second early reader saw only pages 6a and 6b with the sentence naming the torus covered. It traced starts 5 and 3 with identical sounds and kept row ten until the second acknowledgement. At $p=8$ it moved from a hand reading of 1 on row seven to 0 on row eight and explained why those journeys require different initial settings. It traced both joins and asked how to find row eight again on the far side of the folded drawing. With the three green loops labelled, it followed row eight from six through its home ring to ten, then across the seam, using the fold alone. [Research account](../../notes/closed-diagrams.md) · [Exact experiments](../../experiments/closed_diagrams.py)
