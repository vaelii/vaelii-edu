# Justifications and labels

These slides summarize [the unit](../justifications-and-labels.md).

## The question

- The engine keeps a network recording which sentexes support which.
- A sentex is believed, or IN, when the network gives the sentex a well-founded support.
- The unit proves that the labelling is unique and depends only on the stored content.
- The unit then proves that a relabel confined to the affected region keeps the labelling up to date.

## The network and the operator (Definitions 3.1–3.3)

- A justification network (N, P, J) has nodes N, premises P ⊆ N and justifications J.
- Each justification j has an antecedent set A_j ⊆ N, a consequent c_j ∈ N and a strength s_j.
- A justification a rule licenses lists the rule's handle among its antecedents.
- The operator is T(L) = P ∪ {c_j : j ∈ J and A_j ⊆ L}.
- The grounded labelling is the least fixpoint lfp(T), the set of nodes labelled IN.

## Stages, supports, regions and classes (Definitions 3.4–3.6)

- The stage of n ∈ lfp(T) is the least k with n ∈ Tᵏ(∅).
- A support of n is a finite tree rooted at n whose leaves are premises.
- The affected region R(X) is the least set holding X and closed forward along justifications.
- The class equation sets κ(n) to the greatest class a premise mark or a valid justification confers.
- A valid justification j confers min(s_j, min_{a ∈ A_j} κ(a)), with the classes d < m.

## The grounded labelling (Proposition 3.1)

- Proposition 3.1: T is monotone, and lfp(T) = ⋃_{k ≥ 0} Tᵏ(∅) is reached after at most |N| applications.
- The least fixpoint is the intersection of all sets L with T(L) ⊆ L.
- Proof idea: the sequence ∅ ⊆ T(∅) ⊆ T²(∅) ⊆ … increases inside the finite set N.
- Any L with T(L) ⊆ L contains every Tᵏ(∅), by induction on k.

## Well-founded support (Proposition 3.2)

- Proposition 3.2: every node of lfp(T) has a support of height at most its stage.
- A support cycle is a premise-free set C whose members' justifications each have an antecedent in C.
- Proposition 3.2 also states C ∩ lfp(T) = ∅ for a support cycle C.
- Proof idea: an IN member of C of least stage would need an IN antecedent in C of smaller stage.
- Other fixpoints of T can hold a support cycle IN.

## Order independence (Proposition 3.3)

- Proposition 3.3: lfp(T) depends only on the sets P and J.
- A procedure that recomputes lfp(T) after each write ends at the least fixpoint of the final (P, J).
- Proof: Definition 3.2 reads P and J as sets, and Proposition 3.1 characterizes lfp(T) from T alone.
- An engine that keeps the labelling between writes satisfies the proposition only when the kept labelling equals lfp(T).

## Locality (Proposition 3.4)

- Proposition 3.4: a change with region R = R(X) leaves every label outside R as the label was.
- Inside R, the new labelling is the least fixpoint of T_R with the boundary labels L ∖ R held fixed.
- Proof idea: a node outside R has its whole backward closure outside R, where P and J are unchanged.
- A node's label depends only on the premises and justifications of its backward closure.
- The region is a superset of the nodes whose label changes.

## The class fixpoint and a re-assert (Propositions 3.5–3.7)

- Proposition 3.5: the class equation has a least solution, and a greatest solution can differ from the least.
- Proof idea: the right side is built from max and min, so the right side is monotone on {d, m}^L.
- A default premise a and bare rules a → b, b → a admit both all-d and all-m solutions.
- Corollary 3.6: a conclusion every one of whose supports passes through a `:default` node holds `:default`.
- Proposition 3.7: a premise's max strength ignores write order and repeats, as max is associative, commutative and idempotent.

## Classes and a re-assert, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxLab {:strength :monotonic})
      '[(set/forwardRule (implies (p ?x) (q ?x)))
        (set/forwardRule (implies (q ?x) (p ?x)))])
(def pa (v/assert kb '(p A) 'CxLab {:strength :default}))
(def qa (v/handle-of kb '(q A) 'CxLab))
(v/defeat-class kb qa)
;=> :default
(= pa (v/assert kb '(p A) 'CxLab {:strength :monotonic}))
;=> true
(v/defeat-class kb qa)
;=> :monotonic
```

- A bare rule over a `:default` premise concludes `:default`.
- A re-assert at `:monotonic` keeps one handle and raises the class to `:monotonic`.

## A support cycle with no premise, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxLab {:strength :monotonic})
      '[(set/forwardRule (implies (p ?x) (q ?x)))
        (set/forwardRule (implies (q ?x) (p ?x)))])
(def pa (v/assert kb '(p A) 'CxLab {:strength :default}))
(v/ask? kb '(q A) 'CxLab)
;=> true
(v/retract! kb pa)
;=> {:removed-sentexes 2, :removed-justifications 2}
[(v/ask? kb '(p A) 'CxLab) (v/ask? kb '(q A) 'CxLab)]
;=> [false false]
```

- The retraction removes both sentexes of the support cycle and both justifications.
- A labelling that kept the cycle IN would be a fixpoint of T, but not the least one.

## Exercises

- [Exercises 3.1–3.3](../justifications-and-labels.md#on-paper) compute stages, fixpoints and an affected region for one five-node network.
- [Exercises 3.4–3.6](../justifications-and-labels.md#on-paper) prove growth in P and J, a one-pass class solution, and Corollary 3.6.
- [Exercises 3.7–3.9](../justifications-and-labels.md#at-the-repl) retract premises under a three-rule cycle, read a default rule's class, and extend the unit's order experiment.
