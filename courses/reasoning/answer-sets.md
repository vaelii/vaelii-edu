# Dilemmas as answer sets

- **Covers:** choice rules, constraints and stable models with choices; optimal answer
  sets under a lexicographic objective; the resolutions of a set of dilemmas as minimum
  hitting sets; brave and cautious consequences; independent components; and what the
  engine's two classifiers compute.
- **Not here:** how a defeat class decides a nogood →
  [Defeasible reasoning](defeasible-reasoning.md); installing clingo or clasp →
  [asp.md](https://github.com/vaelii/vaelii/blob/main/docs/asp.md#installing-it).
- **Assumes:** [Dilemmas and choices](../../textbook/dilemmas.md),
  [Defeasible reasoning](defeasible-reasoning.md),
  [Negation as failure and stratification](negation-as-failure.md).

A dilemma is two sides of equal strength that cannot both hold. The engine believes both
and reports the pair (Proposition 4.6). This unit asks what follows however the dilemmas
are resolved, and how to choose among the resolutions. Answer set programming states the
choices, the constraints and the objective, and its optimal models are the resolutions.

## Definitions

**Definition 11.1 (program with choices).** A ground program over atoms B has four kinds
of rule:

- a *choice rule* {h} ← b₁, …, bₘ, which allows h to be chosen true or false when the
  body holds;
- a *normal rule* h ← b₁, …, bₘ, not c₁, …, not cₙ;
- an *integrity constraint* ← b₁, …, bₘ, not c₁, …, not cₙ, which forbids its body;
- a *weak constraint*, which costs w at level ℓ when its body holds.

**Definition 11.2 (answer set).** For I ⊆ B, the reduct P^I is built as in Definition 5.5,
and each choice rule {h} ← body contributes h ← body when h ∈ I and nothing otherwise. I
is an *answer set* when I is the least model of P^I and satisfies every integrity
constraint.

**Definition 11.3 (optimal answer set).** The *cost* of an answer set is the vector that
gives, at each level, the sum of the weights of the weak constraints whose bodies it
satisfies. An answer set is *optimal* when its cost vector is least in the lexicographic
order that compares the highest level first.

**Definition 11.4 (resolution).** Let 𝒩 be a family of nogoods over a set M of members,
each nogood a set of members that cannot all be believed. Withdrawing R ⊆ M withdraws R
and every member whose only derivations use a member of R. R *hits* 𝒩 when withdrawing
it withdraws a member of every nogood. A *resolution* is a hitting set of least
cardinality. When no member derives from another, R hits 𝒩 exactly when every nogood
meets R.

**Definition 11.5 (brave, cautious, excluded).** Let belief under R be belief with the
members of R withdrawn. A datum is *cautious* when every resolution believes it, *brave*
when some resolution does, and *excluded* when none does. The engine's names for the three
classes are `:true`, `:supportable` and `:false`, where `:supportable` is brave and not
cautious.

**Definition 11.6 (component).** The *conflict graph* joins two nogoods that share a
member. A *component* of 𝒩 is a connected component of that graph.

## Propositions

**Proposition 11.1 (choices and constraints alone).** If P has only facts, choice rules
whose bodies are facts, and integrity constraints, its answer sets are the sets of facts
together with any subset of the choice heads that violates no constraint.

*Proof.* For such an I, the reduct holds the facts and the rules h ← body for the chosen
h ∈ I. Its least model is the facts and those heads. An atom of I that is neither a fact
nor a choice head has no rule in P^I, so I is the least model exactly when it holds the
facts and choice heads only. ∎

**Proposition 11.2 (an answer set has no self-supporting loop).** Let P hold the fact
reached(r), the rule reached(y) ← reached(x), picked(x, y), and choice rules for
picked(b, c) and picked(c, b). No answer set holds reached(b). The completion of P, which
reads each derived atom as true exactly when some rule body for it holds, has a model
with both picks and reached(b).

*Proof.* In any answer set, the least model of the reduct starts from reached(r), and no
rule body with reached(r) fires, since r has no picked edge. So reached(b) and reached(c)
are absent. In the completion, reached(b) ↔ reached(c) ∧ picked(c, b) and
reached(c) ↔ reached(b) ∧ picked(b, c), which both picks and both atoms true satisfy. ∎

An answer set derives an atom only by a chain that starts at a fact, which is what a
reachability constraint needs.

**Proposition 11.3 (resolutions are the keep-most labelings).** Let no member derive from
another. Encode each member m as a choice atom kept(m), each nogood N as the integrity
constraint ← kept(m₁), …, kept(mₖ), and a weak constraint of weight 1 for each member not
kept. The optimal answer sets keep
exactly the complements of resolutions.

*Proof.* Weak constraints do not change which sets are answer sets. By Proposition 11.1,
the answer sets are the kept sets that contain no whole nogood, which are the complements of the hitting sets. The cost is the number of members
not kept, the size of the hitting set, so the optimal ones are the least hitting sets. ∎

With two members per nogood a hitting set is a vertex cover of the graph whose edges are
the nogoods. Minimum vertex cover is NP-hard, so no known exact method is polynomial on
a cluster of interacting dilemmas.

**Proposition 11.4 (a shared member is excluded).** Let 𝒩 = {{a, b}, {b, c}}. The only
resolution is {b}, so a and c are cautious and b is excluded. With a third nogood {a, c},
the resolutions are the three pairs, and each member is brave and not cautious.

*Proof.* No single member other than b meets both nogoods, and b does, so {b} is the
unique hitting set of size 1. In the triangle no single member meets all three nogoods,
and every pair does. Each member lies outside exactly one pair, so each is kept by one
resolution and dropped by two. ∎

A reading per dilemma, which would treat each nogood alone, finds two resolutions of
each and classifies every member brave. The minimum over the whole family is what
excludes b.

**Proposition 11.5 (derived data).** In a single dilemma {p, q}, a datum derived from p
alone is brave and not cautious, a datum derived from p or from q is cautious, and a
datum derived from p and q together is excluded. Belief with neither withdrawn holds all
three.

*Proof.* The resolutions are {p} and {q}. Each keeps exactly one side, so a datum with a
derivation from either side survives both, and a datum whose only derivation uses both
sides survives neither. ∎

**Proposition 11.6 (components multiply).** If 𝒩 splits into components 𝒩₁, …, 𝒩ₖ, the
resolutions of 𝒩 are the unions R₁ ∪ … ∪ Rₖ of a resolution of each component. A member's
class over 𝒩 equals its class over its component. k independent dilemmas have 2ᵏ
resolutions.

*Proof.* Components share no member, so a set hits 𝒩 exactly when its part in each
component hits that component, and its size is the sum of the parts' sizes. The sum is
least exactly when each part is least. A member of 𝒩ᵢ is kept by the union exactly when
it is kept by Rᵢ, and the other parts range freely. ∎

**Proposition 11.7 (classes and a committed labeling).** Cautious data are brave. If L is
the belief of any one resolution, every cautious datum is in L and no excluded datum is.
If an extra objective level makes the optimum unique, every datum becomes cautious or
excluded.

*Proof.* The set of resolutions is nonempty, so "every" implies "some". L is one of the
resolutions over which the classes are defined. With one optimum, "some" and "every"
coincide. ∎

The last claim is why a classification must ignore any tiebreak a solver uses to make
its single answer stable.

## What the engine computes

- **A dilemma is represented, and a classification is asked for.** `settle` builds no
  program for a default/default clash, so both sides stay believed and `contradictions`
  reports the pair ([labeling.md](https://github.com/vaelii/vaelii/blob/main/docs/labeling.md#why-a-caller-has-to-ask)).
- **`bravely` and `cautiously` read Definition 11.5 without a solver.** The `:brave-cautious`
  reasoner withdraws each resolution's members in the dependency graph and reads belief,
  with no backend. A resolution is a least set of dilemma members, counted by sentex, and a
  member that a defeat drops by cascade counts as withdrawn
  ([labeling.md](https://github.com/vaelii/vaelii/blob/main/docs/labeling.md#the-solve-free-bracket);
  `asp_prover_test/solve-free-brave-cautious`,
  `asp_prover_test/classify-local-excludes-a-conclusion-drawn-from-both-sides`).
- **Coupled dilemmas are enumerated together, and independent ones apart**, as
  Proposition 11.6 allows (`asp_prover_test/classify-local-classifies-independent-dilemmas-apart`).
  A cluster past its caps is classified `:supportable`, which claims neither forced nor
  excluded (`grounded_in_region_test/a-cluster-past-either-cap-is-left-supportable`). The
  classification is sound, and complete within the caps.
- **`do/labeling` commits one resolution into a context.** It takes the resolution whose
  members sort first by content, and copies the kept side into a `genlCx` specialization
  at `:monotonic` ([labeling.md](https://github.com/vaelii/vaelii/blob/main/docs/labeling.md#dolabeling-ctx);
  `labeling_test/the-labeled-side-does-not-depend-on-assertion-order`).
- **`do/label` solves a program with choices.** `set/assumptionRule` is a choice rule,
  `set/solveRule` a normal rule, `set/hardConstraint` an integrity constraint, and
  `set/softConstraint` a weak one. A choice's body is proved over base belief, and the
  grounding is held in memory
  ([solving.md](https://github.com/vaelii/vaelii/blob/main/docs/solving.md#dolabel-base-into-mode)).
  A solve rule's atoms are read as in Proposition 11.2
  (`solve_rule_test/reachability-over-chosen-edges-is-founded-in-the-root`).
- **The objective has three levels.** Violated soft constraints come first, by caller
  priority. Defeated choices come second, which is Proposition 11.3's keep-most objective.
  A content-keyed tiebreak comes last, and every `do/label` mode and every classification
  turns it off, as Proposition 11.7 requires
  ([asp.md](https://github.com/vaelii/vaelii/blob/main/docs/asp.md#the-objective)).
- **`:all` writes each optimal answer set as an inert context, and `do/classify` reads
  them.** A choice head true in every labeling is `forced`, false in every one
  `excluded`, and otherwise `supportable`
  ([solving.md](https://github.com/vaelii/vaelii/blob/main/docs/solving.md#doclassify-into);
  `solve_context_test/classify-gathers-brave-cautious-over-labelings`). `:one` and `:sat`
  return one answer set and write nothing, and `:one` reports `:unsatisfiable` when the
  hard constraints admit no model.
- **`do/label` needs clingo or clasp, and the brave and cautious reading does not.**
  Without a backend `do/label` answers `:count 0` with `:reason :no-backend`
  ([asp.md](https://github.com/vaelii/vaelii/blob/main/docs/asp.md#getting-a-solver)).
- **A rule with a disjunctive head is refused at `assert`**, and the refusal names
  `assumptionRule`. A choice reaches a constraint only through a `set/solveRule`
  ([solving.md](https://github.com/vaelii/vaelii/blob/main/docs/solving.md#what-a-choice-constrains)).

## Worked example

The `do/label` forms need clingo or clasp. Without one, each answers `:count 0` with
`:reason :no-backend`, and the brave and cautious forms answer as shown.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :brave-cautious))

;; Proposition 11.5 over the Nixon diamond.
(run! #(v/assert kb % 'CxVote)
      '[(set/defaultRule (set/forwardRule (implies (quaker ?x) (pacifist ?x))))
        (set/defaultRule (set/forwardRule (implies (republican ?x) (not (pacifist ?x)))))
        (set/forwardRule (implies (pacifist ?x) (has_ethical_stance ?x)))
        (set/forwardRule (implies (not (pacifist ?x)) (has_ethical_stance ?x)))
        (set/forwardRule (implies (pacifist ?x) (opposes_war ?x)))
        (set/forwardRule (implies (and (pacifist ?x) (not (pacifist ?x))) (weird ?x)))])
(run! #(v/assert kb % 'CxVote {:strength :monotonic}) '[(quaker Dick) (republican Dick)])
(for [s '[(pacifist Dick) (has_ethical_stance Dick) (opposes_war Dick) (weird Dick)]]
  [(v/ask? kb s 'CxVote)
   (v/ask? kb (list 'bravely s) 'CxVote)
   (v/ask? kb (list 'cautiously s) 'CxVote)])
;=> ([true true false] [true true true] [true true false] [true false false])

;; A shared member: one context against two.
(run! #(v/assert kb % 'CxUniverse {:strength :monotonic})
      '[(genlCx CxPoll CxPollA) (genlCx CxPoll CxPollB) (genlCx CxPoll CxPollC)])
(def side-a (v/assert kb '(pacifist Joan) 'CxPollA))
(def side-b (v/assert kb '(not (pacifist Joan)) 'CxPollB))
(def side-c (v/assert kb '(not (pacifist Joan)) 'CxPollC))
(count (v/contradictions kb 'CxPoll))
;=> 2
[(v/ask? kb '(pacifist Joan) 'CxPoll)
 (v/ask? kb '(bravely (pacifist Joan)) 'CxPoll)
 (v/ask? kb '(cautiously (not (pacifist Joan))) 'CxPoll)]
;=> [true false true]

;; Proposition 11.3 and 11.4 as a program: keep the most candidates, no clash kept whole.
(run! #(v/assert kb % 'CxUniverse {:strength :monotonic}) '[(genlCx CxCover CxWell)])
(run! #(v/assert kb % 'CxCover {:strength :monotonic})
      '[(candidate Aa) (candidate Bb) (candidate Cc) (clashesWith Aa Bb) (clashesWith Bb Cc)])
(run! #(v/assert kb % 'CxCover)
      '[(set/assumptionRule (implies (candidate ?x) (kept ?x)))
        (set/hardConstraint
         (implies (and (clashesWith ?x ?y) (kept ?x) (kept ?y)) (bothKept ?x ?y)))])
(def plan (v/assert kb '(do/label CxCover CxKeep) 'CxCover))
[(:count plan) (set (map (comp set :true) (:labelings plan)))]
;=> [1 #{#{(kept Aa) (kept Cc)}}]
(def classes (v/assert kb '(do/classify CxKeep) 'CxCover))
(update-vals (select-keys classes [:forced :supportable :excluded]) set)
;=> {:forced #{(kept Aa) (kept Cc)}, :supportable #{}, :excluded #{(kept Bb)}}
(def triangle (v/assert kb '(clashesWith Aa Cc) 'CxCover {:strength :monotonic}))
(def plan (v/assert kb '(do/label CxCover CxKeep) 'CxCover))
[(:count plan) (set (map (comp set :true) (:labelings plan)))]
;=> [3 #{#{(kept Aa)} #{(kept Bb)} #{(kept Cc)}}]

;; Proposition 11.2: a loop of picked edges reaches nothing.
(run! #(v/assert kb % 'CxUniverse {:strength :monotonic}) '[(genlCx CxLoopy CxWell)])
(run! #(v/assert kb % 'CxLoopy {:strength :monotonic})
      '[(candidateEdge Bb Cc) (candidateEdge Cc Bb) (reached Rt) (target Bb)])
(run! #(v/assert kb % 'CxLoopy)
      '[(set/assumptionRule (implies (candidateEdge ?x ?y) (picked ?x ?y)))
        (set/inertRule (set/solveRule (implies (and (reached ?x) (picked ?x ?y)) (reached ?y))))
        (set/hardConstraint (implies (and (target ?x) (not (reached ?x))) (unreached ?x)))])
(select-keys (v/assert kb '(do/label CxLoopy CxReach :one) 'CxLoopy) [:count :reason])
;=> {:count 0, :reason :unsatisfiable}
(def root-edge (v/assert kb '(candidateEdge Rt Cc) 'CxLoopy {:strength :monotonic}))
(def reach (v/assert kb '(do/label CxLoopy CxReach) 'CxLoopy))
[(:count reach) (set (:derived reach))]
;=> [1 #{(reached Rt) (reached Bb) (reached Cc)}]
```

In `CxVote`, base belief holds `(weird Dick)`, because it holds both sides at once. No
resolution holds both, so `weird` is excluded, and `has_ethical_stance` follows from
either side, so it is cautious.

In `CxPoll` each `(not (pacifist Joan))` is a separate sentex in its own context, so the
two nogoods share the member `(pacifist Joan)`. Withdrawing that one member is the only
resolution of size 1, as in Proposition 11.4. A resolution counts sentexes, and two
contexts that state one sentence outnumber one context that states its negation.

In `CxCover` the path a–b–c has the one resolution {b}, and closing the triangle gives
three. In `CxLoopy` the only picks are the two edges between Bb and Cc, so Bb cannot be
reached and the hard constraint admits no model. The edge from Rt founds the chain.

## Exercises

### On paper

**11.1.** Compute the answer sets of the program with the choice rules {p} and {q}, the
rule r ← p, not q, and the constraint ← r. Which are optimal when each of p and q costs 1
at one level if not chosen?

**11.2.** Find every resolution of 𝒩 = {{a, b}, {b, c}, {c, d}} and classify each member.

**11.3.** Twenty independent Nixon diamonds stand in one context. How many resolutions
are there, and how many does the engine enumerate to classify one member? Use
Proposition 11.6.

**11.4.** In one dilemma {p, q}, a datum is derived from p and also from r, where r is
an uncontested fact. Classify it, and explain why base belief would give the same answer.

**11.5.** Three defaults a, b and c stand in one context. b's rules derive ¬a and ¬c,
and a's and c's rules derive ¬b₁ and ¬b₂, two denials of b. The nogoods are {a, ¬a},
{c, ¬c}, {b, ¬b₁} and {b, ¬b₂}. Find the least hitting sets when no derivation is known,
and the resolutions of Definition 11.4 when it is.

**11.6.** A solver adds a level-0 weight that differs for every choice atom. Show that
the set of optimal answer sets then has one member, and say what `do/classify` would report
if it read that one labeling.

### At the REPL

**11.7.** Extend `CxPoll` with a fourth context `CxPollD` below which `CxPoll` also sits,
holding `(pacifist Joan)`. Predict, then check, the brave and cautious readings of both
sides.

**11.8.** Build the program of exercise 11.2 with `candidate`, `clashesWith`, `kept` and
`bothKept`, solve it with `do/label`, and classify it.

**11.9.** In `CxCover` after the triangle, assert `(set/softConstraint (implies (kept Aa)
(disfavoured Aa)))` and solve again. How many labelings remain, and which?
