# Negation as failure and stratification

- **Covers:** negation as failure as a query operator; the polarity of a nested negation;
  stratified programs and their unique stable model; the dependency graph the engine
  checks at assert time; and the closed-world assumption granted per predicate.
- **Not here:** choosing among several stable models of a dilemma →
  [Dilemmas as answer sets](answer-sets.md); aggregates,
  which share the machinery →
  [aggregate.md](https://github.com/vaelii/vaelii/blob/main/docs/aggregate.md).
- **Assumes:** [Exceptions](../../textbook/exceptions.md),
  [Defeasible reasoning](defeasible-reasoning.md).

An `exceptWhen` blocks a rule when a query holds. `(unknown S)` turns the same test into
an antecedent: the rule fires while `S` cannot be derived. This unit gives the logic
programming account of that operator, proves why a cycle through negation has to be
refused for belief to be order independent, and shows the engine's check.

## Definitions

**Definition 5.1 (normal program).** A *normal rule* over a set B of ground atoms is
h ← b₁, …, b_m, not c₁, …, not c_n with h, bᵢ, cⱼ ∈ B. The bᵢ are its *positive* body and
the cⱼ its *negative* body. A *normal program* P is a set of normal rules. A rule with
n = 0 is *definite*, and a program of definite rules has a least model, the least
fixpoint of its immediate consequence operator T_P.

**Definition 5.2 (dependency graph).** The *dependency graph* of P has the predicates of
P as nodes. It has an edge from the predicate of h to the predicate of each bᵢ, labelled
positive, and to the predicate of each cⱼ, labelled negative, for every rule of P.

**Definition 5.3 (stratification).** A *stratification* of P is a map λ from predicates
to ℕ with λ(p) ≥ λ(q) along every positive edge p → q and λ(p) > λ(q) along every
negative edge. P is *stratified* when it has one. Stratum k is the set of rules whose
head predicate has λ = k.

**Definition 5.4 (iterated fixpoint).** Let P be stratified with strata 0, …, K. Put
M₋₁ = ∅. For k = 0, …, K, let M_k be the least fixpoint, above M_{k−1}, of

  T_k(I) = M_{k−1} ∪ {h : a rule of stratum k has every bᵢ ∈ I and every cⱼ ∉ M_{k−1}}.

The *iterated fixpoint* of P is M_K.

**Definition 5.5 (stable model).** For a set I ⊆ B, the *reduct* P^I deletes every rule
with some cⱼ ∈ I and deletes the negative body of every remaining rule. I is a *stable
model* of P when I is the least model of P^I.

**Definition 5.6 (polarity).** Build formulas from atoms with conjunction, the
existential quantifier, and `unknown`. An occurrence of an atom in a formula has *even*
polarity when an even number of `unknown`s enclose it, and *odd* polarity otherwise.

**Definition 5.7 (closed-world assumption).** The *closed-world assumption* for a
predicate p reads ¬p(a) as true exactly when p(a) is not derivable.

## Propositions

**Proposition 5.1 (stratified iff no negative cycle).** P is stratified if and only if
its dependency graph has no cycle that contains a negative edge.

*Proof.* Suppose λ is a stratification and a cycle p₀ → p₁ → … → p₀ has a negative edge.
λ never increases along the cycle and strictly decreases at the negative edge, so
λ(p₀) < λ(p₀), which is false. Conversely, suppose no cycle contains a negative edge.
Every edge inside a strongly connected component lies on a cycle, so every edge inside a
component is positive. The condensation is acyclic. Define λ on components from the
sinks up: λ(X) is the maximum over edges X → Y of λ(Y) + 1 for a negative edge and λ(Y)
for a positive one, and 0 at a sink. Give every predicate its component's value. An edge
inside a component joins equal values and is positive, and an edge between components
meets the inequality by construction. ∎

**Proposition 5.2 (a stratified program has one stable model).** If P is stratified, its
iterated fixpoint M is a stable model, and it is the only one. The stable model does not
depend on the stratification chosen.

*Proof sketch.* A negative body atom c of a stratum-k rule has λ(c) < k, so c ∈ M if and
only if c ∈ M_{k−1}. The reduct P^M therefore keeps a stratum-k rule exactly when T_k
can fire it, and its least model, built stratum by stratum, is M. For uniqueness, let I
be stable and show by induction on k that I and M agree on the atoms of strata ≤ k. The
reduct's stratum-k rules are chosen by I's atoms of lower strata, which agree with M by
the induction hypothesis. The least model's atoms of strata ≤ k come from rules with
heads in those strata only, because a positive body never climbs a stratum. The
definition of a stable model does not mention λ, so the model is the same for every
stratification. ∎

**Proposition 5.3 (a negative cycle gives no model or several).** The program
{p ← not q, q ← not p} has the two stable models {p} and {q}. The program {p ← not p}
has none.

*Proof.* For the first program, the reduct by {p} deletes q's rule and keeps p ← with an
empty body, whose least model is {p}. The case {q} is symmetric. The reduct by ∅ keeps
both rules as facts, with least model {p, q} ≠ ∅, and the reduct by {p, q} deletes both,
with least model ∅. For the second program, the reduct by ∅ is {p ←} with least model
{p}, and the reduct by {p} is empty with least model ∅. Neither candidate is stable. ∎

A procedure that fires a rule when its negative body is absent, and never retracts,
reaches {p} on the first program when p's rule runs first and {q} when q's rule runs
first. The outcome is a function of the order. On the second program the procedure
fires p's rule and then finds its own conclusion violating the rule's condition. A
stratified program has neither defect, because the iterated fixpoint finishes each
negative body's stratum before reading it.

**Proposition 5.4 (polarity decides direction).** Let φ be evaluated over a set F of
facts, with `(unknown ψ)` true when ψ has no solution over F. If every occurrence of the
predicate p in φ has even polarity, adding p-facts to F can only make φ true. If every
occurrence has odd polarity, adding p-facts can only make φ false.

*Proof.* By induction on φ. An atom is monotone in its own predicate and constant in
the others. A conjunction and an existential of formulas monotone in p are monotone in
p. `unknown` turns a monotone formula into an antitone one and an antitone formula into
a monotone one, and it adds one to the count of enclosing `unknown`s. ∎

`(forall ?y (implies (childOf ?x ?y) (asleep ?y)))` is
`(unknown (thereExists ?y (and (childOf ?x ?y) (unknown (asleep ?y)))))`. `childOf` has
odd polarity and `asleep` has even polarity, so an arriving `childOf` fact can withdraw
the conclusion and an arriving `asleep` fact can supply it. A plain `(unknown S)` has
every atom of S at odd polarity, so an arrival can only withdraw.

**Proposition 5.5 (the predicate graph over-approximates).** Ground P over its terms and
build the graph of Definition 5.2 on ground atoms. A negative cycle of the ground graph
maps onto a closed walk of the predicate graph through a negative edge, so a stratified
program has a ground graph with no negative cycle. The converse fails.

*Proof.* Replacing each ground atom by its predicate maps an edge to an edge with the
same label, and a cycle to a closed walk. A closed walk splits into cycles, and the
negative edge lies on one of them. For the converse, take even(0) and even(s(x)) ← not even(x). The ground graph has
the edges even(sⁿ⁺¹(0)) → even(sⁿ(0)), all negative and acyclic, while the predicate
graph has a negative loop on `even`. ∎

**Proposition 5.6 (one write, one place to look).** Let G be a dependency graph with no
negative cycle. Adding one rule creates a negative cycle only through one of the edges
the rule adds. Removing a rule, or any edge, creates none.

*Proof.* A cycle that uses none of the added edges lies in G. Every cycle of a subgraph
is a cycle of G. ∎

## What the engine computes

- **`(unknown S)` is negation as failure over level 6.** It holds while the registry
  finds no solution of S, so a forward-derived fact counts and a fact reachable only by
  backward chaining does not
  ([naf.md](https://github.com/vaelii/vaelii/blob/main/docs/naf.md#evaluated-over-the-registry);
  `naf_test/unknown-holds-for-what-is-not-derivable`). An open `(unknown S)` asks for the
  complement of the domain, and its prover refuses it
  (`naf_test/unknown-refuses-an-open-goal`).
- **`unknown` reads belief.** A stored `S` that a defeat holds OUT is not derivable, so
  `(unknown S)` holds of a defeated default
  (`naf_test/unknown-holds-of-a-defeated-default`).
- **An `unknown` antecedent blocks its firing as an exception does.** Each `unknown`
  antecedent is an independent block condition, so the rule is blocked when any one
  holds. An `exceptWhen` query is one condition, and its conjuncts block only together
  ([naf.md](https://github.com/vaelii/vaelii/blob/main/docs/naf.md#in-a-rule-antecedent);
  `naf_test/multiple-unknowns-block-if-any-holds`). A guarded firing confers `:default`
  whatever its antecedents' classes
  (`naf_test/a-guarded-firing-over-monotonic-facts-confers-default`).
- **`forall` is the nested negation.** The engine canonicalizes it into the nested
  `unknown` above, so the two spellings are one rule with one handle. An arrival can
  release a nested negation, so the engine joins such a rule again whether or not the
  blocked set moved
  ([naf.md](https://github.com/vaelii/vaelii/blob/main/docs/naf.md#forall-is-sugar-for-a-nested-unknown);
  `naf_test/forall-desugars-to-a-nested-unknown`).
- **A justification has no out-list.** Nothing about a negative condition is stored. The
  engine re-evaluates it on the triggers an exception uses, so a block arrives and leaves
  with its blocker
  ([defenses.md](https://github.com/vaelii/vaelii/blob/main/docs/defenses.md#naf-is-re-evaluated-never-an-out-list);
  `naf_test/retracting-the-blocker-takes-the-guard-defeat-out`).
- **A cycle through negation is refused at assert time** with `:type :not-stratified`.
  The graph has rule and predicate nodes, and its edges fan out over the `genl` spec
  closure, which over-approximates as Proposition 5.5 does. Positive recursion is
  accepted. The walk starts from the rule being asserted, as Proposition 5.6 permits, and
  a `genl` edge that would close a cycle is refused too
  ([exceptions.md](https://github.com/vaelii/vaelii/blob/main/docs/exceptions.md#stratification);
  `stratification_test/a-two-rule-cycle-through-negation-is-refused`,
  `stratification_test/mutual-positive-recursion-is-accepted`,
  `stratification_test/a-cycle-that-closes-only-through-a-genl-subtype-is-refused`).
  A derived edge that would close one is dropped and listed by `violations`.
- **The settle uses strata only to refuse.** It runs a fixpoint loop bounded at 16 passes
  and does not order evaluation by stratum. The settled state is unique, and the states
  during a load are not
  ([exceptions.md](https://github.com/vaelii/vaelii/blob/main/docs/exceptions.md#a-derived-edge-is-dropped-not-thrown);
  [defenses.md](https://github.com/vaelii/vaelii/blob/main/docs/defenses.md#the-settle-loop-is-bounded-not-ordered-by-strata)).
- **A closed extent grants the closed-world assumption for one predicate in one context.**
  Under a visible `(closed_extent_predicate P)`, the absence of `(P a)` answers
  `(not (P a))`, and a closed-extent negative is a negative edge of the graph
  ([naf.md](https://github.com/vaelii/vaelii/blob/main/docs/naf.md#a-closed-extent-not-p-a-without-a-stored-negative);
  `naf_test/a-closed-extent-answers-the-negative-from-the-absence-of-a-positive`).

The engine gives no witness for an `(unknown (thereExists ?x S))` and no counterexample
for a `forall`, and a query does not expand a rule
([naf.md](https://github.com/vaelii/vaelii/blob/main/docs/naf.md#limitations)).

## Worked example

```clojure run
(def kb (v/open-kb {}))
(defn refusal [f]
  (try (f) :stored (catch clojure.lang.ExceptionInfo e (:type (ex-data e)))))

;; Birds walk unless they are known to fly.
(run! #(v/assert kb % 'CxNaf {:strength :monotonic})
      '[(set/forwardRule (implies (and (bird ?x) (unknown (flies ?x))) (walks ?x)))
        (bird Kiwi)])
(v/ask? kb '(walks Kiwi) 'CxNaf)
;=> true
(v/defeat-class kb (v/handle-of kb '(walks Kiwi) 'CxNaf))
;=> :default
(def kiwi-flies (v/assert kb '(flies Kiwi) 'CxNaf {}))
(v/ask? kb '(walks Kiwi) 'CxNaf)
;=> false
(:reason (v/why-not kb '(walks Kiwi) 'CxNaf))
;=> :unsupported
(v/retract! kb kiwi-flies)
;=> {:removed-sentexes 2, :removed-justifications 1}
(v/ask? kb '(walks Kiwi) 'CxNaf)
;=> true
(v/ask? kb '(unknown (flies ?x)) 'CxNaf)
;=> false

;; A universal: vacuously true for Bob, and supplied by an arrival for Ann.
(run! #(v/assert kb % 'CxHome {:strength :monotonic})
      '[(set/forwardRule
          (implies (and (person ?x) (forall ?y (implies (childOf ?x ?y) (asleep ?y))))
                   (all_kids_asleep ?x)))
        (person Bob)
        (person Ann)
        (childOf Ann Cy)])
[(v/ask? kb '(all_kids_asleep Bob) 'CxHome) (v/ask? kb '(all_kids_asleep Ann) 'CxHome)]
;=> [true false]
(def cy-asleep (v/assert kb '(asleep Cy) 'CxHome {:strength :monotonic}))
(v/ask? kb '(all_kids_asleep Ann) 'CxHome)
;=> true

;; Stratification: a cycle through negation is refused, positive recursion is not.
(refusal #(v/assert kb '(set/forwardRule (implies (and (node ?x) (unknown (q ?x))) (p ?x)))
                    'CxLoop {:strength :monotonic}))
;=> :stored
(refusal #(v/assert kb '(set/forwardRule (implies (and (node ?x) (unknown (p ?x))) (q ?x)))
                    'CxLoop {:strength :monotonic}))
;=> :not-stratified
(refusal #(v/assert kb '(set/forwardRule (implies (and (node ?x) (unknown (r ?x))) (r ?x)))
                    'CxLoop {:strength :monotonic}))
;=> :not-stratified
(refusal #(v/assert kb '(set/forwardRule
                         (implies (and (parentOf ?x ?y) (ancestorOf ?y ?z)) (ancestorOf ?x ?z)))
                    'CxLoop {:strength :monotonic}))
;=> :stored

;; A genl edge closes a cycle in one direction and not in the other.
(refusal #(v/assert kb '(set/forwardRule
                         (implies (and (bird ?x) (unknown (flightless ?x))) (penguin ?x)))
                    'CxTax {:strength :monotonic}))
;=> :stored
(refusal #(v/assert kb '(genl penguin flightless) 'CxTax {:strength :monotonic}))
;=> :not-stratified
(refusal #(v/assert kb '(genl flightless penguin) 'CxTax {:strength :monotonic}))
;=> :stored

;; The closed-world assumption for one predicate, in one context.
(run! #(v/assert kb % 'CxCalendar {:strength :monotonic})
      '[(closed_extent_predicate month_of_year) (month_of_year January)])
(def open-jan (v/assert kb '(month_of_year January) 'CxOpen {:strength :monotonic}))
[(v/ask? kb '(not (month_of_year Smarch)) 'CxCalendar)
 (v/ask? kb '(not (month_of_year January)) 'CxCalendar)
 (v/ask? kb '(not (month_of_year Smarch)) 'CxOpen)]
;=> [true false false]
(:reason (v/why-not kb '(month_of_year Smarch) 'CxCalendar))
;=> :closed-extent
```

The retraction of `(flies Kiwi)` removes two sentexes: the fact and the guard defeat the
firing placed on `(walks Kiwi)`. The conclusion is believed again with nothing
re-derived.

`(genl penguin flightless)` makes every `penguin` fact answer a `flightless` query. The
rule concluding `penguin` would then read its own conclusion through `unknown`, which is
a one-rule cycle through negation. `(genl flightless penguin)` adds edges in the other
direction only, and no cycle passes through a negative edge.

## Exercises

### On paper

**5.1.** Find a stratification and the iterated fixpoint of
a ← b, not c; b ← d; c ← e, not f; d; e.

**5.2.** Find every stable model of {p ← not q, q ← not p, r ← p, r ← q}. Which atoms
hold in every stable model, and which in some? Compare with `bravely` and `cautiously`
in [Defeasible reasoning](defeasible-reasoning.md).

**5.3.** Show that {p ← not p, p ← q, q} has exactly one stable model, although it
contains the rule of Proposition 5.3 that had none.

**5.4.** Give the polarity of each atom in `(unknown (and (flies ?x) (adult ?x)))` and in
`(unknown (thereExists ?c (and (parentOf ?c ?x) (unknown (alive ?c)))))`. For each, which
arrivals can withdraw the conclusion of a rule carrying it as an antecedent?

**5.5.** Ground even(0) and even(s(x)) ← not even(x) over the terms 0, s(0), s²(0) and
s³(0). Give a stratification of the ground program and its iterated fixpoint.

**5.6.** The engine fans each antecedent's edge out over the `genl` spec closure. Show
that the graph's edge set grows with the set of `genl` edges, and conclude that a
retraction of a `genl` edge never needs the stratification walk.

### At the REPL

**5.7.** Write one rule with two `unknown` antecedents, `(unknown (qq ?x))` and
`(unknown (ss ?x))`, and one rule with `(exceptWhen (and (qq ?x) (ss ?x)) …)`, both over
`(pp ?x)`. Assert `(pp Aa)`, then `(qq Aa)`, then `(ss Aa)`, and report both conclusions
after each step.

**5.8.** In a fresh KB, assert `(genl penguin flightless)` first and the penguin rule of
the session second. Which write is refused? Which proposition says the check must run on
both kinds of write?

**5.9.** Assert even(0) and even(s(x)) ← not even(x) with a `succ` relation. Is it
refused? Rewrite the program with two predicates `even` and `odd` and no negation, and
check `(odd N1)`, `(even N2)` and `(odd N3)`.

**5.10.** In the walking context, assert `(bird Opus)` and `(flies Opus)` at `:default`,
then `(not (flies Opus))` at `:monotonic`. Does Opus walk? Name the two units' results
that combine to give the answer.
