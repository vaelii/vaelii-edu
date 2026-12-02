# Rules and search

These slides summarize [the unit](../rules-and-search.md).

## The question

- Forward chaining applies a rule to the stored facts and stores what the rule concludes.
- Backward chaining starts from a goal and asks what would prove the goal.
- Both compute answers from one least model, and they differ in what makes each stop.
- The unit proves when each stops, what each finds, and what a bound gives up.

## Programs and the least model (Definitions 6.1–6.4)

- A definite program is a finite set of rules h ← b₁, …, b_m, and a fact has no body.
- P is range-restricted when every head variable occurs in its rule's body.
- The least model is lfp(T_P) = ⋃_k T_Pᵏ(∅) over the Herbrand base B_P.
- Semi-naive iteration joins each rule only with bodies that meet the atoms Δ_k new at the last step.
- A proof tree for A has the root A, and each node heads a ground rule instance over its children.

## Loop checks and bounds (Definitions 6.5–6.7)

- Two goals are variants when one is the other with its variables renamed.
- A loop check cuts a subgoal that is a variant of a goal on its own path.
- A_d(G) holds the answers with a proof tree of at most d nonempty-body rule nodes per branch.
- A constant has term depth 0, and f(t₁, …, t_n) has depth one more than its deepest tᵢ.

## Ground conclusions, and termination (Propositions 6.1, 6.2)

- Proposition 6.1: in a range-restricted program, every atom forward chaining derives from ground facts is ground.
- Proof: a firing binds every body variable to a ground term, and every head variable is a body variable.
- Proposition 6.2: a function-free program with constants C has |B_P| = Σ_p |C|^{ar(p)}.
- Forward chaining reaches lfp(T_P) after at most |B_P| strict increases.
- Proof: the stages increase inside the finite set B_P.

## Semi-naive iteration and proof trees (Propositions 6.3, 6.4)

- Proposition 6.3: semi-naive iteration computes the naive stages, N_k = T_Pᵏ(∅) for every k.
- Proof idea: a body that misses Δ_k lies in N_k, so its head is not new.
- A semi-naive step never re-derives an instance from old atoms only.
- Proposition 6.4: A ∈ T_Pᵏ(∅) exactly when A has a proof tree of height at most k.
- Proof: induction on k joins the body atoms' trees under a root A.

## What a loop check loses (Propositions 6.5, 6.6)

- Proposition 6.5: an atom with a proof tree has one in which no atom repeats on a branch.
- Proof idea: replacing the subtree at a repeated atom by the lower occurrence's subtree removes nodes.
- A loop check on ground subgoals therefore cuts only proofs a shorter proof replaces.
- Proposition 6.6: for l(0, Y), a leftmost search with a variant check answers Y = 1 and misses l(0, 2).
- Proof: the subgoal l(0, Z) is a variant of l(0, Y) on its path, so its expansion is cut.

## Depth bounds (Propositions 6.7, 6.8)

- Proposition 6.7: A_d(G) ⊆ A_{d+1}(G), and the union over d is the least model's answer set.
- A recursive rule makes a search bounded at d cut an expansion at every d.
- Proposition 6.8: the number t_d of terms of depth at most d is finite.
- The count follows t₀ = |C| and t_{d+1} = |C| + Σ_{f ∈ F} t_d^{ar(f)}.
- Without the bound, num(s(x)) ← num(x) over num(0) has an infinite least model.

## What the engine computes

- A bare `implies` is used backward only, and `set/forwardRule` adds forward chaining.
- `ask` expands no rule: `ask` runs the prover registry, level 6 of an eight-level stack.
- `prove` is a depth-first search whose loop check keys each goal with its variables collapsed.
- `query` with `:max-depth` runs the node engine, which counts depth per literal and stops at the bound.
- `:max-term-depth`, 8 by default, refuses a firing whose conclusion nests deeper than the bound.

## Forward and backward, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxFam {:strength :monotonic})
      '[(set/forwardRule (implies (parentOf ?x ?y) (ancestorOf ?x ?y)))
        (set/forwardRule
         (implies (and (parentOf ?x ?y) (ancestorOf ?y ?z)) (ancestorOf ?x ?z)))
        (parentOf A0 A1) (parentOf A1 A2) (parentOf A2 A3) (parentOf A3 A4)
        (parentOf A4 A5)])
(count (v/sentexes-matching kb '(ancestorOf ?x ?y) 'CxFam))
;=> 15
(def kin (v/assert kb '(implies (ancestorOf ?x ?y) (kin ?x ?y)) 'CxFam {}))
[(v/ask? kb '(kin A0 A5) 'CxFam) (v/provable? kb '(kin A0 A5) 'CxFam)]
;=> [false true]
```

- The closure of a five-link chain has 5 + 4 + 3 + 2 + 1 = 15 pairs.
- `ask` does not expand the bare `implies`, and `prove` does.

## A recursive rule under a bound, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxH {:strength :monotonic})
      '[(implies (edge ?x ?y) (reach ?x ?y))
        (implies (and (edge ?x ?z) (reach ?z ?y)) (reach ?x ?y))
        (edge N0 N1) (edge N1 N2) (edge N0 N2) (edge N2 N3)])
[(count (v/prove kb '(reach N0 ?y) 'CxH))
 (count (v/query kb '(reach N0 ?y) 'CxH {:max-depth 4}))]
;=> [5 3]
(for [d [0 1 2 3]] (count (v/query kb '(reach N0 ?y) 'CxH {:max-depth d})))
;=> (0 2 3 3)
(:truncated? (v/query-status kb '(reach N0 ?y) 'CxH {:max-depth 6}))
;=> true
```

- `prove` returns one solution per derivation, and the node engine returns each answer once.
- The cut flag stays true at depth 6, where no answer remains to be found.

## A bounded read and its continuation, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxH {:strength :monotonic})
      '[(edge N0 N1) (edge N1 N2) (edge N0 N2) (edge N2 N3)])
(def step1 (v/ask-within kb '(edge ?x ?y) 'CxH {:max-results 3}))
[(:status step1) (:count step1)]
;=> [:capped 3]
(def step2 (v/resume step1 {:max-results 3}))
[(:status step2) (:count step2)]
;=> [:complete 1]
(= (set (concat (:results step1) (:results step2)))
   (set (v/ask kb '(edge ?x ?y) 'CxH)))
;=> true
```

- Proposition 6.9: a prefix is a subset of the answer set, and its membership depends on the order.
- Concatenating the steps reconstructs the unbounded answer set.

## Exercises

- [Exercises 6.1–6.3](../rules-and-search.md#on-paper) trace semi-naive steps on a chain, bound the strict increases, and trace l(Y, 2).
- [Exercises 6.4–6.6](../rules-and-search.md#on-paper) count depth-2 terms, bound the reach search's depth, and compare two capped first steps.
- [Exercises 6.7–6.10](../rules-and-search.md#at-the-repl) count `prove` and `query` solutions, cap term depth at 3, read `explain-levels`, and drive `ask-within`.
