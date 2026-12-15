# Metric time

- **Covers:** the simple temporal problem and its shortest-path closure, negative cycles
  as the only obstacle to a solution, the closure as the minimal network, the one-edge
  update, Allen relations read off endpoint bounds, and sums and overlaps of durations.
- **Not here:** the relation algebras the endpoint reading narrows →
  [Qualitative constraint networks](qualitative-networks.md); calendar terms and their
  epoch offsets → [stp.md](https://github.com/vaelii/vaelii/blob/main/docs/stp.md#calendar-moments).
- **Assumes:** [Quantities and units](../../textbook/quantities.md),
  [Durations](../../textbook/durations.md), [Time](../../textbook/time.md),
  [Qualitative constraint networks](qualitative-networks.md).

Allen's algebra can say that a meeting ended before the next began, and cannot say by how
much. A simple temporal problem bounds the numeric gap between two instants. Its
constraints are intervals of the reals, composition is addition, and tightening takes a
minimum, so path consistency becomes a shortest-path computation. Unlike the qualitative
calculi of the previous unit, this problem has a polynomial algorithm that is complete and
that computes the minimal network.

## Definitions

**Definition 9.1 (simple temporal problem).** A *simple temporal problem* (STP) is a
finite set T of time points and, for some ordered pairs (p, q), a constraint
lo ≤ t(q) − t(p) ≤ hi with lo ≤ hi, where lo may be −∞ and hi may be +∞. A *solution*
is a map t : T → ℝ satisfying every constraint. The STP is *consistent* when it has one.

**Definition 9.2 (distance graph).** The *distance graph* of an STP has an edge p → q of
weight hi and an edge q → p of weight −lo for each constraint, with infinite weights
omitted. The *distance* d(p, q) is the least weight of a path from p to q, or +∞ when no
path exists.

**Definition 9.3 (minimal network).** The *minimal network* of a consistent STP assigns
each pair (p, q) the set of values t(q) − t(p) takes over all solutions t.

**Definition 9.4 (endpoint signature).** For intervals A = [a⁻, a⁺] and B = [b⁻, b⁺] with
a⁻ < a⁺ and b⁻ < b⁺, the *signature* of the pair is the vector of signs of a⁻ − b⁻,
a⁻ − b⁺, a⁺ − b⁻ and a⁺ − b⁺.

**Definition 9.5 (endpoint reading).** Suppose each of the four differences of Definition
9.4 has a bound. The *endpoint reading* R_E(A, B) is the set of Allen relations r whose
signature demands, for each difference, a sign that difference's bound allows.

**Definition 9.6 (interval sum and overlap).** The sum of bounded quantities is
[a, b] + [c, d] = [a + c, b + d]. The *overlap* of intervals A and B is
max(0, min(a⁺, b⁺) − max(a⁻, b⁻)).

## Propositions

**Proposition 9.1 (consistency is the absence of a negative cycle).** An STP is consistent
if and only if its distance graph has no cycle of negative weight.

*Proof.* Each edge p → q of weight w states t(q) − t(p) ≤ w. Summed round a cycle, the left
sides cancel to 0, so a solution makes every cycle weigh at least 0. Conversely, add a
source s with an edge of weight 0 to every point. With no negative cycle, the distance
δ(v) from s is finite for every point, and the triangle inequality δ(q) ≤ δ(p) + w holds
on every edge. So t = δ satisfies every constraint. ∎

**Proposition 9.2 (the closure bounds every solution).** In a consistent STP, every
solution satisfies −d(q, p) ≤ t(q) − t(p) ≤ d(p, q).

*Proof.* Summing the edge inequalities along a path from p to q gives t(q) − t(p) ≤ its
weight, and the least such weight is d(p, q). The lower bound is the same argument for
the paths from q to p. ∎

**Proposition 9.3 (the closure is the minimal network).** In a consistent STP, the minimal
network on (p, q) is the interval from −d(q, p) to d(p, q).

*Proof.* Proposition 9.2 gives one inclusion. For the other, take v in the interval and add
the constraint t(q) − t(p) = v, which adds an edge p → q of weight v and an edge q → p of
weight −v. A negative cycle would pass through a new edge. A simple cycle through p → q
alone weighs at least v + d(q, p) ≥ 0. A simple cycle through q → p alone weighs at least
d(p, q) − v ≥ 0. A simple cycle through both is the pair itself, of weight 0. By
Proposition 9.1 the extended STP has a solution, and that solution puts v on the pair. ∎

All-pairs shortest paths therefore decides consistency and computes the minimal network,
in O(n³) time for n points with the Floyd–Warshall algorithm. One STP constraint allows a
single interval of gaps, so an STP cannot state y ≠ z. That disjunction is what
Proposition 8.5 needs, and the STP has no counterpart of that gap.

**Proposition 9.4 (one relaxation round per edge).** Let D be the distance matrix of a
consistent STP, and add an edge p → q of weight w. The extended graph has a negative cycle
if and only if w + D(q, p) < 0. Otherwise its distance matrix is

  D′(i, j) = min(D(i, j), D(i, p) + w + D(q, j)).

*Proof.* The original graph has no negative cycle, so a negative cycle uses the new edge.
A closed walk through the new edge splits into closed walks that use it once, and each of
those weighs at least w + D(q, p). A least path from q to p closes the new edge into a
cycle of exactly that weight, which proves the first claim. A least path from i to j either avoids the new edge or uses it. If it uses it twice,
the part between the two uses is a cycle through the edge of weight at least 0, and cutting
it out does not increase the weight. So some least path uses the edge at most once, and
its weight is one of the two terms. ∎

Adding k edges this way costs O(k·n²) against O(n³) for a fresh closure. Widening or
removing a constraint has no such update, because D does not record which constraint each
distance came from.

**Proposition 9.5 (signatures name the relations).** The thirteen Allen relations have
thirteen distinct signatures, and the signature of a layout determines its relation.

*Proof sketch.* A relation between proper intervals is defined by the order of the four
endpoints. Given a⁻ < a⁺ and b⁻ < b⁺, that order is fixed by the four comparisons of
Definition 9.4. Thirteen orders of the four points are consistent with the two fixed
comparisons, one for each relation. ∎

**Proposition 9.6 (the endpoint reading is sound, and not sharp).** Let the bounds of
Definition 9.5 be the closure's. Every relation some solution realizes lies in R_E(A, B).
The reverse inclusion can fail.

*Proof.* A solution realizing r satisfies each of r's four orderings, and by Proposition
9.2 each difference lies within its bound, so r survives. For the failure, let A and B
each last exactly 10, and let b⁻ − a⁻ lie in [−5, 5]. Then a⁺ − b⁺ = a⁻ − b⁻ in every
solution, so the first and fourth signs agree, and the solutions realize only `overlaps`,
`equal` and `overlapped-by`. Read independently, the first and fourth signs range over
<, = and >, and the middle two are fixed at < and >. R_E holds the nine relations with
those middle signs. ∎

The four bounds are each tight by Proposition 9.3, but tight one at a time. R_E misses the
link a⁺ − b⁺ = a⁻ − b⁻, which no single bound records.

**Proposition 9.7 (sums and overlaps).** For independent lengths ℓᵢ ∈ [loᵢ, hiᵢ], the
possible sums are exactly [Σ loᵢ, Σ hiᵢ]. The overlap of A and B is 0 when they are
disjoint, |A| when A lies within B, and |B| when B lies within A. Otherwise it lies in
[0, min(|A|, |B|)]. Over endpoint gaps, min(x, y) − max(p, q) equals
min(x − p, x − q, y − p, y − q), so bounds on the four gaps bound the overlap.

*Proof.* The sum is continuous on a product of intervals and takes its extremes at the
corners. The overlap cases follow from Definition 9.6. For the identity,
min(x, y) − max(p, q) = min(x, y) + min(−p, −q), and a sum of minima is the minimum of the
pairwise sums. Each argument enters monotonically, so lower and upper bounds carry
through, and clamping at 0 is monotone. ∎

## What the engine computes

- **A network is a map of gap bounds, and narrowing intersects.** A stated
  `(temporalDistance P Q M)` contributes M's bounds, and two constraints on one pair
  intersect, so the network is a function of the constraint set
  ([stp.md](https://github.com/vaelii/vaelii/blob/main/docs/stp.md#the-network-and-the-closure);
  `stp_test/intersection-is-order-independent`).
- **The closure is Floyd–Warshall, and a negative cycle is the contradiction.** The
  settle of the write that closes the cycle stores one `(contradicts …)` naming the
  cycle's facts, and the violations ledger receives one entry naming it. A read files
  nothing. While the network is unsatisfiable no metric goal is answered, a stated one
  included
  ([stp.md](https://github.com/vaelii/vaelii/blob/main/docs/stp.md#an-unsatisfiable-network-is-a-stored-contradiction);
  `stp_test/a-negative-cycle-is-the-contradiction`,
  `stp_test/an-inconsistent-network-answers-nothing-and-is-reported`).
- **A goal binds the closure, or checks containment.** An open measure binds the tightest
  bound, and a ground one is entailed when the bound lies inside it. A half-bounded gap
  has no answer, because no measure term denotes one
  ([stp.md](https://github.com/vaelii/vaelii/blob/main/docs/stp.md#bind-or-check);
  `stp_test/the-derived-bound-is-the-tightest-one-entailed`).
- **Arriving constraints use Proposition 9.4.** A tightening is relaxed into the held
  closure, and a widening pays the whole pass. The result equals a single pass in every
  order (`stp_test/an-arriving-constraint-is-relaxed-into-the-answer-already-held`, and a
  property test over permuted generated networks in `stp_incremental_test`).
- **Bounds are compared to a tolerance.** Each magnitude is snapped to a grid on the way
  in, and the negative-cycle test reads to `provers/*quantity-tolerance*`. A negative cycle
  whose weight lies within the tolerance of 0 is not reported, though Proposition 9.1 over
  the reals makes it a contradiction
  ([stp.md](https://github.com/vaelii/vaelii/blob/main/docs/stp.md#both-verdicts-are-read-to-the-tolerance);
  `stp_test/noise-a-chain-accumulates-does-not-close-a-cycle`).
- **Magnitudes normalize to the dimension's base unit.** Constraints in minutes and
  hours compose. A pair of constraints whose dimensions differ and which share an instant
  or a calendar moment is a region. The settle defeats the weaker fact and builds the
  metric network from the facts left believed. An equal-strength pair is a dilemma
  ([stp.md](https://github.com/vaelii/vaelii/blob/main/docs/stp.md#constraints-are-measures);
  `stp_test/a-mixed-dimension-pair-is-defeated-and-the-entailed-interval-relation-stays`,
  `stp_test/a-mixed-dimension-pair-is-a-dilemma-and-empties-the-interval-network`).
- **`startOf` and `endOf` feed the endpoint reading to the interval network.** The reading
  is the R_E of Definition 9.5, sound and not sharp, and it runs from metric to
  qualitative only ([stp.md](https://github.com/vaelii/vaelii/blob/main/docs/stp.md#the-bridge-startof-and-endof);
  `stp_test/the-endpoint-signatures-match-the-relation-definitions`,
  `stp_test/an-interval-goal-is-answered-off-the-measures-alone`). A stated Allen relation
  bounds no gap.
- **`totalDuration` sums bounds, and `overlapDuration` reads the relation class.** The
  overlap bound of Proposition 9.7 comes from the possible relations and the stored
  lengths, and is intersected with the bound the four endpoint gaps give
  ([duration.md](https://github.com/vaelii/vaelii/blob/main/docs/duration.md);
  `duration_test/the-overlap-is-read-off-the-possible-relations`,
  `duration_test/a-metric-network-turns-an-indefinite-overlap-into-a-figure`).

## Worked example

The session opens the starter KB, which holds the unit table, so answers come back in
seconds.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :metric-time :allen :duration))

;; Binding: a stated gap in minutes reads back in the base unit.
(run! #(v/assert kb % 'CxTrip {:strength :monotonic})
      '[(temporalDistance Depart Arrive (QuantityFn 90 Minute))])
(v/query kb '(temporalDistance Depart Arrive ?m) 'CxTrip)
;=> ({?m (QuantityFn 5400 Second)})

;; Composition adds bounds, in both directions.
(run! #(v/assert kb % 'CxLegs {:strength :monotonic})
      '[(temporalDistance Pp Qq (QuantityIntervalFn 10 20 Minute))
        (temporalDistance Qq Rr (QuantityIntervalFn 5 10 Minute))])
(v/query kb '(temporalDistance Pp Rr ?m) 'CxLegs)
;=> ({?m (QuantityIntervalFn 900 1800 Second)})
(v/query kb '(temporalDistance Rr Pp ?m) 'CxLegs)
;=> ({?m (QuantityIntervalFn -1800 -900 Second)})

;; A third constraint narrows every pair to the minimal network.
(run! #(v/assert kb % 'CxLegs {:strength :monotonic})
      '[(temporalDistance Pp Rr (QuantityIntervalFn 0 20 Minute))])
[(v/query kb '(temporalDistance Pp Qq ?m) 'CxLegs)
 (v/query kb '(temporalDistance Qq Rr ?m) 'CxLegs)
 (v/query kb '(temporalDistance Pp Rr ?m) 'CxLegs)]
;=> [({?m (QuantityIntervalFn 600 900 Second)}) ({?m (QuantityIntervalFn 300 600 Second)}) ({?m (QuantityIntervalFn 900 1200 Second)})]

;; A check is containment of the derived bound.
[(v/ask? kb '(temporalDistance Pp Qq (QuantityIntervalFn 10 20 Minute)) 'CxLegs)
 (v/ask? kb '(temporalDistance Pp Qq (QuantityIntervalFn 10 15 Minute)) 'CxLegs)
 (v/ask? kb '(temporalDistance Pp Qq (QuantityIntervalFn 11 15 Minute)) 'CxLegs)]
;=> [true true false]

;; The endpoint reading: sharp here, not sharp below.
(run! #(v/assert kb % 'CxMeet {:strength :monotonic})
      '[(startOf Standup StandupStart) (endOf Standup StandupEnd)
        (startOf Review ReviewStart) (endOf Review ReviewEnd)
        (temporalDistance StandupStart StandupEnd (QuantityFn 15 Minute))
        (temporalDistance StandupEnd ReviewStart (QuantityFn 1 Hour))
        (temporalDistance ReviewStart ReviewEnd (QuantityFn 30 Minute))
        (length Standup (QuantityFn 15 Minute)) (length Review (QuantityFn 30 Minute))])
[(v/possible-relations kb :allen 'CxMeet 'Standup 'Review)
 (v/ask? kb '(before Standup Review) 'CxMeet)]
;=> [#{:before} true]
(run! #(v/assert kb % 'CxSlide {:strength :monotonic})
      '[(startOf Talk TalkStart) (endOf Talk TalkEnd)
        (startOf Demo DemoStart) (endOf Demo DemoEnd)
        (temporalDistance TalkStart TalkEnd (QuantityFn 10 Minute))
        (temporalDistance DemoStart DemoEnd (QuantityFn 10 Minute))
        (temporalDistance TalkStart DemoStart (QuantityIntervalFn -5 5 Minute))])
(v/possible-relations kb :allen 'CxSlide 'Talk 'Demo)
;=> #{:contains :during :overlaps :starts :overlapped-by :equal :finished-by :started-by :finishes}
(v/query kb '(temporalDistance TalkEnd DemoEnd ?m) 'CxSlide)
;=> ({?m (QuantityIntervalFn -300 300 Second)})

;; Sums and overlaps of durations.
(v/query kb '(totalDuration (list Standup Review) ?d) 'CxMeet)
;=> ({?d (QuantityFn 2700 Second)})
(v/ask? kb '(totalDuration (list Standup Review) (QuantityFn 45 Minute)) 'CxMeet)
;=> true
(v/query kb '(overlapDuration Standup Review ?d) 'CxMeet)
;=> ({?d (QuantityFn 0 Second)})
(run! #(v/assert kb % 'CxLap {:strength :monotonic})
      '[(length Lecture (QuantityFn 2 Hour)) (length Quiz (QuantityFn 30 Minute))])
(v/query kb '(overlapDuration Lecture Quiz ?d) 'CxLap)
;=> ({?d (QuantityIntervalFn 0 1800 Second)})
(run! #(v/assert kb % 'CxLapFixed {:strength :monotonic})
      '[(length Lecture (QuantityFn 2 Hour)) (length Quiz (QuantityFn 30 Minute))
        (startOf Lecture LectureStart) (endOf Lecture LectureEnd)
        (startOf Quiz QuizStart) (endOf Quiz QuizEnd)
        (temporalDistance LectureStart LectureEnd (QuantityFn 2 Hour))
        (temporalDistance QuizStart QuizEnd (QuantityFn 30 Minute))
        (temporalDistance LectureStart QuizStart (QuantityFn 105 Minute))])
[(v/possible-relations kb :allen 'CxLapFixed 'Lecture 'Quiz)
 (v/query kb '(overlapDuration Lecture Quiz ?d) 'CxLapFixed)]
;=> [#{:overlaps} ({?d (QuantityFn 900 Second)})]
```

The `CxLegs` figures follow from the distance graph. P → R takes at most 20 minutes and
Q → R at least 5, so P → Q takes at most 15. The two legs take at least 15 minutes
together, so P → R takes at least 15. The check accepts any stated range that contains the derived bound, and the range
[11, 15] minutes does not contain [10, 15].

`CxSlide` is the example of Proposition 9.6. The closure bounds the gap between the two
ends by 5 minutes either way, and records no link between that gap and the gap between
the two starts.

In `CxLap` no relation between Lecture and Quiz is known, so the overlap is between 0
and the shorter length. In `CxLapFixed` the Quiz starts 105 minutes into a 120-minute
Lecture, and the four endpoint gaps bound the overlap to 15 minutes.

## Exercises

### On paper

**9.1.** Draw the distance graph of the `CxLegs` network after the third constraint, in
minutes, and compute d for every ordered pair. Check the minimal network against the
session.

**9.2.** In minutes, let t(B) − t(A) = 10, t(C) − t(B) = 10 and t(C) − t(A) = 15. Find a
negative cycle in the distance graph and give its weight.

**9.3.** Show directly that the set of values t(q) − t(p) over the solutions of an STP is
convex, without Proposition 9.3.

**9.4.** The network of Proposition 8.5 without y ≠ z is an STP, with x ≤ y written as
0 ≤ t(y) − t(x). Compute its minimal network on (x, w), and explain why the answer differs
from C*(x, w) in Proposition 8.5.

**9.5.** Talk and Demo each last 10 minutes, and Demo starts between 5 and 15 minutes
after Talk starts. Compute R_E(Talk, Demo), and decide whether each relation in it is
realized by a solution.

**9.6.** A Lecture lasts 120 minutes, a Quiz lasts 30, and the Quiz starts between 100
and 110 minutes after the Lecture starts. Bound the overlap with the identity of
Proposition 9.7, and give the qualitative bound the relation class gives on its own.

### At the REPL

**9.7.** Assert the network of exercise 9.2 with `temporalDistance` over the starter KB.
Ask whether the stated constraint between A and B holds, then read the context's entry in
the violations ledger.

**9.8.** Assert the network of exercise 9.5 and read `possible-relations`.

**9.9.** Assert the network of exercise 9.6, with the two lengths, and ask for
`overlapDuration`.
