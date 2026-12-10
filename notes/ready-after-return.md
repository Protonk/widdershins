# Ready after return

The foundation commit (`BASE`) is `34388d977c021bc539bbbbb2f07a37bff4683616`.

> **What must survive a completed return so that the same mechanism can answer the next request correctly?**

> **A return can finish while an already accepted instruction remains partly unexecuted.**

At the second harmonic return the wheel is home. Its fourth accepted request still owns $1/12$ of credit. A full private handoff must preserve that obligation and whether its tick has been delivered. After acknowledgement the handoff question changes. On a public $1/M$ grid exactly $M$ phase classes suffice to reproduce all subsequent ordinary responses. Asking the acknowledgement to certify home doubles that number. [Wheel proof](../formal/Widdershins/Completion.lean) · [Grid classification](../formal/Widdershins/Grid.lean) · [Home classification](../formal/Widdershins/Home.lean)

## One accepted instruction

Dido submits an exact nonnegative rational credit $u$. One unit funds one complete outward and inward stroke. The wheel keeps its completed cycles $j$ and phase $0\le s<1$. Outbound position is $p=s$ until the turnaround at $s=1/2$. The turnaround faces inward, with $p=1-s$ on the return leg. Positive departure arms the circuit. Reaching home from the inward leg increments $j$, restores outward phase zero and issues one tick.

The executor owns the original instruction and its unspent balance $c$. The reporting controller owns the delivery stage. Only delivery appends to Dido’s record. Her ordinary interface gives her the credits she chose and an ordered stream of `tick` and `complete`. The event loop erases silent acts. Its step count, cycle register, phase, direction, remaining credit and audit receipts are private.

| Private stage | Next enabled act | Public delivery |
| --- | --- | --- |
| Idle | Accept one credit and enter motion | — |
| Moving | Spend up to the turnaround, home or exhaustion | — |
| Tick due | Deliver the issued tick and stay paused at home | `tick` |
| Tick delivered | Resume the same request with its remaining balance | — |
| Completion due | Acknowledge exhaustion and reopen admission | `complete` |

The next gate in lifted phase is $g=1/2$ outbound and $g=1$ inbound. Put $v=s+c$. If $v<g$, leave $s=v,c=0$ and issue completion. At the turnaround leave $s=1/2,c=v-1/2$ and reverse. At home leave $s=0,c=v-1$, increment $j$ and pause. A zero balance in the moving stage issues completion on its next driver act. Thus zero credit earns no tick, exact turnaround exhaustion earns only completion, and exact home exhaustion delivers its tick before acknowledgement. Remaining at home cannot issue another tick. A different request must wait for acknowledgement. [Executable rules and ports](../experiments/request_wheel.py) · [Primitive Lean steps](../formal/Widdershins/Wheel.lean)

Dido submits $1,1/2,1/3,1/4$ in order, awaiting each acknowledgement. These are two private inspections within the fourth request.

| Boundary | $j$ | $s$ | $c$ |
| --- | ---: | ---: | ---: |
| Second return issued | 2 | 0 | $1/12$ |
| Same request resumed and acknowledged | 2 | $1/12$ | 0 |

An authorized transfer serializes cycle count, physical position and direction, pending and original credit, and stage. It suspends the old owner. A fresh executor recovers $s$ from $p$ and direction. It resumes from these bytes alone. For instance, `tick due` owes delivery and `tick delivered` owes resumption. The transfer consumes zero credit. One owner drives at a time and a trusted recipient imports a packet once. The model assumes reliable delivery and excludes queues, cancellation, duplicate packet consumers and crashes. The checked round trip preserves every remaining word and final state. The completed-request theorem also gives an actual finishing suffix at each reachable cut. [Handoff proof](../formal/Widdershins/Wheel.lean) · [Completion after a cut](../formal/Widdershins/Completion.lean) · [Boundary tests](../tests/test_request_wheel.py)

## What completion certifies

Starting quiescent at $(j_0,s_0)$, every legal prefix satisfies

$$
j+s+c=j_0+s_0+\sum_{\text{accepted }i}u_i .
$$

Admission adds $u$ once. Reversal moves credit into phase, and a return moves one unit into the cycle count. Issuance, delivery and transfer spend no additional credit. For a finite request the declared driver takes every enabled movement, delivery and resumption. Before reaching home it crosses at most one turnaround. Each whole return lowers the remaining lifted distance by one and requires finitely many controller acts. When the lifted distance is less than one, exhaustion and acknowledgement follow. A scheduler that can leave the owner paused forever can withhold completion.

From phase $s$, the unique completed response is $q$ ticks followed by one acknowledgement. The final phase $t$ has $s+u=q+t$ and $0\le t<1$, hence $q=\lfloor s+u\rfloor$ and $t=s+u-q$. Lean constructs the run from the gate rules and proves the outcome for every run that reaches idle. The independent batch wheel consumes the whole request before returning its receipts. Both wheels spend the distance to the same next gate or exhaustion. At the $i$-th return of a request both record the private remainder $s+u-i$. Induction on those gate crossings gives identical overshoots and final position, direction and cycles. The comparison between the two Python implementations has exact regressions and this paper argument. The kernel proofs concern the Lean transition system. [Formal derivation and client](../formal/Clients/Wheel.lean) · [Batch wheel](../experiments/harmonic_reports.py) · [Exact comparisons](../tests/test_request_wheel.py)

## A false acknowledgement

The separately named discarding control charges the unused balance to a loss counter at a return, then declares completion. Its ledger satisfies $j+s+c+\mathrm{loss}=j_0+s_0+\sum u_i$ because each debit to pending credit has an equal credit to loss. Any positive loss contradicts the accepted-work contract. An acknowledgement is still delivered.

| Implementation | First four harmonic return indices, privately audited | Phase after term 4 | Public response to $11/12$ |
| --- | --- | ---: | --- |
| Retaining | $1,4,11,31$ | $1/12$ | `tick, complete` |
| Discarding | $1,4,12,34$ | $0$ | `complete` |

Dido submits the same challenge immediately after the fourth acknowledgement. She decides whether a tick preceded its acknowledgement. A bare listener hears four unindexed ticks in each run and cannot read the term indices or use silence as a timer. [Fault and audit](../experiments/discarded_credit.py) · [Public and private tests](../tests/test_discarded_credit.py)

## Which phase information can be reused?

The handoff is now **quiescent**. Pending credit is zero, acknowledgement has been delivered and no report remains in flight. Compared runs start with the same public cycle-count information. Any rational $s\in[0,1)$ is admissible. The receiver gets only its phase message and the public request family. It has no private wheel, prior credit transcript or generator index that reconstructs $s$. A single known rooted harmonic run would supply a different initial family.

For public integer $M\ge1$ write $Ms=r+\delta$ with $r=\lfloor Ms\rfloor$ and $0\le\delta<1$. Divide $r+k=Mq+a$, $0\le a<M$. Then

$$
M(s+k/M)=Mq+a+\delta .
$$

The proved gate correspondence gives $q$ returns and scaled final phase $a+\delta$. The receiver emits those ticks and completion, and keeps $a=(r+k)\bmod M$ for the next request. Induction gives the outputs and final residue of every finite sequence. These sessions exist for every permitted starting phase and input sequence.

| Permitted credits and completion port | Sufficient state at handoff | Separating common request |
| --- | --- | --- |
| Integers, ordinary | One class. Credit $k$ gives $k$ ticks for every phase, including $k=0$. | All finite request sequences agree. |
| $1/M$ grid, ordinary | $r$ | For $r<r'$, use $(M-r')/M$. Every lower phase earns zero ticks, every upper phase earns one. |
| All nonnegative rationals, ordinary | Exact rational $s$ | For $s<t$, use $1-t$. Only the upper phase earns a tick. |
| $1/M$ grid, home at completion | $(r,e)$ with $e=[\delta=0]$ | Within cell $r$, use $(M-r)/M$. Both runs earn one tick. Only the boundary phase finishes home. |

The strengthened port reads phase zero at the instant of acknowledgement and delivers `complete(home)`. Each preceding tick is still unlabelled. Grid alignment $e$ persists because $\delta$ persists. The final home bit is $[a=0]\land e$. With $M>1$, $s=1/M$ is aligned and away from home. At $M=1$, ordinary integer requests need zero phase bits, while enhanced completion needs one even for a zero request.

Every cell has a rational boundary representative $r/M$ and an interior representative $(r+1/2)/M$. If two separable phases share a message, a deterministic receiver given that message and the same challenge must return the same word. The actual words differ. A challenger can choose the common request after identifying a colliding pair. The receiver needs neither hidden phase. Thus the exact $b$-bit conditions are $M\le2^b$ and $2M\le2^b$. The least ordinary width is $\lceil\log_2 M\rceil$ and enhanced delivery costs exactly one additional bit. Arbitrary rational requests separate more phases than any fixed finite message set can encode. Exact rationals have finite variable-length descriptions. The message bound counts phase storage at handoff. Public request representation, arithmetic and delivery of arbitrarily many ticks have their own costs. Each executable receiver streams individual ticks and commits its new residue on acknowledgement. The tests take a prefix of a request whose tick count exceeds the platform’s maximum sequence length. [Ordinary proof](../formal/Widdershins/Grid.lean) · [Enhanced proof](../formal/Widdershins/Home.lean) · [Executable receivers](../experiments/phase_summaries.py) · [Tests against full motion](../tests/test_phase_summaries.py)

## Returning a station and reusing a mark

Work in one fixed oriented plane with labelled noncollinear $A,B,C$. The three direct similarities take the ordered pairs $(A,B)\to(B,C)\to(C,A)\to(A,B)$. The original travelling station and second mark come back to $A,B$. A direct similarity $qz+t$, $q\ne0$, fixing two distinct points has $q=1$ by subtraction and then $t=0$. Thus the full circuit fixes every point. In the separate survey protocol the first directed-segment report already locates $C$. [Original planar control](three-point-construction.md)

Keep $F_A,F_B$ and replace $F_C$ with $F'_C=R_A\circ F_C$, where $R_A(z)=2A-z$. The final map still sends $C$ to $A$ and now sends $A$ to $2A-B$. The whole circuit is $R_A$. Give Dido only `at A` in each run and an opaque right to submit the same carried second mark. The receiving station compares it with its retained $B$. It accepts the original mark and refuses the weakened one. As a separate test, apply $F_B$ directly to the two marks. Injectivity distinguishes their images. At $A=0,B=1,C=i$, the original mark reaches $i$ and the weakened mark reaches $1$. Independently supplying $B$ permits replacement and restores the original result in both runs.

If reflected similarities are permitted, reflection in $AB$ fixes both axis points. In the directed $AB$ chart it conjugates the coordinate of the third point, whose imaginary part is nonzero. A third mark exposes the reflection while labels and observer stay fixed. The direct algebra is kernel-checked. The reflection, guard and replacement interpretations have paper arguments and exact tests. [Checked maps](../formal/Widdershins/CarriedMark.lean) · [Concrete client](../formal/Clients/CarriedMark.lean) · [Executable witnesses](../experiments/carried_mark.py)

## Evidence and scope

The exact results attain both proposed class counts. Counterexamples concern discarding accepted credit, omitting alignment at the stronger port, and reusing a second mark after losing its incidence. The mathematical expectations held. Adversarial review found that materializing an entire tick tuple imposed a machine-size ceiling on legal grid requests. Streaming the deliveries removes that ceiling. Private packets encode integers in hexadecimal numerator/denominator fields so that a small credit such as $10^{-5000}$ survives transfer under Python’s decimal conversion limit. The frozen foundation retains its original batch interface.

A fresh reviewer traced the gate rules, full-state transfers, summary decoders and planar controls against their access contracts. The complete suite passed independently on Python 3.9, 3.11 and 3.14. The protocol assumes one active driver per request. Wire bytes are copyable; the single-use transfer rule belongs to the legal history.

The finite tests cover every cut for initial phases $i/6$, $0\le i<6$, and credits $k/6$, $0\le k\le15$, including transfers at every subsequent act. Batch comparison uses every phase $i/d$ with $1\le d\le6$, $0\le i<d$, and credits $k/7$, $0\le k\le28$. Ordinary grid sequences use $M=1,\ldots,8$ and starting denominators through 9. The strengthened sequences use $M=1,\ldots,9$ and cell offsets $0,1/17,1/2,16/17$. Alignment challenges use every cell through $M=10$. Arbitrary rational separators use all pairs of distinct phases with denominator through 10. The lower-bound tests read the full motion implementation independently of the summary decoder. [Request tests](../tests/test_request_wheel.py) · [Summary tests](../tests/test_phase_summaries.py) · [Geometric tests](../tests/test_carried_mark.py)

The planar control assumes its plane and frame. Constructing a common plane from local agreements or a toroidal transport remains open. The analytical asymptotics retain their paper-proof status. Run `./scripts/check.sh` from the repository root to check the pins, exact tests, formal clients, kernel replays and local links. [Status ledger](../STATUS.md) · [Analytical arguments](affine-and-logarithmic.md) · [Reproduction instructions](../README.md#reproduce)
