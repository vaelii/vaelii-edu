# Sentences, contexts and canonical form

These slides summarize [the unit](../canonical-form.md).

## The question

- The engine stores each piece of knowledge under one integer handle.
- Two spellings of one sentence in one context reach the same handle.
- Two different sentences reach two handles.
- The engine decides which spellings are one sentence by computing a canonical form.
- The unit proves that the pick of one spelling per class depends on the class alone.

## Sentences and sentexes (Definitions 1.1, 1.2)

- A formula with no free variable is a sentence.
- A rule `(implies A C)` is a sentence whose variables are read as universally quantified.
- A literal holding a free variable is a pattern.
- A sentex is a pair (s, c) of a sentence s and a context c.
- The store is a finite partial function from sentexes to handles.

## Equivalence, orbit and canonical form (Definitions 1.3–1.5)

- An equivalence ~ on X is a reflexive, symmetric and transitive relation.
- The classes [x] = {y ∈ X : y ~ x} of an equivalence partition X.
- The orbits G·x = {g·x : g ∈ G} of a group action are the classes of an equivalence.
- A canonical form c : X → X keeps each x in its class: c(x) ~ x.
- A canonical form gives equivalent elements one value: x ~ y implies c(x) = c(y).

## The spelling group of a rule (Definition 1.6)

- A renaming applies a bijection of variable names to every occurrence.
- An antecedent permutation reorders the antecedents and keeps the held-back ones in their written order.
- An argument permutation reorders a ground literal's arguments within the positions a declaration lets commute.
- The comparison converse writes `(greaterThan a b)` as `(lessThan b a)`.
- Two spellings are alpha-equivalent when a renaming takes one to the other.

## Held-back literals (Definition 1.7)

- A deferred literal, such as `lessThan`, `different` or `unknown`, consumes bindings instead of producing them.
- A rule's recursive literal is the antecedent that names the rule's own consequent predicate.
- Canonicalization keeps the relative order of the held-back literals, the deferred and the recursive ones, as written.
- The order of the held-back literals decides which test the planner runs first.
- Two spellings that differ only in the order of two deferred literals are two handles.

## A canonical form decides the equivalence (Propositions 1.1, 1.2)

- Proposition 1.1: for a canonical form c, x ~ y holds exactly when c(x) = c(y).
- Proof: c(x) = c(y) gives x ~ c(x) = c(y) ~ y, and transitivity gives x ~ y.
- Condition 2 applied to the pair (c(x), x) gives the idempotence c(c(x)) = c(x).
- Proposition 1.2: for finite orbits and a total order <, c(x) = min(G·x) is a canonical form.
- Proof: x ~ y gives G·x = G·y, so the two minima coincide.

## Blind order, then numbering (Proposition 1.3)

- The procedure sorts a rule's antecedents with a comparator that ignores variable names.
- The procedure breaks each remaining tie by the least form any order of the tied antecedents produces.
- The procedure then numbers the variables `?var0`, `?var1`, … by first occurrence.
- Proposition 1.3: the result is the same for alpha-equivalent spellings.
- Proof idea: numbering by first occurrence erases a renaming ρ, so both spellings give one candidate set.

## Canonicalization decides graph isomorphism (Proposition 1.4)

- Proposition 1.4: a canonical form under renaming and antecedent permutation decides graph isomorphism.
- The rule r(G) has antecedents `(e ?vi ?vj)` and `(e ?vj ?vi)` per edge and `(node ?vi)` per vertex.
- A renaming that maps r(G)'s antecedent set onto r(H)'s is an edge-preserving vertex bijection.
- The rules r(G) and r(H) therefore share a canonical form exactly when G ≅ H.
- A canonicalizer correct on every input and polynomial would give a polynomial graph isomorphism algorithm.

## Splitting, and the disjunctive head (Propositions 1.5, 1.6)

- Proposition 1.5: `(implies (or A B) C)` is equivalent to `(implies A C)` and `(implies B C)` together.
- Proof: (A ∨ B) → C and (A → C) ∧ (B → C) are false in the same assignments.
- Splitting m disjunctions of n1, …, nm disjuncts and p conjuncts gives n1 · … · nm · p rules.
- Proposition 1.6: no conjunction of definite rules is equivalent to `(implies A (or C D))`.
- Proof idea: definite rules have intersection-closed models, and the models {A, C} and {A, D} intersect in a non-model.

## AC and ACI normal forms (Definition 1.8, Proposition 1.7)

- An AC function F is associative and commutative, and an ACI function is also idempotent.
- Proposition 1.7: flattening nested AC applications into one sorted argument list gives a canonical form.
- The ACI normal form also drops repeats after the sort and replaces a one-argument application by its argument.
- Proof idea: under AC a ground term denotes the multiset of its arguments, which a sorted list represents.
- The engine flattens an `associative` application, drops an `idempotent` repeat and sorts a commuting one.

## Symmetry, the converse and splitting, in a session

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def a (v/assert kb '(siblingOf Bob Ann) 'CxCanon {}))
(def b (v/assert kb '(siblingOf Ann Bob) 'CxCanon {}))
(= a b)
;=> true
(v/sentence-of (v/canonical-sentex kb '(greaterThan 3 2) 'CxCanon))
;=> (lessThan 2 3)
(count (v/assert kb '(implies (or (cat ?x) (dog ?x))
                              (and (pet_kind ?x) (furry ?x)))
                 'CxCanon {}))
;=> 4
```

- The shipped KB declares `siblingOf` symmetric, so its ground facts sort.
- The split rule returns a vector of four handles, the 2 · 2 rules of Proposition 1.5.

## Renaming and antecedent order, in a session

```clojure run
(def kb (v/open-kb {}))
(def s1 '(implies (and (livesIn ?x ?c) (cold_place ?c)) (owns_coat ?x)))
(def s2 '(implies (and (cold_place ?t) (livesIn ?w ?t)) (owns_coat ?w)))
(= (v/assert kb s1 'CxCanon {}) (v/assert kb s2 'CxCanon {}))
;=> true
(v/sentence-of (v/canonical-sentex kb s2 'CxCanon))
;=> (implies (and (cold_place ?var0) (livesIn ?var1 ?var0)) (owns_coat ?var1))
(def c1 (v/assert kb '(implies (dog ?x) (animal ?x)) 'CxCanon {}))
(def c2 (v/assert kb '(implies (not (animal ?x)) (not (dog ?x))) 'CxCanon {}))
(= c1 c2)
;=> false
```

- Two alpha-equivalent spellings with their antecedents in two orders reach one handle.
- A contrapositive is an equivalent sentence the canonical form does not identify.

## Exercises

- [Exercises 1.1–1.3](../canonical-form.md#on-paper) ask for the renaming group and the antecedent orders of a rule.
- [Exercises 1.4–1.7](../canonical-form.md#on-paper) ask for a name-sorting counterexample, a split count, an intersection proof and an ACI form.
- [Exercises 1.8–1.10](../canonical-form.md#at-the-repl) check a `commutative` declaration, deferred antecedent order and two refusals at the REPL.
