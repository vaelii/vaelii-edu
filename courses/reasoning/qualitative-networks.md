# Qualitative constraint networks

- **Covers:** relation algebras over jointly exhaustive and pairwise disjoint base
  relations; constraint networks and their solutions; path consistency as a greatest
  fixpoint; what the entailment and refutation readings guarantee; and where path
  consistency is complete.
- **Not here:** numeric bounds between time points →
  [Metric time](metric-time.md); the directions and
  distance calculi in detail →
  [space.md](https://github.com/vaelii/vaelii/blob/main/docs/space.md).
- **Assumes:** [Space](../../textbook/space.md), [Events](../../textbook/events.md),
  [Rules and search](rules-and-search.md).

A KB rarely knows where a region's boundary runs or at what minute a meeting started, but
it often knows how two things stand relative to each other: inside, before, overlapping.
Six calculi in the engine reason over relations of that kind with one algorithm. This
unit defines the algebra and the network, proves that path consistency removes no
solution and lands on one fixpoint, and shows where it stops short of the minimal
network.

## Definitions

**Definition 8.1 (relation algebra).** Let B be a finite set of *base relations* that are
jointly exhaustive and pairwise disjoint: exactly one holds between any two objects of
the domain. A *relation* is a subset of B, read as "one of these". B has an identity
id ∈ B and a converse ⌣, an involution on B extended to subsets pointwise. A
*composition table* gives, for base relations r and s, the set r∘s of base relations
possible between a and c when r(a, b) and s(b, c). Composition extends to relations by
union: R∘S = ⋃ {r∘s : r ∈ R, s ∈ S}.

**Definition 8.2 (network).** A *network* over nodes N assigns each ordered pair a
constraint C(i, j) ⊆ B, with C(j, i) = C(i, j)⌣ and C(i, i) = {id}. A pair no fact
mentions has the constraint B.

**Definition 8.3 (solution).** A *solution* maps each node to an object of the domain so
that the base relation between the images of i and j lies in C(i, j) for every pair. A
network is *satisfiable* when it has one. The table is *sound* for the domain when
r(a, b) and s(b, c) imply that the relation between a and c lies in r∘s.

**Definition 8.4 (path consistency).** The *tightening* of a triple (i, j, k) replaces
C(i, k) by C(i, k) ∩ C(i, j)∘C(j, k), and C(k, i) by its converse. A network is
*path-consistent* when no tightening changes it.

**Definition 8.5 (minimal network).** The *minimal network* C* of a satisfiable network
assigns each pair the set of base relations that pair takes in some solution.

**Definition 8.6 (the two readings).** For a predicate P with denotation D(P) ⊆ B and a
path-consistent network C:

- (P a b) is *entailed* when C(a, b) ⊆ D(P);
- (P a b) is *refuted* when C(a, b) ∩ D(P) = ∅.

**Definition 8.7 (constraint graph).** The *constraint graph* joins i and j when C(i, j)
is a proper subset of B.

## Propositions

**Proposition 8.1 (the cycle law).** If the table is defined by a domain, so that
t ∈ r∘s exactly when some a, b, c have r(a, b), s(b, c) and t(a, c), then

  t ∈ r∘s ⟺ s ∈ r⌣∘t.

*Proof.* t ∈ r∘s holds when some a, b, c have r(a, b), s(b, c) and t(a, c). The same
three objects give r⌣(b, a) and t(a, c), and s(b, c) is the relation between b and c, so
s ∈ r⌣∘t. The converse direction applies the same argument to r⌣ and uses (r⌣)⌣ = r. ∎

A transcribed table can be checked against laws of this kind without a domain: a
mistyped cell breaks the law at the cell's cycled counterparts.

**Proposition 8.2 (tightening keeps every solution).** If the table is sound, every
solution of a network is a solution of its tightening.

*Proof.* In a solution, let r and s be the relations between i and j and between j and
k. Soundness puts the relation between i and k in r∘s ⊆ C(i, j)∘C(j, k). It lies in
C(i, k) already, so it lies in the intersection. ∎

**Proposition 8.3 (one fixpoint, in any order).** Order networks pointwise by ⊆. Each
tightening is monotone and removes relations only. Applying tightenings in any order,
until none changes the network, ends at the greatest path-consistent network below the
start.

*Proof.* The networks below the start form a finite lattice, so the process stops. Let
X* be the greatest path-consistent network below the start, which is the union of all of
them. A tightening φ of a network D ⊇ X* gives φ(D) ⊇ φ(X*) = X*, by monotonicity. So
every network the process passes through contains X*. The end point is path-consistent
and lies below the start, so it is contained in X*. ∎

Iterating up from the empty network instead reaches the least fixpoint, which sets every
constraint to ∅ and reads every network as contradictory. Path consistency starts from
the network as given, so it removes only what the constraints rule out.

**Proposition 8.4 (the readings are sound).** Let C be the path-consistent network of a
satisfiable network with minimal network C*. Then C*(a, b) ⊆ C(a, b) for every pair. An
entailed (P a b) holds in every solution, and a refuted one holds in none. An empty
constraint means no solution exists.

*Proof.* By Proposition 8.2 every solution survives each tightening, so each relation of
C*(a, b) remains in C(a, b). If C(a, b) ⊆ D(P), the relation in every solution lies in
D(P). If C(a, b) ∩ D(P) = ∅, it never does. A solution would put some relation in every
constraint, which an empty one excludes. ∎

**Proposition 8.5 (path consistency is not the minimal network).** In the point algebra,
let x ≤ y, x ≤ z, y ≤ w, z ≤ w and y ≠ z. Path consistency narrows C(x, w) to {<, =} and
changes nothing else, while C*(x, w) = {<}.

*Proof.* The triples (x, y, w) and (x, z, w) narrow C(x, w) from the universe to
≤ ∘ ≤ = {<, =}. Every other triple composes to a set that contains the constraint it
would tighten: (y, x, z) composes ≥ ∘ ≤, the universe, and (x, w, y) composes
{<, =} ∘ ≥, the universe. In a solution with x = w, the chains x ≤ y ≤ w and x ≤ z ≤ w
force y = x = z, which y ≠ z forbids. The order x < y < z < w is a solution, so <
remains. ∎

A goal of `before` between x and w is therefore not entailed, although every solution
satisfies it. Path consistency does decide satisfiability in the point algebra, and in
the ORD-Horn subclass of the interval algebra and the ĤRCC-8 subclass of RCC-8. On the
full interval algebra and the full RCC-8, satisfiability is NP-complete, and a
path-consistent network can be unsatisfiable.

**Proposition 8.6 (a negative fact is a constraint).** Under joint exhaustiveness and
pairwise disjointness, ¬P(a, b) holds exactly when the relation between a and b lies in
B \ D(P). The converse pair is constrained by (B \ D(P))⌣ = B \ D(P)⌣.

*Proof.* Exactly one base relation holds between a and b, so P fails exactly when that
relation lies outside D(P). Converse is a bijection on B, and a bijection maps a
complement to the complement of the image. ∎

**Proposition 8.7 (components are independent).** Suppose B∘R = R∘B = B for every
nonempty R. While no constraint is empty, no tightening changes a pair whose ends lie in
different components of the constraint graph. A tightening inside a component reads
nothing from the others either.

*Proof.* A triple whose path leaves a component composes through a pair with constraint
B. The other pair of the path is nonempty, so the composition is B, and intersecting
with B changes nothing. ∎

An unsatisfiable component therefore leaves the other components' answers intact.

## What the engine computes

- **Six calculi share one engine.** RCC-8, cardinal direction, relative direction,
  qualitative distance, Allen's interval algebra and the point algebra each supply a
  table and a vocabulary, and one path-consistency engine serves all six
  ([qcn.md](https://github.com/vaelii/vaelii/blob/main/docs/qcn.md)). A calculus answers
  goals once `add-reasoner` registers it, and `possible-relations` and
  `qualitative-network` read the network whether or not it is registered.
- **The pass computes the greatest fixpoint, in any order.** The result does not depend
  on the order of the nodes, and an emptied constraint reports the network inconsistent
  ([qcn.md](https://github.com/vaelii/vaelii/blob/main/docs/qcn.md#greatest-not-least);
  `qcn_test/the-result-does-not-depend-on-the-order-of-the-nodes`,
  `qcn_test/an-emptied-constraint-is-inconsistent`).
- **The network is read from belief.** Each believed fact intersects its pair with its
  predicate's denotation, and a believed negative fact with the complement
  ([qcn.md](https://github.com/vaelii/vaelii/blob/main/docs/qcn.md#negation-refutation-and-negative-facts-as-constraints);
  `qcn_negation_test/a-chain-of-containments-refutes-disconnection`).
- **A goal is answered by the two readings of Definition 8.6.** An open pair answers
  neither (`qcn_negation_test/an-open-pair-refutes-nothing`). A non-entailment means "not
  provable" ([qcn.md](https://github.com/vaelii/vaelii/blob/main/docs/qcn.md#two-numbers-bound-this-layer-and-neither-is-a-cache)).
- **Unsatisfiability is per component.** No goal naming a node of an unsatisfiable
  component is answered, and the other components answer as before. The whole network
  reports `:consistent? false`, and the violations ledger records
  `:qualitative-inconsistency`
  ([qcn.md](https://github.com/vaelii/vaelii/blob/main/docs/qcn.md#unsatisfiability-is-per-component);
  `qcn_integration_test/an-unsatisfiable-network-reaches-the-violations-ledger`).
- **Two tables are derived again by their tests, and all six are checked by laws.**
  `interval_test` and `point_test` derive Allen's and the point algebra's tables from
  endpoint orderings. `qcn_algebra_test` checks every algebra against the converse,
  identity and cycle laws, which is the only check RCC-8's table has
  ([qcn.md](https://github.com/vaelii/vaelii/blob/main/docs/qcn.md)).
- **A scenario is one solution of the network.** `qualitative-scenario` runs a
  backtracking search that decides the most constrained pair first and re-runs the pass
  after each choice, breaking ties on content
  ([scenario.md](https://github.com/vaelii/vaelii/blob/main/docs/scenario.md#the-search)).

Path consistency does not compute the minimal network, so a goal the minimal network
entails can go unanswered, as Proposition 8.5 shows.

## Worked example

```clojure run
(def kb (v/add-reasoner (v/open-kb {}) :allen :rcc8 :point))

;; Allen: composition of before with before.
(run! #(v/assert kb % 'CxDay {:strength :monotonic})
      '[(before Breakfast Lunch) (before Lunch Dinner)])
(v/ask? kb '(before Breakfast Dinner) 'CxDay)
;=> true
(v/possible-relations kb :allen 'CxDay 'Breakfast 'Dinner)
;=> #{:before}

;; A derived predicate is entailed where no base predicate is.
(run! #(v/assert kb % 'CxShift {:strength :monotonic}) '[(meets Aa Bb) (metBy Bb Dd)])
(v/possible-relations kb :allen 'CxShift 'Aa 'Dd)
;=> #{:equal :finished-by :finishes}
[(v/ask? kb '(sharesTimeWith Aa Dd) 'CxShift)
 (v/ask? kb '(intervalEqual Aa Dd) 'CxShift)
 (v/ask? kb '(not (before Aa Dd)) 'CxShift)]
;=> [true false true]

;; RCC-8: a chain of proper parts, and a negative fact that entails a positive one.
(run! #(v/assert kb % 'CxMap {:strength :monotonic})
      '[(nonTangentialProperPart Paris France) (nonTangentialProperPart France Europe)])
[(v/ask? kb '(nonTangentialProperPart Paris Europe) 'CxMap)
 (v/ask? kb '(partOfRegion Paris Europe) 'CxMap)
 (v/ask? kb '(not (spatiallyDisconnected Paris Europe)) 'CxMap)]
;=> [true true true]
(run! #(v/assert kb % 'CxSea {:strength :monotonic}) '[(not (regionConnectedTo Atlantis Lemuria))])
(v/possible-relations kb :rcc8 'CxSea 'Atlantis 'Lemuria)
;=> #{:dc}
(v/ask? kb '(spatiallyDisconnected Atlantis Lemuria) 'CxSea)
;=> true

;; The point algebra: path-consistent, satisfiable, and not minimal.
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

;; An unsatisfiable component, beside a satisfiable one.
(run! #(v/assert kb % 'CxBad {:strength :monotonic})
      '[(nonTangentialProperPart Aa Bb) (not (partOfRegion Aa Bb)) (spatiallyEqual Cc Dd)])
[(:consistent? (v/qualitative-network kb :rcc8 'CxBad))
 (v/possible-relations kb :rcc8 'CxBad 'Aa 'Bb)
 (v/possible-relations kb :rcc8 'CxBad 'Cc 'Dd)]
;=> [false #{} #{:eq}]
(set (map :violation (v/violations kb)))
;=> #{:qualitative-inconsistency}
```

`(meets Aa Bb)` and `(metBy Bb Dd)` make Aa and Dd end where Bb starts, and say nothing
about where they start. The pair keeps three relations. `sharesTimeWith` holds of all
three, so it is entailed, and `before` holds of none, so its denial is entailed.

`(not (regionConnectedTo Atlantis Lemuria))` leaves the complement of C's seven relations,
which is `DC` alone, so a negative fact entails the positive `spatiallyDisconnected`.

The point network is the network of Proposition 8.5, and the engine leaves the pair
`(Xx, Ww)` at `{<, =}` as the proposition predicts.

## Exercises

### On paper

**8.1.** Use the point algebra's table (< ∘ < = {<}, < ∘ > = the universe, = is the
identity) to compute ≤ ∘ ≤, ≤ ∘ ≥ and ≠ ∘ ≠, each as a set of base relations.

**8.2.** Verify the cycle law of Proposition 8.1 for the point algebra with r = <,
s = > and every t.

**8.3.** Run path consistency by hand on the point network x < y, y < z, z < x. Which
tightening empties a constraint?

**8.4.** In the point network of Proposition 8.5, add the constraint x = w. Show that
path consistency now empties a constraint, and name the triple.

**8.5.** RCC-8's C denotes every relation but DC. Show that `(not (regionConnectedTo a b))`
and `(spatiallyDisconnected a b)` give the same constraint on the pair, and compute the
constraint on the converse pair.

**8.6.** The relations between a and c given `during(a, b)` and `contains(b, c)` form the
universe of Allen's algebra. Draw three placements of the intervals that give three
different relations between a and c.

### At the REPL

**8.7.** Assert `(during Aa Bb)` and `(during Bb Cc)`. Which of `during`, `subintervalOf`,
`sharesTimeWith` and `before` does the engine entail between Aa and Cc, and which does it
refute?

**8.8.** Assert the three facts of exercise 8.3 with `instantBefore`. What do
`qualitative-network`'s `:consistent?` and `possible-relations` report for `(Xx, Yy)`?

**8.9.** Extend the session's point network with `(instantEqual Xx Ww)`. What does the
network report now? Compare with your answer to 8.4.
