# Justifications and labels

- **Covers:** the justification network; belief as the least fixpoint of a monotone
  operator; well-founded support; the defeat class as a second least fixpoint; and why
  belief is a function of the stored content and not of arrival order. It also covers
  locality, the proof that a relabel confined to the affected region reaches the global
  labels.
- **Not here:** what happens when two believed sentences clash →
  [nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#soft-prioritized-contradictions-the-settle-layer);
  what an agent believes, which the engine answers by asking in the agent's context →
  [belief.md](https://github.com/vaelii/vaelii/blob/main/docs/belief.md).
- **Assumes:** [Strength](../../textbook/strength.md), [Rules](../../textbook/rules.md),
  [Belief and defeat](../../textbook/belief-and-defeat.md),
  [Preorders and closures](preorders-and-closures.md).

The engine keeps, beside the stored sentexes, a network recording which sentexes support
which. A sentex is believed, or IN, when the network gives it a well-founded support. This
unit defines the network and the labelling, and proves that the labelling is unique and
depends only on the stored content. It then proves that work confined to the part of the
network a change reaches keeps the labelling up to date.

## Definitions

**Definition 3.1 (justification network).** A *justification network* is a tuple
(N, P, J). N is a finite set of nodes, the stored sentexes. P ⊆ N is the set of
*premises*, the sentexes a writer asserted. J is a finite set of *justifications*. Each
j ∈ J has a finite antecedent set A_j ⊆ N, a consequent c_j ∈ N and a strength s_j. A
justification a rule licenses lists the rule's handle among its antecedents, since the
justification is valid only while its rule is believed.

**Definition 3.2 (the operator).** For a set L ⊆ N, let

T(L) = P ∪ {c_j : j ∈ J and A_j ⊆ L}.

A justification j is *valid* under L when A_j ⊆ L.

**Definition 3.3 (labelling).** A *labelling* is a set L ⊆ N, read as the nodes labelled
IN. The *grounded labelling* is the least fixpoint of T, written lfp(T).

**Definition 3.4 (stage, support).** The *stage* of n ∈ lfp(T) is the least k with
n ∈ Tᵏ(∅). A *support* of n is a finite tree whose root is n, whose leaves are premises,
and whose every inner node m has as children the antecedents of one justification with
consequent m.

**Definition 3.5 (region).** For a set X ⊆ N, the *affected region* R(X) is the least
set holding X and closed forward: if some antecedent of j lies in R(X), then c_j ∈ R(X).
The nodes outside R(X) are the *boundary*.

**Definition 3.6 (defeat class).** The classes are `:default` < `:monotonic`, written
d < m. A premise p has a premise strength σ(p). For a grounded labelling L, a *class
assignment* is a map κ : L → {d, m}. The *class equation* is

κ(n) = max( σ(n) if n ∈ P, max over valid j with c_j = n of min(s_j, min_{a ∈ A_j} κ(a)) ).

The engine's s_j is `:monotonic` for a bare rule and `:default` for a `set/defaultRule`
or a guarded rule.

## Propositions

**Proposition 3.1 (the grounded labelling).** T is monotone: L ⊆ L' implies
T(L) ⊆ T(L'). lfp(T) exists, equals ⋃_{k ≥ 0} Tᵏ(∅), and is reached after at most |N|
applications of T. It is the intersection of all sets L with T(L) ⊆ L.

*Proof.* If A_j ⊆ L ⊆ L', then A_j ⊆ L', so every member of T(L) is a member of T(L').
The sequence ∅ ⊆ T(∅) ⊆ T²(∅) ⊆ … increases, by induction with monotonicity, and lives
in the finite set N, so it is constant from some k ≤ |N|. Call the limit F. Then
T(F) = F. If T(L) ⊆ L, then by induction Tᵏ(∅) ⊆ L for every k, since Tᵏ⁺¹(∅) =
T(Tᵏ(∅)) ⊆ T(L) ⊆ L. So F lies in every such L, F is itself such an L, and F is the
least fixpoint and the intersection. ∎

**Proposition 3.2 (well-foundedness).** Every node of lfp(T) has a support of height at
most its stage. Let C ⊆ N be a set such that every justification with a consequent in C
has an antecedent in C, and C ∩ P = ∅. Then C ∩ lfp(T) = ∅.

*Proof.* By induction on the stage k. A node of stage 1 is a premise or the consequent of
a justification with no antecedents, and its support is the node alone. A node of stage
k + 1 that is not a premise is the consequent of some j with A_j ⊆ Tᵏ(∅). Each
antecedent has a support of height at most k, and the trees join under the node. For the
second claim, suppose some member of C is IN, and take one, n, of least stage. n is not a
premise, so n has a justification whose antecedents all have smaller stages. That
justification has an antecedent in C, which is then an IN member of C of smaller stage.
The choice of n excludes such an antecedent. ∎

A set C of nodes that justify only one another, with no premise among them, is the
*support cycle* of the classic truth maintenance failure. T has other fixpoints: C itself
satisfies T(C) ⊇ C when every justification of a member of C has its antecedents in C.
The least fixpoint is the one that leaves C OUT, and the grounded labelling is defined as
the least for that reason.

**Proposition 3.3 (order independence).** lfp(T) depends only on the sets P and J. A
procedure that recomputes the least fixpoint after each write ends, after any sequence
of writes, at the least fixpoint of the final (P, J).

*Proof.* Definition 3.2 reads P and J as sets, and Proposition 3.1 characterizes lfp(T)
from T alone. The last recomputation reads the final sets, whatever order the writes took
to build them. ∎

Proposition 3.3 is a property of the definition. An engine that keeps the labelling
between writes satisfies it only when its maintained labelling equals lfp(T) of the
current state after each write. Proposition 3.4 shows how to keep that equality without
recomputing the whole network.

**Proposition 3.4 (locality).** Let a change alter P or J, and let X be the set of nodes
whose own premise mark or whose own set of justifications changed. Let R = R(X), let L be
the old grounded labelling and L' the new one. Then:

1. L' and L agree on every node outside R;
2. L' ∩ R is the least fixpoint of T_R(Y) = (P' ∩ R) ∪ {c_j ∈ R : A_j ⊆ Y ∪ (L ∖ R)}, with
   the boundary values L ∖ R held fixed.

*Proof sketch.* Let n lie outside R. Every antecedent of every justification of n lies
outside R, since R is closed forward and n ∉ R. By the same argument, the whole backward
closure B of n lies outside R. No node of B is in X, so P and J restricted to B are
the same before and after the change. A node's membership in the least fixpoint depends
only on the premises and justifications of its backward closure, by Proposition 3.2's
supports. So n is IN in L' exactly when it is IN in L, which is claim 1. For claim 2,
compute L' in two strata: first the nodes outside R, whose values claim 1 fixes at L ∖ R;
then the nodes of R, whose justifications read the first stratum as constants. The least
fixpoint of the second stratum is the least fixpoint of T_R. ∎

The region is a superset of the nodes whose label changes. A node of R can keep its label,
for example when a second support holds it IN.

**Proposition 3.5 (the class fixpoint).** The class equation has a least solution, and
the solution is unique as a least fixpoint. A greatest solution can differ from it.

*Proof.* Order the assignments pointwise. The right-hand side of the class equation is
built from max and min, which are monotone, so it is a monotone map on the finite
lattice {d, m}^L. Its least fixpoint exists by the argument of Proposition 3.1, starting
from the assignment that gives every node d. For the second claim, take a default
premise a, a bare rule giving a → b, and a bare rule giving b → a. The assignment
κ(a) = κ(b) = d solves the equation, and so does κ(a) = κ(b) = m: each node reads the
other's m through a `:monotonic` justification. The least solution is d for both, which
is what the premise grounds. ∎

**Corollary 3.6 (no conclusion outranks its grounds).** In the least solution, κ(n) ≤
min_{a ∈ A_j} κ(a) for the justification that sets κ(n), and a conclusion every one of
whose supports passes through a `:default` node holds `:default`.

*Proof.* The class a valid justification confers is at most the class of each
antecedent, and in the least solution κ(n) is the class one premise mark or one
justification confers. ∎

**Proposition 3.7 (a re-assert takes the maximum).** If the strength of a premise after a
sequence of writes is the maximum of the strengths written, the result does not depend on
the order of the writes or on repeats.

*Proof.* max is associative, commutative and idempotent. ∎

## What the engine computes

- **Belief is a least fixpoint over the network.** The IN set is the only record of
  belief, and a datum is OUT when it has no valid derivation
  ([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#the-tms-vaeliiimpljtms)).
  A support cycle with no ground outside it never enters
  (`strength_test/an-ungrounded-support-cycle-never-believes-itself`), which is
  Proposition 3.2.
- **The relabel is confined to the affected region.** The engine relabels the forward
  consequence closure of what changed with the boundary held fixed, and the page states
  the uniqueness argument of Proposition 3.4
  ([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#2-locality);
  `jtms_locality_test/adding-a-premise-touches-only-its-own-region`,
  `jtms_locality_test/retraction-touches-only-the-retracted-datums-closure`).
- **Two classes, and a justification confers the minimum.** A justification confers
  `min(its own strength, the weakest of its antecedents' classes)`, a bare rule's own
  strength is `:monotonic`, and a `set/defaultRule` or a guarded rule confers `:default`.
  The engine solves the class equation as a least fixpoint inside the region relabel
  ([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#strength-propagates-from-the-antecedents)).
  The `genl` edges a firing climbed are antecedents too, which gives the bottleneck of
  [Preorders and closures](preorders-and-closures.md).
- **A re-assert takes the stronger class**, by the max of Proposition 3.7
  ([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#strengths-and-the-defeat-class-vaeliiimplstrength);
  `order_independence_test/a-re-assert-never-downgrades-a-premises-class`).
- **Belief is a function of the stored content.** The engine states order independence
  as its first invariant and tests it by running every permutation of each scenario
  ([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#1-order-independence);
  `order_independence_test/penguin-cascade-is-order-independent`).
- **A reference function defines belief.** `believed?(W, S, C)` is a function of a world
  W, the set of premises offered, and a context C, with no region, memo or pass. The
  engine is compared with it on random small worlds in every arrival order
  ([reference.md](https://github.com/vaelii/vaelii/blob/main/docs/reference.md#the-function);
  `reference_test/a-random-world-settles-as-the-reference-says`).

Order independence holds of belief over the stored content, and the engine's writes do
not all store what was offered. `try-assert` refuses a write that clashes with believed
content, and `assert` refuses a `genl` or `genlCx` edge that closes a cycle, so arrival
order decides what those two store
([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#1-order-independence)).
The reference function covers a stated fragment of the engine. Equality, generators,
backward-only rules, the qualitative calculi and the answer-set solver lie outside it
([reference.md](https://github.com/vaelii/vaelii/blob/main/docs/reference.md#the-fragment)).

## Worked example

The session opens bare KBs. The first block builds a support cycle through two forward
rules, reads the class, re-asserts the premise at the stronger class, and retracts it.

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxLab {:strength :monotonic})
      '[(set/forwardRule (implies (p ?x) (q ?x)))
        (set/forwardRule (implies (q ?x) (p ?x)))])
(def pa (v/assert kb '(p A) 'CxLab {:strength :default}))
(v/ask? kb '(q A) 'CxLab)
;=> true

;; A bare rule over a :default premise concludes :default.
(def qa (v/handle-of kb '(q A) 'CxLab))
(v/defeat-class kb qa)
;=> :default

;; The same premise re-asserted at :monotonic: one handle, and the class rises.
(def pa2 (v/assert kb '(p A) 'CxLab {:strength :monotonic}))
(= pa pa2)
;=> true
(v/defeat-class kb qa)
;=> :monotonic

;; (q A) rests on (p A), and (p A) rests on (q A) besides its premise mark.
;; Retracting the premise leaves a support cycle with no ground.
(v/retract! kb pa)
;=> {:removed-sentexes 2, :removed-justifications 2}
[(v/ask? kb '(p A) 'CxLab) (v/ask? kb '(q A) 'CxLab)]
;=> [false false]
```

The retraction removes both sentexes and both justifications. A labelling that kept the
cycle IN would be a fixpoint of T, but not the least one.

The second block writes the same three sentences in all six orders, each order into a
KB of its own, and collects the class of the conclusion.

```clojure run
(def writes '[[(set/forwardRule (implies (bird ?x) (flies ?x))) {:strength :monotonic}]
              [(bird Tweety) {:strength :default}]
              [(bird Tweety) {:strength :monotonic}]])

(defn perms [xs]
  (if (empty? xs) [[]] (for [x xs p (perms (remove #{x} xs))] (cons x p))))

(defn outcome [i order]
  (let [k (v/open-kb {:space i})]
    (doseq [[s o] order] (v/assert k s 'CxLab o))
    (v/defeat-class k (v/handle-of k '(flies Tweety) 'CxLab))))

(count (perms writes))
;=> 6
(set (map-indexed outcome (perms writes)))
;=> #{:monotonic}
```

Each order opens a KB with its own `:space`, so no two orders share a store. All six
orders end at `:monotonic`, as Propositions 3.3 and 3.7 require.

## Exercises

### On paper

**3.1.** N = {a, b, c, d, e}, P = {a}, and J holds ({a} → b), ({b} → d), ({c} → d),
({d} → c), ({a} → e) and ({e} → c). Compute Tᵏ(∅) for each k until it is constant. Give
each node's stage.

**3.2.** In the network of 3.1, delete the premise a. Which fixpoints does T now have?
Which is the grounded labelling?

**3.3.** In the network of 3.1, remove the justification ({a} → e). Compute R(X) for this
change. Which nodes of R(X) change label, and which do not?

**3.4.** Prove that lfp(T) grows when P or J grows: if P ⊆ P' and J ⊆ J', the least
fixpoint for (P, J) lies inside the one for (P', J'). Conclude that retracting a premise
can only remove beliefs from the grounded labelling.

**3.5.** Show that on an acyclic network one pass over the IN nodes in topological order
solves the class equation. Give a cyclic network where a single pass in some order gives
a different answer from the least solution.

**3.6.** Prove Corollary 3.6 for the case of a node with two valid justifications, one
conferring `:monotonic` and one `:default`.

### At the REPL

**3.7.** Write three forward rules r → s, s → t and t → r over one variable, and assert
`(r B)` and `(t B)` as premises. Retract `(r B)` and ask whether `(s B)` holds. Then
retract `(t B)` and ask again.

**3.8.** Assert `(u B)` at `:monotonic` and a forward default rule u → v. What class does
`(v B)` hold? Which part of the class equation sets it?

**3.9.** Extend the order experiment of the worked example to four writes by adding a
second forward rule `flies → moves`. How many orders are there, and how many distinct
classes of `(moves Tweety)` do they give?
