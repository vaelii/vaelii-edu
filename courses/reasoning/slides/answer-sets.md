# Dilemmas as answer sets

These slides summarize [the unit](../answer-sets.md).

## The question

- A dilemma is two sides of equal strength that cannot both hold.
- The engine believes both sides and reports the pair, by Proposition 4.6.
- The unit asks what follows however the dilemmas are resolved, and how to choose among the resolutions.
- Answer set programming states the choices, the constraints and the objective.
- The optimal answer sets of that program are the resolutions.

## Programs with choices (Definitions 11.1–11.3)

- A choice rule {h} ← body allows h to be chosen true or false when the body holds.
- An integrity constraint forbids its body, and a weak constraint costs w at level ℓ when its body holds.
- The reduct P^I adds h ← body for each choice rule {h} ← body with h ∈ I.
- I is an answer set when I is the least model of P^I and satisfies every integrity constraint.
- An optimal answer set has the least cost vector, compared lexicographically from the highest level.

## Resolutions and classes (Definitions 11.4, 11.5)

- A nogood is a set of members that cannot all be believed.
- Withdrawing R withdraws R and every member whose only derivations use a member of R.
- A resolution is a least set R whose withdrawal withdraws a member of every nogood.
- A datum is cautious when every resolution believes it, brave when some does, and excluded when none does.
- The engine names the classes `:true`, `:supportable` and `:false`, with `:supportable` brave and not cautious.

## Choices, and founded derivations (Propositions 11.1, 11.2)

- Proposition 11.1 takes a program of facts, choice rules with fact bodies, and integrity constraints.
- Its answer sets are the facts plus each subset of the choice heads that violates no constraint.
- Proposition 11.2 takes the fact reached(r), the rule reached(y) ← reached(x), picked(x, y), and choices picked(b, c), picked(c, b).
- No answer set holds reached(b), while the completion has a model with both picks and reached(b).
- Proof: the reduct's least model starts at reached(r), and no picked edge leaves r.

## Resolutions are keep-most labelings (Proposition 11.3)

- Proposition 11.3 encodes each member m as a choice atom kept(m) and each nogood as an integrity constraint.
- A weak constraint of weight 1 charges each member not kept.
- When no member derives from another, the optimal answer sets keep exactly the complements of resolutions.
- Proof: Proposition 11.1 makes the answer sets the complements of hitting sets, and the cost counts the hitting set.
- With two members per nogood, a resolution is a minimum vertex cover, and that problem is NP-hard.

## Shared members and derived data (Propositions 11.4, 11.5)

- Proposition 11.4: for 𝒩 = {{a, b}, {b, c}}, the only resolution is {b}, so a and c are cautious.
- The member b is excluded, and a reading per dilemma would classify every member brave.
- With a third nogood {a, c}, the resolutions are the three pairs, and no member is cautious.
- Proposition 11.5: in a dilemma {p, q}, a datum from p alone is brave and not cautious.
- A datum derived from p or from q is cautious, and one derived from p and q together is excluded.

## Components and a committed labeling (Definition 11.6, Propositions 11.6, 11.7)

- The conflict graph joins nogoods that share a member, and a component is a connected component of that graph.
- Proposition 11.6: the resolutions are the unions of one resolution per component, so k independent dilemmas have 2ᵏ.
- Proof: components share no member, so a set hits 𝒩 exactly when each part hits its component.
- Proposition 11.7: the belief of any one resolution holds every cautious datum and no excluded datum.
- An extra objective level that makes the optimum unique makes every datum cautious or excluded.

## What the engine computes

- `settle` builds no program for a default/default clash, so both sides stay believed.
- The `:brave-cautious` reasoner answers `bravely` and `cautiously` by withdrawing each resolution's members, with no solver.
- A cluster past its caps is classified `:supportable`, which claims neither forced nor excluded.
- `do/label` solves a program of `set/assumptionRule`, `set/solveRule`, `set/hardConstraint` and `set/softConstraint` rules with clingo or clasp.
- The objective ranks soft constraints, then defeated choices, and every classification turns off the content-keyed tiebreak.

## Derived data in one dilemma, in a session

```clojure run
(def kb (v/open-kb {}))
(def kb (v/add-reasoner kb :brave-cautious))
(run! #(v/assert kb % 'CxVote)
      '[(set/forwardRule (implies (pacifist ?x) (has_ethical_stance ?x)))
        (set/forwardRule (implies (not (pacifist ?x)) (has_ethical_stance ?x)))
        (set/forwardRule
         (implies (and (pacifist ?x) (not (pacifist ?x))) (weird ?x)))
        (pacifist Dick) (not (pacifist Dick))])
(for [s '[(pacifist Dick) (has_ethical_stance Dick) (weird Dick)]]
  [(v/ask? kb s 'CxVote) (v/ask? kb (list 'bravely s) 'CxVote)
   (v/ask? kb (list 'cautiously s) 'CxVote)])
;=> ([true true false] [true true true] [true false false])
```

- Each resolution withdraws one side, so `has_ethical_stance` survives both and `weird` survives neither.
- Base belief withdraws no side, so base belief holds all three data.

## A shared member, in a session

```clojure run
(def kb (v/open-kb {}))
(def kb (v/add-reasoner kb :brave-cautious))
(run! #(v/assert kb % 'CxUniverse {:strength :monotonic})
      '[(genlCx CxPoll CxPollA) (genlCx CxPoll CxPollB)
        (genlCx CxPoll CxPollC)])
(v/assert kb '(pacifist Joan) 'CxPollA)
(v/assert kb '(not (pacifist Joan)) 'CxPollB)
(v/assert kb '(not (pacifist Joan)) 'CxPollC)
[(v/ask? kb '(pacifist Joan) 'CxPoll)
 (v/ask? kb '(bravely (pacifist Joan)) 'CxPoll)
 (v/ask? kb '(cautiously (not (pacifist Joan))) 'CxPoll)]
;=> [true false true]
```

- Each `(not (pacifist Joan))` is a separate sentex, so the two nogoods share `(pacifist Joan)`.
- Withdrawing that one member is the only resolution of size 1, as in Proposition 11.4.

## A keep-most program, in a session

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(genlCx CxCover CxWell) 'CxUniverse {:strength :monotonic})
(run! #(v/assert kb % 'CxCover)
      '[(candidate Aa) (candidate Bb) (candidate Cc)
        (clashesWith Aa Bb) (clashesWith Bb Cc)
        (set/assumptionRule (implies (candidate ?x) (kept ?x)))
        (set/hardConstraint
         (implies (and (clashesWith ?x ?y) (kept ?x) (kept ?y))
                  (bothKept ?x ?y)))])
(def plan (v/assert kb '(do/label CxCover CxKeep) 'CxCover))
[(:count plan) (set (map (comp set :true) (:labelings plan)))]
;=> [1 #{#{(kept Aa) (kept Cc)}}]
```

- The path Aa–Bb–Cc has the one resolution {Bb}, so the one labeling keeps Aa and Cc.
- Closing the triangle with `(clashesWith Aa Cc)` gives three labelings, one per kept candidate.

## Exercises

- [Exercises 11.1–11.3](../answer-sets.md#on-paper) compute answer sets with costs, classify a path of three nogoods, and count independent resolutions.
- [Exercises 11.4–11.6](../answer-sets.md#on-paper) classify a datum with a second derivation, find hitting sets of three defaults, and add a level-0 tiebreak.
- [Exercises 11.7–11.9](../answer-sets.md#at-the-repl) extend `CxPoll` with `CxPollD`, solve exercise 11.2's program, and add a soft constraint to `CxCover`.
