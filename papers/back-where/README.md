# Back Where?

An eight-page illustrated paper. The last page is a complete two-person game with a twelve-mark dial, two triangular cards, and a coverable decoder. Print at actual size on US Letter, or fit the whole page to A4. Alice needs a pencil tip or small counter and something to screen the dial. [Read or print the paper](back-where.pdf) · [Theorem-to-paper guide](theorem-to-paper.md)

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

The [print check](verify.py) extracts the printed trace rows, six second-card choices and all 36 decoder cells, then operates an independent covered wheel to check them. The fresh-reader test used a separate AI reader with access only to a reading-size rendering of page eight. It recovered all twelve marks and verified both returns in all twelve games. Its print suggestion was to enlarge the card arrowheads, which the final cards incorporate. [Research account](../../notes/closed-diagrams.md) · [Exact experiments](../../experiments/closed_diagrams.py)
