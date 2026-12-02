# The mathematics of the engine's reasoning

This course teaches the mathematics behind what the Vaelii engine concludes. Each unit
takes one kind of answer the engine gives and names the structure the engine computes
it over: an equivalence, a preorder, a justification graph, a constraint network, a
program's stable models. The unit states what that structure guarantees as mathematics,
with proofs. It then states what the engine computes over the structure, each claim
linked to the engine page that owns it, and shows the claim in a session.

## Aims

A reader who finishes the course can, for each kind of answer the engine gives:

- name the structure the answer is computed over, and define it;
- state what the structure guarantees, and prove the central propositions;
- state where the engine computes less than the full structure, with the page that says
  so;
- write a session that checks a claim against a running KB.

## Prerequisites

The course assumes discrete mathematics at the level of relations, partial orders,
graphs and propositional logic. It assumes the textbook chapters each unit lists under
**Assumes**. A reader who has worked through these chapters has them all:

- [True and useful](../../textbook/true-and-useful.md),
  [Rules](../../textbook/rules.md), [Contexts](../../textbook/contexts.md),
  [Strength](../../textbook/strength.md) and
  [Relation properties](../../textbook/relation-properties.md), for every unit;
- the chapters a unit's subject comes from, listed in the unit's **Assumes** line.

## Units

1. [Sentences, contexts and canonical form](canonical-form.md): canonical forms as a
   choice of one representative per equivalence class, under variable renaming,
   antecedent order and argument order.
2. [Preorders and closures](preorders-and-closures.md): `genl` and `genlCx` closures as
   preorders, read per context and from belief, with the strength of a path.
3. [Justifications and labels](justifications-and-labels.md): belief and the defeat class
   as least fixpoints over the justification network, order independence and locality.
4. [Defeasible reasoning](defeasible-reasoning.md): nogoods and their verdicts, rebut and
   undercut, the vantage of a defeat, and the comparison with argumentation and
   defeasible logic.
5. [Negation as failure and stratification](negation-as-failure.md): `unknown` as negation
   as failure, stratified programs and their unique stable model, the stratification
   check, and closed extents.
6. [Rules and search](rules-and-search.md): the least model, forward chaining as
   semi-naive iteration, backward search with a loop check or a depth bound, and the
   anytime contract.
7. [Equality](equality.md): the equivalence closure and its representative, ground
   congruence, the unique-name assumption, and schematic equations as a terminating
   rewrite system.
8. [Qualitative constraint networks](qualitative-networks.md): relation algebras, path
   consistency as a greatest fixpoint, the entailment and refutation readings, and where
   path consistency stops short of the minimal network.
9. [Metric time](metric-time.md): the simple temporal problem, negative cycles, the
   closure as the minimal network, Allen relations read off endpoint bounds, and interval
   arithmetic for durations.
10. [Sign algebra](sign-algebra.md): set-valued sign tables, the comparison that resolves
    a mixed sum, the greatest fixpoint over sets of signs, and what forward narrowing
    cannot derive.
11. [Dilemmas as answer sets](answer-sets.md): choice rules and stable models, optimal
    answer sets, resolutions as minimum hitting sets, brave and cautious consequences, and
    independent components.

Each unit's slides are under [slides/](slides/), in a deck with the unit's file name.

## How to work a unit

Each unit has four parts, read in order.

1. **Definitions.** Read each definition and write one example and one non-example of
   it before going on.
2. **Propositions.** Try each proof before reading the one given. A proof sketch names
   the steps; fill each step in on paper.
3. **What the engine computes, and the worked example.** Each engine claim names the page
   that owns it. Paste the session into a REPL with `vaelii.core` aliased `v` and
   `vaelii.starter` aliased `starter`, and compare each value with its `;=>` comment.
4. **Exercises.** The paper exercises prove or compute; the REPL exercises check a claim
   against a KB. The course publishes no answers to its exercises.

A session opens a KB of its own, writes into a context of its own, and states each
answer as the exact value its form returns. A session never prints a handle: handles
are allocated in assertion order, and the answers name sentences by content.

The mathematics and the engine claims are kept apart. A proposition is a theorem about
the structure and holds for any implementation of it. A sentence that starts "the
engine" is a claim about Vaelii at the revision in `ENGINE_REV`, and its link names the
page that states it.
