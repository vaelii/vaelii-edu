# Sentences, contexts and canonical form

- **Covers:** the sentex as a sentence paired with a context; the equivalence on spellings
  that the store identifies; and canonical forms as one representative per class. The
  unit treats the group actions behind variable renaming, antecedent order and argument
  order, the splitting of a disjunctive antecedent, and the equivalences the store does
  not identify.
- **Not here:** which spellings of a name are legal →
  [naming.md](https://github.com/vaelii/vaelii/blob/main/docs/naming.md); equality between
  terms, which identifies denotations and not spellings → [Equality](equality.md).
- **Assumes:** [Rules](../../textbook/rules.md), [Contexts](../../textbook/contexts.md),
  [Relation properties](../../textbook/relation-properties.md).

The engine stores each piece of knowledge under one integer handle. Two spellings of one
sentence in one context reach the same handle, and two different sentences reach two.
The engine decides which spellings are one sentence by computing a canonical form. This
unit states the mathematics of that decision: an equivalence relation on spellings, a
function that picks one member of each class, and the proof that the pick depends on the
class alone.

## Definitions

**Definition 1.1 (term, literal, sentence, pattern).** A *term* is a symbol, a number, a
string, a variable (a symbol starting with `?`), or a compound `(f t1 … tn)` of a function
symbol and terms. A *predication* is a compound `(P t1 … tn)` whose functor is a
predicate. A *literal* is a predication or its negation `(not …)`. A *formula* is a
literal, or a connective (`and`, `implies`, `not`) applied to formulas. A formula with
no free variable is a *sentence*. A rule `(implies A C)` holding variables is a sentence:
its variables are read as universally quantified over the whole rule. A literal holding
a free variable is a *pattern*. A pattern reaches the engine as a goal or as an
antecedent of a rule, and the store holds no pattern on its own
([glossary](https://github.com/vaelii/vaelii/blob/main/docs/glossary.md#f)).

**Definition 1.2 (sentex).** A *sentex* is a pair (s, c) of a sentence s and a context
c. The store is a finite partial function from sentexes to handles. Two sentexes with
one handle are one stored item: one belief label, one set of justifications, one
retraction.

**Definition 1.3 (equivalence, class, quotient).** A relation ~ on a set X is an
*equivalence* when it is reflexive, symmetric and transitive. The *class* of x is
[x] = {y ∈ X : y ~ x}. The classes partition X, and the set of classes is the quotient
X/~.

**Definition 1.4 (group action, orbit).** A group G *acts* on X when each g ∈ G gives a
map x ↦ g·x with e·x = x and (gh)·x = g·(h·x). The *orbit* of x is G·x = {g·x : g ∈ G}.
The relation "y lies in the orbit of x" is an equivalence, and its classes are the
orbits.

**Definition 1.5 (canonical form).** Let ~ be an equivalence on X. A function c : X → X
is a *canonical form* for ~ when, for all x and y in X:

1. c(x) ~ x, and
2. x ~ y implies c(x) = c(y).

**Definition 1.6 (the spelling group of a rule).** Fix a rule r with variable set V and
antecedent list (a1, …, ak). Four kinds of change act on r:

- a *renaming*, a bijection of variable names applied to every occurrence;
- an *antecedent permutation*, a reordering of the antecedents that keeps the relative
  order of the *held-back* antecedents (Definition 1.7);
- an *argument permutation* of a ground literal or a ground compound, within the
  positions a declaration lets commute (`symmetric`, `commutative`,
  `commutativeInArgs`, `commutativeInArgAndRest`);
- the *comparison converse*, which writes `(greaterThan a b)` as `(lessThan b a)`.

The changes generate a group acting on the spellings of r. Two spellings are
*alpha-equivalent* when a renaming takes one to the other.

**Definition 1.7 (held-back literal).** A *deferred* literal consumes bindings instead
of producing them: `evaluate`, `lessThan`, `different`, `unknown` and the other names on
`sentex/deferred-predicates`. A rule's *recursive* literal is the antecedent that names
the rule's own consequent predicate. Both kinds are *held back*: canonicalization keeps
their relative order as written
([canonicalization.md](https://github.com/vaelii/vaelii/blob/main/docs/canonicalization.md#canonical-literal-order)).

**Definition 1.8 (AC and ACI terms).** A binary function F is *associative* when
F(F(a, b), c) = F(a, F(b, c)), *commutative* when F(a, b) = F(b, a), and *idempotent*
when F(a, a) = a. An *AC theory* holds the first two equations for F, and an *ACI
theory* holds all three.

## Propositions

**Proposition 1.1.** Let c be a canonical form for ~. Then x ~ y if and only if
c(x) = c(y), and c(c(x)) = c(x) for every x.

*Proof.* The forward direction is condition 2. For the converse, suppose c(x) = c(y). By
condition 1, x ~ c(x) = c(y) ~ y, and transitivity gives x ~ y. For idempotence, c(x) ~
x by condition 1, so condition 2 applied to the pair (c(x), x) gives c(c(x)) = c(x). ∎

A canonical form therefore decides the equivalence by one equality test, and a store
keyed by c(x) holds one entry per class.

**Proposition 1.2 (least member of the orbit).** Let G act on X with finite orbits, and
let < be a total order on X. Then c(x) = min(G·x) is a canonical form for the orbit
relation.

*Proof.* The minimum exists because the orbit is finite and < is total. c(x) lies in
G·x, so c(x) ~ x. If x ~ y then G·x = G·y, and the two minima coincide. ∎

The engine does not enumerate orbits. Proposition 1.2 still states what its procedure
must compute: some function of the orbit alone. Proposition 1.3 shows how a procedure
reaches such a function without reading the variable names it is given.

**Proposition 1.3 (blind order, then numbering).** Order a rule's antecedents with a
comparator that ignores variable names. Break each remaining tie by the least form that
any order of the tied antecedents produces. Then number the variables `?var0`, `?var1`,
… by first occurrence. The result is the same for alpha-equivalent spellings.

*Proof sketch.* Let r' = ρ·r for a renaming ρ. A comparator that ignores variable names
returns the same comparison for an antecedent of r and its image in r', so the sort
produces the same sequence of tie groups. Within a tie group, the candidate orders of r'
are the images under ρ of the candidate orders of r. Numbering by first occurrence
erases ρ, since it replaces each variable by the position of its first occurrence. So
each candidate of r' numbers to the same form as the matching candidate of r. The least
form over the same set of numbered candidates is the same form. ∎

The comparator must ignore variable names. A comparator that sorted `(livesIn ?a ?b)`
against `(livesIn ?b ?a)` by the names would order two alpha-equivalent spellings
differently, and Exercise 1.4 asks for such a pair.

**Proposition 1.4 (canonicalization is as hard as graph isomorphism).** Computing a
canonical form for rules under renaming and antecedent permutation decides graph
isomorphism.

*Proof.* Encode a finite graph G with vertex set {1, …, n} as the rule r(G) whose
antecedents are `(e ?vi ?vj)` and `(e ?vj ?vi)` for each edge {i, j}, plus `(node ?vi)`
for each vertex i, and whose consequent is the ground literal `(graph_seen Marker)`. The
antecedents of r(G) are pairwise distinct. A renaming that maps the antecedent set of
r(G) onto the antecedent set of r(H) is a bijection of vertices that preserves edges,
which is a graph isomorphism. Conversely, an isomorphism gives such a renaming. So r(G)
and r(H) lie in one orbit exactly when G ≅ H, and by Proposition 1.1 they share a
canonical form exactly then. The encoding takes time linear in the size of G. ∎

A canonicalizer that is correct on every input and runs in polynomial time would give a
polynomial algorithm for graph isomorphism, and none is known. The engine's page states
where its search costs O(k²) numberings: a tie group whose literals are
distinguishable, and the joinless automorphic case it prunes by the consequent
([canonicalization.md](https://github.com/vaelii/vaelii/blob/main/docs/canonicalization.md#canonical-literal-order)).

**Proposition 1.5 (splitting).** For formulas A, B, C1 and C2 with free variables
read universally,

1. `(implies (or A B) C)` is equivalent to the conjunction of `(implies A C)` and
   `(implies B C)`, and
2. `(implies A (and C1 C2))` is equivalent to the conjunction of `(implies A C1)` and
   `(implies A C2)`.

A rule whose antecedent is a conjunction of m disjunctions with n1, …, nm disjuncts and
whose consequent conjoins p literals splits into n1 · … · nm · p rules.

*Proof.* Under any assignment, (A ∨ B) → C is false exactly when C is false and one of A
and B is true. The pair (A → C) ∧ (B → C) is false in exactly the same assignments. The
second equivalence is the same argument with the roles exchanged: A → (C1 ∧ C2) is false
exactly when A is true and one of C1 and C2 is false. A universal quantifier distributes
over a conjunction, so both equivalences hold with the variables bound. Distributing the
conjunction of m disjunctions gives the n1 · … · nm conjunctions of one disjunct from
each, and part 2 multiplies the count by p. ∎

**Proposition 1.6 (a disjunctive head is not a set of rules).** No conjunction of
definite rules, each of the form `(implies (and B1 … Bk) H)` with H an atom, is
equivalent to `(implies A (or C D))`.

*Proof.* A set of definite rules is closed under intersection of models: if two
interpretations satisfy every rule, so does the interpretation making true only the
atoms both make true. Take the propositional case. The interpretations {A, C} and {A, D}
satisfy A → (C ∨ D), and their intersection {A} does not. So the models of A → (C ∨ D)
are not closed under intersection, and no set of definite rules has those models. ∎

Proposition 1.6 is the mathematics behind the refusal of `or` in a conclusion. The engine
refuses `(implies A (or C D))` as `:not-well-formed` and routes a disjunctive choice to
the solver ([canonicalization.md](https://github.com/vaelii/vaelii/blob/main/docs/canonicalization.md#where-or-cannot-go)).
The solver's mathematics is stable-model semantics
([solving.md](https://github.com/vaelii/vaelii/blob/main/docs/solving.md)).

**Proposition 1.7 (AC and ACI normal forms).** Fix a total order on ground terms. For an
AC function F, flatten nested applications of F into one argument list and sort it. The
result is a canonical form for the AC theory on ground terms. For an ACI function, also
drop each argument equal to its neighbour after the sort, and replace a one-argument
application by its argument. The result is a canonical form for the ACI theory.

*Proof sketch.* Under associativity and commutativity, a ground term F(…) built from
arguments that do not apply F denotes the multiset of those arguments, and two terms are
equal in the theory exactly when their multisets are equal. A sorted list is a
representation of a multiset that two equal multisets share. Under idempotence, the
multiset becomes a set, and a sorted list without repeats represents a set. Apply the
argument innermost-first, so each argument is already in normal form when its parent is
sorted. ∎

## What the engine computes

The engine's canonicalization is a function on spellings that satisfies Definition 1.5
for the group of Definition 1.6, plus the rewrites of Propositions 1.5 and 1.7. Each
claim below is stated on the page that owns it.

- **Rules identical up to variable names, antecedent order, symmetric or commuting
  argument order, and comparison direction share one handle**
  ([canonicalization.md](https://github.com/vaelii/vaelii/blob/main/docs/canonicalization.md);
  `canon_test/rules-dedup-up-to-variable-names-and-literal-order`,
  `canon_test/symmetric-arguments-canonicalize-to-one-sentex`,
  `canon_test/comparison-siblings-fold-onto-less-than`).
- **The canonical form is idempotent** (`canon_test/canonicalization-is-idempotent`), the
  second half of Proposition 1.1.
- **Argument sorting applies to ground literals and ground compounds only.** A pattern
  keeps its written order, and a match probes each order a stored fact could hold
  ([canonicalization.md](https://github.com/vaelii/vaelii/blob/main/docs/canonicalization.md#symmetric-arguments-sorted--ground-literals-only)).
  A pattern sorted with its variables last would move its ground argument into another
  slot and miss the stored fact.
- **Held-back literals keep their relative order**, so two spellings that differ only in
  the order of two deferred literals are two handles
  ([canonicalization.md](https://github.com/vaelii/vaelii/blob/main/docs/canonicalization.md#canonical-literal-order)).
  The group of Definition 1.6 excludes those permutations on purpose: the order decides
  which test the planner runs first.
- **A disjunctive antecedent and a conjunctive consequent split** into the product of
  Proposition 1.5, and `assert` returns the vector of handles
  ([canonicalization.md](https://github.com/vaelii/vaelii/blob/main/docs/canonicalization.md#polycanonicalization-one-rule-written-several-stored);
  `disjunctive_antecedent_test/a-disjunctive-antecedent-and-a-conjunctive-consequent-store-the-product`).
  A rule over 16 alternatives is refused as `:disjunction-too-wide`.
- **Declared function marks reshape a ground application** as Proposition 1.7 describes:
  `associative` flattens, `idempotent` drops a repeat, and a commuting mark sorts
  ([canonicalization.md](https://github.com/vaelii/vaelii/blob/main/docs/canonicalization.md#a-functions-terms-reshaped-by-declaration)).

The engine stops short of logical equivalence. Validity in first-order logic is
undecidable, so no canonical form identifies every pair of equivalent sentences. The
engine's page lists the changes that fold, and a contrapositive is not on the list: the
session below stores `(implies (dog ?x) (animal ?x))` and its contrapositive under two
handles.

## Worked example

The session writes into its own context, `CxCanon`. `siblingOf` is declared symmetric in
the shipped KB, so its ground facts sort.

```clojure run
(def kb (starter/load-into (v/open-kb {})))

;; Two spellings of a symmetric fact are one sentex.
(def a (v/assert kb '(siblingOf Bob Ann) 'CxCanon {}))
(def b (v/assert kb '(siblingOf Ann Bob) 'CxCanon {}))
(= a b)
;=> true
(v/sentence-of (v/canonical-sentex kb '(siblingOf Bob Ann) 'CxCanon))
;=> (siblingOf Ann Bob)

;; The comparison converse: only the lessThan direction is stored.
(v/sentence-of (v/canonical-sentex kb '(greaterThan 3 2) 'CxCanon))
;=> (lessThan 2 3)

;; Renaming and antecedent order: two spellings, one handle.
(def r1 (v/assert kb '(implies (and (livesIn ?x ?c) (cold_place ?c)) (owns_coat ?x))
                  'CxCanon {}))
(def r2 (v/assert kb '(implies (and (cold_place ?town) (livesIn ?who ?town)) (owns_coat ?who))
                  'CxCanon {}))
(= r1 r2)
;=> true
(v/sentence-of (v/canonical-sentex kb '(implies (and (cold_place ?town) (livesIn ?who ?town))
                                                (owns_coat ?who))
                                   'CxCanon))
;=> (implies (and (cold_place ?var0) (livesIn ?var1 ?var0)) (owns_coat ?var1))
(v/readable-sentence (v/canonical-sentex kb '(implies (and (cold_place ?town) (livesIn ?who ?town))
                                                      (owns_coat ?who))
                                         'CxCanon))
;=> (implies (and (cold_place ?town) (livesIn ?who ?town)) (owns_coat ?who))

;; Splitting: two alternatives times two conjuncts.
(def rs (v/assert kb '(implies (or (cat ?x) (dog ?x)) (and (pet_kind ?x) (furry ?x)))
                  'CxCanon {}))
(vector? rs)
;=> true
(count rs)
;=> 4

;; A contrapositive is an equivalent sentence the canonical form does not identify.
(def c1 (v/assert kb '(implies (dog ?x) (animal ?x)) 'CxCanon {}))
(def c2 (v/assert kb '(implies (not (animal ?x)) (not (dog ?x))) 'CxCanon {}))
(= c1 c2)
;=> false
```

The session compares handles with `=` and prints none. `readable-sentence` restores the
variable names of the spelling the canonical sentex was built from, through the varmap
`{?var0 ?town, ?var1 ?who}`.

## Exercises

### On paper

**1.1.** Show that "r' is a renaming of r" is an equivalence on rules. Name the group
whose action it is.

**1.2.** A rule has the antecedents `(p ?x)`, `(q ?y)` and `(r ?x ?y)`, none held back.
How many antecedent orders does it have? After the blind sort of Proposition 1.3, how many
candidate orders remain to compare?

**1.3.** Give a rule of k antecedents of one binary predicate, sharing no variable, whose
k! orders all number to the same antecedent list. Explain why only the consequent can
then separate the orders.

**1.4.** Give two alpha-equivalent rules that a procedure sorting antecedents by their
variable names, before numbering, stores as two different forms.

**1.5.** How many rules does
`(implies (and (or A B) (or C D E)) (and F G))` store? Which proposition gives the
count?

**1.6.** Prove that the models of a set of definite rules are closed under intersection.
Then show that `(implies (and A B) C)` has this property and `(implies A (or C D))` does
not.

**1.7.** F is associative, commutative and idempotent, and A < B < C in the term order.
Give the normal form of `(F A (F B A) (F C B))`.

### At the REPL

**1.8.** Declare a ternary predicate of your own `commutative` in a fresh context, assert
one fact in two argument orders, and compare the handles. Read the stored order with
`v/canonical-sentex`.

**1.9.** Write a rule with two deferred antecedents, `(lessThan ?a ?b)` and
`(different ?x ?y)`, and assert it twice, once with each deferred order. Then assert a
third spelling that moves only the non-deferred antecedents. Which handles are equal?

**1.10.** Ask `v/check` about `(not (or (dog Rex) (cat Rex)))` and about
`(implies (dog ?x) (or (pet ?x) (stray ?x)))`. Which proposition explains the second
refusal?
