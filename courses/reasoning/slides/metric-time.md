# Metric time

These slides summarize [the unit](../metric-time.md).

## The question

- Allen's algebra can say that a meeting ended before the next began, and cannot say by how much.
- A simple temporal problem bounds the numeric gap between two instants.
- Composition is addition and tightening takes a minimum, so path consistency becomes a shortest-path computation.
- The simple temporal problem has a complete polynomial algorithm that computes the minimal network.

## The simple temporal problem (Definitions 9.1–9.3)

- An STP bounds pairs of time points by constraints lo ≤ t(q) − t(p) ≤ hi.
- A solution is a map t : T → ℝ satisfying every constraint.
- A constraint gives edges p → q of weight hi and q → p of weight −lo.
- The distance d(p, q) is the least weight of a path from p to q.
- The minimal network gives each pair (p, q) the values t(q) − t(p) takes over all solutions.

## Endpoints, sums and overlaps (Definitions 9.4–9.6)

- The signature of intervals A and B is the vector of signs of the four endpoint differences.
- The endpoint reading R_E(A, B) keeps each Allen relation whose four signs the four bounds allow.
- The sum of bounded quantities is [a, b] + [c, d] = [a + c, b + d].
- The overlap of A and B is max(0, min(a⁺, b⁺) − max(a⁻, b⁻)).

## Consistency (Proposition 9.1)

- Proposition 9.1: an STP is consistent exactly when its distance graph has no cycle of negative weight.
- Proof, forward: the edge inequalities summed round a cycle give 0 ≤ the cycle's weight.
- Proof, converse: with no negative cycle, a source s joined to every point by weight 0 gives finite distances δ.
- The distances satisfy δ(q) ≤ δ(p) + w on every edge, so t = δ is a solution.

## The closure is the minimal network (Propositions 9.2, 9.3)

- Proposition 9.2: every solution satisfies −d(q, p) ≤ t(q) − t(p) ≤ d(p, q).
- Proof: summing the edge inequalities along a path from p to q bounds t(q) − t(p) by its weight.
- Proposition 9.3: the minimal network on (p, q) is the interval from −d(q, p) to d(p, q).
- Proof idea: adding t(q) − t(p) = v for v in the interval creates no negative cycle.
- All-pairs shortest paths therefore decides consistency and the minimal network in O(n³) time.

## One relaxation round per edge (Proposition 9.4)

- Proposition 9.4: an edge p → q weighing w closes a negative cycle iff w + D(q, p) < 0.
- Otherwise the new distances are D′(i, j) = min(D(i, j), D(i, p) + w + D(q, j)).
- Proof idea: some least path uses the new edge at most once, since a repeat encloses a nonnegative cycle.
- Adding k edges this way costs O(k·n²) against O(n³) for a fresh closure.
- Widening or removing a constraint has no such update, because D does not record which constraint each distance came from.

## Allen relations off endpoint bounds (Propositions 9.5, 9.6)

- Proposition 9.5: the thirteen Allen relations have thirteen distinct signatures.
- Proof idea: with a⁻ < a⁺ and b⁻ < b⁺ given, the four comparisons fix the endpoint order.
- Proposition 9.6: every relation some solution realizes lies in R_E(A, B), and the reverse inclusion can fail.
- Proof of the failure: two 10-unit intervals whose starts differ by at most 5 realize three relations.
- R_E holds nine relations there, since R_E reads the first and fourth signs independently.

## Sums and overlaps (Proposition 9.7)

- Proposition 9.7: independent lengths ℓᵢ ∈ [loᵢ, hiᵢ] have exactly the possible sums [Σ loᵢ, Σ hiᵢ].
- The overlap of A and B is 0 when the two are disjoint, and |A| when A lies within B.
- Otherwise the overlap lies in [0, min(|A|, |B|)].
- Over gaps, min(x, y) − max(p, q) equals min(x − p, x − q, y − p, y − q).
- Proof idea: a sum takes its extremes at the corners, and each gap enters the identity monotonically.

## Composition and the minimal network, in a session

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :metric-time))
(run! #(v/assert kb % 'CxLegs {:strength :monotonic})
      '[(temporalDistance Pp Qq (QuantityIntervalFn 10 20 Minute))
        (temporalDistance Qq Rr (QuantityIntervalFn 5 10 Minute))])
(v/query kb '(temporalDistance Pp Rr ?m) 'CxLegs)
;=> ({?m (QuantityIntervalFn 900 1800 Second)})
(run! #(v/assert kb % 'CxLegs {:strength :monotonic})
      '[(temporalDistance Pp Rr (QuantityIntervalFn 0 20 Minute))])
(v/query kb '(temporalDistance Pp Qq ?m) 'CxLegs)
;=> ({?m (QuantityIntervalFn 600 900 Second)})
```

- Composition adds the bounds, and magnitudes normalize to the base unit, the second.
- The third constraint narrows Pp to Qq to [10, 15] minutes, the minimal network's interval.

## The endpoint reading is not sharp, in a session

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :metric-time :allen))
(run! #(v/assert kb % 'CxSlide {:strength :monotonic})
    '[(startOf Talk TalkStart) (endOf Talk TalkEnd)
      (startOf Demo DemoStart) (endOf Demo DemoEnd)
      (temporalDistance TalkStart TalkEnd (QuantityFn 10 Minute))
      (temporalDistance DemoStart DemoEnd (QuantityFn 10 Minute))
      (temporalDistance TalkStart DemoStart (QuantityIntervalFn -5 5 Minute))])
(v/possible-relations kb :allen 'CxSlide 'Talk 'Demo)
;=> #{:contains :during :overlaps :starts :overlapped-by :equal :finished-by
;     :started-by :finishes}
```

- Each of the four gap bounds is tight, and no single bound records a⁺ − b⁺ = a⁻ − b⁻.
- The reading keeps nine relations, and the solutions realize three, as Proposition 9.6 states.

## Overlaps and sums of durations, in a session

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :metric-time :duration))
(run! #(v/assert kb % 'CxLap {:strength :monotonic})
      '[(length Lecture (QuantityFn 2 Hour))
        (length Quiz (QuantityFn 30 Minute))])
(v/query kb '(overlapDuration Lecture Quiz ?d) 'CxLap)
;=> ({?d (QuantityIntervalFn 0 1800 Second)})
(run! #(v/assert kb % 'CxMeet {:strength :monotonic})
      '[(length Standup (QuantityFn 15 Minute))
        (length Review (QuantityFn 30 Minute))])
(v/query kb '(totalDuration (list Standup Review) ?d) 'CxMeet)
;=> ({?d (QuantityFn 2700 Second)})
```

- With no relation known, the overlap lies between 0 and the shorter length.
- `totalDuration` sums the bounds, 15 and 30 minutes, to 2700 seconds.

## Exercises

- [Exercises 9.1–9.3](../metric-time.md#on-paper) draw the `CxLegs` distance graph, find a negative cycle, and prove convexity directly.
- [Exercises 9.4–9.6](../metric-time.md#on-paper) compare an STP with Proposition 8.5, compute an endpoint reading, and bound an overlap.
- [Exercises 9.7–9.9](../metric-time.md#at-the-repl) assert the networks of exercises 9.2, 9.5 and 9.6 and read the engine's answers.
