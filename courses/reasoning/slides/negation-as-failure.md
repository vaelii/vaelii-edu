# Negation as failure and stratification

These slides summarize [the unit](../negation-as-failure.md).

## The question

- An `exceptWhen` blocks a rule when a query holds.
- `(unknown S)` turns the same test into an antecedent: the rule fires while S cannot be derived.
- The unit gives the logic programming account of `unknown`.
- The unit proves why a cycle through negation has to be refused for belief to be order independent.
- The unit then shows the engine's stratification check.

## Programs and strata (Definitions 5.1–5.3)

- A normal rule is h ← b₁, …, b_m, not c₁, …, not c_n over ground atoms.
- A definite program, with n = 0 in every rule, has a least model lfp(T_P).
- The dependency graph has an edge from each head's predicate to each body predicate, labelled positive or negative.
- A stratification is a map λ with λ(p) ≥ λ(q) along positive edges and λ(p) > λ(q) along negative ones.
- P is stratified when P has a stratification.

## Fixpoints, stable models, polarity (Definitions 5.4–5.7)

- The iterated fixpoint takes each stratum's least fixpoint above the strata below, reading negation from those strata.
- The reduct P^I deletes each rule with some cⱼ ∈ I and the negative bodies of the rest.
- I is a stable model of P when I is the least model of P^I.
- An atom's polarity is even under an even number of enclosing `unknown`s, and odd otherwise.
- The closed-world assumption for p reads ¬p(a) as true exactly when p(a) is not derivable.

## Stratified means no negative cycle (Proposition 5.1)

- Proposition 5.1: P is stratified exactly when its dependency graph has no cycle containing a negative edge.
- Proof, forward: λ never increases round a cycle and drops at the negative edge, so λ(p₀) < λ(p₀).
- Proof, converse: every edge inside a component is positive, and the condensation is acyclic.
- λ is then defined from the sinks up, adding 1 across each negative edge.

## One stable model (Proposition 5.2)

- Proposition 5.2: a stratified program's iterated fixpoint M is its only stable model.
- The stable model does not depend on the stratification chosen.
- Proof idea: a stratum-k rule's negative body lies below stratum k, so the reduct keeps the rules T_k fires.
- Uniqueness follows by induction on k, since a positive body never climbs a stratum.
- The definition of a stable model does not mention λ.

## A negative cycle gives no model or several (Proposition 5.3)

- Proposition 5.3: {p ← not q, q ← not p} has the two stable models {p} and {q}.
- Proposition 5.3 also states that {p ← not p} has no stable model.
- Proof idea: each candidate set is compared with the least model of its own reduct.
- A procedure that fires on absence and never retracts reaches {p} or {q} by rule order.
- A stratified program finishes each negative body's stratum before reading the negative body.

## Polarity decides direction (Proposition 5.4)

- Proposition 5.4: with every p occurrence at even polarity, adding p-facts can only make φ true.
- With every p occurrence at odd polarity, adding p-facts can only make φ false.
- Proof idea: by induction on φ, `unknown` swaps monotone and antitone and adds one enclosing `unknown`.
- `forall` canonicalizes to `(unknown (thereExists ?y (and (childOf ?x ?y) (unknown (asleep ?y)))))`.
- An arriving `childOf` fact can withdraw the conclusion, and an arriving `asleep` fact can supply the conclusion.

## The check the engine runs (Propositions 5.5, 5.6)

- Proposition 5.5: a negative cycle of the ground graph maps onto a closed walk through a negative predicate edge.
- The converse fails: even(s(x)) ← not even(x) has an acyclic ground graph and a negative predicate loop.
- Proposition 5.6: adding one rule creates a negative cycle only through an edge the rule adds.
- Removing a rule, or any edge, creates no negative cycle.
- The engine's walk therefore starts from the rule being asserted.

## Negation as failure, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxNaf {:strength :monotonic})
      '[(set/forwardRule
         (implies (and (bird ?x) (unknown (flies ?x))) (walks ?x)))
        (bird Kiwi)])
(v/defeat-class kb (v/handle-of kb '(walks Kiwi) 'CxNaf))
;=> :default
(def kiwi-flies (v/assert kb '(flies Kiwi) 'CxNaf {}))
(v/ask? kb '(walks Kiwi) 'CxNaf)
;=> false
(v/retract! kb kiwi-flies)
;=> {:removed-sentexes 2, :removed-justifications 1}
```

- A guarded firing confers `:default`, and an arriving `(flies Kiwi)` blocks the firing.
- The retraction removes the fact and the guard defeat on `(walks Kiwi)`.

## The stratification check, in a session

```clojure run
(def kb (v/open-kb {}))
(defn refusal [r]
  (try (v/assert kb (list 'set/forwardRule r) 'CxLoop {:strength :monotonic})
       :stored (catch clojure.lang.ExceptionInfo e (:type (ex-data e)))))
(refusal '(implies (and (node ?x) (unknown (q ?x))) (p ?x)))
;=> :stored
(refusal '(implies (and (node ?x) (unknown (p ?x))) (q ?x)))
;=> :not-stratified
(refusal '(implies (and (parentOf ?x ?y) (ancestorOf ?y ?z))
                   (ancestorOf ?x ?z)))
;=> :stored
```

- A cycle through negation is refused at assert time with `:type :not-stratified`.
- Positive recursion, as in the `ancestorOf` rule, is accepted.

## A closed extent, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxCalendar {:strength :monotonic})
      '[(closed_extent_predicate month_of_year) (month_of_year January)])
(def open-jan (v/assert kb '(month_of_year January) 'CxOpen
                        {:strength :monotonic}))
[(v/ask? kb '(not (month_of_year Smarch)) 'CxCalendar)
 (v/ask? kb '(not (month_of_year January)) 'CxCalendar)
 (v/ask? kb '(not (month_of_year Smarch)) 'CxOpen)]
;=> [true false false]
(:reason (v/why-not kb '(month_of_year Smarch) 'CxCalendar))
;=> :closed-extent
```

- A closed extent grants the closed-world assumption for one predicate in one context.
- `CxOpen` states no closed extent, so an absence there answers no negative.

## Exercises

- [Exercises 5.1–5.3](../negation-as-failure.md#on-paper) ask for an iterated fixpoint and the stable models of two small programs.
- [Exercises 5.4–5.6](../negation-as-failure.md#on-paper) ask for polarities, a ground stratification of `even`, and why a `genl` retraction needs no walk.
- [Exercises 5.7–5.10](../negation-as-failure.md#at-the-repl) compare `unknown` with `exceptWhen`, reorder the penguin writes, rewrite `even`, and combine two units' results.
