# widdershins

*observers, clocks, and improper motion*

A walker leaves home, reverses at one of two stations, and comes back. You hear one tick. Did the walker visit station 2?

| Private path | Sound at return | Terminal display (station, cycles, moves) | Visited 2? |
| --- | --- | --- | --- |
| $0\to1\to0$ | tick | $(0,1,2)$ | no |
| $0\to2\to0$ | tick | $(0,1,2)$ | yes |

You can count both moves and still owe opposite answers. Give the walker a latch that sets on visiting 2. If its value travels with the return tick, you can answer on receipt. The latch has to survive the trip home. [Run the excursions](experiments/reciprocal_returns.py) · [Read the checked impossibility proof](formal/Widdershins/Returns.lean)

Play the continuation in [*Back Where?*](papers/back-where/back-where.pdf). Dido closes a walk without seeing the starting phase. Put one finger on the dial and another on the triangle when the tick sounds. Two triangular cards then let her name the covered setting and leave it exactly as she found it. Sheet 8 has everything two players need. Sheet 8a follows one free label around a Feynman triangle. The optional game on sheet 9 adds a hidden coin. [Paper source and build](papers/back-where/README.md) · [Theorem guide](papers/back-where/theorem-to-paper.md)

In [*When, Again?*](papers/when-again/when-again.pdf) two guests try to put a seating plan right. Every arrangement already earns the highest possible score. Keep a finger on the guest who approves. On sheets 8 and 9 a guest can compare two waits before the last letter arrives, then write the answer into the seating plan. [Read in Markdown](papers/when-again/when-again.md) · [Play and check](papers/when-again/README.md)

**What can a continuation make available that was not independently supplied—and what must remain recognizable for that new reference to support the next act?**

We study an arithmetic procedure together with its observation, its clock, and its terminal predicate, written $\mathcal E=(P,O,K,\Phi)$. A reference has an owner, a construction and a permitted use. In a triangle circuit, a receiver given two labelled points in an oriented chart can locate all three local fixed points from the first measured segment. In a reflected equilateral pair, a receiver can have the centre in hand and still need a sighting to name the next vertex.

**What relations does one tick certify, and what work between ticks keeps those relations available for the next certification?** A clock in this investigation earns its tick by departing, reversing and returning. The runner of a simulation can see many private acts between deliveries. A listener can count only what its interface supplies. [Programme and observation model](notes/programme.md) · [Clocks and references](notes/clocks-and-references.md)

At the second harmonic return, the wheel is home and still owes $1/12$ of the fourth request. Its tick reports a completed stroke. Its later acknowledgement reports that the fourth request has finished. Once a request is acknowledged, a receiver on a $1/M$ grid can continue with exactly $M$ possible phase messages. Asking the acknowledgement to certify home requires $2M$. [Completed research account](notes/ready-after-return.md) · [Checked wheel and message bounds](formal/Widdershins/Home.lean)

One predetermined continuation already forces indefinitely finer distinctions. Give every wheel the credits $1,1/2,1/3,\ldots$ and count delivered ticks at each acknowledgement. After $N\ge1$ requests there are exactly $N$ possible ordinary records. Recording home at every completion gives $2N$. A positive home acknowledgement recovers the exact initial phase. From $1/6$ this occurs at request 3; from $1/3$ it never occurs. The wheel follows the same schedule in both runs. [Predetermined continuation](notes/predetermined-continuation.md)

## Try a question

| Question | Executable | Argument |
| --- | --- | --- |
| Can Dido predict the letter and still need a knock? | [Slips, bells and strokes](experiments/seating.py) | [Six arrangements](formal/Widdershins/Seating.lean) · [Reader trials](papers/when-again/reading.md) |
| Did the returning walker visit 2? | [Two excursions](experiments/reciprocal_returns.py) | [Reports and latches](notes/clocks-and-references.md#two-excursions) |
| Where are the local fixed points? Which label comes next after reflection? | [Exact triangle comparisons](experiments/triangle_continuation.py) | [Point construction and planar control](notes/three-point-construction.md) |
| What does one halt signal tell a listener? | [Doubling loop](experiments/affine_halt.py) | [Affine traces and their domains](notes/affine-and-logarithmic.md#the-doubling-loop) |
| How can one carry tape give deadlines 5 and 17? Who posts before the gate closes? | [Carry and gate replays](experiments/carry_deadlines.py) | [Two deadlines and a race](notes/clocks-and-references.md#one-tape-two-deadlines) |
| Which logarithmic phase survives a crossing report? | [Harmonic crossings and return wheel](experiments/harmonic_reports.py) | [Averages and crossings](notes/affine-and-logarithmic.md#one-deterministic-sequence) |
| What has finished at a tick, and what is still owed? | [Transferable wheel](experiments/request_wheel.py) · [Discarded-credit control](experiments/discarded_credit.py) | [Request boundaries](notes/ready-after-return.md#one-accepted-instruction) |
| Which phase information serves the next grid request? | [Ordinary and exact-home receivers](experiments/phase_summaries.py) | [Reusable phase classification](notes/ready-after-return.md#which-phase-information-can-be-reused) |
| Can one scheduled continuation distinguish every pair of initial phases? | [Harmonic observer and handoff emulator](experiments/predetermined_continuation.py) | [Finite records, stopping and eventual separation](notes/predetermined-continuation.md) |
| Can Dido name a covered setting and restore it in two laps? | [All twelve plays and 3,025 fixed pairs](experiments/closed_diagrams.py) | [Closed walks, joined triangles and the decoder](notes/closed-diagrams.md) |
| Does a returned station restore a second carried mark? | [Guard, next image and replacement](experiments/carried_mark.py) | [Geometric control](notes/ready-after-return.md#returning-a-station-and-reusing-a-mark) |

## Reproduce

Install Git, Python 3.9 or newer, and Elan with its `lean` and `lake` commands on your path. The first full check fetches the pinned Lean toolchain, public Git dependencies and public compiled Mathlib modules. The Python experiments use the standard library. [Elan release used in CI](https://github.com/leanprover/elan/releases/tag/v4.4.0) · [Pinned Linux setup](.github/workflows/check.yml)

```sh
git clone --recurse-submodules https://github.com/Protonk/widdershins.git
cd widdershins
python3 experiments/reciprocal_returns.py
./scripts/check.sh
```

To reproduce the retained research branch, add `--branch ready-after-return` to the clone command. For an existing clone, initialize the source with `git submodule update --init upstream/landfall`. The check verifies the gitlink and dependency revisions, runs exact regressions, builds both Lean targets, replays the local modules and the two named upstream carry modules with `leanchecker`, and checks documentation links and vector masters against the traces. The paper job rebuilds the PDF and checks the printed decoder. [Paper reproduction](papers/back-where/README.md#build-from-the-checkout-root)

Transient build products live under `.build/`. The submodule supplies source through local links and stays read-only. [Check command](scripts/check.sh) · [Build layout](scripts/build_view.sh)

[Proof and experiment status](STATUS.md) identifies the kernel results, paper proofs and open constructions. [Source ledger](SOURCES.md) records the revisions, hypotheses and uses. [Contributor instructions](AGENTS.md) give the rules for extending an experiment.

**What does a continuation make available, and what must survive so that someone can legitimately continue from it?**
