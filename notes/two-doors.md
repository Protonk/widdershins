# Two doors and the first choice

[When, Again?](../papers/when-again/when-again.md#a-letter-still-on-the-way) takes the two simultaneous letters from Adam Hyland’s [*How Far Must We Go to Report a Return?*, §1](https://github.com/Protonk/Martingale/blob/99550588b162decf6d100a1cb38e9acade2bcc84/references/papers/report-a-return.md#1-the-experiment). We add one dispatch. Alice immediately sends the first returned letter straight to Dido again. Dido can distinguish the two entrances. Neither guest gets a date or a length. This is a new game after the seventh sheet.

## What a door supplies

Measure lengths in travel times for the proof. Write $a$ for the direct route and $b+c$ for the detour. The triangle inequality gives $a<b+c$. Dido passes each original letter back immediately. Alice reissues once. Dido accepts the echo without sending it back. She can recognize the second straight arrival even after she has disarmed. Letters pass freely. No delay is charged at B, at the reversal or at the reissue.

Alice’s waits are $2a$ and $b+c-a$. Dido arms at $a$. She issues a single comparison on the first of $3a$ and $b+c$, distinguishing both doors at once in case of equality. Her second straight arrival comes first precisely when the second wait is longer. The reply from the detour can still be on its outward leg when she knows. Reporting to Alice requires a delivery of its own.

To see the cost of remembering the entrances, erase them and retain just the number of simultaneous arrivals at each knock. Both triangles on sheet 8 give three single knocks. The arbitrary delivery times of the seating game alone would not license this comparison either. For example, an extra delay on the short road could reverse the order at C. When the detour takes exactly three straight crossings, merging simultaneous arrivals into a single unlabelled knock loses the tie information at that knock.

## A letter to the table

For a strict comparison Dido remembers B for longer, C for shorter. We give them the common opening AB and the rule for completing the slips. Dido writes the entry for Alice at A and completes her slip. Alice receives the entry over a reliable channel exactly once. She can reconstruct her own slip from the promise. With B she objects immediately. With C she first sends a release and stays put. Dido waits for that release in the C case. Setup never arms a bell. The seat reports take over on the first move and may again take any finite time. The guests need no further access to the triangle.

The [replay](../experiments/two_doors.py) passes only entrance events to the bell. It compares the forced pair with the complete list of legal slips. The [tests](../tests/test_two_doors.py) also check the first mover, equal waits, a pair differing at the fiftieth decimal place and the erased-door record. The general argument above is on paper.
