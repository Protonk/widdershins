# Clocks and references

> The tick of a clock is a report on a reciprocal motion. Being able to audibly tick means finer wheels must already be in motion which we cannot hear.

What relations does one tick certify, and what work between ticks keeps those relations available for the next certification? We use reciprocal motion in the sense of an outward and a returning stroke, with a comparison kept across the reversal. An interval, a counter and a weight such as $1/n$ each require a mechanism before they can drive such a clock. [A reciprocal wheel for the harmonic crossings](affine-and-logarithmic.md#a-wheel-for-the-crossings)

## Two excursions

Start at station 0 with an unarmed clock and zero completed cycles. The producer privately selects turnaround station $s=1$ or $s=2$. The listener knows the starting holdings, both legal routes and the delivery convention. It hears a tick for the first completed return. Departure arms the clock, reaching $s$ reverses the permitted direction, and reaching 0 on the return stroke increments the cycle count and sets a pending latch. Issuance consumes that latch. At home another call to issue emits nothing. The executable couples issuance to the end of the same arrival transition. The next excursion can reuse the home position and the disarmed latch while retaining the advanced cycle counter. [Producer and delivery policies](../experiments/reciprocal_returns.py)

The question is “did this excursion visit 2?” The terminal predicate for the clock is completion of one armed return. For the questioner it is possession of a justified yes or no. A second receiver explicitly receives a terminal display of station, cycle and number of motion transitions. Here is the failed sufficiency claim and its repair.

| Private history | Bare record | Additional terminal display | Required answer | Flag delivered *with* tick |
| --- | --- | --- | --- | --- |
| $0,1,0$ | tick | $(0,1,2)$ | no | false |
| $0,2,0$ | tick | $(0,1,2)$ | yes | true |

The producer starts the run with one Boolean cleared. Visiting 2 sets it, and all subsequent moves retain it. The flag receiver stores the bit on delivery and can decide at that first tick. The bare listener can retain its whole list of ticks and still cannot decide. Lean compares the latch to membership in the whole private path, proves what the flag receiver gets at a return, and rules out a decoder even for the stronger display. [Checked collision and latch invariant](../formal/Widdershins/Returns.lean)

Refine each leg by a gate halfway along it. The outward crossing records the gate's position, the next motion reaches the reversal, and the inward crossing tests the same gate on the way back. In the following table the final return itself issues the tick. Positions and directions are explicit extra measurements.

| Refined private history | Bare record and terminal display | Required answer | Leg receiver’s deliveries |
| --- | --- | --- | --- |
| $0,1/2,1,1/2,0$ | tick, $(0,1,4)$ | no | out $1/2$, turn $1$, in $1/2$, tick |
| $0,1,2,1,0$ | tick, $(0,1,4)$ | yes | out $1$, turn $2$, in $1$, tick |

Hiding the three leg reports preserves the coarse **sound** in each case. The separately wired move display distinguishes the resolutions. A listener that gets a blank on every silent motion counts three blanks before the refined tick, versus one in the two-move version. For the two allowed refined routes even the first tagged crossing determines which excursion was chosen. If the question is about a visit *already made*, the long walker has yet to reach 2 at its outward halfway crossing.

A liveness assumption matters. Permit the armed walker to wait at the turnaround by silent self-loops. For every $k$ there is a legal run that waits $k$ steps and returns, and there is one that waits forever. Every finite prefix of the latter's public silence agrees with a prefix that can still produce the tick. Preserving a visible prefix, or proving soundness for each issued tick, cannot certify a future issue. A rule obliging the next inward step after a finite wait, with eventual delivery, would discharge that obligation.

For a one-excursion comparison, let another producer secretly choose a finite $k$ at departure, wait precisely $k$ times and complete the trip. Both producers allow exactly the same finite visible prefixes (empty or one tick). Only the second guarantees a tick on every maximal run under the stated schedule.

## One tape, two deadlines

Root Eve at $x_0=1$, $C_0=0$. At each move multiply by $m=3/2$, compare with 2, and halve exactly when the product reaches or exceeds 2. The register stays in $[1,2)$. An arrival bit is 1 for a halving and 0 otherwise. The producer may continue indefinitely. Two receivers are given the common root, candidate $\rho=3/5$ and one bit **for every multiplication**. They need no reading of the multiplier. They initialize $n=C=0$, increment $n$ for each delivery and add its bit to $C$. They can test either predicate after each arrival and can record their first rejection. [Code and work counters](../experiments/carry_deadlines.py)

| First failure sought | $n$ | $C_n$ | $n\rho-C_n$ |
| --- | ---: | ---: | ---: |
| $\lfloor n\rho\rfloor\ne C_n$ | 5 | 2 | $1$ |
| $n\rho-C_n\notin[0,1]$ | 17 | 9 | $6/5$ |

The bit prefix `01010` puts the fifth count at 2. Floor reproduction needs $C_n\le n\rho<C_n+1$ for every arrival. The closed residual test includes its upper endpoint. Through arrival 16 the closed test still accepts. At 17 the separator $10/17$ lies strictly between $\log_2(3/2)$ and $3/5$. The executable checks all earlier prefixes with fractions. The Lean client also checks the actual counts and residuals at the two named indices. [Regression tests](../tests/test_foundation.py) · [Carry client](../formal/Clients/Carry.lean)

The product identity $x_n2^{C_n}=m^n$ gives $C_n=\lfloor n\log_2m\rfloor$. In Landfall's `candidates` the two sets of accepted rates are the closed and half-open versions of the same cell for $N>0$ and a stream producing the prescribed floors. With irrational true rate $\theta$, `exposure_iff` characterizes a closed failure at positive $n$ by an integer $p$ with $p/n$ strictly between $\theta$ and $\rho$. For $\rho\ne\theta$, `first_exposure` identifies the two least positive indices. Rational $1<m<2$ gives the required irrational $\log_2m$. Dropping that hypothesis fails for the synthetic $\theta=1/2,\rho=0,n=2$. The residual is $-1$ and there is no strictly intervening half-integer. [Thin local interface](../formal/Widdershins/Landfall.lean) · [Inherited statements and proofs](../SOURCES.md)

At $N=0$ there are no constraints and every real candidate passes. When $\rho=\theta$, no closed failure ever occurs. Taking $m=4$ outside the binade hypothesis would require two halvings on the very first multiplication to recover a position below 2.

### Who gets the count?

A halving-only port discards each 0 and emits `halve` for each 1. The receiver can retain its count of deliveries. After two and three multiplications on the same rooted walk it has seen exactly one `halve`. The current multiplication indices differ. Delivering zero bits repairs this collision. When the multiplier and root are also given, a receiver can separately *compute* the index of its $j$-th received halving. Even then, elapsed silent progress since that event needs another observation. For an observer joining at an unindexed actual halving, even the opening ordinal is absent.

The private implementation keeps a reduced pair $p/q$ and a reduced multiplier $a/b$. At one multiplication it forms $pa,qb$, doubles the new denominator, compares, and reuses that double as the denominator on a halving. It then runs one gcd and two exact integer divisions. At 17 moves it has made 17 rational multiplications and 9 halvings. The two ports deliver 17 and 9 reports. The underlying routine charges 34 integer products, 17 doublings, 17 comparisons, 17 gcd calls and 34 divisions. This ledger treats each listed instruction as one call. Operand widths, gcd internals, receiver work and audit logging need separate cost models. The report order follows producer moves. No duration is attached.

### Between actual halvings

Start immediately after an actual halving on a walk in $[1,2)$ with $1<m<2$. Both this position $x$ and the arrival $y$ at the $K$-th later halving lie in $[1,m)$, since each halved product was at least 2 and strictly less than $2m$. For $K\ge1$ and $d$ intervening multiplications, $xm^d=y2^K$ and $1/m<x/y<m$. Hence

$$
m^{d-1}<2^K<m^{d+1}.
$$

For $m=3/2$, $(3/2)^5<8<(3/2)^6$ restricts $d$ to 5 or 6. Moves 2 to 7 and 12 to 18 realize both. An observer joining at either opening and receiving only three later halving sounds has the same record and owes different exact counts. A multiplication counter measured from the opening distinguishes them. The derivation and exact finite checks have paper and computation status. [Source and scope](../SOURCES.md) · [Tested intervals](../tests/test_foundation.py)

The opening position matters. Start instead at $16/9$, above the post-halving range. The next two multiplications both halve, arriving at $4/3$ and then 1. Here $K=d=2$ and $2^K=4>(3/2)^3$.

## The closing gate

Open just after Eve's halving at move 2. Alice gets $X=5/4$ and may square her current value five times. The fifth square posts $X^{32}$. Eve runs moves 3 through 7 of the same walk. The third later halving closes the peg and samples whether the right value has been posted. The referee alone gets the resulting bit. A delayed post has no effect on the sampled result. Both participants finish their private computations in both replays.

Each E in a schedule executes one complete Eve move, and each A one Alice square with its associated post if due. Each owner keeps its own order. Executing the shared effects in schedule order supplies the coupling.

| Schedule | Alice’s final value | Eve’s closing move | Peg report |
| --- | --- | ---: | --- |
| E A E A E A E A **A E** | $(5/4)^{32}$ | 7 | accepted |
| E A E A E A E A **E A** | $(5/4)^{32}$ | 7 | rejected |

Both private operand and result lists agree owner by owner. The missing comparison is the order of the last post and closure. The peg bit repairs the ambiguity for a receiver of those lists. The test enumerates all $\binom{10}{5}=252$ order-preserving interleavings. The construction and the two distinguished replays come from Landfall. [Frozen work-and-time source](https://github.com/Protonk/landfall/blob/0ae637a90ae33828bc557e74b4085e2343cd1427/SPEND-AND-TIME.md) · [Executable schedules](../experiments/carry_deadlines.py)
