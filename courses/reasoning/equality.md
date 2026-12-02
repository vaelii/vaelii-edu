# Equality

- **Covers:** the equivalence closure of stated identities and its representative; ground
  congruence by rewriting to representatives; the unique-name assumption as negation as
  failure over the closure; and schematic equations as a terminating rewrite system,
  with what confluence adds.
- **Not here:** reifying a function application to a constant →
  [nat.md](https://github.com/vaelii/vaelii/blob/main/docs/nat.md); identity across
  contexts as a modelling choice → [Coreference](../../textbook/coreference.md).
- **Assumes:** [Identity](../../textbook/identity.md),
  [Canonical form](canonical-form.md),
  [Preorders and closures](preorders-and-closures.md).

Two names can denote one thing. The engine keeps the names distinct until an equation
says otherwise, and then answers every question about one name with the facts of both.
This unit gives the closure an equation set generates, proves that rewriting to a
representative decides ground congruence, and shows what a terminating rewrite system
can and cannot decide about equations with variables.

## Definitions

**Definition 7.1 (equivalence closure).** For a set E of pairs over a set V, the
*equivalence closure* ≈_E is the least equivalence relation on V containing E. Its
classes form a *partition* of V.

**Definition 7.2 (representative).** A *representative function* for a partition is a
map r: V → V with r(x) ≈ x, constant on each class. Given a total order on V, the
*least-member* representative maps each x to the least member of its class.

**Definition 7.3 (congruence).** An equivalence ≡ on ground terms is a *congruence* when
sᵢ ≡ tᵢ for every i implies f(s₁, …, s_n) ≡ f(t₁, …, t_n). The *congruence closure* of a
set of ground equations is the least congruence containing it.

**Definition 7.4 (unique-name assumption).** Under the *unique-name assumption* two
names denote different things unless the closure of the stated equations puts them in
one class.

**Definition 7.5 (rewrite system).** A *rewrite rule* l → r is a pair of terms whose
right side has no variable the left side lacks. A term s *rewrites* to t when some
subterm of s is lσ for a substitution σ and t replaces it by rσ. A *normal form* is a
term with no rewrite. A rewrite system is *terminating* when no infinite rewrite
sequence exists, and *confluent* when any two terms reachable from one term have a
common reduct.

**Definition 7.6 (reduction order).** A *reduction order* is a well-founded strict
order ≻ on terms that is closed under substitution (s ≻ t implies sσ ≻ tσ) and under
context (s ≻ t implies u[s] ≻ u[t]).

**Definition 7.7 (unit weight).** The *weight* w(t) of a term is the number of
occurrences of symbols and variables in it, function symbols included. |t|ₓ is the
number of occurrences of the variable x in t.

**Definition 7.8 (critical pair).** Let l₁ → r₁ and l₂ → r₂ be rules with disjoint
variables, and let a non-variable subterm u of l₁ unify with l₂ by the most general
unifier σ. The pair (r₁σ, l₁σ[r₂σ at u]) is a *critical pair*. It *joins* when both
terms have a common reduct.

## Propositions

**Proposition 7.1 (the closure is connectivity).** x ≈_E y if and only if x and y are
connected in the undirected graph with edge set E.

*Proof.* Connectivity is reflexive, symmetric and transitive, and it contains E, so it
contains ≈_E. Every equivalence containing E contains each path's endpoints by
transitivity, so it contains connectivity. ∎

Union-find maintains the classes under added pairs in near-linear time. A removed pair
can split a class, which union-find does not undo, so a closure that supports retraction
recomputes the affected classes.

**Proposition 7.2 (a least-member representative is order independent).** The
least-member representative is a function of the partition and the order alone. Two
sequences of the same pairs, added in any order, give the same representative.

*Proof.* By Proposition 7.1, the partition is a function of the set E. The least member
of a class is a function of the class and the order. ∎

A representative chosen as the first name seen would depend on arrival order. The
engine's representative is the least member under a content order, with one refinement:
a name a `rewriteOf` deprecates is never chosen while another member is preferred.

**Proposition 7.3 (representatives decide ground congruence over constants).** Let E be
a set of equations between constants, ≈ its equivalence closure with representative r,
and ≡ the congruence closure of E on ground terms. Let r̂ replace every constant in a term
by its representative. Then s ≡ t if and only if r̂(s) = r̂(t).

*Proof.* The relation r̂(s) = r̂(t) is an equivalence. It is a congruence, because
r̂(f(s₁, …, s_n)) = f(r̂(s₁), …, r̂(s_n)). It contains E, because two constants equated by
E share a representative. So it contains the least such congruence ≡. Conversely, every
constant c satisfies c ≡ r(c), since ≈ lies in ≡, and induction on terms gives s ≡ r̂(s)
for every s. If r̂(s) = r̂(t), then s ≡ r̂(s) = r̂(t) ≡ t. ∎

An equation between compound terms, such as f(a) = b, falls outside Proposition 7.3, and
deciding its congruence closure needs a congruence-closure algorithm over the term graph.
The engine reifies a ground application of a reifiable function to a constant before the
closure reads it, which brings such an equation back to constants.

**Proposition 7.4 (the unique-name assumption is antitone).** Let D_E be the set of pairs
the closure of E keeps apart. If E ⊆ E′, then D_{E′} ⊆ D_E.

*Proof.* ≈_E ⊆ ≈_{E′} by Proposition 7.1, and D_E is the complement of ≈_E. ∎

`different` is negation as failure over the closure, and an added equation can withdraw a
conclusion drawn from it, as an added fact withdraws one drawn from `unknown`.

**Proposition 7.5 (a reduction order makes rewriting terminate).** If ≻ is a reduction
order and l ≻ r for every rule, every rewrite sequence is finite.

*Proof.* A rewrite replaces lσ by rσ inside a context. Closure under substitution gives
lσ ≻ rσ, and closure under context gives s ≻ t for the whole terms. An infinite rewrite
sequence would be an infinite descending chain, which well-foundedness rules out. ∎

**Proposition 7.6 (two equations no reduction order orients).**

1. No reduction order orients f(x, y) → f(y, x) or its mirror.
2. If |r|ₓ > |l|ₓ for some x, then w(rσ) > w(lσ) for some σ, so no order that decreases
   weight under every substitution orients l → r.

*Proof.* For the first, suppose f(x, y) ≻ f(y, x). The substitution exchanging x and y
gives f(y, x) ≻ f(x, y), and transitivity gives f(x, y) ≻ f(x, y), which contradicts
irreflexivity. The mirror is the same argument. For the second, unit weights give

  w(lσ) − w(rσ) = w(l) − w(r) + Σₓ (|l|ₓ − |r|ₓ)(w(σx) − 1).

Choose σ mapping x to a term heavier than |w(l) − w(r)| + 1 and every other variable to
a constant. The sum is then negative. ∎

The Knuth–Bendix order with unit weights orients l → r when w(l) > w(r), or when the
weights tie and a symbol precedence ranks l above r, provided |l|ₓ ≥ |r|ₓ for every x.
That order is a reduction order.

**Proposition 7.7 (confluence by critical pairs).** A terminating rewrite system is
confluent if and only if every critical pair joins. In a terminating and confluent
system, two terms are equal in the equational theory if and only if they have the same
normal form.

*Proof sketch.* The critical pair lemma shows that a system is locally confluent exactly
when every critical pair joins. Newman's lemma shows, by well-founded induction on ≻,
that a terminating locally confluent system is confluent. In a confluent and terminating
system every term has one normal form, and two terms joined by a chain of equation
steps have the same one, which is the Church–Rosser property. ∎

**Proposition 7.8 (a fixed rule order is sound and can miss an equation).** Let a
procedure normalize a term by trying rules in a fixed order. Its result is equal to the
term in the equational theory. Without confluence, two terms equal in the theory can get
different results.

*Proof.* Each step replaces lσ by rσ, an instance of an equation. For the second claim,
take twice(twice(x)) → quad(x) and twice(twice(x)) → four(x). The terms quad(a) and
four(a) are equal in the theory and are both normal forms. ∎

## What the engine computes

- **Three relations feed one closure.** `rewriteOf`, `sameAs` and `equals` merge two
  ground names into one class. The representative is chosen on content: a preferred,
  undeprecated member first, then a constant before a reified `nat/` or `cx/` constant,
  then the lexicographically smallest symbol
  ([equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md#choosing-the-representative);
  `equality_test/same-as-states-no-preference-so-the-smaller-symbol-represents`).
- **A merge restates every fact that names a retired term.** Each such sentex gets a
  derived twin under the representative, justified by the original and the equation.
  The original stays stored and is superseded: it is not believed, does not match, and
  `why-not` reports `:superseded`. Retracting the equation sweeps the twins and revives
  the originals
  ([equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md#what-a-merge-does);
  `equality_test/retracting-the-equality-sweeps-the-twins-and-revives-the-originals`).
- **Ground congruence is the migration.** The inverted term index finds a merged term at
  any nesting depth, and migration rewrites it there, which is Proposition 7.3 applied
  to the stored content
  ([equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md#congruence-comes-free);
  `equality_test/a-merged-term-nested-inside-a-compound-is-rewritten-too`).
- **An equation is forced-monotonic.** No defeat hides a merge, and only a retraction of
  a premise it rests on undoes one. `(functional P)` with two `:monotonic` facts naming
  different symbols derives `(equals V1 V2)`. A collision with a `:default` fact is a
  nogood instead
  ([equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md#functional-infers-equality-instead-of-throwing);
  `equality_test/a-collision-merges-only-when-both-facts-are-monotonic`).
- **An equation applies where it is visible.** A merge stated in a context applies there
  and in every context that sees it, and a context that does not see it keeps the names
  apart
  ([equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md#scope-context-and-re-election);
  `equality_test/an-equation-is-answered-only-where-it-is-visible`).
- **The unique-name assumption holds.** `(different A B)` is provable when A and B share
  no class. It is not assertible, it refuses an open argument, and a rule it guards is
  re-checked when a merge arrives or leaves
  ([equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md#the-unique-name-assumption-survives);
  `equality_test/different-tracks-the-closure-in-both-directions`). A term marked
  `indeterminate_term` suspends it for its class.
- **A schematic equation is a rewrite rule.** The engine orients it by the Knuth–Bendix
  order with unit weights and refuses a permutative equation. Rules are tried in a
  content-sorted order, so the normal form does not depend on arrival order even for a
  non-confluent set. A pair of rules whose critical pair does not join is recorded as a
  `:non-confluent` violation, and the engine does not complete the set. An overlap of a
  rule with itself is not checked
  ([equational.md](https://github.com/vaelii/vaelii/blob/main/docs/equational.md#confluence--surfaced-not-completed);
  [equational.md](https://github.com/vaelii/vaelii/blob/main/docs/equational.md#orientation-and-termination);
  `rewrite_test/orient-picks-the-shrinking-direction`,
  `rewrite_test/non-joining-pairs-surfaces-inter-rule-conflicts`).

The engine has no E-unification or paramodulation, so a goal open on both sides returns
the stated equations only. It has no Knuth–Bendix completion and no AC-rewriting
([equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md#what-is-not-built)).

## Worked example

```clojure run
(def kb (v/open-kb {}))
(defn refusal [f]
  (try (f) :stored (catch clojure.lang.ExceptionInfo e (:type (ex-data e)))))

;; A merge, its representative, and the restated fact.
(def born (v/assert kb '(bornIn Obama Honolulu) 'CxPol {:strength :monotonic}))
(def same (v/assert kb '(sameAs Obama BarackObama) 'CxPol {:strength :monotonic}))
[(v/representative kb 'Obama 'CxPol) (v/equiv-class kb 'Obama 'CxPol)]
;=> [BarackObama #{Obama BarackObama}]
(:reason (v/why-not kb born))
;=> :superseded
(map :sentence (v/sentexes-matching kb '(bornIn ?x Honolulu) 'CxPol))
;=> ((bornIn BarackObama Honolulu))
[(v/ask? kb '(bornIn Obama Honolulu) 'CxPol) (v/ask? kb '(bornIn BarackObama Honolulu) 'CxPol)]
;=> [true true]
(v/ask? kb '(bornIn BarackObama Honolulu) 'CxOther)
;=> false

;; Retracting the equation gives the original spelling back.
(v/retract! kb same)
;=> {:removed-sentexes 2, :removed-justifications 1}
(map :sentence (v/sentexes-matching kb '(bornIn ?x Honolulu) 'CxPol))
;=> ((bornIn Obama Honolulu))

;; The closure is symmetric and transitive, and different reads it.
(run! #(v/assert kb % 'CxChain {:strength :monotonic}) '[(sameAs Aa Bb) (sameAs Bb Cc)])
[(v/ask? kb '(sameAs Cc Aa) 'CxChain)
 (v/ask? kb '(different Aa Cc) 'CxChain)
 (v/ask? kb '(different Aa Dd) 'CxChain)]
;=> [true false true]

;; functional merges two monotonic values, and defeats a default one.
(run! #(v/assert kb % 'CxFam {:strength :monotonic})
      '[(functional birthMotherOf) (birthMotherOf Tom Mary) (birthMotherOf Tom MrsSmith)])
(v/same-class? kb 'Mary 'MrsSmith 'CxFam)
;=> true
(run! #(v/assert kb % 'CxFam2 {:strength :monotonic})
      '[(functional birthMotherOf) (birthMotherOf Ann Sue)])
(def kate (v/assert kb '(birthMotherOf Ann Kate) 'CxFam2 {}))
[(v/ask? kb '(birthMotherOf Ann Kate) 'CxFam2) (v/same-class? kb 'Sue 'Kate 'CxFam2)]
;=> [false false]

;; A schematic equation is oriented toward the lighter side.
(def gf (v/assert kb '(equals (grandfather_of ?x) (fatherOf (fatherOf ?x))) 'CxEq
                  {:strength :monotonic}))
(def chain (v/assert kb '(parent_chain (fatherOf (fatherOf Tom))) 'CxEq
                     {:strength :monotonic}))
(map :sentence (v/sentexes-matching kb '(parent_chain ?x) 'CxEq))
;=> ((parent_chain (grandfather_of Tom)))
(refusal #(v/assert kb '(equals (rel ?x ?y) (rel ?y ?x)) 'CxEq {:strength :monotonic}))
;=> :not-well-formed

;; Two rules with one left side: the critical pair does not join.
(def quad-rule (v/assert kb '(equals (twice (twice ?x)) (quad ?x)) 'CxConf
                         {:strength :monotonic}))
(v/ask? kb '(equals (twice (twice Aa)) (quad Aa)) 'CxConf)
;=> true
(def four-rule (v/assert kb '(equals (twice (twice ?x)) (four ?x)) 'CxConf
                         {:strength :monotonic}))
(set (map :violation (v/violations kb)))
;=> #{:non-confluent}
[(v/ask? kb '(equals (twice (twice Aa)) (four Aa)) 'CxConf)
 (v/ask? kb '(equals (twice (twice Aa)) (quad Aa)) 'CxConf)]
;=> [true false]
```

The representative is `BarackObama` because it sorts before `Obama`. The stored
`(bornIn Obama Honolulu)` is superseded and its twin carries the fact, so a read under
either name answers.

The last two answers show Proposition 7.8 at work. Rules are tried in content order, and
`(four ?x)` sorts before `(quad ?x)`, so `(twice (twice Aa))` normalizes to
`(four Aa)`. `(quad Aa)` is already a normal form, and the instance of the first stated
equation is no longer answered.

## Exercises

### On paper

**7.1.** E = {(a, b), (c, d), (b, e)} over V = {a, b, c, d, e, f}. Give the partition and
the least-member representative of each class under alphabetical order. Then remove
(a, b) and give the partition again.

**7.2.** With E = {a = b}, decide by Proposition 7.3 whether g(f(a), c) ≡ g(f(b), c) and
whether f(a) ≡ f(c).

**7.3.** Let E = {f(a) = b}. Show that f(f(a)) ≡ f(b) in the congruence closure, and that
rewriting constants to representatives alone does not decide it.

**7.4.** Orient each equation by the Knuth–Bendix order with unit weights, or say why it
cannot be oriented: fatherOf(fatherOf(x)) = grandfather_of(x); g(x, x) = h(x);
k(x) = m(x, x); f(x, y) = f(y, x).

**7.5.** For the rules twice(twice(x)) → quad(x) and twice(twice(x)) → four(x), compute
the critical pair. Then compute the critical pairs of the single rule
twice(twice(x)) → quad(x) with itself, overlapping at the inner `twice`, and decide
whether they join.

**7.6.** A rule concludes `(distinctPair ?x ?y)` from `(different ?x ?y)`. Which
proposition says the engine must re-check its firings when an equation arrives, and in
which direction can the arrival move belief?

### At the REPL

**7.7.** State `(rewriteOf Zed Ann)`, then `(sameAs Ann Bea)`. Which representative does
the class take, and is `Ann` deprecated? Compare with the representative the plain
alphabetical rule would pick.

**7.8.** In a context that sees `CxPol`, state the merge of the session there instead.
Which contexts answer `(bornIn BarackObama Honolulu)`?

**7.9.** In a fresh context, state only `(equals (twice (twice ?x)) (quad ?x))`, and ask
whether `(twice (twice (twice (twice Aa))))` equals `(quad (quad Aa))`. Show the
rewrite steps.
