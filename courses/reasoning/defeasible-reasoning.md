# Defeasible reasoning

- **Covers:** nogoods; the verdict two strength classes give a clash; rebutting and
  undercutting defeat; the vantage a defeat is placed at; and the rounds that define the
  defeated set. It compares the engine's verdicts with abstract argumentation and with
  defeasible logic.
- **Not here:** how an exception is evaluated, which is negation as failure →
  [Negation as failure and stratification](negation-as-failure.md); choosing a side of a
  dilemma → [Dilemmas as answer sets](answer-sets.md).
- **Assumes:** [Belief and defeat](../../textbook/belief-and-defeat.md),
  [Exceptions](../../textbook/exceptions.md),
  [Justifications and labels](justifications-and-labels.md).

[Justifications and labels](justifications-and-labels.md) computes a grounded labelling
that only grows when premises are added. Common-sense reasoning needs a write to take a
belief away: "birds fly" is withdrawn for a bird observed not to fly. This unit defines
the two ways the engine withdraws a belief, a defeat that decides a clash and an
exception that blocks a firing, and proves what each guarantees.

## Definitions

**Definition 4.1 (nogood).** A *nogood* at a context C is a finite set G of sentences
believed at C that cannot all hold, together with its *grounds*: the declarations and
edges the conviction reads. The *members* of G are weighed; the grounds are not. The
negation family is G = {S, `(not S)`}. Declarations such as `disjoint`, `functional` and
`anti_transitive` give the other families
([reference.md](https://github.com/vaelii/vaelii/blob/main/docs/reference.md#the-function), item 6).

**Definition 4.2 (verdict).** Let κ give each member of G its defeat class, with
d < m. Let μ = min_{g ∈ G} κ(g) and W = {g ∈ G : κ(g) = μ}. The *verdict* on G is:

- *defeat of g* when μ = d and W = {g};
- *dilemma* when μ = d and |W| ≥ 2;
- *conflict* when μ = m.

A defeat takes its loser out of belief. A dilemma and a conflict leave every member
believed and report the nogood.

**Definition 4.3 (rebut, undercut).** A *rebutting* defeat attacks a conclusion with a
rival conclusion: the two form a nogood, and the verdict decides it. An *undercutting*
defeat attacks the step from premises to conclusion: it blocks one firing of one rule
and asserts no rival. The engine's undercut is `exceptWhen`.

**Definition 4.4 (vantage).** The *vantages* of a nogood are the maximal common
descendants (Definition 2.8 of [Preorders and closures](preorders-and-closures.md)) of
the contexts that state its members and grounds. A defeat placed at a vantage V hides
its loser at every context of ↓V, and at no other context.

**Definition 4.5 (the defeated set).** Fix a world W of premises and a context C. For a
set O of sentences, let derived(C, O) be the closure of the premises C sees, minus O,
under the rules C sees. Start with O₀ = ∅. Let O_{k+1} be O_k plus the loser of every
nogood over derived(C, O_k) whose verdict is a defeat. The *defeated set* O* is the
first O_k with O_{k+1} = O_k, and the belief at C is derived(C, O*)
([reference.md](https://github.com/vaelii/vaelii/blob/main/docs/reference.md#the-function),
items 7 and 8).

**Definition 4.6 (argumentation framework).** An *argumentation framework* is a pair
(A, ⇀) of a set of arguments and an attack relation. A set S ⊆ A is *conflict-free* when
no member attacks a member. S *defends* a when S attacks every attacker of a. The
*characteristic function* is F(S) = {a : S defends a}. The *grounded extension* is the
least fixpoint of F. A *preferred extension* is a maximal set that is conflict-free and
defends each of its members. An argument is accepted *credulously* when some preferred
extension holds it, and *skeptically* when every one does.

## Propositions

**Proposition 4.1 (the verdict reads classes only).** The verdict on G is a function of
the multiset {κ(g) : g ∈ G} together with the identity of the members of W. It does not
depend on any order of the members, and it never picks one of two equal members.

*Proof.* μ and W are defined from κ by min and by a set comprehension, which do not read
an order. When |W| ≥ 2 the verdict is a dilemma or a conflict, and neither names a
loser. A loser is named only when W is a singleton, and then the choice is forced. ∎

A tie between two `:default` members therefore has no loser, and the engine has no
second axis, such as type specificity, to break it
([defenses.md](https://github.com/vaelii/vaelii/blob/main/docs/defenses.md#there-is-no-second-axis)).

**Proposition 4.2 (two classes suffice for a decision).** With a totally ordered set of
classes, every nogood has exactly one of the three verdicts. With a partially ordered set
of classes, a nogood can have no weakest member and no tie.

*Proof.* In a total order, μ exists and W is nonempty, so exactly one case of Definition
4.2 applies. For the second claim, take classes x and y that are incomparable and a
two-member nogood {g, h} with κ(g) = x and κ(h) = y. Neither is weaker, so no unique
weakest member exists, and the two classes are not equal. ∎

The engine keeps exactly two classes. A third class would keep the order total, and the
engine's page gives the reason it has none. The case a third class serves, a specific
default over a general one, is the case an exception states without a rank
([defenses.md](https://github.com/vaelii/vaelii/blob/main/docs/defenses.md#two-strength-classes-not-three)).

**Proposition 4.3 (the rounds stop, and choose nothing).** The sequence O₀ ⊆ O₁ ⊆ … is
increasing and reaches O* after at most |N| rounds, where N is the set of sentences
derivable from W. O* is a function of W and C.

*Proof.* Each round adds to O and removes nothing, and O lies in the finite set N, so
the sequence is constant after at most |N| strict increases. Each step reads
derived(C, O_k), which is a function of W, C and O_k, and the verdicts, which are
functions of classes by Proposition 4.1. No step reads an order of W. ∎

**Proposition 4.4 (a defeat is invisible above its vantage).** Let a nogood with member
contexts and ground contexts S have a vantage V. A context C that does not see every
context of S lies outside ↓V, so the defeat leaves C's belief unchanged.

*Proof.* Suppose C ∈ ↓V. Then C sees V, and V sees every context of S, since V lies in
D(S). By transitivity C sees every context of S, which contradicts the assumption. ∎

**Proposition 4.5 (an undercut forms no nogood).** If an exception blocks every firing
that concludes S, no stored support for S is valid, so S takes part in no nogood and no
verdict is taken on it.

*Proof.* A nogood's members are believed sentences (Definition 4.1). A blocked firing
supports nothing, so S has no valid justification and is OUT unless another rule or a
premise supports it. With no other support, S is not believed and is no member. ∎

**Proposition 4.6 (grounded and preferred on two rebutting arguments).** Let A = {a, b}.

1. If a ⇀ b and b ⇀ a, the grounded extension is ∅, the preferred extensions are {a}
   and {b}, and both arguments are credulously but not skeptically accepted.
2. If a ⇀ b alone, the grounded extension and the one preferred extension are {a}.

*Proof.* F is monotone, so its least fixpoint is ⋃ Fᵏ(∅). In case 1, F(∅) = ∅, since
each argument has an attacker and ∅ attacks nothing. {a} is conflict-free and defends a
against b, because a attacks b; it is maximal, since {a, b} is not conflict-free. The
same holds for {b}. In case 2, F(∅) = {a}, since a has no attacker, and F({a}) = {a},
since b's attacker a is not attacked. ∎

Read a defeat class as an attack: a `:monotonic` member attacks a `:default` one, and
two members of one class attack each other. A defeat is case 2, and the engine's verdict
agrees with both semantics. A dilemma is case 1. The engine believes both members, which
is credulous acceptance, and reports the pair. The skeptical reading is available on
request through the `:brave-cautious` reasoner, whose `cautiously` holds a sentence
true in every resolution of the standing dilemmas.

## What the engine computes

- **The verdict is Definition 4.2.** A unique weakest member loses through a placed
  `defeat`, a shared `:default` minimum is a dilemma that `contradictions` reports, and a
  shared `:monotonic` minimum is an irreducible clash that `conflicts` reports. No
  nogood the settle places reaches a solver
  ([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#soft-prioritized-contradictions-the-settle-layer);
  `nmtms_test/nixon-diamond-is-reported-as-a-dilemma-not-decided`,
  `nmtms_test/irreducible-clash-is-reported-not-thrown`).
- **The verdict weighs the members outside the forced-monotonic set.** A `genlCx` edge, a
  relation mark such as `functional`, and an `arity` binding are never a loser, and a
  denial of one loses to it at either class. An all-`:monotonic` `functional`,
  `functionalInArg` or `anti_symmetric` nogood over two symbols merges the two terms
  instead of standing as a clash
  ([reference.md](https://github.com/vaelii/vaelii/blob/main/docs/reference.md#the-function),
  item 7; [nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#the-forced-monotonic-set)).
- **A defeat names the datum, not one derivation.** The placed `defeat` hides the loser
  with every justification it has, and a read hides what rests only on it
  ([defenses.md](https://github.com/vaelii/vaelii/blob/main/docs/defenses.md#a-defeated-datums-other-derivations-are-not-a-second-chance)).
  Retracting the defeater revives the loser on its stored justifications
  (`nmtms_test/defeated-default-revives-when-defeater-retracted`).
- **A defeat is scoped to its vantage.** The engine places a nogood at the maximal common
  descendants of its members' and grounds' contexts, and a context above the vantage
  keeps believing the loser
  ([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#a-defeat-is-scoped-to-its-vantage)).
- **`exceptWhen` undercuts.** An exception blocks the firing at the bindings where it
  holds, and no nogood arbitrates it. A conclusion an exception does not block holds
  `:default`, because a later fact can block it
  ([exceptions.md](https://github.com/vaelii/vaelii/blob/main/docs/exceptions.md#semantics)).
- **A reference function defines the defeated set** by the rounds of Definition 4.5. The
  engine reaches the same set without rounds: the settle places each nogood's `defeat`,
  and a read applies the defeats over the asked sentence's support
  ([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#why-a-read-runs-no-rounds)).
- **Against defeasible logic**, facts map to `:monotonic` premises, strict rules to bare
  rules, defeasible rules to `set/defaultRule`, and a defeater to an `exceptWhen`. The
  engine has no superiority relation. A priority r' > r compiles into an `exceptWhen` on r
  whose query is r''s body
  ([from-defeasible-logic.md](https://github.com/vaelii/vaelii/blob/main/docs/from-defeasible-logic.md#superiority-compiles-into-exceptwhen)).
  The two systems differ on a tie: defeasible logic concludes neither side, and the
  engine believes both and reports a dilemma
  ([from-defeasible-logic.md](https://github.com/vaelii/vaelii/blob/main/docs/from-defeasible-logic.md#a-tie-is-believed-not-withheld)).

The engine stops short of a preference order among defaults. A default against a default
is never decided by the settle, a defeater applies to one rule handle and not to a
literal, and team defeat is written by hand as exceptions
([from-defeasible-logic.md](https://github.com/vaelii/vaelii/blob/main/docs/from-defeasible-logic.md#what-you-lose)).

## Worked example

The session opens a bare KB and writes each case into its own context.

```clojure run
(def kb (v/open-kb {}))

;; Rebut, decided: an observation defeats an expectation.
(run! #(v/assert kb % 'CxBirds {:strength :monotonic})
      '[(set/defaultRule (set/forwardRule (implies (bird ?x) (flies ?x))))
        (bird Opus)
        (not (flies Opus))])
(v/ask? kb '(flies Opus) 'CxBirds)
;=> false
(:reason (v/why-not kb '(flies Opus) 'CxBirds))
;=> :defeated

;; Rebut, tied: the Nixon diamond is a dilemma, and both sides stay believed.
(run! #(v/assert kb % 'CxNixon {:strength :monotonic})
      '[(set/defaultRule (set/forwardRule (implies (quaker ?x) (pacifist ?x))))
        (set/defaultRule (set/forwardRule (implies (republican ?x) (not (pacifist ?x)))))
        (quaker Nixon)
        (republican Nixon)])
[(v/ask? kb '(pacifist Nixon) 'CxNixon) (v/ask? kb '(not (pacifist Nixon)) 'CxNixon)]
;=> [true true]
(map :sentence (v/contradictions kb))
;=> ((contradicts (pacifist Nixon) (not (pacifist Nixon))))

;; Credulous and skeptical readings of the dilemma.
(def kb (v/add-reasoner kb :brave-cautious))
[(v/ask? kb '(bravely (pacifist Nixon)) 'CxNixon)
 (v/ask? kb '(cautiously (pacifist Nixon)) 'CxNixon)]
;=> [true false]

;; Undercut: the exception blocks the firing and asserts no rival.
(run! #(v/assert kb % 'CxDodo {:strength :monotonic})
      '[(exceptWhen (heavy ?x)
          (set/defaultRule (set/forwardRule (implies (bird ?x) (flies ?x)))))
        (bird Dodo)
        (heavy Dodo)])
[(v/ask? kb '(flies Dodo) 'CxDodo) (v/ask? kb '(not (flies Dodo)) 'CxDodo)]
;=> [false false]
(:reason (v/why-not kb '(flies Dodo) 'CxDodo))
;=> :excepted

;; The vantage: CxCage sees CxSky, so the defeat is placed in CxCage.
(def pip (v/assert kb '(flies Pip) 'CxSky {}))
(def sees (v/assert kb '(genlCx CxCage CxSky) 'CxUniverse {:strength :monotonic}))
(def caged (v/assert kb '(not (flies Pip)) 'CxCage {:strength :monotonic}))
[(v/ask? kb '(flies Pip) 'CxSky) (v/ask? kb '(flies Pip) 'CxCage)]
;=> [true false]

;; The decided nogoods, with where each defeat is placed.
(map (juxt :placed-in (comp :sentence :loser)) (v/conflicts kb {:defeats? true}))
;=> ([[CxBirds] (flies Opus)] [[CxCage] (flies Pip)])
```

The undercut leaves no `(flies Dodo)` stored and no contradiction, as Proposition 4.5
states. The Pip clash is placed at `CxCage`, so `CxSky`, which does not see the denial,
keeps believing `(flies Pip)`, as Proposition 4.4 states.

## Exercises

### On paper

**4.1.** Give the verdict on each nogood, with classes in order: (d, d, m), (m, d),
(m, m, m), (d), (d, m, m).

**4.2.** A `disjoint` nogood has the members `(dog Rex)` at d and `(cat Rex)` at d, and
its grounds are `(disjoint dog cat)` at d and two `genl` edges at m. What is the verdict?
Why are the grounds not weighed?

**4.3.** Let classes be the subsets of {x, y} ordered by inclusion. Give a three-member
nogood whose members have pairwise distinct classes and which has a unique weakest
member, and one which has no weakest member.

**4.4.** CxA holds `(p K)` at d. CxB holds `(not (p K))` at m. CxC sees CxA and CxB, and
CxE sees CxC. CxF sees CxA only. Where is the nogood placed? Which of CxA, CxB, CxC, CxE
and CxF believe `(p K)`?

**4.5.** Draw the argumentation framework for three arguments a, b and c with
a ⇀ b, b ⇀ c and c ⇀ a. Compute the grounded extension and every preferred extension.

**4.6.** In defeasible logic with team defeat, x1: quaker ⇒ pacifist, x2: churchgoer ⇒
pacifist, y1: republican ⇒ ¬pacifist, y2: hawk ⇒ ¬pacifist, x1 > y1 and x2 > y2. Nixon
is all four. What does team defeat conclude? Write the exceptions that compile it.

### At the REPL

**4.7.** Compile the priority r' > r for r: bird ⇒ flies and r': broken_wing ⇒ ¬flies
into an `exceptWhen`. Assert the facts `(bird Tweety)` and `(broken_wing Tweety)`, and
report both sides and the number of contradictions.

**4.8.** Repeat the vantage example with the denial at `:default`. Which contexts
believe `(flies Pip)` now, and what does `v/contradictions` report?

**4.9.** In the Opus context, retract `(not (flies Opus))` and ask again. Which
proposition of [Justifications and labels](justifications-and-labels.md) explains why
nothing has to be re-derived?
