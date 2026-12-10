# A predetermined arithmetic continuation

Can one public continuation distinguish unknown phases indefinitely, with its choice of requests fixed before any reports arrive? This investigation starts from `43bb4e1d2dbb521f8eaa1a3f1dffc862ee329351`. A wheel at an acknowledged handoff has phase $s\in[0,1)\cap\mathbb Q$. All compared runs disclose the same initial cycle count. Pending credit is zero and there is no outstanding delivery. [Completed-return semantics](ready-after-return.md)

## The mixed-grid witness

| Initial phase (private audit) | First response to $1/2$ and resulting phase | Next response to $1/3$ and resulting phase |
| --- | --- | --- |
| $1/12$ | `complete`, $7/12$ | `complete`, $11/12$ |
| $1/4$ | `complete`, $3/4$ | `tick, complete`, $1/12$ |

The handed-off pair $(\lfloor2s\rfloor,\lfloor3s\rfloor)$ equals $(0,0)$ in both cases. After the common first request the third-grid readings are $\lfloor3(7/12)\rfloor=1$ and $\lfloor3(3/4)\rfloor=2$. The first receipt agrees, so a receiver cannot choose the correct update. The second receipt exposes the collision. Each individual grid theorem guarantees reuse for credits on its own grid. A sixth-grid message would support this mixed request family. [Grid hypothesis](../formal/Widdershins/Grid.lean) · [Two checked executions and impossibility](../formal/Widdershins/CreditSession.lean)

## The public controller

Fix $u_n=1/n$ starting at $n=1$. Dido submits each credit after delivery of the preceding acknowledgement. Her record contains the schedule and the delivered events in order. Counting acknowledgements locates the request. The schedule index starts at one for every phase and determines each credit. Dido receives no earlier credit history or reconstructive state. An announced horizon counts completed requests. The driver's private movement steps and its audit of the phase are separate from public deliveries. [Controller](../experiments/predetermined_continuation.py) · [Regressions](../tests/test_predetermined_continuation.py)

## From motion to cumulative counts

Write $H_0=0$ and $H_n=\sum_{j=1}^n1/j$. Let $T_n=\lfloor s+H_n\rfloor$ and $s_n=s+H_n-T_n$. At entry $T_0=0$ and $s_0=s$. For the next credit, the wheel theorem produces a word of $q$ ticks and one completion, with $0\le s_n+1/(n+1)-q<1$. Adding the integer $T_n$ gives $T_{n+1}=T_n+q$ and final phase $s_{n+1}$. Concatenating these actual runs proves existence. The wheel's unique completed outcome at each step proves the formula for every admitted run. The cumulative counts are private cycle differences until their ticks are delivered. Dido recovers them by tallying ticks at each acknowledgement. Conversely, successive differences recover each tick word and its closing acknowledgement. A checked parser counts ticks and closes a word on the delivered acknowledgement. Even a prefix ending at a tick can be shared by two initial phases. [Parsing the flat event stream](../formal/Widdershins/HarmonicWire.lean) · [Session correspondence](../formal/Widdershins/HarmonicSession.lean) · [Exact lifted oracle](../experiments/predetermined_continuation.py)

## A different cut at every request

The cut $c_n=\lceil H_n\rceil-H_n$ is the initial phase which lands exactly home at acknowledgement $n$. The first four are $0,1/2,1/6,11/12$. These positions refer to the **initial** phase. The travelling wheel at request $n$ occupies $s_n$.

Equal cuts at indices $1\le n<m$ would give an integer difference $H_m-H_n$. A singleton block gives $1/(n+1)$ strictly between zero and one. In a longer block let $2^e$ be the largest power of two dividing any denominator. At least one denominator is even. Two with exact exponent $e$ would be $2^e$ times odd numbers with an even multiple in between, contradicting maximality. With common denominator $L$ equal to the least common multiple, exactly this one entry contributes an odd $L/k$. Their sum is odd, and $L$ is even. Multiplication by any odd integer preserves the obstruction. The Lean proof extracts the odd coefficient from the defining divisibility of the LCM and checks uniqueness using the intervening multiple. [Checked interval theorem](../formal/Widdershins/ReciprocalBlock.lean) · [First cuts and finite block checks](../tests/test_predetermined_continuation.py)

## Ordinary records and the two clients

For $N\ge1$ sort the $N$ cuts, starting with $b_0=0$, and append $b_N=1$. At request $n$ the cumulative count is $\lceil H_n\rceil$ when $s\ge c_n$ and $\lceil H_n\rceil-1$ when $s<c_n$. This follows by comparing $s+H_n$ with these consecutive integers, including equality on the right of the cut. Two phases therefore agree at every acknowledgement precisely when they lie in the same $[b_i,b_{i+1})$. Each left endpoint realizes its cell. There are exactly $N$ ordinary classes. With no requests, every phase gives the empty record.

The next request splits the unique old interval whose interior contains $c_{N+1}$. Its old lower endpoint and the new cut are witnesses on opposite sides. The first successive splits are $[0,1)$ at $1/2$, $[0,1/2)$ at $1/6$, and $[1/2,1)$ at $11/12$. A listener in another cell keeps both endpoints. [Threshold, intervals and refinement](../formal/Widdershins/HarmonicCells.lean)

The **identifying observer** starts with $[0,1)$. From the delivered cumulative count $T_n$ she intersects her interval with $[T_n-H_n,T_n+1-H_n)$. This is exactly the floor condition for a candidate initial phase, so the true phase remains possible and the intersection is precisely the cell above. Her display gives the interval, the last request that refined it, and the acknowledgement count. Run `python3 experiments/predetermined_continuation.py --horizon 8`. The optional `--audit` view adds private simulator values.

The **handoff emulator** receives an announced horizon and one phase-dependent message. Encode the sorted interval index, then run the public schedule from its rational left endpoint. Equal records throughout the horizon justify the substitution. Distinct intervals must send different messages because their required records differ. Thus $N\le2^b$ is necessary and sufficient for $b$ fixed phase bits. The minimum is $\lceil\log_2 N\rceil$ for $N\ge1$. Encoding counts only information about the phase sent at handoff. The horizon, calculation of its sorted cuts, request generation and delivery of the output all have separate costs. An extension can split the named cell and exceed the message's promise. [Message theorem](../formal/Widdershins/HarmonicCells.lean) · [Observer and emulator](../experiments/predetermined_continuation.py)

## When the acknowledgement measures home

The enhanced port samples phase zero at **each** acknowledgement. The bit at $n$ is positive precisely when $s+H_n$ is an integer. For $0\le s<1$, that integer must equal $\lceil H_n\rceil$, so $s=c_n$. In particular the first request always delivers one tick, and its home bit is true exactly for initial phase zero. [Checked port and incidence](../formal/Widdershins/HarmonicHome.lean)

Through $N\ge1$ each ordinary interval divides into its singleton left endpoint and the open interval to the next endpoint. Each endpoint has a positive bit at its own unique request. Every interior phase has all negative bits. Across ordinary cells the tick tallies already differ. Inside one cell the two possibilities differ at the request for its left endpoint. The endpoint and the rational midpoint realize both possibilities. A message naming either class suffices by running the schedule from the corresponding representative. Distinct classes require distinct messages, giving exactly $2N$ classes and the sharp condition $2N\le2^b$. For $N=0$ both ports deliver the empty record. [Class and cost theorems](../formal/Widdershins/HarmonicHome.lean) · [Examples and axiom audit](../formal/Clients/Predetermined.lean)

On a positive acknowledgement Dido returns the rational $T_n-H_n$ and stops her identification task. This number equals $c_n$ and the initial $s$. An ordinary record always leaves two distinct rational candidates, for example $s$ and a point strictly between $s$ and its upper endpoint. With only negative home reports and at least one completion, every rational in the open cell remains possible. Thus exact identification at finite horizon occurs precisely for a cut reached by that horizon. The demonstration delivers the certificate immediately. Its controller then issues all remaining credits up to the announced horizon with Dido's identification task already closed.

For $n\ge2$ the odd-numerator/even-denominator argument applied to $1,\ldots,n$ gives an even reduced denominator for $H_n$. If $H_n+1/3$ were integral then $3H_n$ would be an integer, which the odd-multiplier argument excludes. At $n=1$, $1+1/3=4/3$. Dido therefore waits indefinitely at $s=1/3$. Compare `python3 experiments/predetermined_continuation.py --home --initial 1/6 --horizon 8` with the same command at `--initial 1/3`. The two runs separate soundness of an issued certificate from a guarantee to issue one. [Stopping observer](../experiments/predetermined_continuation.py) · [Even denominator and never-home proof](../formal/Widdershins/HarmonicHome.lean)

## Separation along the fixed schedule

For an integer $a\ge1$ the $a$ terms with denominators $a+1,\ldots,2a$ each contribute at least $1/(2a)$. Summing these blocks gives $H_{2^k}\ge1+k/2$ for every $k\ge0$. The heights therefore exceed any prescribed level.

Fix rational $0<a<b<1$ and a starting request. Choose $J$ at least that index with $1/(J+1)<b-a$. Take an integer $q$ with $q+a>H_J$. Divergence gives a first $n$ with $H_n>q+a$. Monotonicity places $n>J$. Since $H_{n-1}\le q+a$, the crossing obeys
$$
q+a < H_n \le q+a+1/n < q+b.
$$
Thus $\{H_n\}$ visits $(a,b)$ arbitrarily late. The executable finds such a visit with rational comparisons only. [Late-visit proof](../formal/Widdershins/HarmonicVisits.lean) · [Exact witness finder](../experiments/predetermined_continuation.py)

For any $s<t$ choose an open rational subinterval strictly inside $(1-t,1-s)$. At a visit, writing $h=\lfloor H_n\rfloor$, we get $T_n(s)=h$ and $T_n(t)=h+1$. This includes $s=0$ because the chosen subinterval can have upper endpoint strictly below one. The quantifiers are $\forall s\ne t,\ \forall J,\ \exists n>J$ with unequal cumulative counts. The analyst selects an index witnessing the difference. Both wheels received exactly the same $1,1/2,1/3,\ldots$. No probabilities enter the argument.

Every finite ordinary record still admits a whole nondegenerate rational interval. A different pair can agree through any announced horizon. An alphabet of $K$ phase-dependent messages already fails at horizon $K+1$, even if the encoder and decoder may be chosen anew for each horizon. An exact rational phase can have a finite variable-length description. The obstruction concerns a common fixed bound on messages. [Checked separation and message obstruction](../formal/Widdershins/HarmonicVisits.lean) · [Finite identification theorem](../formal/Widdershins/HarmonicHome.lean)

## Reproduce and read the evidence

For a public ordinary example, the first four tallies $1,1,2,2$ leave successive initial-phase intervals $[0,1)$, $[0,1/2)$, $[1/6,1/2)$ and $[1/6,1/2)$. The last refinement was request 3 even though the fourth request introduced a new cut elsewhere. If request 3 also delivers `home=true`, the same tally 2 yields the exact reference $2-11/6=1/6$. Dido can report this value immediately. An announced horizon ending without that event simply ends the sample.

Run these commands from the repository root.

```sh
python3 experiments/predetermined_continuation.py --horizon 4
python3 experiments/predetermined_continuation.py --home --initial 1/6 --horizon 8
python3 experiments/predetermined_continuation.py --home --initial 1/3 --horizon 8
./scripts/check.sh
```

The universal statements in this account have Lean proofs. The public client imports the transition and classification modules, instantiates admissible examples and prints their axiom dependencies. `delivered_views` connects either projection of an actual wheel execution to its classified record. The exact Python experiments compare the full executor, its two public ports, the sorted representative decoder and an independent cumulative-floor calculation. [Formal client](../formal/Clients/Predetermined.lean) · [Check entry point](../scripts/check.sh) · [Proof ledger](../STATUS.md)

| Exact regression | Range |
| --- | --- |
| Partition counts, endpoint ownership, interior representative and compatible interval | Every cut and adjacent midpoint at every horizon 1 through 64, plus the empty record |
| Both wheel ports close to cuts | Horizon 16, at fractions $0,1/100,1/2,99/100$ of each gap |
| Private export and resumption | Every driver step for 16 requests, from $0,1/6,1/3,11/12$ and common cycle count 7 |
| Splits and parity witnesses | First 32 refinements after request 1; reciprocal blocks with $1\le n\le20$ and lengths 1 through 12 |
| Stopping and the schedule | Every cut through 64; negative acknowledgements through 256 at $1/3$; full 16-credit schedule after early certification |
| Late visits and separation | Three open rational intervals after indices 0, 7, 32 and 64; all ten pairs from $0,1/12,1/4,1/3,7/8$ after 12 |

The finite experiments exercise the implementation. The upper and lower message bounds, the infinite never-home control and the arbitrarily-late statements follow from the proofs for all admissible rational phases. [Exact tests](../tests/test_predetermined_continuation.py)
