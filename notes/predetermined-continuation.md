# A predetermined arithmetic continuation

Can one public continuation distinguish unknown phases indefinitely, with its choice of requests fixed before any reports arrive? This investigation starts from `43bb4e1d2dbb521f8eaa1a3f1dffc862ee329351`. A wheel at an acknowledged handoff has phase $s\in[0,1)\cap\mathbb Q$. All compared runs disclose the same initial cycle count. Pending credit is zero and there is no outstanding delivery. [Completed-return semantics](ready-after-return.md)

## The mixed-grid witness

| Initial phase (private audit) | First response to $1/2$ and resulting phase | Next response to $1/3$ and resulting phase |
| --- | --- | --- |
| $1/12$ | `complete`, $7/12$ | `complete`, $11/12$ |
| $1/4$ | `complete`, $3/4$ | `tick, complete`, $1/12$ |

The handed-off pair $(\lfloor2s\rfloor,\lfloor3s\rfloor)$ equals $(0,0)$ in both cases. The common first request requires the third-grid reading to become 1 or 2 respectively. The first receipt agrees, so a receiver cannot choose the correct update. The second receipt exposes the collision. Each individual grid theorem guarantees reuse for credits on its own grid. A sixth-grid message would support this mixed request family. [Grid hypothesis](../formal/Widdershins/Grid.lean) · [Two checked executions and impossibility](../formal/Widdershins/CreditSession.lean)

## The public controller

Fix $u_n=1/n$ starting at $n=1$. Dido submits each credit after delivery of the preceding acknowledgement. Her record contains the schedule and the delivered events in order. Counting acknowledgements locates the request. The schedule index generates credits; its initial value is the same for all phases. Dido receives no earlier credit history or reconstructive state. An announced horizon counts completed requests. The driver's private movement steps and its audit of the phase are separate from public deliveries. [Controller](../experiments/predetermined_continuation.py) · [Regressions](../tests/test_predetermined_continuation.py)

## From motion to cumulative counts

Write $H_0=0$ and $H_n=\sum_{j=1}^n1/j$. Let $T_n=\lfloor s+H_n\rfloor$ and $s_n=s+H_n-T_n$. At entry $T_0=0$ and $s_0=s$. For the next credit, the wheel theorem produces a word of $q$ ticks and one completion, with $0\le s_n+1/(n+1)-q<1$. Adding the integer $T_n$ gives $T_{n+1}=T_n+q$ and final phase $s_{n+1}$. Concatenating these actual runs proves existence. The wheel's unique completed outcome at each step proves the formula for every admitted run. The cumulative counts are private cycle differences until their ticks are delivered. Dido recovers them by tallying ticks at each acknowledgement. Conversely, successive differences recover each tick word and its closing acknowledgement. [Session correspondence](../formal/Widdershins/HarmonicSession.lean) · [Exact lifted oracle](../experiments/predetermined_continuation.py)

## A different cut at every request

The cut $c_n=\lceil H_n\rceil-H_n$ is the initial phase which lands exactly home at acknowledgement $n$. The first four are $0,1/2,1/6,11/12$. These positions refer to the **initial** phase. The travelling wheel at request $n$ occupies $s_n$.

Equal cuts at indices $1\le n<m$ would give an integer difference $H_m-H_n$. A singleton block gives $1/(n+1)$ strictly between zero and one. In a longer block let $2^e$ be the largest power of two dividing any denominator. At least one denominator is even. Two with exact exponent $e$ would be $2^e$ times odd numbers with an even multiple in between, contradicting maximality. With common denominator $L$ equal to the least common multiple, exactly this one entry contributes an odd $L/k$. Their sum is odd, and $L$ is even. Multiplication by any odd integer preserves the obstruction. The Lean proof extracts the odd coefficient from the defining divisibility of the LCM and checks uniqueness using the intervening multiple. [Checked interval theorem](../formal/Widdershins/ReciprocalBlock.lean) · [First cuts and finite block checks](../tests/test_predetermined_continuation.py)
