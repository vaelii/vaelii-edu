# Sign algebra

- **Covers:** the three-valued sign domain, the qualitative sum, difference and product as
  set-valued tables, the comparison that resolves the ambiguous sum, the greatest
  fixpoint over sets of signs, what it guarantees, and what it cannot derive.
- **Not here:** comparing two figures with units →
  [Quantities and units](../../textbook/quantities.md); relation algebras over pairs →
  [Qualitative constraint networks](qualitative-networks.md).
- **Assumes:** [Signs and trends](../../textbook/signs-and-trends.md),
  [Qualitative constraint networks](qualitative-networks.md).

A KB often knows which way a quantity goes and not how far. The tap adds water, the drain
removes it, and the tap runs faster. Those facts fix the sign of the net flow, and so
whether the level rises, with no figure stated. This unit defines the arithmetic of
signs, shows where it is exact and where it loses information, and proves that the
engine's reading is a sound greatest fixpoint.

## Definitions

**Definition 10.1 (sign).** The *sign* of a real x is [x] ∈ S = {−, 0, +}: − when x < 0,
0 when x = 0 and + when x > 0. The three values are jointly exhaustive and pairwise
disjoint.

**Definition 10.2 (qualitative operations).** For s, t ∈ S,

  s ⊕ t = {[x + y] : [x] = s, [y] = t},
  s ⊖ t = {[x − y] : [x] = s, [y] = t},
  s ⊗ t = {[x · y] : [x] = s, [y] = t}.

Each extends to sets of signs by union over the pairs.

**Definition 10.3 (sign network).** A *sign network* has a set of quantities and
constraints of five kinds. The arithmetic constraints are sum(A, B, Q), diff(A, B, Q)
and prod(A, B, Q), which state Q = A + B, Q = A − B and Q = A · B. The comparison gt(A, B)
states |A| > |B|, and der(R, Q) states that R is the rate of change of Q. The *trend* of Q is the sign of its rate. A *model*
assigns each quantity a real, and each rate the derivative of its quantity, so that every
constraint holds.

**Definition 10.4 (forward narrowing).** A *state* assigns a set of possible signs to
each quantity and to each quantity's trend. A set starts as S, or as the singleton of a
stated sign or trend. The narrowing of sum(A, B, Q)
replaces P(Q) by P(Q) ∩ (P(A) ⊕ P(B)), and likewise for diff and prod. When gt(A, B)
holds and P(A) and P(B) are opposite nonzero singletons, the sum's narrowing uses P(A)
in place of the table entry. The narrowing of der(R, Q) intersects the rate's set with
the trend's set in both directions.

## Propositions

**Proposition 10.1 (the tables).** Zero is the identity of ⊕, and s ⊕ s = {s}. The two
mixed entries are the whole of S: + ⊕ − = − ⊕ + = S. Subtraction is addition of the
negation: s ⊖ t = s ⊕ (−t). The product is single-valued: s ⊗ t = {st}, with the usual
rule of signs.

*Proof.* The witnesses 2 + (−1) = 1, 1 + (−1) = 0 and 1 + (−2) = −1 put every sign in
+ ⊕ −. Two reals of one strict sign sum to that sign, and adding 0 changes nothing. For
subtraction, x − y = x + (−y) and [−y] = −[y]. For the product, |xy| = |x||y| and the
sign of xy is the product of the signs, so [xy] = [x][y]. ∎

**Proposition 10.2 (a comparison resolves the mixed sum).** If [a] and [b] are opposite
and nonzero and |a| > |b|, then [a + b] = [a].

*Proof.* With [a] = σ ∈ {−1, +1} and [b] = −σ, a + b = σ(|a| − |b|), and |a| − |b| > 0. ∎

The comparison is strict, so the sum is not 0 either. For a difference, the mixed
entries are those with like signs, and the same comparison resolves them.

**Proposition 10.3 (the reading is a greatest fixpoint, reached in any order).** Applying
the narrowings of Definition 10.4 in any order, until none changes the state, ends at
the greatest state below the initial one that every narrowing leaves fixed. At most
3n narrowings change the state, for n sets.

*Proof.* Each narrowing is monotone in the state and only removes signs. The argument of
Proposition 8.3 then applies unchanged. Each set starts with at most three signs, and a
narrowing that changes the state removes at least one. ∎

**Proposition 10.4 (the reading is sound).** In every model, each quantity's sign lies in
its set at the fixpoint. A set narrowed to ∅ means the network has no model.

*Proof.* In a model, the sign of A + B lies in [A] ⊕ [B] by Definition 10.2, and
Proposition 10.2 covers the comparison rule. So each narrowing keeps the model's sign, by
the argument of Proposition 8.2. An empty set would have to hold the model's sign. ∎

**Proposition 10.5 (the reading is not complete).** Each of the following networks has a
quantity whose sign is the same in every model, while forward narrowing leaves its set at
S:

- diff(A, A, D) with [A] = +, where D = 0 in every model;
- sum(A, B, Q) with [Q] = + and [A] = −, where B = Q − A > 0 in every model;
- prod(A, A, Q) with no sign stated, where Q ≥ 0, so − never occurs;
- gt(A, B), gt(B, C), [A] = + and [C] = −, with sum(A, C, Q), where |A| > |C| and
  [Q] = + in every model.

*Proof.* Each "in every model" claim is elementary algebra. In the first, + ⊖ + = S. The
second has no narrowing that reaches B, since narrowing runs from the addends to the
sum. In the third, S ⊗ S = S. In the fourth, gt(A, C) is not a constraint of the network,
so the sum uses the table's mixed entry. ∎

The first and third networks lose information because the table treats the two
occurrences of A as independent quantities, the dependency problem of interval
arithmetic. Proposition 9.6 is the same loss over endpoint gaps.

**Proposition 10.6 (rates of sums and products).** For differentiable A and B,
(A + B)′ = A′ + B′, so the trend of a sum is constrained by the sum table over the
addends' trends. The trend of a product is not a function of the signs of A, B, A′ and
B′.

*Proof.* The first claim is linearity of the derivative. For the second, take
A = B = 1 with A′ = 1 and B′ = −2, so that (AB)′ = A′B + AB′ = −1. With A′ = 2 and
B′ = −1 instead, (AB)′ = 1. The four signs agree in the two cases and the trends differ. ∎

## What the engine computes

- **Seven predicates, one opt-in prover.** `signOf`, `trendOf`, `derivativeOf`,
  `qualitativeSum`, `qualitativeDifference`, `qualitativeProduct` and
  `greaterInMagnitudeThan` are shipped vocabulary. `add-reasoner` with `:sign` makes them
  compose, and without it they are inert facts
  ([sign.md](https://github.com/vaelii/vaelii/blob/main/docs/sign.md#opt-in);
  `sign_test/without-the-prover-the-relations-are-inert`).
- **The tables are Proposition 10.1's, and a stated comparison applies Proposition
  10.2** ([sign.md](https://github.com/vaelii/vaelii/blob/main/docs/sign.md#the-tables);
  `sign_test/like-signs-add-and-opposite-ones-need-a-comparison`,
  `sign_test/a-product-is-never-ambiguous`).
- **The reading is the greatest fixpoint of Proposition 10.3.** It is the same in every
  assertion order, and a `derivativeOf` edge constrains both ways
  ([sign.md](https://github.com/vaelii/vaelii/blob/main/docs/sign.md#the-fixpoint);
  `sign_test/the-same-knowledge-in-any-order-gives-the-same-answer`).
- **An emptied set is a contradiction.** The violations ledger records
  `:sign-inconsistency` with the emptied quantities, and no sign goal in the context is
  answered, a stated one included
  (`sign_test/contradictory-signs-are-reported-and-answer-nothing`). `signOf` is not
  declared `functional`, so two stated signs are a contradiction, not a merge of the two
  sign values (`sign_test/two-stated-signs-that-disagree-are-a-contradiction-not-a-merge`).
- **A goal is answered by entailment or refutation.** `(signOf Q S)` holds when Q's set
  is exactly {S}, and `(not (signOf Q S))` when the set excludes S. A quantity no
  constraint reaches is answered with nothing under either polarity
  ([sign.md](https://github.com/vaelii/vaelii/blob/main/docs/sign.md#reading-out);
  `sign_test/a-quantity-nothing-constrains-is-answered-with-nothing`).
- **A derived sign rests on its inputs, and on a comparison only where the comparison
  decided it.** Retracting that comparison withdraws a forward firing on the sign
  ([sign.md](https://github.com/vaelii/vaelii/blob/main/docs/sign.md#what-a-derived-sign-rests-on);
  `sign_test/a-comparison-the-result-does-not-depend-on-is-not-in-its-support`).
- **The engine has no reverse arithmetic, no chained comparison, no magnitudes, no
  division and no link to time.** Proposition 10.5's second and fourth networks are two
  of those absences
  ([sign.md](https://github.com/vaelii/vaelii/blob/main/docs/sign.md#what-is-not-here)).
  The starter declares `greaterInMagnitudeThan` transitive, so `(greaterInMagnitudeThan A C)`
  is answered true from `A > B` and `B > C`. The sign reading consults only the stored
  comparisons, and leaves the sum of `A` and `C` ambiguous.
  No rule infers rate arithmetic from quantity arithmetic, so a rate of a sum is stated
  as a sum of rates ([sign.md](https://github.com/vaelii/vaelii/blob/main/docs/sign.md#trends-are-signs-one-edge-along)).

## Worked example

The session opens the starter KB, which declares `greaterInMagnitudeThan` transitive.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :sign))

;; The tub: the mixed sum is open until a comparison resolves it.
(run! #(v/assert kb % 'CxTub {:strength :monotonic})
      '[(signOf Tap SignPositive) (signOf Drain SignNegative)
        (qualitativeSum Tap Drain NetFlow) (derivativeOf NetFlow WaterLevel)])
[(v/query kb '(signOf NetFlow ?s) 'CxTub)
 (v/ask? kb '(not (signOf NetFlow SignZero)) 'CxTub)
 (v/query kb '(trendOf WaterLevel ?s) 'CxTub)]
;=> [() false ()]
(def faster (v/assert kb '(greaterInMagnitudeThan Tap Drain) 'CxTub {:strength :monotonic}))
[(v/query kb '(signOf NetFlow ?s) 'CxTub)
 (v/ask? kb '(not (signOf NetFlow SignZero)) 'CxTub)
 (v/query kb '(trendOf WaterLevel ?s) 'CxTub)]
;=> [({?s SignPositive}) true ({?s SignPositive})]
(v/retract! kb faster)
;=> {:removed-sentexes 1, :removed-justifications 2}
(v/query kb '(trendOf WaterLevel ?s) 'CxTub)
;=> ()

;; A product is never ambiguous, and a rate fixes its quantity's trend.
(run! #(v/assert kb % 'CxCool {:strength :monotonic})
      '[(signOf Diff SignPositive) (signOf Rate SignNegative)
        (qualitativeProduct Rate Diff Flow) (derivativeOf Flow Temp)])
(v/query kb '(trendOf Temp ?s) 'CxCool)
;=> ({?s SignNegative})

;; The derivative edge runs upward too: a trend fixes every rate of its quantity.
(run! #(v/assert kb % 'CxStock {:strength :monotonic})
      '[(trendOf Stock SignNegative) (derivativeOf Inflow Stock) (derivativeOf Outflow Stock)
        (qualitativeProduct Inflow Inflow Sq)])
[(v/query kb '(signOf Outflow ?s) 'CxStock) (v/query kb '(signOf Sq ?s) 'CxStock)]
;=> [({?s SignNegative}) ({?s SignPositive})]

;; Two networks of Proposition 10.5.
(run! #(v/assert kb % 'CxSelf {:strength :monotonic})
      '[(signOf Aa SignPositive) (qualitativeDifference Aa Aa Dd)])
(v/query kb '(signOf Dd ?s) 'CxSelf)
;=> ()
(run! #(v/assert kb % 'CxRev {:strength :monotonic})
      '[(signOf Total SignPositive) (signOf Part1 SignNegative)
        (qualitativeSum Part1 Part2 Total)])
(v/query kb '(signOf Part2 ?s) 'CxRev)
;=> ()

;; A contradiction answers nothing in its context.
(run! #(v/assert kb % 'CxBadSign {:strength :monotonic})
      '[(signOf Xx SignPositive) (signOf Yy SignPositive)
        (qualitativeSum Xx Yy Zz) (signOf Zz SignNegative)])
[(v/ask? kb '(signOf Xx SignPositive) 'CxBadSign) (v/query kb '(signOf Zz ?s) 'CxBadSign)]
;=> [false ()]
(->> (v/violations kb)
     (filter #(= 'CxBadSign (:context %)))
     (map (juxt :violation (comp :quantities :detail))))
;=> ([:sign-inconsistency [Zz]])
```

In `CxTub` the comparison decides the sum, so the trend rests on it, and retracting it
returns the sum to the mixed entry. In `CxStock` the stated trend narrows both rates, and
the square of a negative rate is positive by the product table. That last answer holds
because Inflow's sign is known: with Inflow unknown, S ⊗ S = S, which is Proposition
10.5's third network.

## Exercises

### On paper

**10.1.** Compute {+, 0} ⊕ {−}, S ⊗ {0}, S ⊗ {+} and {+} ⊖ {+, 0}.

**10.2.** Reverse narrowing would replace P(B) by P(B) ∩ (P(Q) ⊖ P(A)) for sum(A, B, Q).
Compute what it gives for B when [Q] = + and [A] = −, and when [Q] = + and [A] = +.

**10.3.** Let A, B > 0 with A′ > 0 and B′ > 0. Show that the trend of AB is +. Then, with
A′ > 0 and B′ < 0, give values of A, B, A′ and B′ for each of the three trends of AB.

**10.4.** Give a network of n quantities in which exactly n − 1 narrowings change the
state, and one in which a contradiction is found after a single narrowing.

**10.5.** With gt(A, B), gt(B, C), [A] = + and [C] = −, what is [A + C] in every model?
Which stored fact would let forward narrowing derive it?

**10.6.** For prod(A, A, Q) with no sign stated, which refutations hold in every model?
Which does the engine's reading give?

### At the REPL

**10.7.** In one context, assert the `CxRev` network with `(signOf Part2 SignPositive)`
added. In another, add `(signOf Part2 SignNegative)` instead. What does the engine report
for each, and what does that show about forward narrowing and contradictions?

**10.8.** Assert the network of exercise 10.5 with `greaterInMagnitudeThan`, read Q's
sign and ask whether `(greaterInMagnitudeThan Aa Cc)` holds. Then assert that comparison
and read Q's sign again.

**10.9.** Assert `(qualitativeProduct Aa Aa Qq)` alone and ask the engine to refute
`(signOf Qq SignNegative)`.
