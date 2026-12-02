# Sign algebra

These slides summarize [the unit](../sign-algebra.md).

## The question

- A KB often knows which way a quantity goes and not how far.
- The tap adds water, the drain removes water, and the tap runs faster.
- Those three facts fix the sign of the net flow with no figure stated.
- The unit defines the arithmetic of signs and shows where the arithmetic is exact and where it loses information.
- The unit proves that the engine's reading is a sound greatest fixpoint.

## Signs, operations and networks (Definitions 10.1–10.4)

- S = {−, 0, +} is the sign domain, and [x] ∈ S is the sign of a real x.
- The qualitative sum is s ⊕ t = {[x + y] : [x] = s, [y] = t}.
- ⊖ and ⊗ are defined the same way, and each operation extends to sets of signs by union.
- A sign network has quantities and the constraints sum, diff, prod, gt and der.
- Forward narrowing replaces P(Q) by P(Q) ∩ (P(A) ⊕ P(B)) for sum(A, B, Q).

## The tables, and the comparison (Propositions 10.1, 10.2)

- Proposition 10.1: zero is the identity of ⊕, and s ⊕ s = {s}.
- The product is single-valued: s ⊗ t = {st}, by the rule of signs.
- Witnesses 2 + (−1), 1 + (−1) and 1 + (−2) give the mixed entry + ⊕ − = S.
- Proposition 10.2: if [a] and [b] are opposite and nonzero and |a| > |b|, then [a + b] = [a].
- Proof: a + b = σ(|a| − |b|) with σ = [a] and |a| − |b| > 0.

## A sound greatest fixpoint (Propositions 10.3, 10.4)

- Proposition 10.3: narrowings applied in any order end at the greatest state below the start that all fix.
- At most 3n narrowings change the state of n sets, since each change removes a sign.
- Proof idea: each narrowing is monotone and only removes signs, so Proposition 8.3's argument applies.
- Proposition 10.4: in every model, each quantity's sign lies in its set at the fixpoint.
- A set narrowed to ∅ means the network has no model.

## What forward narrowing cannot derive (Proposition 10.5)

- Proposition 10.5: forward narrowing is not complete.
- The network diff(A, A, D) with [A] = + leaves D at S, though D = 0 in every model.
- With [Q] = + and [A] = −, sum(A, B, Q) leaves B at S, though B > 0.
- The network prod(A, A, Q) with no sign stated leaves Q at S, though Q ≥ 0.
- The first and third networks lose information because the table treats two occurrences of A independently.

## Rates of sums and products (Proposition 10.6)

- Proposition 10.6: (A + B)′ = A′ + B′, so the sum table constrains the trend of a sum.
- The trend of a product is not a function of the signs of A, B, A′ and B′.
- Proof: A = B = 1 with A′ = 1 and B′ = −2 gives (AB)′ = −1.
- A′ = 2 and B′ = −1 give (AB)′ = 1 with the same four signs.

## What the engine computes

- Seven shipped predicates, `signOf` through `greaterInMagnitudeThan`, compose once `add-reasoner` registers `:sign`.
- Without the `:sign` prover, the seven predicates are inert facts.
- `(signOf Q S)` holds when Q's set is exactly {S}, and `(not (signOf Q S))` when the set excludes S.
- An emptied set records `:sign-inconsistency`, and no sign goal in its context is answered.
- The engine has no reverse arithmetic, no chained comparison, no magnitudes, no division and no link to time.

## The tub, in a session

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :sign))
(run! #(v/assert kb % 'CxTub {:strength :monotonic})
      '[(signOf Tap SignPositive) (signOf Drain SignNegative)
        (qualitativeSum Tap Drain NetFlow) (derivativeOf NetFlow WaterLevel)
        (greaterInMagnitudeThan Tap Drain)])
(v/query kb '(trendOf WaterLevel ?s) 'CxTub)
;=> ({?s SignPositive})
(v/retract! kb (v/handle-of kb '(greaterInMagnitudeThan Tap Drain) 'CxTub))
;=> {:removed-sentexes 1, :removed-justifications 2}
(v/query kb '(trendOf WaterLevel ?s) 'CxTub)
;=> ()
```

- The comparison resolves the mixed sum to +, as Proposition 10.2 states.
- The trend rests on the comparison, and retracting the comparison returns the sum to the mixed entry.

## Products and trends, in a session

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :sign))
(run! #(v/assert kb % 'CxCool {:strength :monotonic})
      '[(signOf Diff SignPositive) (signOf Rate SignNegative)
        (qualitativeProduct Rate Diff Flow) (derivativeOf Flow Temp)])
(v/query kb '(trendOf Temp ?s) 'CxCool)
;=> ({?s SignNegative})
(run! #(v/assert kb % 'CxStock {:strength :monotonic})
      '[(trendOf Stock SignNegative) (derivativeOf Inflow Stock)
        (derivativeOf Outflow Stock) (qualitativeProduct Inflow Inflow Sq)])
(v/query kb '(signOf Sq ?s) 'CxStock)
;=> ({?s SignPositive})
```

- A product is never ambiguous, and a rate fixes its quantity's trend.
- The stated trend narrows the rate Inflow to −, and the product table squares − to +.

## Incompleteness and a contradiction, in a session

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :sign))
(run! #(v/assert kb % 'CxSelf {:strength :monotonic})
      '[(signOf Aa SignPositive) (qualitativeDifference Aa Aa Dd)])
(v/query kb '(signOf Dd ?s) 'CxSelf)
;=> ()
(run! #(v/assert kb % 'CxBadSign {:strength :monotonic})
      '[(signOf Xx SignPositive) (signOf Yy SignPositive)
        (qualitativeSum Xx Yy Zz) (signOf Zz SignNegative)])
[(v/ask? kb '(signOf Xx SignPositive) 'CxBadSign)
 (v/query kb '(signOf Zz ?s) 'CxBadSign)]
;=> [false ()]
```

- The first network of Proposition 10.5 leaves Dd unanswered, though Dd = 0 in every model.
- The contradiction answers no sign goal in `CxBadSign`, a stated one included.

## Exercises

- [Exercises 10.1–10.3](../sign-algebra.md#on-paper) compute set-valued operations, try reverse narrowing, and find the trends of a product.
- [Exercises 10.4–10.6](../sign-algebra.md#on-paper) count the narrowings that change a state, resolve a chained comparison, and list the refutations of a square.
- [Exercises 10.7–10.9](../sign-algebra.md#at-the-repl) assert `CxRev` with each sign of Part2, add a comparison, and refute a negative square.
