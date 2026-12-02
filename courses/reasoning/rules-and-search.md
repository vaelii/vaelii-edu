# Rules and search

- **Covers:** the least model of a definite program; forward chaining as semi-naive
  iteration; backward chaining as a search over proof trees; what a loop check, a depth
  bound and a term-depth bound each guarantee; and the anytime contract.
- **Not here:** negation in a rule body →
  [Negation as failure and stratification](negation-as-failure.md); the query planner's
  cost model → [inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md#conjunctive-query-planning-vaeliiimplplan).
- **Assumes:** [Asking the KB](../../textbook/asking.md),
  [Justifications and labels](justifications-and-labels.md).

A rule can be used two ways. Forward chaining applies it to the stored facts and stores
what it concludes. Backward chaining starts from a goal and asks what would prove it.
Both compute answers from one least model, and they differ in what makes each stop. This
unit proves when each stops, what each finds, and what a bound gives up.

## Definitions

**Definition 6.1 (definite program).** A *definite rule* is h ← b₁, …, b_m over atoms,
with m = 0 for a fact. A *definite program* P is a finite set of definite rules. P is
*function-free* when its terms are constants and variables. P is *range-restricted*
when every variable of a head occurs in its rule's body.

**Definition 6.2 (Herbrand base, consequence operator).** The *Herbrand base* B_P is the
set of ground atoms built from P's predicates and terms. T_P(I) is the set of heads of
ground rule instances whose body atoms all lie in I. The *least model* of P is
lfp(T_P) = ⋃_k T_Pᵏ(∅). The *stage* of an atom A in the least model is the least k with
A ∈ T_Pᵏ(∅).

**Definition 6.3 (semi-naive iteration).** Put N₀ = ∅ and Δ₀ = T_P(∅). Put
N_{k+1} = N_k ∪ Δ_k, and let Δ_{k+1} be the heads of the ground rule instances whose body
lies in N_{k+1} and meets Δ_k, less N_{k+1}. The iteration stops when Δ_k is empty.

**Definition 6.4 (proof tree).** A *proof tree* for a ground atom A is a finite tree of
ground atoms rooted at A. Each node is the head of a ground rule instance whose body
atoms are its children, so each leaf is a fact. Its *height* is the number of nodes on
its longest branch.

**Definition 6.5 (loop check).** A top-down search expands a goal by unifying it with a
rule head and replacing it with the rule's body. Two goals are *variants* when one is
the other with its variables renamed. A *loop check* cuts the expansion of a subgoal
that is a variant of a goal on its own path from the root.

**Definition 6.6 (depth-bounded answers).** For a goal G and a bound d, A_d(G) is the
set of ground instances of G with a proof tree in which no branch passes through more
than d rule nodes with a nonempty body.

**Definition 6.7 (term depth).** A constant has depth 0, and f(t₁, …, t_n) has depth one
more than the deepest tᵢ.

## Propositions

**Proposition 6.1 (range restriction grounds every conclusion).** If P is
range-restricted, every atom forward chaining derives from ground facts is ground.

*Proof.* A rule fires on a substitution that maps its body onto ground atoms, so the
substitution binds every body variable to a ground term. Every head variable is a body
variable. ∎

**Proposition 6.2 (forward chaining terminates on a function-free program).** If P is
function-free with constants C, then |B_P| = Σ_p |C|^{ar(p)}, and the iteration reaches
lfp(T_P) after at most |B_P| strict increases.

*Proof.* A ground atom of predicate p is a choice of a constant for each of its ar(p)
places. The stages T_Pᵏ(∅) increase inside B_P, so they can increase strictly at most
|B_P| times, and the first repeated stage is the fixpoint. ∎

**Proposition 6.3 (semi-naive equals naive).** For every k, N_k = T_Pᵏ(∅).

*Proof.* By induction. Suppose N_j = T_Pʲ(∅) for j ≤ k + 1, and take a ground instance
whose head is new at stage k + 2. Its body lies in N_{k+1}. If its body missed
Δ_k = N_{k+1} \ N_k, its body would lie in N_k, and its head would already be in
T_P(N_k) = N_{k+1}. So the body meets Δ_k, and Definition 6.3 finds the head. ∎

A semi-naive step therefore joins each rule with at least one atom new in the previous
step, and never re-derives the same instance from old atoms only.

**Proposition 6.4 (stages are proof-tree heights).** A ground atom A lies in
T_Pᵏ(∅) if and only if A has a proof tree of height at most k.

*Proof.* By induction on k. T_P¹(∅) is the set of facts, whose proof trees are single
nodes. A lies in T_P^{k+1}(∅) exactly when some instance with head A has its body in
T_Pᵏ(∅), which by the hypothesis is exactly when each body atom has a proof tree of
height at most k. Those trees under a root A form a tree of height at most k + 1. ∎

**Proposition 6.5 (a loop check loses no ground answer).** If a ground atom A has a proof
tree, it has one in which no atom repeats on any branch. In a function-free program
that tree has height at most |B_P|.

*Proof.* Let an atom occur at a node n and again at a descendant m on one branch.
Replacing the subtree at n by the subtree at m gives a proof tree for A with fewer
nodes. Repeat until no branch repeats an atom, which ends because the node count
decreases. A branch of distinct ground atoms has at most |B_P| nodes. ∎

A search that cuts a ground subgoal equal to one on its own path therefore cuts only
proofs that a shorter proof replaces.

**Proposition 6.6 (a variant check can lose an answer of an open goal).** Let P be
l(x, y) ← e(x, y), l(x, y) ← l(x, z), l(z, y), e(0, 1) and e(1, 2). A leftmost search
for l(0, Y) with the loop check of Definition 6.5 answers Y = 1 only, while l(0, 2) lies
in the least model.

*Proof.* The first rule gives Y = 1. The second rule replaces l(0, Y) by l(0, Z), l(Z, Y).
The subgoal l(0, Z) is a variant of l(0, Y), which is on its path, so its expansion is
cut, and it has no stored match because l has no facts. The conjunction fails. ∎

A table of the answers of each cut variant, fed back into the variant until no answer
is added, removes this loss. That method is tabling, the evaluation strategy of SLG
resolution.

**Proposition 6.7 (a depth bound is monotone, and its cut flag is not a certificate).**
A_d(G) ⊆ A_{d+1}(G), and the union over d is the set of answers in the least model. For
a function-free program, A_{|B_P|}(G) is that whole set. If a rule's body holds an atom
of its own head's predicate, a search bounded at d cuts an expansion at every d.

*Proof.* A tree within d rule nodes per branch is within d + 1. Every proof tree has a
finite height, so it lies inside some bound. By Proposition 6.5, every ground answer has
a proof tree with at most |B_P| nodes per branch. For the last claim, a goal reached
with no depth left can always be unified with the recursive rule's head, so the bound
refuses that expansion. ∎

The bound that makes a search complete is a property of the data, and a flag that
reports "the bound cut something" holds on every recursive rule set.

**Proposition 6.8 (a term-depth bound makes the base finite).** Let C be a finite set of
constants and F a finite set of function symbols. The number of terms of depth at most
d is t_d, with t₀ = |C| and t_{d+1} = |C| + Σ_{f ∈ F} t_d^{ar(f)}.

*Proof.* A term of depth at most d + 1 is a constant or f(t₁, …, t_n) with each tᵢ of
depth at most d. ∎

Without the bound, the rule num(s(x)) ← num(x) over num(0) has an infinite least model,
and forward chaining does not stop.

**Proposition 6.9 (a prefix is sound, and its membership is an order).** Let a search
enumerate the answer set S as a sequence. The first k elements are a subset of S, and
the concatenation of successive prefixes reproduces the sequence. Which k elements the
first prefix holds depends on the sequence, while S does not.

*Proof.* A prefix of a sequence is a subsequence of it. Two orders of one set have the
same set of elements and, in general, different first elements. ∎

## What the engine computes

- **A rule is a sentex with a direction.** A bare `implies` is used backward only, and
  `set/forwardRule` adds forward chaining to the backward use
  ([inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md#rule-direction-virtual-predicates)).
  A rule must be range-restricted, so a fired conclusion is ground.
- **Forward chaining is semi-naive**, with one agenda for strict and defeasible rules
  alike. A function-free rule set terminates on the data: a 400-link chain through one
  recursive rule derives all 400 conclusions (`chaining_contracts_test`). A rule that
  builds terms is held by `:max-term-depth`, 8 by default, which refuses a firing whose
  conclusion nests deeper than the bound and than every term it rests on
  ([inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md#forward-chaining)).
- **`ask` expands no rule.** It runs the prover registry, level 6 of an eight-level
  stack in which each level adds one mechanism. `explain-levels` reports the answers at
  each level. Climbing never loses an answer except at two named joints: level 2 narrows
  level 1, and level 4 drops what an `except` hides
  ([levels.md](https://github.com/vaelii/vaelii/blob/main/docs/levels.md#monotonicity-and-the-two-joints-where-it-is-not-free)).
- **`prove` is a depth-first search that terminates on the data.** Its loop check keys
  each goal with its variables collapsed and its ground arguments kept, and cuts a goal
  whose key repeats one on its own path. A second check cuts a subgoal whose terms nest
  more than `:max-term-growth`, 8 by default, past the deepest term its path has met.
  It returns one solution per derivation
  ([inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md#backward-chaining)).
  Proposition 6.5 covers this check for a ground goal, and Proposition 6.6 shows what a
  check of this kind can cost an open goal.
- **`query` with `:max-depth` runs the node engine, which terminates on the bound.** Its
  depth is counted per literal, and it returns one solution per answer. Without a depth,
  `query` answers from the registry and expands no rule. `query-status` reports whether the bound cut the search,
  and on a recursive rule set it reports a cut at every depth, as Proposition 6.7 states
  ([inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md#the-bound-is-the-termination-condition);
  [anytime.md](https://github.com/vaelii/vaelii/blob/main/docs/anytime.md#the-partial-result-contract)).
- **The proving levels agree with belief.** An answer a rule expansion produces is
  dropped when a defeat in force at the query's context removes the stored sentex it
  names (`defeated_goals_test`).
- **A bounded run returns a prefix.** `ask-within` and `prove-within` return a step with
  a `:status` and a `:resume` continuation, and concatenating the steps reconstructs the
  unbounded stream (`budget_test`). Under `:max-results`, which answers the first step
  holds depends on the order the facts were asserted in, as Proposition 6.9 allows
  (`order_independence_test`;
  [anytime.md](https://github.com/vaelii/vaelii/blob/main/docs/anytime.md#the-one-idea-bound-a-lazy-stream-keep-the-tail)).
- **A rule may conclude a rule.** A generator's firing stores the rule it concludes, and
  range restriction is checked on the generated rule
  ([generators.md](https://github.com/vaelii/vaelii/blob/main/docs/generators.md#the-scoping-rule)).

The engine keeps no table of subgoal answers across queries. Within one query, the node
engine drops a second branch that reaches a claimed subgoal, and `prove` re-derives it
per branch
([inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md#sharing-a-subgoal-across-branches)).

## Worked example

```clojure run
(def kb (v/open-kb {}))

;; Forward: the closure of a five-link chain has 5 + 4 + 3 + 2 + 1 pairs.
(run! #(v/assert kb % 'CxFam {:strength :monotonic})
      '[(set/forwardRule (implies (parentOf ?x ?y) (ancestorOf ?x ?y)))
        (set/forwardRule (implies (and (parentOf ?x ?y) (ancestorOf ?y ?z)) (ancestorOf ?x ?z)))
        (parentOf A0 A1) (parentOf A1 A2) (parentOf A2 A3) (parentOf A3 A4) (parentOf A4 A5)])
(count (v/sentexes-matching kb '(ancestorOf ?x ?y) 'CxFam))
;=> 15

;; A bare implies is used backward only: ask does not expand it, prove does.
(def kin-rule (v/assert kb '(implies (ancestorOf ?x ?y) (kin ?x ?y)) 'CxFam
                        {:strength :monotonic}))
[(v/ask? kb '(kin A0 A5) 'CxFam) (v/provable? kb '(kin A0 A5) 'CxFam)]
;=> [false true]
(map (juxt :level :count) (v/explain-levels kb '(kin A0 A5) 'CxFam))
;=> ([0 0] [1 0] [2 0] [3 0] [4 0] [5 0] [6 0] [7 1])

;; Backward over a recursive rule, on a graph with two routes from N0 to N2.
(run! #(v/assert kb % 'CxH {:strength :monotonic})
      '[(implies (edge ?x ?y) (reach ?x ?y))
        (implies (and (edge ?x ?z) (reach ?z ?y)) (reach ?x ?y))
        (edge N0 N1) (edge N1 N2) (edge N0 N2) (edge N2 N3)])
(sort (set (map #(get % '?y) (v/prove kb '(reach N0 ?y) 'CxH))))
;=> (N1 N2 N3)
[(count (v/prove kb '(reach N0 ?y) 'CxH))
 (count (v/query kb '(reach N0 ?y) 'CxH {:max-depth 4}))]
;=> [5 3]
(for [d [0 1 2 3]] (count (v/query kb '(reach N0 ?y) 'CxH {:max-depth d})))
;=> (0 2 3 3)
(:truncated? (v/query-status kb '(reach N0 ?y) 'CxH {:max-depth 6}))
;=> true

;; A rule that builds terms stops at the default nesting bound of 8.
(run! #(v/assert kb % 'CxNum {:strength :monotonic})
      '[(set/forwardRule (implies (num ?x) (num (SuccFn ?x))))
        (num Zero)])
(count (v/sentexes-matching kb '(num ?x) 'CxNum))
;=> 9

;; A bounded read, then its continuation.
(def step1 (v/ask-within kb '(edge ?x ?y) 'CxH {:max-results 3}))
[(:status step1) (:count step1)]
;=> [:capped 3]
(def step2 (v/resume step1 {:max-results 3}))
[(:status step2) (:count step2)]
;=> [:complete 1]
(= (set (concat (:results step1) (:results step2))) (set (v/ask kb '(edge ?x ?y) 'CxH)))
;=> true
```

`prove` returns five solutions for three answers, because N2 and N3 each have two
derivations, one through each route to N2. The node engine returns each answer once.
At depth 1 it has expanded the recursive rule once and has N1 and N2, and depth 2 adds
N3. The cut flag stays true at depth 6, where no answer remains to be found.

## Exercises

### On paper

**6.1.** For the ancestor program over a chain A0 → … → An, give the atoms new at each
step of the semi-naive iteration, and the number of steps until Δ is empty.

**6.2.** A function-free program has three binary predicates, two unary predicates and
ten constants. Bound the number of strict increases before its least model is reached.

**6.3.** Repeat the trace of Proposition 6.6 for the goal l(Y, 2), with Y open. Which
answers does the search find? Explain why the left and right arguments behave
differently.

**6.4.** Count the terms of depth at most 2 over the constant `Zero`, a unary `SuccFn`
and a binary `PairFn`.

**6.5.** For the reach program of the session over four nodes, give a depth beyond which
no new answer can appear, using Proposition 6.5. Why does the engine not stop there on
its own?

**6.6.** Two KBs hold the same four `edge` facts asserted in different orders. Show that
`(ask-within … {:max-results 1})` can return different answers in the two KBs, and that
the drive loop of resumes returns the same set in both.

### At the REPL

**6.7.** Count the solutions `prove` and `query` return for the ground goal
`(reach N0 N3)` on the session's graph. Draw the proof trees that account for the
difference.

**6.8.** Assert the `num` rule into a fresh context and `(num Zero)` with the option
`:max-term-depth 3`. How many `num` facts are stored? Check the count against
Proposition 6.8.

**6.9.** With `(genl dog animal)` and `(dog Rex)`, report the counts of
`explain-levels` for `(animal Rex)`. Which level first answers, and which mechanism
does that level add?

**6.10.** Drive `ask-within` over the four `edge` facts with `{:max-results 1}` until
`:resume` is `nil`, and list the statuses. Why does the last step return no result?
