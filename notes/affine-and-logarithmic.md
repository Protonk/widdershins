# Affine traces, averaging and harmonic crossings

## The doubling loop

Give the producer a real $x\ge1$ and two working registers initialized to $y=1,k=0$. While $2y\le x$, replace $(y,k)$ by $(2y,k+1)$. The terminal predicate is $2y>x$, tested by the producer. The executable takes exact rational inputs. [Loop and delivery channels](../experiments/affine_halt.py)

**Bracket.** The invariant $y=2^k\le x$ holds initially and survives each successful guard. Choose an integer $M$ with $2^M>x$, which exists because the powers of 2 are unbounded. The loop cannot take $M$ successful updates. At the first failed guard we therefore have $2^k\le x<2^{k+1}$. Monotonicity of $\log_2$ gives $k=\lfloor\log_2x\rfloor$. The weak comparison in the guard matters at $x=2^j$, where the answer is $j$.

Within a fixed trace every numerical update is affine in the available registers. The tested guard selects a trace. The concrete $k$ returned on each input interval $[2^k,2^{k+1})$ is constant there. Across traces this gives a nonconstant staircase.

Suppose the receiver knows the rules but has no $x$ or timer. One output channel delivers $k$ as data on completion. Another delivers one un-timestamped `halt`. For $x=4,8$ both halt records are identical and the iteration counts required as answers are 2 and 3. A third channel delivers one `step` per accepted update and then `halt`. Its receiver keeps a counter and can recover the return value. In each case the producer performs the same guard tests. A receiver given $x$ as well could run a separate computation. A finite trace with its last report dropped has no external indication of completion.

### Can finite affine traces return the exact logarithm?

**Paper-proof task, with argument.** Take one real input in a positive interval of nonzero length. Assume countably many finite traces, affine initialization of a finite tuple of numerical registers from $x$, and affine numerical updates with coefficients fixed on each trace. Tests may select among instructions. The reported scalar must come from a register (an affine readout can be included as a last instruction). Require termination with the exact value on every input in the interval. No test may inject a new non-affine real value into a register.

Fix a terminating trace. Induction on its instructions expresses every final register as $ax+b$ on the inputs that take that trace, regardless of how disconnected their set is. The function $\log_2x-(ax+b)$ is strictly concave on the whole positive axis. If it vanished at three increasing points, strict concavity between the outer two would make its middle value positive. Thus any one trace is correct on at most two inputs. A countable union of such sets is countable. The interval is uncountable, contradicting exact total output.

The countability and scalar-readout assumptions have content. A primitive giving a separate instruction “return $\log_2 c$” for each real input value $c$ would permit uncountably many traces. Returning a symbolic pair such as `(log2, x)` has a different output type. Countability alone leaves rational-input tasks undecided. Requested finite accuracy, progressively emitted digits, and infinite real representations require their own success and stopping predicates. This is a paper argument. [Status](../STATUS.md)

## One deterministic sequence

Begin with the positive integers $1,2,3,\ldots$. For fixed real $t\ne0$ the analyst reads $z_n=n^{it}=\exp(it\log n)$, with **natural** logarithms. Define $\mathcal A_0(z)_N=z_N$ and $\mathcal A_{k+1}(z)_N=N^{-1}\sum_{n=1}^N\mathcal A_k(z)_n$. Fix $k$ before sending $N$ to infinity.

For a finite probe experiment the analyst supplies $t,k$ and a target $N$. One probe value enters per integer in increasing order. Keep a running sum for each averaging level. On each arrival update the levels from low to high, dividing the current level's sum by the term count to supply the next. A second accumulator takes the weighted sum below. At the requested endpoint the controller delivers the two statistics. The question is how their magnitudes change as the requested endpoint increases. The mathematical limit quantifies over these runs. A finite endpoint delivers an illustration.

For differentiable complex $f$, comparing $f(n)$ with each value on $[n,n+1]$ and integrating gives

$$
\left|\sum_{n=1}^N f(n)-\int_1^N f(u)\,du\right|
\le |f(N)|+\int_1^N|f'(u)|\,du.
$$

Indeed $|f(n)-f(u)|\le\int_n^u|f'(v)|\,dv$ on that unit interval. Sum the bounds for $1\le n<N$ and include the unpaired last sample.

Apply this to $u^{it}$. The derivative has magnitude $|t|/u$ and the integral of the function is $(N^{1+it}-1)/(1+it)$. Division by $N$ gives
$N^{-1}\sum_{n\le N}n^{it}=N^{it}/(1+it)+O_t((1+\log N)/N)$. A sequence tending to zero has means tending to zero, by splitting at a fixed index after which its magnitude is below any chosen $\epsilon$. Starting at $k=0$, average the induction hypothesis once and use the one-step estimate on its leading term. This proves for every fixed $k$ that

$$
\mathcal A_k(z)_N=\frac{N^{it}}{(1+it)^k}+o(1).
$$

The magnitude tends to $(1+t^2)^{-k/2}>0$. Every subsequence of endpoints tending to infinity has that same magnitude limit. One can choose endpoints with a particular phase. Erasing the mode would need a change of statistic, such as an additional mixture of values from differently stopped runs. Its distribution of stops is part of that new procedure.

Schatte’s 1986 analysis of sums includes the corresponding factor $(1+2\pi ir)^{-k}$ at base-$e$ integer frequency $r\ne0$ for the nonzero-mean regime. For independent identically distributed steps of nonzero mean and finite variance, the objects averaged there are the marginal laws at each length. An almost-sure assertion about the time average along a single random trajectory needs a separate theorem. Our starting sequence is deterministic throughout. [Source audit and publication](../SOURCES.md#historical-sources)

### Rational weights

Let $H_0=0$, $H_N=\sum_{n=1}^N1/n$, and $L_N(z)=H_N^{-1}\sum_{n=1}^N z_n/n$. For $f(u)=u^{-1+it}$ the integral is $(N^{it}-1)/(it)$ of magnitude at most $2/|t|$. The derivative has magnitude $\sqrt{1+t^2}/u^2$ with finite integral on $[1,\infty)$. The same comparison therefore bounds the entire numerator by a constant depending only on $t$. Since $H_N\ge\log(N+1)$, we obtain $L_N(z)\to0$ (indeed $O_t(1/H_N)$).

For a finite input list the weights $1/n$, their sum and the normalized weights are rational. An exact generator holds $n$ and a rational accumulator, advances the counter, forms a reciprocal and adds the weight. Input-dependent division is additional equipment for an affine machine. A full ledger would charge integer sizes, gcds, divisions and storage. The transcendental probe belongs to the analyst. An optional `--probe` display illustrates finite values with floating point and supplies no finite decisions. [Rational generator and optional illustration](../experiments/harmonic_reports.py)

### Crossing events

Set $N_j=\min\{N\ge1:H_N\ge j\}$ for integers $j\ge1$. Positivity and divergence give a first crossing of each level. Each increment is at most 1. Exact rational comparisons regenerate the first eight indices

$$1,\quad 4,\quad 11,\quad 31,\quad 83,\quad 227,\quad 616,\quad 1674.$$

To control their phases, put $b_N=H_N-\log N$. The integral of $1/u$ on $[N,N+1]$ is strictly between $1/(N+1)$ and $1/N$. Thus $b_N-b_{N+1}>0$ and $b_N-b_{N+1}<1/N-1/(N+1)$. Also $b_N\ge\log(N+1)-\log N>0$. The decreasing sequence has a limit $\gamma$, and summing the last difference bound to infinity gives $0\le b_N-\gamma\le1/N$. Hence $H_N=\log N+\gamma+O(1/N)$.

Minimality gives $H_{N_j-1}<j\le H_{N_j}$, so $0\le H_{N_j}-j<1/N_j$. The indices tend to infinity since any finite prefix has bounded total. Substitution yields $\log N_j=j-\gamma+O(1/N_j)=j-\gamma+o(1)$. For an integer $r$, $\exp(2\pi irj)=1$, hence

$$
\exp(2\pi ir\log N_j)\ \longrightarrow\ \exp(-2\pi ir\gamma).
$$

The normalized weights cancel every fixed nonzero natural-log Fourier mode. For $t=0$ every sample and both normalized averages equal 1. Sampling at the crossings concentrates the unweighted probe at one natural-log phase modulo 1. Changing the log base changes the phase increment between successive crossings. The integer-frequency cancellation of $j$ above uses the stated base.

## A wheel for the crossings

Initially regard $N_j$ as crossing events detected by a threshold comparison. To *report them by a reciprocal motion*, give a wheel a home at 0, a turnaround at $1/2$, an outgoing/incoming direction, and a completed-return counter $j=0$. Position $p$ is measured along the segment. Define the retained phase $s=p$ outbound and $s=1-p$ inbound. Initialize at home facing outward. The producer counts terms from 1 and supplies **travel credit** $1/n$ for term $n$.

Consume each credit by moving toward the current gate. If it would pass the gate, move exactly to it and retain the unspent credit. Reaching the far gate reverses the direction and arms return. An inward arrival home earns one tick. At that event the wheel increments $j$, records the credit still unspent and faces outward again. Zero credit at home earns no tick. The first credit pays for departure, the full outward half-stroke, reversal and the inward return.

During travel, $j+s$ increases by the distance spent. At reversal the two definitions of $s$ agree. At a return the limiting phase 1 is exchanged for a counter increment and phase 0. Thus after processing term $n$, $j+s=H_n$ with $0\le s<1$. Starting empty, the $j$-th tick belongs to the term $N_j$. The unspent credit at that instant is the overshoot $H_{N_j}-j$. It becomes retained phase by the end of the harmonic term.

`Wheel.spend` collects the receipts during the call and gives control back to its caller only after spending the entire credit. On term 4 the wheel reaches home for the second time with phase 0 and $1/12$ still to spend. It uses that $1/12$ to begin the next outward stroke. When the caller receives the one-entry tuple $(1/12,)$, the wheel has completed two cycles and its phase is already $1/12$. The receipt describes the earlier arrival.

An unindexed listener can count one tick per receipt. For the audit, `wheel_crossings` tags each receipt after the batch with the producer's term index $n$ and completed count $j$. Each harmonic credit is at most 1 and earns at most one return, so the triple $(n,j,\text{overshoot})$ identifies $N_j$. A receiver knowing the generating rule can also calculate $N_j$ autonomously, paying for that second computation. The demonstrated terminal predicate is receipt of the requested number of returns, eight in the example. Divergence and the schedule that finishes each term ensure every requested return occurs. Eight is an experimental horizon for the continuing producer. [Exact wheel](../experiments/harmonic_reports.py) · [Phase and receipt tests](../tests/test_foundation.py)
