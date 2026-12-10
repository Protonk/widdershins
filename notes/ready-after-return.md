# Ready after return

The foundation commit (`BASE`) on `main` is `34388d977c021bc539bbbbb2f07a37bff4683616`.

> **What must survive a completed return so that the same mechanism can answer the next request correctly?**

> **A return can finish while an already accepted instruction remains partly unexecuted.**

## Starting evidence

The batch wheel spends one rational credit per call. At each inward arrival home it records the unused credit, spends any remainder, and gives the caller the receipts when the call finishes. At the second harmonic return the receipt records $1/12$. By the time the caller can act, that $1/12$ has already moved the wheel outward. The batch wheel and its exact regressions supply the reference behavior for completed calls. [Wheel](../experiments/harmonic_reports.py) · [Batch tests](../tests/test_foundation.py) · [Phase invariant](affine-and-logarithmic.md#a-wheel-for-the-crossings)

In the existing oriented planar control, the receiver knows labelled $A,B$ in a fixed chart. Its first measured directed segment gives $C-B$ and suffices to construct all three local fixed points. The full circuit of direct similarities fixes both $A$ and $B$ by its ordered-pair incidences and therefore closes on every carried mark. [Planar control and survey protocol](three-point-construction.md)

## Proposed research programme

The following contracts, expected traces and theorem statements are targets for future work.

Two additional obligations govern this investigation. Derive the completed-request floor and remainder from the interruptible gate transitions, prove that a full private handoff preserves the remaining execution, and compare the executable with the independent batch wheel.

Also test a second delivery policy that measures exact home at completion. For grid size $M$, determine whether the residue together with exact grid alignment gives precisely $2M$ reusable classes. Prove the update, separate all classes by common requests, and include the integer grid $M=1$.

### 1. Deliver a return during an active request

Give the caller a point at which it can receive a tick and pause before the executor spends the rest of the credit. Preserve the batch wheel as a reference or keep its contract through a wrapper that runs to exhaustion.

| Owner | State and access |
| --- | --- |
| Wheel | Hold the position $p\in[0,1/2]$, direction and completed-cycle count $j$. The retained phase is $s=p$ outbound and $s=1-p$ inbound. Positive departure from home arms the return. Reverse at $p=1/2$, then disarm and face outward on reaching home. |
| Executor | Own the accepted request $u\in\mathbb Q_{\ge0}$, its pending credit $c$, and its status (idle, active, or exhausted awaiting completion delivery). Accept one request when idle. |
| Reporting controller | Track which tick or completion acknowledgement is due, issued, or already delivered. Preserve delivery order and single delivery across a handoff. |
| Dido, the requester | Choose credits and retain the ordered public deliveries. An authorized executor taking over the work receives the private motion, request and delivery state. A private auditor can inspect that snapshot. Dido's ordinary port exposes only ticks and completion. |

At a completed inward return, increment $j$, restore home and outward direction, issue exactly one tick and pause. Permit inspection or transfer immediately after issuance. Deliver the tick while the wheel is paused. On explicit resumption, spend the carried $c$ on the same request. Transfer and delivery each consume zero credit. The incoming executor must be able to tell whether the tick still needs delivery.

Once the credit is exhausted and every earned tick has been delivered, issue one completion acknowledgement. Its delivery admits the next request. Zero credit earns no return and can be acknowledged immediately. If the credit runs out exactly at home, Dido receives the tick before the acknowledgement. Waiting at home cannot reissue the tick. Receipt of a tick alone leaves the current request open. Queueing and cancellation would require additional rules.

Starting with no outstanding request and lifted position $j_0+s_0$, require the following invariant at every boundary, including a paused handoff. Count each accepted credit once, including the active one.

$$
j+s+c = j_0+s_0+\sum_{\text{accepted requests }i}u_i .
$$

Drive the wheel from home with credits $1,1/2,1/3,1/4$, awaiting each completion before submitting the next term. Compare these two **private** snapshots for term 4.

| Inspection point | Cycles $j$ | Phase $s$ | Pending credit $c$ |
| --- | ---: | ---: | ---: |
| Paused at issuance of the second return | 2 | 0 | $1/12$ |
| Resumed, term 4 exhausted and its acknowledgement delivered | 2 | $1/12$ | 0 |

The executor now produces both rows. A private export suspends its owner and serializes the cycle count, physical position, direction, pending and original credit, and delivery stage into bytes. A new owner reconstructs the phase and the exact next enabled act from those values. The trusted recipient consumes a packet once. The model assumes reliable transfer and one owner. The ordinary port yields a tick while positive credit can still be pending. [Executor](../experiments/request_wheel.py) · [Private handoff theorem](../formal/Widdershins/Wheel.lean) · [Cut-by-cut tests](../tests/test_request_wheel.py)

For a moving state, write $v=s+c$. The next gate is $1/2$ outbound and $1$ inbound. If $v$ lies short of that gate, the wheel exhausts the request there. Reaching the turnaround leaves $v-1/2$ pending. Reaching home adds one cycle, leaves $v-1$ pending and issues a tick. Each rule preserves the lifted balance. Admission adds the credit once. The fair driver takes the enabled act at every stage, including resumption after delivery. Before each home arrival it traverses at most one turnaround. A home arrival reduces the remaining lifted distance by one, and a finite number of delivery acts separates successive movements. Thus it finishes a finite request. An owner who pauses indefinitely can withhold completion.

Starting at phase $s$, the delivery word consists of $q$ ticks followed by completion, where the final phase $t$ satisfies $s+u=q+t$ and $0\le t<1$. These facts give the floor and remainder. Lean constructs a finite run from the actual gates and proves uniqueness of any acknowledged outcome. The batch comparison checks each private overshoot as well as the final position, direction and cycle count. [Gate and delivery proof](../formal/Widdershins/Completion.lean) · [Independent batch wheel](../experiments/harmonic_reports.py)

### 2. Expose a discarded remainder

Build a separately named faulty control with the same tick and completion ports. It follows the wheel's motion up to exhaustion or a return. At a return it charges the unused part of the current credit to a private loss counter, clears that credit and declares the request exhausted. It delivers the earned tick before acknowledging completion. A positive loss makes its acknowledgement a violation of the accepted-credit contract. Keep its executions outside the retaining machine's legal histories.

The executable feeds each machine harmonic credits from home. Its private audit counts the input terms. The table gives the exact results. The faulty control moves the remainder from pending credit to loss, preserving $j+s+c+\mathrm{loss}$ at every act. At term 4 its acknowledgement leaves $1/12$ of accepted work charged to loss. [Fault control](../experiments/discarded_credit.py) · [Accounting and public challenge](../tests/test_discarded_credit.py)

| Implementation | First four return indices | Phase after completing term 4 |
| --- | --- | ---: |
| Retaining wheel | $1,4,11,31$ | $1/12$ |
| Discarding control | $1,4,12,34$ | $0$ |

At that completed handoff, give Dido the same challenge in both runs. She submits $11/12$ and waits for the delivered acknowledgement. Require the retaining response to be `tick, complete` and the faulty response to be `complete` alone. Completion closes the record on which she decides whether a tick preceded it. The negative control is a bare listener with only unindexed ticks. Its first four sounds agree in both runs. Reading the analyst's term indices would require a separate observation.

### 3. Hand off a reusable phase summary

First restrict the theorem to **quiescent handoffs**. Pending credit is zero, completion has been delivered, and no report is in flight. An exhausted request still awaiting acknowledgement lies outside this domain. Allow any rational initial phase $s\in[0,1)$, with the initial cycle count fixed alike across comparisons. A single known rooted harmonic run would give a different family of histories.

The receiver gets a summary and the public request family. Its sole phase-dependent input at handoff is that summary. It has no exact prior credit transcript, reconstructive generator index or access to the original wheel's private phase. For a completed request $u\in\mathbb Q_{\ge0}$, establish the target transition

$$
q=\lfloor s+u\rfloor,\qquad s'=s+u-q.
$$

Expose $q$ individual ticks in order followed by one completion. Phase, direction, overshoot, substep count and duration are all outside that response. Compare phases by the deliveries of the actual wheel under the same finite sequences of requests. A proposed summary must earn both its response rule and its update rule against those executions. [Foundation observation model](programme.md#when-an-answer-factors)

- **Integer credits.** Show that a request $k\in\mathbb N$ gives exactly $k$ returns at every phase and that all phases are equivalent for continued integer requests. Include $k=0$.
- **Fixed grid.** Fix a public integer $M\ge1$. For arbitrary rational $s$, retain the class $r=\lfloor Ms\rfloor$. For every request $k/M$, $k\in\mathbb N$, prove the response count and the next class are
  $q=\lfloor(r+k)/M\rfloor$ and $r_{\rm next}=(r+k)\bmod M$. Require $r_{\rm next}=\lfloor Ms'\rfloor$, including exact boundary hits. Implement a receiver with $r$ as its only phase register and induct over finite request sequences to justify reuse. For class labels $r<r'$, test the **common** credit $(M-r')/M$ on every choice of one phase in each class. Use separation and reachability of all $M$ classes to prove necessity, and the reusable encoding to prove sufficiency, of $\lceil\log_2 M\rceil$ fixed-width bits. Include the zero-bit case $M=1$.
- **All nonnegative rational credits.** For each pair of distinct rational phases $s<t$, test $u=1-t$ in both runs. Show that only the upper phase earns a tick before completion. Use that separation to rule out a fixed finite set of summaries serving every phase and every allowed request. A challenger may select the request after finding a colliding pair. It then submits identical input in the two runs. The receiver need not know either hidden phase.

For the checked derivation write $Ms=r+\delta$, $0\le\delta<1$, and divide $r+k=Mq+a$ with $0\le a<M$. Then $M(s+k/M)=Mq+a+\delta$, so the completed gate run emits $q$ ticks and leaves scaled phase $a+\delta$. The receiver retains $a$ for its next request. Induction gives the same words after each request in a finite session. A lower class plus $M-r'$ stays below $M$ in scaled units, while class $r'$ reaches $M$. Each boundary $r/M$ realizes its own class. Any two representatives sharing a message would force the same decoder to give opposite answers on the common challenge. Thus the exact fixed-width condition is $M\le2^b$. Arbitrary rational requests apply the same collision argument to more distinct phases than any proposed finite message set. Processing a large public $k$ and delivering its ticks take additional work. [Motion-based grid proofs](../formal/Widdershins/Grid.lean) · [Reusable receiver](../experiments/phase_summaries.py) · [Exact comparisons](../tests/test_phase_summaries.py)

Exact rationals admit finite variable-length descriptions. The proposed lower bound concerns uniform finite state and fixed-width handoffs. Extra measurements, intervention during a request, or a query about whether the final phase is exactly zero can change the classes.

### Exact home at completion

The second controller measures final phase zero as it delivers completion. It exposes `tick … complete(home)`. Phase within the cell has the scaled fraction $\delta$ above. Its vanishing says that $Ms$ is integral and survives every grid input. Store $e=[\delta=0]$ beside $r$. After updating to $a=(r+k)\bmod M$, the new home bit is $[a=0]\land e$. For $M>1$, phase $1/M$ starts aligned and away from home.

Return counts still distinguish different cells. Within cell $r$, supply $(M-r)/M$. Every phase gives one tick, and only $r/M$ finishes home. The boundary and interior representatives $r/M$ and $(r+1/2)/M$ realize all $2M$ classes. The exact message condition becomes $2M\le2^b$, one additional bit. At $M=1$ the ordinary decoder sends zero bits. The enriched decoder needs one bit even for a request of zero. [Enriched proof and bit bound](../formal/Widdershins/Home.lean) · [Completion port](../experiments/request_wheel.py) · [Exact receiver tests](../tests/test_phase_summaries.py)

### 4. Test reuse of a carried mark

Keep the original direct-similarity circuit as the positive control. In the same oriented plane with distinct, noncollinear labelled $A,B,C$, its three maps carry the ordered pairs $(A,B)\to(B,C)\to(C,A)\to(A,B)$. Keep $F_A,F_B$ and change the last comparison to $F'_C=R_A\circ F_C$ with nonidentity rotation $R_A$ about $A$. Use the exact half-turn $R_A(z)=2A-z$ first.

Verify the target composite $F'_C F_B F_A=R_A$. The last comparison still sends $C$ to $A$. The removed incidence is the promise that it sends $A$ to $B$. Carry a travelling station initially at $A$ and a second mark initially at $B$. Give Dido only the station's return report `at A`, with the choice of final comparison hidden. Then ask her to start the next $B\to C$ leg **using that same second mark**. The receiver of the mark retains labelled $B$ and accepts the leg exactly when the mark coincides with $B$. Test identical home reports followed by acceptance for the original circuit and refusal for the half-turn, whose carried mark is expected at $2A-B$.

A direct similarity has the form $qz+t$, $q\ne0$. Fixing two distinct marks forces $q=1$ by subtraction and then $t=0$. Thus the original ordered incidences force identity, and postcomposing its final comparison by $R_A$ gives $R_A$ on every mark. At $A$ this fixes the travelling station. At $B$ it yields $2A-B\ne B$. Both station reports say `at A`. The receiver accepts the original carried mark at $B$ and refuses the weakened one. Even without the guard, $F_B$ sends the two marks to different images by injectivity. At $A=0,B=1,C=i$ these images are respectively $i$ and $1$. A participant separately supplied with $B$ can replace the carried mark and reach $i$ in either run.

A reflection in $AB$ fixes both axis marks. In the directed $AB$ chart it conjugates the coordinate of the third mark. Noncollinearity makes that imaginary part nonzero, so the reflected mark moves. The comparison frame, observer and named stations remain fixed for the test. This is a planar control; the free/cylindrical/toroidal progression remains a separate investigation. [Checked direct similarities](../formal/Widdershins/CarriedMark.lean) · [Executable mark, guard and repair](../experiments/carried_mark.py) · [Exact tests](../tests/test_carried_mark.py)

## Planned research commits

1. Explicit pending credit, return delivery, and request completion.
2. Retain/discard control and observable separating requests.
3. Rational phase update and exact finite-grid continuation theorem.
4. Minimality and separation for arbitrary rational requests.
5. Geometric return-versus-reuse witness.

Each implementation commit should include its exact tests, the matching exposition and an update to the evidence in the status ledger. Run `./scripts/check.sh` from the repository root. Extend the general observation model only when a concrete proof needs it. [Contributor rules](../AGENTS.md) · [Status ledger](../STATUS.md) · [Reproduction instructions](../README.md#reproduce)
