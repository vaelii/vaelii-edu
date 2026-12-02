# Qualitative constraint networks

These slides summarize [the unit](../qualitative-networks.md).

## The question

- A KB often knows how two things stand relative to each other: inside, before, overlapping.
- RCC-8, two direction calculi, qualitative distance, Allen's algebra and the point algebra share one engine.
- The unit proves that path consistency removes no solution and reaches one fixpoint.
- The unit shows where path consistency stops short of the minimal network.

## Relation algebras and networks (Definitions 8.1–8.3)

- The base relations B are jointly exhaustive and pairwise disjoint: exactly one holds between two objects.
- A relation is a subset of B, read as "one of these".
- Composition extends to relations by union: R∘S = ⋃ {r∘s : r ∈ R, s ∈ S}.
- A network assigns each ordered pair a constraint C(i, j) ⊆ B, with C(j, i) = C(i, j)⌣.
- A solution maps each node to an object so that every pair's relation lies in its constraint.

## Path consistency and the readings (Definitions 8.4–8.7)

- Tightening (i, j, k) replaces C(i, k) by C(i, k) ∩ C(i, j)∘C(j, k).
- A network is path-consistent when no tightening changes the network.
- The minimal network C* gives each pair the base relations the pair takes in some solution.
- (P a b) is entailed when C(a, b) ⊆ D(P), and refuted when C(a, b) ∩ D(P) = ∅.
- The constraint graph joins i and j when C(i, j) is a proper subset of B.

## The cycle law and sound tightening (Propositions 8.1, 8.2)

- Proposition 8.1: if a domain defines the table, t ∈ r∘s ⟺ s ∈ r⌣∘t.
- Proof: the three objects that witness t ∈ r∘s also witness s ∈ r⌣∘t.
- A mistyped cell of a transcribed table breaks the law at the cell's cycled counterparts.
- Proposition 8.2: with a sound table, every solution of a network is a solution of its tightening.
- Proof: soundness puts the relation between i and k in C(i, j)∘C(j, k).

## One fixpoint, and sound readings (Propositions 8.3, 8.4)

- Proposition 8.3: tightenings applied in any order end at X*, the greatest path-consistent network below the start.
- Proof idea: each tightening is monotone, so every network the process passes through contains X*.
- Iterating up from the empty network would reach the least fixpoint, which reads every network as contradictory.
- Proposition 8.4: C*(a, b) ⊆ C(a, b), so an entailed goal holds in every solution.
- A refuted goal holds in no solution, and an empty constraint means no solution exists.

## Path consistency is not the minimal network (Proposition 8.5)

- Proposition 8.5's point network is x ≤ y ≤ w and x ≤ z ≤ w, with y ≠ z.
- Path consistency narrows C(x, w) to {<, =}, while the minimal network C*(x, w) is {<}.
- Proof: a solution with x = w forces y = x = z, which y ≠ z forbids.
- A `before` goal between x and w is therefore not entailed, though every solution satisfies the goal.
- On the full interval algebra and the full RCC-8, satisfiability is NP-complete.

## Negative facts and components (Propositions 8.6, 8.7)

- Proposition 8.6: ¬P(a, b) holds exactly when the relation between a and b lies in B ∖ D(P).
- Proof: exactly one base relation holds between a and b, so P fails exactly outside D(P).
- Proposition 8.7: if B∘R = R∘B = B for nonempty R, no tightening crosses components of the constraint graph.
- Proof: a path that leaves a component composes through a pair with constraint B, giving B.
- An unsatisfiable component therefore leaves the other components' answers intact.

## Allen's algebra, in a session

```clojure run
(def kb (v/open-kb {}))
(def kb (v/add-reasoner kb :allen))
(run! #(v/assert kb % 'CxShift {:strength :monotonic})
      '[(meets Aa Bb) (metBy Bb Dd)])
(v/possible-relations kb :allen 'CxShift 'Aa 'Dd)
;=> #{:equal :finished-by :finishes}
[(v/ask? kb '(sharesTimeWith Aa Dd) 'CxShift)
 (v/ask? kb '(intervalEqual Aa Dd) 'CxShift)
 (v/ask? kb '(not (before Aa Dd)) 'CxShift)]
;=> [true false true]
```

- `sharesTimeWith` holds of all three relations, so the engine entails `sharesTimeWith`.
- `before` holds of none of the three, so the engine entails the denial of `before`.

## RCC-8 and a negative fact, in a session

```clojure run
(def kb (v/open-kb {}))
(def kb (v/add-reasoner kb :rcc8))
(run! #(v/assert kb % 'CxMap {:strength :monotonic})
      '[(nonTangentialProperPart Paris France)
        (nonTangentialProperPart France Europe)])
[(v/ask? kb '(partOfRegion Paris Europe) 'CxMap)
 (v/ask? kb '(not (spatiallyDisconnected Paris Europe)) 'CxMap)]
;=> [true true]
(run! #(v/assert kb % 'CxSea {:strength :monotonic})
      '[(not (regionConnectedTo Atlantis Lemuria))])
(v/possible-relations kb :rcc8 'CxSea 'Atlantis 'Lemuria)
;=> #{:dc}
```

- A chain of proper parts entails `partOfRegion` and refutes disconnection.
- The negative fact leaves the complement of C's seven relations, DC alone, as Proposition 8.6 states.

## The point algebra's missed entailment, in a session

```clojure run
(def kb (v/open-kb {}))
(def kb (v/add-reasoner kb :point))
(run! #(v/assert kb % 'CxPts {:strength :monotonic})
      '[(instantNotAfter Xx Yy) (instantNotAfter Xx Zz)
        (instantNotAfter Yy Ww) (instantNotAfter Zz Ww)
        (instantNotEqual Yy Zz)])
(:consistent? (v/qualitative-network kb :point 'CxPts))
;=> true
(v/possible-relations kb :point 'CxPts 'Xx 'Ww)
;=> #{:equal :before}
(v/ask? kb '(instantBefore Xx Ww) 'CxPts)
;=> false
```

- The engine leaves the pair (Xx, Ww) at {<, =}, as Proposition 8.5 predicts.
- Path consistency does not compute C*, so a goal the minimal network entails can go unanswered.

## An unsatisfiable component, in a session

```clojure run
(def kb (v/open-kb {}))
(def kb (v/add-reasoner kb :rcc8))
(run! #(v/assert kb % 'CxBad {:strength :monotonic})
      '[(nonTangentialProperPart Aa Bb) (not (partOfRegion Aa Bb))
        (spatiallyEqual Cc Dd)])
[(:consistent? (v/qualitative-network kb :rcc8 'CxBad))
 (v/possible-relations kb :rcc8 'CxBad 'Aa 'Bb)
 (v/possible-relations kb :rcc8 'CxBad 'Cc 'Dd)]
;=> [false #{} #{:eq}]
(set (map :violation (v/violations kb)))
;=> #{:qualitative-inconsistency}
```

- The constraint on (Aa, Bb) is emptied, and the component of Cc and Dd answers as before.
- The violations ledger records `:qualitative-inconsistency`.

## Exercises

- [Exercises 8.1–8.3](../qualitative-networks.md#on-paper) compute point-algebra compositions, check the cycle law, and run path consistency on a cycle.
- [Exercises 8.4–8.6](../qualitative-networks.md#on-paper) add x = w to Proposition 8.5's network, derive an RCC-8 constraint, and place three intervals.
- [Exercises 8.7–8.9](../qualitative-networks.md#at-the-repl) read the entailments of two `during` facts, a point cycle, and an added `instantEqual`.
