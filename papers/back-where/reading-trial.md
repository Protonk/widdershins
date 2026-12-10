# Where readers stumbled in *Back Where?*

Both readers who tried the playable sheet moved Alice’s hand through three correct landings and returned it to its starting mark. Both chose the wrong departure for lap two. Give them a pair of reports already written down, and both can use the decoder. The point where play broke was between hearing a tick and recording which leg it belonged to. [Paper as tested](https://github.com/Protonk/widdershins/blob/31a38737133c3ce5a435378deafdaae31af81e7e/papers/back-where/back-where.pdf)

## Two games on sheet 8

| Reader and start | What the reader did | What Dido should hear and do |
| --- | --- | --- |
| L07, mark 9 | Traced 9 → 3 → 7 → 9, assigned the tick to leg two and chose EIGHT. | The first move, 9 → 3, crosses zero. Record **1A** and choose TWO. The next landings are 11, 1, 9 and the second report is **2A**. |
| L08, mark 5 | Traced 5 → 11 → 3 → 5. Heard the tick on the four-credit edge, wrote **4A** and chose TWO. | Four is the credit on **leg two**. Record **2A** and choose EIGHT. The next landings are 1, 3, 5 and the second report is **1A**. |

L07 correctly looked up **2A / 1H** as 4 in a separate play. L08 correctly looked up **1A / 3A** as 7. The play and key images were available to both readers from the start. L07 reported seeing them together. A stronger test would deliver the key only after collecting both played reports.

The first revision I would test is three pencil spaces per lap headed **Leg 1**, **Leg 2**, **Leg 3**. Dido marks a space as soon as Alice says “tick” and adds H or A there when Alice finishes that edge. If the middle space holds the first lap’s tick, Dido starts at EIGHT. The spaces work from either departure. A pair at a table could try starts 9 and 5 and hand over their six spaces before looking up the mark.

## Which reply has Alice delivered?

On sheet 3, three full-text readers (S02, S08, S09) paused at “Dido can append that word herself or remove it again.” They initially gave Dido the power to supply or waive Alice’s acknowledgement. All three recovered from the surrounding text. A small edit would put the agency in the verbs. “Alice still sends the closing reply. Dido can write it in her record before she hears it.”

The distinction matters on sheet 6a. Two readers saw the top of the sheet through the two-finger question, with the worked strips covered. At the tick L03 and L15 both put the hand at zero. L03 let the other finger stray onto a spoke and later put the *hand* at ten. L15 wondered whether the six had actually finished and advanced four fresh marks from the tick. At that instant the rim can read 7, 8, 9 or 10, with 3, 2, 1 or 0 still owed. When Alice says “away,” the rim is at 10 and the three possible hands read 3, 2 and 1. Two edits worth trying on the uncovered part are “Done, away” after the six and “Let Alice spend what is left of the four.”

Timing the question changed what readers could use. L04 saw a five-then-three puzzle and its later “away” together and ruled out an exact landing one reply early. L16 received the deliveries separately, kept the exact landing at the tick and found the right two hands after “away,” then paired them with the rows in reverse order. In the full-text trial S11 and S12 also received that puzzle in stages. Both kept all three rows at the tick. One then followed a *home* continuation to a single start, the other an *away* continuation to two starts. The first answer was on record before either reader learned which reply was coming.

## Other passages readers had to work through

| Sheets | What readers could do, and where they needed help |
| --- | --- |
| 1, the walker | S03 read “two moves” as hops between adjacent station numbers and counted four via station 2. The prose settled that each excursion has one outward leg and one return. The route strokes had disappeared from the plain-text copy. L01 and L02 both worked out how a delivered latch reading could distinguish two excursions. |
| 5, carrying the spoke | L05 and L06 found the shared centre 9. Their excerpt omitted the preceding sentence saying that the incoming spoke adds the credit. One tried subtracting, the other asked which way to advance. With that sentence restored, fresh readers L17 and L18 advanced rim and hand to (9, 0) and (3, 6) on their respective puzzles. Keep the update beside the example when excerpting it. |
| 6 and 6b, returning | L13 found the harmonic close 11/12 but read the closing home bit as evidence that the walk closed. L14 distinguished the right starts but added an entry observation and dropped an acknowledgement. One example could do both jobs. From 1/4 the opening unit says “tick, done away.” Its shortened, zero-credit counterpart says “done away.” Both end where they began. On 6b, S04 and S10 initially gave Dido the reader’s power to move up a row. “Alice keeps one h throughout the lap” resolved it. Put those words beside the first vertical move. |
| 7, counting | S05 and S06 initially counted empty gaps between adjacent cuts. Both obtained eight records for the fresh pair (3, 4, 5) and (4, 4, 4) by listing the twelve starts. Five cuts isolate five marks and only three gaps contain a mark. “Count the occupied gaps” would make the bound easier to use. |
| 8a, relabelling a diagram | L09 and L10 matched all three line values under relabelling, then restarted the dial at zero. L09 had even written down 11, 5, 9 before tracing 0 → 6 → 10 → 0. The crop omitted the sentence tying the first line value to mark three’s row. With the full text S07 and S08 each took a new value of −2 on CA and traced 10 → 4 → 8 → 10. Keep the worked example with any excerpt of the figure. |

On the optional coin page, L11 and L12 traced different little squares, then each found the twelve-up walk. S09 and S10 took twelve steps right *and then* twelve up. They correctly got tails for Rim and heads for Hand, reversing the answers to the printed vertical-only puzzle. This gives a check on whether the rule can be used on an unfamiliar walk.

## How the reading worked

The corrected PDF was on public main before the readings began. Twelve fresh Sol readers received the complete 3,977-word layout-preserving text extraction, including tables and figure labels. Linework and colored dots disappear in that format. Eighteen fresh Luna readers received individual puzzles, some with crops from the published PDF. Each reader had to work a problem and identify a specific hesitation. Four received the next delivery in a second message. Two Astra readers independently reviewed the numerical answers and the source of the reported difficulties. [Published revision and checks](https://github.com/Protonk/widdershins/actions/runs/48628218103)

All 12 Sol readers completed their assigned calculations or traces. Six Luna readers completed every part and twelve produced partial answers. Excusing the missing credit-update instruction in L05 and L06 gives eight Luna readers who completed every scorable part. Recognition of a citation or diagram earned no credit. The groups saw different tasks and different material. These are observations from model readers. Human table play, including the proposed pencil spaces, remains untested in this trial.

The published transcript gives each reader’s model, exact questions and answers, and the page and rectangle for each crop. A local clone can read the original with `git show fd9cceb:papers/back-where/reader-evidence.jsonl`. The Sol input can be recovered with `pdftotext -layout back-where.pdf full.txt` from the edition linked above. [Original packets and 34 responses](https://github.com/Protonk/widdershins/blob/fd9ccebd394c7da3961d588c2c3044ad25b4fb60/papers/back-where/reader-evidence.jsonl)

The next edition added pencil spaces for the tick and revised the closing reply. Fresh readers tried the earlier and revised sheets with the decoder withheld through both laps. [Follow-up report](reading-followup.md)
