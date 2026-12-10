# Back Where?

A twelve-page illustrated paper. Pages 6a and 6b pause the first lap at its tick and follow the journeys Dido could still be making. Sheet 8 is a complete two-person game with a twelve-mark dial, two triangular cards, and a coverable decoder. Its conclusion counts the journeys that fit the replies. On sheet 8a the reader can compare three starts that sound alike and trace one momentum assignment through two drawings of a Feynman diagram. The optional final sheet, *What flipped the coin?*, lets Dido request a change of row. Print at actual size on US Letter, or fit the whole page to A4. Alice needs a pencil tip or small counter and something to screen the dial. [Read or print the paper](back-where.pdf) · [Theorem-to-paper guide](theorem-to-paper.md)

## Build from the checkout root

Use Python 3.11 or 3.12 for the paper environment. Poppler supplies `pdftotext` and `pdftoppm` for verification and rendering.

```sh
python3 -m venv .build/paper
.build/paper/bin/python -m pip install -r papers/back-where/requirements.txt
python3 papers/back-where/figures.py
.build/paper/bin/python papers/back-where/build.py
python3 papers/back-where/verify.py
mkdir -p .build/pages
pdftoppm -r 108 -png papers/back-where/back-where.pdf .build/pages/back-where
```

[Paper text and layout](build.py) use the checked-in [SVG masters](figures). They are editable in a vector editor. [Figure source](figures.py) regenerates them with `--write` and compares them with exact traces by default. The wheel, latch and lap labels come from their executors. Only drawing coordinates use floating point. The PDF uses standard types and invariant metadata. For a second build, pass `--output .build/reprint.pdf` to the typesetter and compare the two files with `cmp`.

The print check extracts the printed axes, trace rows, six second-card choices and all 36 decoder cells. It locates each solid dot from its vector coordinates and compares it with the executor sampled at delivery. The two joins share the same corner labels, marked home readings and three surviving rows. On sheet 8a it compares the three branches with wheel runs and checks the symbolic and numerical momentum on each line in both drawings. It also traces the four edges of the coin exercise and reads the example’s two sets of corner marks back from the printed page. [Print check](verify.py) · [Journey drawings](journey_figures.py) · [Delivered traces](../../experiments/dial_pauses.py)

## Reader tests

One fresh AI reader saw only the reading-size image of the playable sheet. It recovered all twelve marks and verified both returns in all twelve games. Its print suggestion was to enlarge the card arrowheads, which the final cards incorporate.

A second fresh AI reader saw only pages 6a and 6b with the sentence naming the torus covered. It traced starts 5 and 3 with identical sounds and kept row ten until the second acknowledgement. At $p=8$ it moved from a hand reading of 1 on row seven to 0 on row eight and explained why those journeys require different initial settings. It traced both joins and asked how to find row eight again on the far side of the folded drawing. With the three green loops labelled, it followed row eight from six through its home ring to ten, then across the seam, using the fold alone. [Research account](../../notes/closed-diagrams.md) · [Exact experiments](../../experiments/closed_diagrams.py)
