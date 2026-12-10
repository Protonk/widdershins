# Closing a walk and naming its phase

## Who can ask

Each trial starts at an idle request boundary, with rational wheel phase $0\le s<1$, cycle count $j$, empty pending balance and no queued delivery. Alice owns the phase, the motion, credit balance, cycle register and delivery stage. Dido knows the entire schedule and the port. She counts ticks and acknowledgements from entry and remembers their order. She may compute and submit the next credit after the preceding acknowledgement. The fair wheel driver runs every accepted credit to completion. The finite horizon counts acknowledgements, including the closing one. No run time or private register enters the record. [Wheel protocol](ready-after-return.md#one-accepted-instruction)

During a stroke the wheel departs zero, reverses at phase $1/2$ and issues a tick on the completed inward return. Its delivery stage allows one delivery before motion resumes with the remaining credit. Exact exhaustion at home still gives a tick followed by completion. On the enhanced port Alice samples phase zero at completion and delivers the bit with the acknowledgement. The truth of restoration holds at the final phase. Dido can certify it from the schedule and receipts. Naming the place asks for the actual phase at that join. In the game she waits for the second completion before announcing her answer.

## The visible closing instruction

Let $U_i$ be the first $i$ credits summed, $U_0=0$, and $T_i$ the ticks delivered through acknowledgement $i$. Completed-request conservation gives $T_i=\lfloor s+U_i\rfloor$ and final phase $s+U_i-T_i$. These equalities telescope through the actual runs. Put $U=U_n$, $m=\lceil U\rceil$ and append $m-U$. The lifted endpoint is $s+m$, of floor $m$ and remainder $s$. Thus the last reply consists of $m-T_n$ ticks followed by completion. Dido knows both operands before sending the request. Projection deletes that last reply and deterministic extension reconstructs it. Equality of ordinary records goes both ways. A restoring credit $v$ must make $U+v$ integral. The half-open interval $[U,U+1)$ contains exactly $m$. This includes integral $U$ and the empty walk, whose close delivers a zero-tick acknowledgement. [Request composition and proofs](../formal/Widdershins/Closure.lean)

Take the minimum of $1-s$ and $\lfloor s+U_i\rfloor+1-(s+U_i)$ over all legs, including the close. Every term is positive, even at an exact hit. Add half the minimum to $s$. All floors, their differences, and the complete ordered ordinary deliveries agree. Indeed the entire right-hand interval below that minimum works. With home measured, any positive bit gives $s=T_i-U_i$. When every bit is negative the same perturbation preserves all bits. In particular the enhanced close adds precisely the test $s=0$. A designer may submit $1-r$ to test any particular rational $r$. The closure theorem describes the guarantee of the prescribed closing credit. [Right-hand margin and measured equalities](../formal/Widdershins/Closure.lean)

## Which joining rule makes a plane?

After inverses cancel and adjacent steps commute, count the signed occurrences of $u,v,w$. Any word can be sorted into these three powers, so this first quotient is $\mathbb Z^3$. Inserting or deleting $u+v+w$ translates the triple by $(1,1,1)$ or its negative. Declare these to generate all route equalities. Subtract $c$ copies to reach $(a-c,b-c,0)$. The two differences are invariant at each generating move. Consequently every pair of integers occurs exactly once among the normal addresses.

From $x=(i,j)$ travel east then north, or north then east. Close both paths along the diagonal in direction $w$. In local square coordinates $(r,t)\in[0,1]^2$, the first filled triangle is $t\le r$, the second $r\le t$. The interiors have opposite strict inequalities and their intersection is the common diagonal. Translating by all integer pairs covers the plane, since taking floors of both coordinates puts each point in a translated unit square. Neighbouring squares have disjoint interiors and present identical endpoints along a shared side. Lean checks the address equivalence, the ordered endpoints and **all** incident face owners for each horizontal, vertical and diagonal edge. The covering and disjoint-interior argument here is on paper. Sending $(i,j)$ to $(i-j/2,\sqrt3\,j/2)$ is invertible and sends $u,v,w$ to unit vectors. It preserves incidences and the labelled, counterclockwise order of $u,v$. Reflection reverses their determinant while preserving their names and lengths. [Discrete construction](../formal/Widdershins/Tiles.lean)

Imposing $6u=0$ now identifies exactly $(i+6m,j)$ with $(i,j)$. Display the addresses $(i\bmod6,j)$ on a strip six units wide. Join its vertical edges at equal height to obtain a cylinder. Its second coordinate is unbounded. Also imposing $6v=0$ leaves $(i\bmod6,j\bmod6)$. Joining the top and bottom edges of a six-by-six square as well gives a torus. The same normal-form argument applies by reducing each newly periodic coordinate and retaining the other. The curved lines below display the images of grid edges and diagonals. The cylinder picture shows six of its infinitely many rows.

![Triangulated cylinder and torus under the extra period identifications](figures/quotients.svg)

In the address display the reading is $6i+4j\pmod {12}$. Its change along $w=(-1,-1)$ is $-10=2\pmod {12}$. The two additional periods contribute $36$ and $24$, both zero on the dial. Already $2u$ takes $(0,0)$ to $(2,0)$ with reading zero. A reading on its own therefore cannot establish which surface was joined. [Reading and witness](../formal/Widdershins/Tiles.lean)

## One inner vertex, one free value

Start with three disjoint copies, numbered cyclically. Each has three corners, one inner and two outer. Identify the inner end of outgoing spoke $i$ with the inner end of incoming spoke $i+1$. Identify their outer ends as well. The generated equivalence has precisely four classes. All three inner corners are joined successively. The other classes each consist of the outgoing outer corner of one copy and the incoming outer corner of its successor. A map naming the inner class and the three outer indices is invariant on every seam. Each loose corner is joined to the representative bearing its name. This establishes the vertex before any value is assigned to it. [Checked quotient](../formal/Widdershins/Spokes.lean)

For a closed rim on $\mathbb Z/D$, $D>0$, initialize $p_0=0$ and update $p_{i+1}=p_i+k_i$. A consistent incoming label obeys $a_{i+1}=a_i+k_i$. Subtract the equations. $p_i-a_i$ is constant, and its value $h=-a_0$ is unique. Conversely each choice of $h$ supplies $a_i=p_i-h$ and respects the last seam. A measured zero at corner $i$ gives $h=p_i$ and permits calculating every spoke. For $6,4,2$ the successive rim readings are $0,6,10$, then $0$ again.

When two circuits share an equally labelled outer edge $p\to p+k$, each accepts arbitrary choices $h,g$ because both pairs of differences obey the same update. For instance at $p=0,k=6,D=12$, interiors $3,4$ give incoming readings $9,8$ and outgoing readings $3,2$. Match a carried spoke at the *same labelled endpoint* and $p-h=p-g$ forces $h=g$. On the next card assign outer reading zero to the chosen departure and accumulate the printed credits from there. Alice carries the first lap's final wheel reading directly into that zero-labelled endpoint. Thus the incoming readings, and hence the two inner values, agree. [Carried lap and public strategy](../formal/Widdershins/Dial.lean) [Labelling and transfer theorems](../formal/Widdershins/Spokes.lean)

## The harmonic prefix inside the rim

At the $N$th acknowledgement the wheel is home exactly when $s+H_N$ is an integer. For $0\le s<1$ this says $s=c_N=\lceil H_N\rceil-H_N$. The same number, submitted as a credit, makes the **total submitted** integral whatever $s$ was. Exact home on the added acknowledgement tests $s=0$. Request one already supplied that bit and one tick. Dido can reconstruct the entire closing word from her original delivered stream by framing at acknowledgements and tallying ticks.

Remove the opening unit. Every remaining leg starts at the same physical phase as before. The shortened loop has total $\lceil H_N\rceil-1$ and finishes at $s$. Two equal original records give equal shortened records by predicting the close and deleting the first word. Conversely, the shortened records give the original words from request two onward by dropping the close. Prepend one tick and completion, using the last home bit as the opening bit on the enhanced port. At $N=1$ the only shortened instruction is zero. The parser recovers a word boundary at each delivered completion. [Prediction, partition equivalences and restoration](../formal/Widdershins/ClosedHarmonic.lean)

Let $L=\operatorname{lcm}(1,\ldots,N)$ and $D=2L$. Multiplying each partial harmonic sum and its cut by $L$ gives an integer. The right endpoint of each gap is another cut or $1$. Its midpoint multiplied by $2L$ is the sum of the two integer endpoint numerators. Thus the grid represents the boundary and interior of every cell, including the final gap ending at $1$. The earlier classification gives $N$ distinct cuts including zero, $N$ ordinary half-open cells, and $2N$ enhanced types. Every grid point lies in that same partition. This computes the support of the closed sum without enumerating its potentially enormous grid. [General grid theorem](../formal/Widdershins/ClosedGrid.lean)

From $1/3$ none of the positive-index harmonic requests ever finishes home. The closed enhanced record at each horizon admits its open interval between successive cuts, using $1$ at the last right endpoint. Choose, for example, the midpoint between $1/3$ and that upper endpoint. The rival belongs to this horizon. The original infinite schedule eventually separates each *fixed* pair. At $N=3$, $1/4$ and $1/3$ both cross on leg two and give three negative home bits on the shortened loop. The wheel restores the first to $1/4$ and the second to $1/3$. [Never-home proof](../formal/Widdershins/HarmonicHome.lean) · [Closed interval witness](../formal/Widdershins/ClosedHarmonic.lean)

## Summing over the joined labels

Use ordered words as monomial keys. The local table entry at a directed leg is

$$
 V_i(a,k,b)={\bf1}_{b=(a+k)\bmod D}\,x_i^{\lfloor(a+k)/D\rfloor} y_i^{[b=0]}.
$$

Fix the three credits. The product contributes only when the three endpoint labels match cyclically. Each surviving term describes the full ordered tick and home record. Summing gives $\sum_{a,b,c}V_1(a,6,b)V_2(b,4,c)V_3(c,2,a)=\operatorname{tr}(V_1V_2V_3)$. For each initial $a$ the rim recurrence forces exactly one $b,c$. The free inner value $h=-a$ runs over the same twelve legal labellings exactly once. The grid step theorem identifies the quotient and remainder with the completed wheel's tick count and phase, hence the same words occur with the same multiplicities. Lean compares all three lists up to permutation and proves equality of their counts at **every** record. [Kernel tables](../formal/Widdershins/Counting.lean)

On $6,4,2$, the away multiplicities by tick leg are $5,3,1$ and the home multiplicities are $1,1,1$. The rendered polynomial is $x_1(5+y_1)+x_2(3+y_2)+x_3(1+y_3)$. It counts twelve settings when all variables equal one. The exponents retain leg order through their subscripts.

For the pairing calculation, take independent sign vectors $r,s,t$, each with independent symmetric $\pm1$ entries indexed by settings. Expand
$$
\mathbb E[(r^T V_1 s)(s^T V_2 t)(t^T V_3 r)].
$$
A term with indices $i,j;k,l;m,n$ receives the factor $\mathbb E[r_i r_n]\mathbb E[s_j s_k]\mathbb E[t_l t_m]$. Equal indices give one. For distinct indices, flipping just one sign pairs opposite contributions. The remaining sum is $\sum_{i,j,l}(V_1)_{ij}(V_2)_{jl}(V_3)_{li}$. This identity holds coefficient by coefficient with formal monomials. The regression computes the identity second-moment matrix of the uniform twelve-sign law used independently at all three joins, and directly sums all independent sign triples for a smaller non-diagonal matrix example. [Tables, sign sum and regressions](../tests/test_closed_diagrams.py)

## The covered dial

Alice starts at an arbitrary one of twelve marks with the wheel idle. A card is any ordered positive integer triple summing to twelve. Submit one credit at a time in units of $1/12$. Each card causes one return and restores the starting setting. Only the crossing leg can land on zero because the three partial totals are strictly increasing and span exactly twelve. Its leg number and exact-home bit determine all three words. Dido can obtain these facts by counting Alice's acknowledgements and retaining the bit on the ticked leg.

For a triple $(i,j,k)$ the three cut settings in increasing order are $0,k,12-i$. Starting at or above $12-i$ crosses on leg one. Starting in $[k,12-i)$ crosses on leg two. The rest cross on leg three. Equality at a cut gives the positive home bit. Two preselected triples have at most five distinct cuts. Each cut and each open interval after it has a constant joint record, giving at most ten. The pair $(6,4,2),(4,4,4)$ attains ten. There are $\binom{11}{2}=55$ triples and the ordered-pair enumeration groups their $3{,}025$ outcomes as follows.

| Distinct joint records | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed pairs | 3 | 48 | 310 | 864 | 1110 | 600 | 90 |

Use $(6,4,2)$ first. When the tick is on leg two, Dido departs the second card at eight, giving $(8,2,2)$. Otherwise she departs at the marked two, giving $(2,2,8)$. Both branches ask a fresh question of the same setting. Ordinary reports give only three outcomes per lap, hence at most nine histories even with adaptive departure. With home reported, the two-lap decoder has twelve distinct rows. Dido sees only the two wires, parses and compresses the words, and names the setting on second completion. The harness can inspect Alice's phase and cycle count at both boundaries. [Checked strategy and lower bounds](../formal/Widdershins/Dial.lean) · [Three evaluations and exhaustive fixed pairs](../experiments/closed_diagrams.py)

## Pausing the covered lap at a delivery

Start idle at any of the twelve settings. For this experiment Dido supplies $6,4,2$ in twelfths and keeps the ordered wire prefix. Alice alone can inspect the phase, the stage and the unspent credit. At each delivery the trace harness samples the executor before resumption. Its unrolled coordinate $p$ is the credit admitted so far less the outstanding balance. Reading a directed spoke from centre $h$ to rim $p$ gives $a=p-h$ modulo twelve. For the first positive return we display the departure residue $h=0$ on row twelve.

| Delivered prefix | Compatible $(p,h)$ in twelfths | Hand readings in the same row order |
| --- | --- | --- |
| Empty | $(0,h)$ for $h=1,\ldots,12$ | $11,10,\ldots,0$ |
| Away | $(6,h)$ for $h=7,\ldots,12$ | $11,10,9,8,7,6$ |
| Away, tick | $(7,7),(8,8),(9,9),(10,10)$ | $0,0,0,0$ |
| Away, tick, away | $(10,7),(10,8),(10,9)$ | $3,2,1$ |
| Away, tick, away, away | $(12,7),(12,8),(12,9)$ | $5,4,3$ |

At the sound the outstanding balances are $3,2,1,0$. All four executors have delivered a tick and are waiting to resume. Row ten resumes with zero credit, goes to acknowledgement due, then delivers home. Rows seven and nine both give the entire displayed away-ending wire. Consequently any observer with equal public holdings has equal memory on those two histories. The once-per-lap stop can be defined on every play as the prefix ending at its first delivered tick. Its leg and earlier acknowledgements vary across plays. [Delivered-prefix experiment](../experiments/dial_pauses.py) · [Wheel states and observer client](../formal/Clients/DialPauses.lean)

On one lap Alice's $h$ is constant. Varying $h$ at fixed $p$ compares different entries to the experiment. Starting at $(p,h)$, spending $n$ marks takes the rim to $(p+n,h)$. Moving a finger up $n$ rows instead gives $(p,h+n)$ and a hand reading of $(p-h)-n$, all modulo twelve. Along either coordinate the starting vertex recurs exactly when $12\mid n$. The first positive return takes twelve steps. [Unit steps and returns in Lean](../formal/Clients/Coin.lean)

For the continuous display, extend both readings to real turns. The quotient of the unit square by opposite-edge translations is $(\mathbb R/\mathbb Z)^2$. Subtraction descends to a well-defined hand reading on this quotient. Home is the diagonal. The quotient argument and the interpolated surface are the paper construction. The finite prefix and hand claims are checked independently by the wheel and the kernel.

## A coin on the torus

Each trial starts with a heads-up coin. Alice keeps one secret rule throughout. Rim counts traversals of the unordered edge $\{11,0\}$ by $p$, and Hand counts them by $a=p-h$. An odd count flips the final face. Dido receives the usual wheel reports on cards. The coin has no influence on the wheel, and she receives its face only at the end of a walk closed in both coordinates. Selecting the next departure is a choice of card and incurs no step. Every positive card spends twelve marks horizontally and both rules count exactly one crossing. Inductively the same reported history permits the same next departure. After any finite number of laps the two rules still give identical reports and faces at every completed lap boundary. [Wheel correspondence](../formal/Widdershins/Dial.lean) · [Crossings and public observations](../formal/Clients/Coin.lean)

The optional trial gives Dido new moves at a lattice vertex. She can request either unit change of $p$ or either unit change of $h$. Alice executes the request and acknowledges it. A row change is a physical adjustment of the dial, with $a$ advancing by the negative of the change in $h$. The two rules operate on exactly the same motions and deliveries. Only the privately maintained coin differs. In particular, the proof uses no intermediate observation of a flip.

Lift a walk to integer coordinates $P,H$ in units of one mark. Each signed rim crossing changes $\lfloor P/12\rfloor$ by one in the corresponding direction. For the hand the corresponding integer is $\lfloor(P-H)/12\rfloor$. Modulo two, either direction counts once. For a closed walk write its total displacement as $(12m,12n)$. The Rim and Hand products of edge signs are therefore $(-1)^m$ and $(-1)^{m-n}$. Every elementary square gives $+1$ under both rules. Twelve steps right give $-1$ under both, whereas twelve steps up give $+1$ and $-1$. Lean counts the actual unit crossings from every starting vertex and proves the repeated-card statement by induction. The winding formula here gives the paper proof for arbitrary closed walks. [Kernel client](../formal/Clients/Coin.lean) · [Cologne exercise](../SOURCES.md#the-coin-exercise)
