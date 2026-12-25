# Representation over code over prose

- **Covers:** where knowledge is stated: as a KB sentence, as engine code, or as prose; a
  term's definition stated as rules; a declined decision stated as a negation; and a name
  or an argument order chosen from KB content.
- **Not here:** what a comment holds once the definition is stated →
  [Comments](comments.md); negation as failure and closed extents →
  [Negation](negation.md).
- **Assumes:** [True and useful](true-and-useful.md).

Knowledge can live in three places. A KB sentence is read by the engine, scoped to a
context, justified, retractable and queryable. Engine code is tested, but no query reads
it and no context can hold it differently from another. Prose, in a `comment` string or a
review thread, is read only by a person. The first three principles below rank the places
and apply the ranking to definitions and to decisions not to do something. The fourth
keeps a natural language's reading out of the reasons for a modelling choice.

## OE over code over text

*Prefer OE over code over text: a KB sentence first, code second, text last*

**specPrinciple:** represent the definition, references in seeAlso

**Practice.** State a constraint, a policy or a relationship as a KB sentence where Vaelii
can express it. Fall back to engine code only for what no sentence can state, and to prose
only for what neither can state. The more logical a form is, the better, and the more
freeform its text, the worse.

**Example.** The abduction policy of CxBiology is a sentence in that context, not an entry
in a code table (CxBiology.txt):

```clojure
(abducible_predicate asleep)
```

The engine reads the grant from the asking context's `genlCx` ancestor set, so CxBiology
and every context below it may hypothesize that an animal is asleep, and a context that
does not see CxBiology hypothesizes nothing. A second case from core.txt states a
well-formedness condition as argument declarations instead of a code check: a
per-argument closure grant at position N names a predicate with N or more arguments.

```clojure
(interArgEqual closedExtentForArg 2 2 1 at_least_binary)
(interArgEqual closedExtentForArg 2 3 1 at_least_ternary)
```

Examples of a term take one of four forms, from the least to the most precise. An example
in a `comment` ("such as a process") is the least precise form, because nothing marks it
as an example. A `positiveExampleComment` states that the string is an example, of which
term, and of which kind. A `positiveExample` is more precise still, because
`curation_test` proves its quoted sentence in the example's own context. A rule that
concludes the membership is the most precise form.

**What the engine concludes.** The session reads the abduction grant from a context under
`CxWell`, which sees CxBiology, and from CxUniverse, which does not. It then states two
closure grants on `siblingOf`, a relation bound to two arguments: one at position 2, and
one past the relation's arity at position 3.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRep CxWell) 'CxUniverse)

;; the grant holds where CxBiology is seen
(v/ask? kb '(abducible_predicate asleep) 'CxRep)          ;=> true
(v/ask? kb '(abducible_predicate asleep) 'CxUniverse)     ;=> false

;; a grant within the arity, and one past it
(v/assert kb '(closedExtentForArg siblingOf 2 Ann) 'CxRep)
(v/ask? kb '(at_least_binary siblingOf) 'CxRep)           ;=> true
(v/assert kb '(closedExtentForArg siblingOf 3 Ann) 'CxRep)
[(v/ask? kb '(at_least_ternary siblingOf) 'CxRep)
 (v/ask? kb '(not (at_least_ternary siblingOf)) 'CxRep)]
;=> [true true]
```

**Why.**

- *Logical.* A KB sentence has a precise meaning fixed by the vocabulary it is written in.
  A code check means whatever the code does, and prose means whatever a reader takes from
  it. Of the three, only the sentence can be compared with other sentences for
  consistency.
- *Engine.* A sentence takes part in every mechanism the engine runs. It is scoped:
  `(abducible_predicate asleep)` holds where CxBiology is seen and nowhere else, which a
  global code table cannot express. It is checked: under the entailing reading of argument
  types ([Argument types](argument-types.md#arg-and-genlarg)), the grant at position 3
  derives `(at_least_ternary siblingOf)`, and the arity classes' separation denies it.
  `conflicts` reports the pair as a clash
  ([Asking the KB](asking.md#stored-not-believed)), and `try-assert` refuses the grant
  ([Belief and defeat](belief-and-defeat.md#the-same-knowledge-in-any-order)). The
  `interArgEqual` declarations do the work a code check would do, and report through the
  same clash path as every other separation. It is justified and retractable: retracting
  the grant withdraws the abductions resting on it.
- *Maintenance.* A reviewer finds a sentence by querying for it. A constraint hidden in
  code is found only by reading the code, and a constraint in prose is found only by
  reading the prose, and neither is checked against the next change to the vocabulary it
  mentions.

**Why not the other ways.**

- **Code.** Some mechanisms do belong in code, and the KB still states what they
  implement. `decontextualized_predicate` lifts every fact of a declared predicate into
  CxUniverse, and its comment gives the reason the lift is code: it runs wherever content
  is stored, and a rule stating it would match every fact in the store. The declaration
  that switches the lift on is still a sentence, `(decontextualized_predicate transitive)`
  among them. Where code computes something the KB could state, the KB states it inert:
  space.txt writes each converse pair as `(set/inert (inverse eastOf westOf))` so a reader
  finds the pair, while the spatial algebra computes converses itself.
- **Prose.** A sentence in a comment string is opaque to every read: no query matches it,
  no clash names it, and no retraction moves it.

**Audit.** For each constraint a change adds in code or in prose, ask whether the KB could
state it, and state it there when it can. For each example a change adds to a comment
("such as", "for example", "e.g."), state it as a general fact or rule where the KB can
(a `genl` edge, a rule). Otherwise move it to `positiveExample`, `negativeExample` or
`borderlineExample` where the KB can state it as a sentence, and otherwise to their
`…ExampleComment` string siblings. `vocabulary-audit` classifies every
`definitional_predicate` and every `syncategorematic` constant as `:enforced` (a code path
reads it) or `:inert` (nothing does, with the reason), and lists a term that landed with
neither under `:unclassified`.

## represent the definition

*Represent a new term's definition as rules, not only in its comment*

**genlPrinciple:** OE over code over text

**Practice.** For a new term:

- Consider its `seeAlso` and `termsRelated` partners, so the definition is stated against
  the terms it is read with.
- For each sentence of its comment, state the sentence as a fact or a rule where Vaelii
  can express it. Use `set/inertRule` for a rule that must not fire. The comment keeps
  only what no sentence can say.
- Run `kb-integrity` over the new terms.

**Example.** The `properPartOf` comment says that the whole is not a part of the part, and
abstract.txt states that sentence as a rule:

```clojure
(set/forwardRule (implies (properPartOf ?part ?whole) (not (partOf ?whole ?part))))
```

The `dead` comment says that death denies life, and CxBiology states it:

```clojure
(set/forwardRule (implies (and (dead ?x)) (not (alive ?x))))
```

core.txt's comment on `closedExtentForArg` says that a closure of a whole predicate
entails the closure at every position and value. A forward rule would store one grant per
value, so the sentence is stated inert:

```clojure
(set/inertRule (implies (and (closed_extent_predicate ?pred) (admitsArgnum ?pred ?position) (thing ?value)) (closedExtentForArg ?pred ?position ?value)))
```

**What the engine concludes.** The session states a dog and a proper part of the dog,
then states the dog dead, reads the two rules' conclusions, and retracts the death.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRep CxWell) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxRep)
(v/ask? kb '(alive Rex) 'CxRep)                           ;=> true

;; each comment's sentence, stated as a rule, concludes a denial
(v/assert kb '(properPartOf Tail1 Rex) 'CxRep)
(v/ask? kb '(not (partOf Rex Tail1)) 'CxRep)              ;=> true
(def death (v/assert kb '(dead Rex) 'CxRep))
(v/ask? kb '(not (alive Rex)) 'CxRep)                     ;=> true
(v/ask? kb '(alive Rex) 'CxRep)                           ;=> false

;; the denial rests on the fact
(v/retract! kb death)
(v/ask? kb '(not (alive Rex)) 'CxRep)                     ;=> false
(v/ask? kb '(alive Rex) 'CxRep)                           ;=> true
```

**Why.**

- *Logical.* A defining rule fixes what the comment's English leaves open: which
  argument is which, which direction an entailment runs, and whether a denial is stated
  or merely absent.
- *Engine.* A forward rule fires on every matching fact and justifies each conclusion
  by the rule and the facts, so retracting either withdraws the conclusion. CxBiology's
  `dead` rule makes `(not (alive Rex))` a stored, queryable claim that an application can
  argue from. An inert rule is stored, believed, indexed under its predicates and browsable,
  and chains in neither direction, so it records an entailment the engine must not run
  without leaving the entailment in prose.
- *Maintenance.* A comment drifts from the definitions around it without any check
  noticing. A rule is checked at the write: the naming invariants read every literal in
  it, and a rule whose variable no term can fill under the argument declarations is held
  inert. `kb-integrity` reads the stored rules as well.

**Why not the other ways.** A definition kept only in the comment is the prose case of
**OE over code over text**: the engine cannot use it, and two readers can take it two
ways. An inert rule is better than the comment even when it fires nowhere, because its
argument order and its quantifiers are explicit.

**Audit.** Apply the three steps to every new term. Run `kb-integrity` with the new terms
as the candidate set, for example `(v/kb-integrity kb #{made natural formation}
'CxUniverse)`. A clean run answers `{:status :audited …}`; a `:gap` names each category
with findings, among them `:definition-inconsistencies` (a term that passes a sufficient
definition and fails a necessary one), `:not-under-thing` and `:implicit-genl`.

## bank the decision

*Bank a decision not to model something: state the no, with its reason, in the KB*

**Practice.** When a modelling question is weighed and answered no, state the no in the KB
as an explicit negation, with a `;;` note giving the reason. A relation decided not
transitive gets `(not (transitive R))`. A separation weighed and declined is banked as
`(orthogonal A B)`, not as `(not (disjoint A B))`; it needs no witness, and the note names
one when one is known. Assert a negation only for a decision someone made, never to fill a
gap: absence is not negation. A decision the KB entails by definition needs no banked
sentence: two types a `genl` edge relates are not disjoint by the edge.

**Example.** abstract.txt weighs antisymmetry for `partOf` and declines it, because two
coextensive regions stay two regions:

```clojure
(not (anti_symmetric partOf))
```

core.txt declines all four preservation declarations for `orthogonal`, because a subtype
of one side may be disjoint from the other and a supertype of one side may subsume the
other:

```clojure
(not (transitiveInArgInverse orthogonal 1 genl))
(not (transitiveInArg orthogonal 1 genl))
```

The `knows` comment in society.txt records in prose that `knows` is not symmetric, since
many people know someone who does not know them. The form this principle asks for adds
the decision as a sentence:

```clojure composed
(not (symmetric knows))
```

abstract.txt banks three declined separations with no witness named:

```clojure
(orthogonal substance formation)
(orthogonal food biological)
(orthogonal food formation)
```

**What the engine concludes.** The session banks the composed decision on `knows` in a
context of its own and states one acquaintance. The change states the two positives the
decisions declined: `partOf` antisymmetric and `knows` symmetric.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRep CxWell) 'CxUniverse)
(v/ask? kb '(not (anti_symmetric partOf)) 'CxRep)         ;=> true
(v/ask? kb '(orthogonal food formation) 'CxRep)           ;=> true
(v/assert kb '(not (symmetric knows)) 'CxRep)
(v/assert kb '(knows Ann Bob) 'CxRep)
(v/ask? kb '(knows Bob Ann) 'CxRep)                       ;=> false

;; the reversals meet the banked denials
(v/assert kb '(anti_symmetric partOf) 'CxRep)
(v/ask? kb '(not (anti_symmetric partOf)) 'CxRep)         ;=> false
(v/assert kb '(symmetric knows) 'CxRep)
[(v/ask? kb '(symmetric knows) 'CxRep) (v/ask? kb '(not (symmetric knows)) 'CxRep)]
;=> [true true]
```

**Why.**

- *Logical.* The KB reads open-world. A missing `(transitive R)` says only that nobody
  stated it, so silence cannot distinguish "considered and declined" from "never
  considered". The negation states the first.
- *Engine.* A stated negation meets a later positive. The engine places the two as a
  nogood, a set of sentexes it does not believe together, and reads the nogood's verdict
  from the members' strengths ([Belief and defeat](belief-and-defeat.md#three-verdicts)).
  `anti_symmetric` is in the forced-monotonic set
  ([Strength](strength.md#the-forced-monotonic-set)), so a stated `(anti_symmetric
  partOf)` wins and the denial stops being believed. `symmetric` is not, so the two sides,
  each at `:default`, are a dilemma that `contradictions` reports, and `ask?` answers both
  ([Belief and defeat](belief-and-defeat.md#a-dilemma-left-standing)). With no negation
  stored, the positive lands with nothing to meet.
- *Engine.* `disjointness-audit` ([Disjointness](disjointness.md)) reads a declared
  `orthogonal` as `:orthogonal` with `:witness :declared`, so the banked pair leaves the
  `:unknown` set. The audit reads no `(not (disjoint A B))`, and a pair banked that way
  stays `:unknown`. A later separation over the pair, or over a supertype of each, is
  placed against the `orthogonal` as a nogood, so the reversing change meets the decision.
  [Overlap](overlap.md#orthogonal) reads the nogood's verdict by strength.
- *Maintenance.* A decision in a review thread is lost to the next reviewer. A decision
  in the KB is found by a query, travels with the term through exports and reloads, and
  is retracted on purpose when someone changes their mind.

**Why not the other ways.** A code comment or a review thread holds the decision where the
engine cannot read it, which is the prose case of **OE over code over text**. A negation
asserted to fill a gap, for every property nobody considered, states decisions nobody made
and blocks later positives that nobody weighed against it.

**Audit.** For each property, edge or declaration a vocabulary change weighed and declined,
the KB states its negation, and each `(not …)` mark has a decision behind it. A query such
as `(v/ask kb '(not (symmetric knows)) 'CxUniverse)` confirms the decision is stated.
For a `kb-integrity` rule-macro suggestion that a reviewer declines, `declined_rule_macro`
banks the no: a default run stops reporting a suggestion the rule's context sees declined,
a run that names `:rule-macro-review` lists it, and retracting the record brings the
finding back. abstract.txt states a container hollow by a default rule, and its note says
why the edge the sweep suggests is declined: "A container is made to be hollow, and a box
crushed flat is still a box."

```clojure
(set/defaultRule (set/forwardRule (implies (and (container ?x)) (hollow ?x))))
(declined_rule_macro (Quote (genl container hollow)))
```

`acknowledgedFinding` records the same decision with its reason
([The vocabulary change](vocab-pr.md#acknowledged-findings)).

## no natural-language reading

*Rest no modelling choice on a natural-language reading*

**Practice.** Choose a predicate's name, its argument order, its direction and the split
between an attribute and a relation from what the KB states. When one choice reads better
in English, find the distinction the reading stands for: an argument role, a
correspondence position or a direction of functionality. State that distinction as a fact
or a rule, and take the choice it settles.

**Example.** `timeOf` puts the thing first. time.txt states the correspondence that
settles the order: `TimeOfFn` maps a temporal thing to its time, and `timeOf` holds of the
function's argument and then its value.

```clojure
(functionCorrespondingBinaryPredicate TimeOfFn timeOf)
```

`fatherOf` puts the child first, and `parentOf` puts the parent first. kinship.txt relates
the two orders by an edge between their genetic readings, so each predicate's order is
stated against the other's:

```clojure
(genlInverse (GeneticKinFn fatherOf) (GeneticKinFn parentOf))
```

**What the engine concludes.** The session states Bambi's genetic father Ronno child first
and reads the parent relation through the inverse edge. The change writes the same fact
parent first, as the English phrase "Ronno is the father of Bambi" lists them.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRep CxWell) 'CxUniverse)
(def father (v/assert kb '((GeneticKinFn fatherOf) Bambi Ronno) 'CxRep))
(v/ask? kb '((GeneticKinFn parentOf) Ronno Bambi) 'CxRep) ;=> true
(v/ask? kb '(parentOf Ronno Bambi) 'CxRep)                ;=> true

;; parent first, the edge reads Bambi as Ronno's parent
(v/retract! kb father)
(v/assert kb '((GeneticKinFn fatherOf) Ronno Bambi) 'CxRep)
(v/ask? kb '(parentOf Ronno Bambi) 'CxRep)                ;=> false
(v/ask? kb '(parentOf Bambi Ronno) 'CxRep)                ;=> true
```

**Why.**

- *Logical.* An argument order is a convention until a sentence reads it. Once a
  correspondence or an inverse edge reads it, the order is part of what the vocabulary
  states. The English phrase "father of" fits either order, and two readers can take it
  two ways; the inverse edge fixes one.
- *Engine.* core.txt concludes `(functionCorrespondingPredicate TimeOfFn timeOf 2)` from
  the binary form, and the engine reads the function's value at position 2. A believed
  `:monotonic` `timeOf` fact merges `(TimeOfFn ?thing)` with the time that fact names, and
  with no such fact the engine projects the minted constant back onto position 2
  ([nat.md](https://github.com/vaelii/vaelii/blob/main/docs/nat.md#the-corresponding-predicate)).
  A `timeOf` fact written time-first, `(timeOf Morning1 Lecture1)` for the lecture held in
  Morning1, would make the lecture the value of `(TimeOfFn Morning1)`.
- *Engine.* Through the `genlInverse` edge, each `(GeneticKinFn fatherOf)` fact answers a
  `(GeneticKinFn parentOf)` query with its two arguments swapped, and the unqualified
  `parentOf` above it, so each order is read off the other by the engine and not by a
  reader. A fact written in the other order is read in the other direction, with nothing
  refused.
- *Maintenance.* A reason that cites KB content is checked by a query, and a change to
  that content shows every choice resting on it. A reason that cites a reading is checked
  by nothing, and a reader of another language does not share it.

**Why not the other ways.** An order picked because the name reads that way in English
fixes nothing in the KB, so the next predicate of the family can take the other order
unremarked. A distinction drawn because one phrasing takes an adjective and another a verb
follows the grammar of one language, and the KB holds no fact that the two sides differ by.

**Audit.** For each naming, argument-order or modelling choice in a vocabulary change, the
stated reason cites KB content, not how the result reads. For an argument order, name the
correspondence, the `genlInverse` edge or the `arg` declaration that reads the order. A
choice no sentence reads is stated as one first: a correspondence for a function, an
inverse edge for a predicate of the same family.
