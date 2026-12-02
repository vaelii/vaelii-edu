# Defeasible reasoning

These slides summarize [the unit](../defeasible-reasoning.md).

## The question

- The grounded labelling of the previous unit only grows when premises are added.
- Common-sense reasoning needs a write to take a belief away.
- The belief "birds fly" is withdrawn for a bird observed not to fly.
- The engine withdraws a belief by a defeat that decides a clash, or by an exception that blocks a firing.
- The unit proves what each of the two mechanisms guarantees.

## Nogoods (Definition 4.1)

- A nogood at a context C is a finite set G of sentences believed at C that cannot all hold.
- The negation family is G = {S, `(not S)`}, and declarations such as `disjoint` and `functional` give others.
- The grounds of a nogood are the declarations and edges the conviction reads.
- The verdict weighs the members of a nogood and not its grounds.
- μ is the least class in G, and W holds the members of class μ.

## The verdict (Definition 4.2)

| μ | W | Verdict | Effect |
|---|---|---|---|
| d | {g} | defeat of g | the loser g leaves belief |
| d | two or more members | dilemma | all members stay believed and are reported |
| m | any | conflict | all members stay believed and are reported |

## Rebut, undercut, vantage and rounds (Definitions 4.3–4.5)

- A rebutting defeat attacks a conclusion with a rival conclusion, and the verdict decides their nogood.
- An undercutting defeat, the engine's `exceptWhen`, blocks one firing of one rule and asserts no rival.
- The vantages of a nogood are the maximal common descendants of its members' and grounds' contexts.
- A defeat placed at a vantage V hides its loser at every context of ↓V and at no other context.
- The defeated set O* adds the loser of every decided nogood, round by round, until a round adds none.

## The verdict reads classes only (Propositions 4.1, 4.2)

- Proposition 4.1: the verdict reads only the classes and the members of W, never an order.
- Proof idea: min and a set comprehension read no order, and only W = {g} names a loser.
- A tie between two `:default` members therefore has no loser.
- Proposition 4.2: with totally ordered classes, every nogood has exactly one of the three verdicts.
- With two incomparable classes x and y, the nogood {g, h} has no weakest member and no tie.

## The rounds, and the vantage (Propositions 4.3, 4.4)

- Proposition 4.3: the rounds O₀ ⊆ O₁ ⊆ … reach O* after at most |N| rounds.
- Proof idea: each round only adds to O inside the finite set N.
- O* is a function of W and C, because no step reads an order of W.
- Proposition 4.4: a context that does not see every context of S lies outside ↓V and keeps its belief.
- Proof: a context C ∈ ↓V sees V, and V sees all of S, so C sees all of S.

## Undercut, and defeasible logic (Proposition 4.5)

- Proposition 4.5: an exception that blocks every firing concluding S leaves S out of every nogood.
- Proof: a blocked firing supports nothing, so S has no valid justification unless another support holds S.
- Defeasible logic's facts, strict rules, defeasible rules and defeaters map to `:monotonic` premises, bare rules, `set/defaultRule` and `exceptWhen`.
- A priority r' > r compiles into an `exceptWhen` on r whose query is the body of r'.
- On a tie, defeasible logic concludes neither side, and the engine believes both and reports a dilemma.

## Argumentation (Definition 4.6, Proposition 4.6)

- An argumentation framework (A, ⇀) is a set of arguments with an attack relation.
- The grounded extension is the least fixpoint of F(S) = {a : S defends a}.
- A preferred extension is a maximal conflict-free set that defends each of its members.
- Proposition 4.6: mutual attack gives the grounded extension ∅ and the preferred extensions {a} and {b}.
- With a ⇀ b alone, the grounded extension and the one preferred extension are {a}.

## A defeat and an undercut, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxBirds {:strength :monotonic})
      '[(set/defaultRule (set/forwardRule (implies (bird ?x) (flies ?x))))
        (bird Opus) (not (flies Opus))])
(:reason (v/why-not kb '(flies Opus) 'CxBirds))
;=> :defeated
(run! #(v/assert kb % 'CxDodo {:strength :monotonic})
      '[(exceptWhen (heavy ?x)
          (set/defaultRule (set/forwardRule (implies (bird ?x) (flies ?x)))))
        (bird Dodo) (heavy Dodo)])
(:reason (v/why-not kb '(flies Dodo) 'CxDodo))
;=> :excepted
```

- The observation `(not (flies Opus))` at `:monotonic` defeats the `:default` expectation.
- The exception blocks the Dodo firing and asserts no rival, as Proposition 4.5 states.

## A dilemma and its two readings, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxNixon {:strength :monotonic})
      '[(set/defaultRule (set/forwardRule (implies (quaker ?x) (pacifist ?x))))
        (set/defaultRule
         (set/forwardRule (implies (republican ?x) (not (pacifist ?x)))))
        (quaker Nixon) (republican Nixon)])
(map :sentence (v/contradictions kb))
;=> ((contradicts (pacifist Nixon) (not (pacifist Nixon))))
(def kb (v/add-reasoner kb :brave-cautious))
[(v/ask? kb '(bravely (pacifist Nixon)) 'CxNixon)
 (v/ask? kb '(cautiously (pacifist Nixon)) 'CxNixon)]
;=> [true false]
```

- The engine's belief in both sides of the dilemma is credulous acceptance.
- `cautiously` gives the skeptical reading, a sentence true in every resolution of the standing dilemmas.

## A defeat placed at its vantage, in a session

```clojure run
(def kb (v/open-kb {}))
(def pip (v/assert kb '(flies Pip) 'CxSky {}))
(def sees (v/assert kb '(genlCx CxCage CxSky) 'CxUniverse
                    {:strength :monotonic}))
(def caged (v/assert kb '(not (flies Pip)) 'CxCage {:strength :monotonic}))
[(v/ask? kb '(flies Pip) 'CxSky) (v/ask? kb '(flies Pip) 'CxCage)]
;=> [true false]
(map (juxt :placed-in (comp :sentence :loser))
     (v/conflicts kb {:defeats? true}))
;=> ([[CxCage] (flies Pip)])
```

- `CxCage` sees `CxSky`, so the engine places the Pip defeat in `CxCage`.
- `CxSky` does not see the denial and keeps believing `(flies Pip)`, as Proposition 4.4 states.

## Exercises

- [Exercises 4.1–4.3](../defeasible-reasoning.md#on-paper) ask for verdicts on class lists, a `disjoint` nogood, and partially ordered classes.
- [Exercises 4.4–4.6](../defeasible-reasoning.md#on-paper) ask for a placement, the extensions of a three-cycle, and team defeat compiled into exceptions.
- [Exercises 4.7–4.9](../defeasible-reasoning.md#at-the-repl) compile a priority into `exceptWhen`, rerun the vantage at `:default`, and retract the Opus denial.
