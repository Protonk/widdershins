# Three points and a carried comparison

$$
\text{one point: free}\quad\longrightarrow\quad
\text{two points: cylindrical}\quad\longrightarrow\quad
\text{three points: toroidal}.
$$

These are proposed organizations of motion and retained comparisons. Their content depends on which acts and comparisons the participants can perform. A classification of arbitrary configuration spaces would need quite different hypotheses.

## What the points can compare

**One point.** Supply one unmarked station with the ability to recognize self-incidence. Supply neither a heading nor an external frame. In a homogeneous ambient space any translation of the entire experiment preserves that sole relation. A participant asked whether it has moved relative to an outside peg lacks both the peg and a measurement. A recorded departure from a retained mark would already change the holdings. “Free” asks which motions these scant relations can expose.

**Two points.** Distinct labels $A,B$ and their retained separation supply an ordered axis in a Euclidean spatial control. Moving the second endpoint relative to an independently retained direction can change the axis. Turning a carried object about the fixed axis can leave both endpoints where they were. The ordered pair can be used to aim along $AB$. Measuring azimuth about it needs a transverse reference, a choice of zero and an orientation. The separation by itself also has the same value on differently directed axes. “Cylindrical” names the question about axial and angular comparisons.

**Three points.** Let each station have a register for a carried reference. For a direct route $i\to j$ prescribe a transport $T_{ij}$ between its allowed register values. To compare a direct $A\to C$ with $A\to B\to C$, send the same admissible $v$ by each route and compare $T_{AC}(v)$ with $T_{BC}(T_{AB}(v))$ using the receiving station’s equality test. This is a testable rule once the transports, initial register and equality test are given. Returning the station label to $A$ leaves another test, whether the final register can serve the same promised use. For example, on a bit register let every edge copy except $B\to C$, which toggles. The two routes to $C$ disagree and a circuit can return the station with its bit flipped.

The central meta-point is a **research obligation**. Which local comparisons construct a reference, what relation certifies it at other stations, and who can reuse it? A proof of existence in a completed diagram does not put a handle in anyone’s register. Depending on the transports, the fixed set could be all positions, a locus, several local answers, or empty. A stage-dependent role is a possible outcome.

The three-point proposal still owes its cyclic variables and their joining law. A torus would require two independent periodic identifications and a rule for transport that respects both. A twist on return can change how the ends join. Even consistent pairwise comparisons in local charts need an extension argument before one may work in a common plane. The following experiment **assumes** such a plane for its entire duration.

## A planar similarity control

Use an oriented Euclidean plane identified with $\mathbb C$ in one fixed chart. Label three noncollinear stations $A,B,C$. An allowed comparison takes an ordered pair $(u,v)$ to $(s,t)$, with distinct entries in each, by

$$
F(z)=s+q(z-u),\qquad q=\frac{t-s}{v-u}.
$$

This is the unique direct similarity with those two images. Its length factor is $|q|$ and its angle is $\arg q$. Each comparison can rescale the carried segment. The formula uses two point incidences and prescribes no centre.

Apply the rule to $(A,B)\to(B,C)$, $(B,C)\to(C,A)$ and $(C,A)\to(A,B)$, obtaining $F_A,F_B,F_C$. The composite fixes $A$ and $B$ because the two labels travel through successive ordered pairs and come back. A map $z\mapsto qz+t$ fixing two distinct values has $q=1$ by subtraction, and then $t=0$. Thus $F_CF_BF_A=\mathrm{id}$ on the entire plane. In particular the indirect comparison $F_BF_A$ agrees with the direct inverse $F_C^{-1}$ on every carried point. Whole-circuit return alone selects every point as fixed.

Each *local* map has $q\ne1$, since successive sides of a noncollinear triangle have different directions. For $F(z)=qz+t$ its unique fixed point is $t/(1-q)$. Certify a proposed reference by substituting it into its own map. Retain the map label with the solution when subsequent operations distinguish the three.

Noncollinearity has a job here. At the collinear stations $0,1,2$, the first comparison is translation by 1 and has no fixed point.

### Equilateral agreement

Put $u=B-A$, $v=C-B$, $w=A-C$. Here $u+v+w=0$ and all three lengths are equal. Write $q=v/u$. Then $|q|=|1+q|=1$, so $q+\bar q=-1$ and $q^2+q+1=0$. It follows that $w/u=-1-q=q^2$ and $q^3=1$. The first map takes $A$ to $B$, $B$ to $C$, and $C$ to $C+qv=C+w=A$. Uniqueness on an ordered pair now makes all three maps coincide. Their common map permutes $A,B,C$ and therefore fixes their barycentre $G=(A+B+C)/3$. Since $q\ne1$, $G$ is its unique fixed point. Its distances to the vertices agree because the map cycles them isometrically. This identifies the usual equilateral centre *after* constructing the maps. The identity composite still fixes every point.

### Three different exact references

In this particular rule, even two local fixed points can coincide only for an equilateral triangle. For instance, $F_A$ and $F_B$ already agree at $B$, which each sends to $C$. A common fixed point would be distinct from $B$ and give a second agreement, forcing the maps to coincide. The common map would send $A\to B\to C\to A$. Its scale cubed would be 1, so it would preserve lengths and all three sides would be equal. Cycling the labels proves the other two cases. Thus for every nonequilateral noncollinear triangle there are three distinct exact answers to the three local questions.

Take $A=(0,0), B=(1,0), C=(0,1)$. Substitution gives

$$
\begin{aligned}
F_A(x,y)&=(1-x-y,\ x-y),\\
F_B(x,y)&=((1-x-y)/2,\ (1+x-y)/2),\\
F_C(x,y)&=(1-y,\ x).
\end{aligned}
$$

Solving the local fixed-point equations gives $(2/5,1/5)$, $(1/5,2/5)$ and $(1/2,1/2)$ in that order. For example, $F_A$ requires $x=2y$ and $2x+y=1$. The first two scales are $\sqrt2$ and $1/\sqrt2$. All three coefficients and the full composite can be tested by exact arithmetic. In this example “smeared” has a candidate meaning. Three individually exact central references split apart while whole-circuit return survives. It would be a separate question whether other continuation rules produce a locus or another common point. [Implementation](../experiments/triangle_continuation.py) · [Exact map and reflection tests](../tests/test_foundation.py)

## When the first report suffices

A coordinate-rich receiver handed all three labelled positions needs zero deliveries. To test acquisition through continuation, give the receiver only $A,B$ in the fixed oriented chart, the comparison rules, and the promise that $C$ is noncollinear. Give the surveying producer access to all three stations. On traversing the first comparison it sights the transported directed segment and reports its two components $d=F_A(B)-F_A(A)$ in that chart. This is a measurement. The next two comparisons can be traversed in order regardless of when the receiver stops.

Since $F_A(A)=B$ and $F_A(B)=C$, the receiver recovers $C=B+d$ on report 1. From the three labelled coordinates it constructs all three maps and stores the three fixed points with their map labels. It can now park a marker at a requested local fixed point, or decide whether one reference will be fixed throughout. Substitution certifies the chosen operation. At report 0 take $A=0,B=1$ and $C=i$ or $-i$. The holdings agree. All three fixed points in the second history are conjugates of those in the first and each differs from its partner. The reports $-1+i$ and $-1-i$ distinguish them. Thus report 1 is the first sufficient prefix for this protocol. A terminal predicate here is the ability to return the three certified handles. The arrival of the last circuit label is a different predicate. [Executable recovery](../experiments/triangle_continuation.py)

## The same centre, opposite next acts

Use a fixed oriented plane and the ordered coordinates
$A=(1,0)$, $B=(-1/2,\sqrt3/2)$, $C=(-1/2,-\sqrt3/2)$. Reflect the labelled triangle in the line through $A$ and the recovered centre $G$. The line is the $x$-axis. Each label stays on its own moving point. The observer, chart and counterclockwise sense stay fixed. Reflection reverses signed area. A planar rotation preserves its sign, retracing a route reverses the order of travel, and a passive chart change also transforms the comparison frame.

The handoff receiver is given just the three labelled pairwise distances (stored as their squares, an exact encoding of nonnegative lengths) and the central reference. It retains that record and can accept the centre. It is then asked which named vertex is next counterclockwise from $A$ around $G$.

| Legal configuration | $(AB^2,BC^2,CA^2;G)$ | Required label | Extra sighting |
| --- | --- | --- | --- |
| Original | $(3,3,3;(0,0))$ | $B$ | $B$ is left of the directed ray $GA$ |
| Reflected | $(3,3,3;(0,0))$ | $C$ | $B$ is right of the directed ray $GA$ |

The central-reference predicate holds at handoff in both histories. The naming predicate fails on their shared record. At the receiver’s request a surveyor with access to the labelled marks and the retained orientation reads the sign of $\det(A-G,B-G)$. One additional bit repairs this two-configuration ambiguity. The tests use $x+v\,i\sqrt3$ with rational $x,v$ and compute both signs exactly. This experiment concerns sufficiency for a named next act. Intrinsic side lengths are preserved under rigid rotation as well. [Witness and one-bit decoder](../experiments/triangle_continuation.py)

### Optional equipment

The perpendicular bisectors of the sides of a noncollinear triangle meet at one centre. Set a compass there and draw the rim through the first vertex. The other two lie at the same radius, so the rim passes through them as well. Keeping the three labelled marks preserves the incidences and chord lengths. Erasing the marks leaves only the centre and radius. A disk may contain all three vertices strictly inside its rim. A positive sense and a distinguished zero on the rim need explicit retention. Discarding the triangle after drawing the rim can erase exactly the label distinction in the table.

For a spatial variant embed the last drawing in the $xy$-plane. A half-turn in space about $GA$ takes the marks to the displayed reflected positions. If labels ride the marks, the observer is held on the positive-$z$ side, and the comparison normal stays $+z$, the same next-label reversal is measured. A material normal carried with the marks would end at $-z$. Comparing with that transported normal gives a different question. The planar control and its spatial embedding leave the general toroidal construction open.
