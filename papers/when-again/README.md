# When, Again?

[Read the nine sheets](when-again.pdf) · [Markdown](when-again.md) · [What the readers tried](reading.md)

Print at actual size on US Letter or fit to A4. A finger on each row will do for the third sheet. On the seventh, cover the answer below the question and write five letters. The game starts on the first sheet and assumes no earlier reading.

## Play from the checkout root

```sh
python3 experiments/seating.py
python3 -m unittest discover -s tests -p test_seating.py -v
```

[The replay](../../experiments/seating.py) shows the table to the reader. Each guest gets only her slip, her place, the shared opening and the letters she sends or hears. She keeps her most recent report of the other seat, a bell that can be armed, a count and a written line. At the opening both bells are disarmed. The written line and the count can be covered without changing a move. An objection calls for a move. Each move and each delivery must finish after some finite delay. Only the recipient can ring on delivery. No stopwatch is supplied.

* **Sheets 1–2.** [Seating.lean](../../formal/Widdershins/Seating.lean) checks all distinct placements, the two qualifying pairs of slips and their opposite directions. The circuit has no distinguished opening. The players are given one when they play it.
* **Sheets 3–5.** The paper constructs the two roads and the quotient. The theorem `in_flight` checks the two approvals at the ends of a correction. The argument that the listener keeps her old reading until delivery uses her access rule. [Tests](../../tests/test_seating.py) try each opening in both directions, compare a knock with a letter, and put Dido in two situations where acting on the predicted reply has different consequences. On Fable’s slips the replay chooses prompt delivery before every further move. This one schedule suffices for the counterexample.
* **Sheet 6.** The overlap bound is a paper argument for a continuous stroke with one hand held still. The attaining schedule uses the agreed opening and stroke length. The tests use rational endpoints for each even denominator from 4 to 160. The stroke count gives no elapsed duration.
* **Sheet 7.** The theorem `concession` checks the remaining chain. The [client](../../formal/Clients/Seating.lean) tests both successors at AB and prints the axiom dependencies. The replay compares all of Dido’s holdings at every step through the fifth delivery. Once the report is out of her hands she gets no acknowledgement of its arrival.

Run [the full check](../../scripts/check.sh) with the pinned submodule initialized to build and replay the proofs. [Repository instructions](../../README.md#reproduce)

* **Sheets 8–9.** A common propagation rule and an extra traversal allow Dido to compare two waits. The letter she sends to the table determines a pair of slips. [What a door supplies](../../notes/two-doors.md) gives the argument, the original return experiment and the equal-arrival case. Run `python3 experiments/two_doors.py` for 13,515 ordered integer triangles. [Tests](../../tests/test_two_doors.py) include a tie and arrivals separated by three units in the fiftieth decimal place.

## Print from the checkout root

Use Python 3.11 or 3.12 and Poppler. The two papers share a typesetter, Latin Modern fonts and pinned packages.

```sh
python3 -m venv .build/paper
.build/paper/bin/python -m pip install -r papers/back-where/requirements.txt
python3 papers/when-again/draw.py
.build/paper/bin/python papers/when-again/print_paper.py --output .build/when-again.pdf
cmp papers/when-again/when-again.pdf .build/when-again.pdf
python3 papers/when-again/verify.py .build/when-again.pdf
```

Edit the [manuscript](when-again.md) and [figure source](draw.py). Use `--write` with the latter to renew the twelve SVGs. Run [the typesetter](print_paper.py) without `--output` to update the reading copy. The [print check](verify.py) reads the PDF back, including the position of the blank answer, both runs of seats and the instructions on the five writing spaces. [Font provenance](../back-where/fonts/README.md)
