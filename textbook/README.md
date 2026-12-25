# Vaelii

Ontology, Inference, and Truth Maintenance.
Preliminary Edition, covers Vaelii 0.38.

A knowledge base (KB) is a store of sentences in a formal language, read by a program that
concludes further sentences from them. That program is an inference engine, and Vaelii is
one, written in Clojure for common-sense knowledge: what kinds of thing exist, how they
relate, and what holds of them always or typically. An ontology is the vocabulary a KB
states its sentences in: its types, its relations, and the sentences that define each.
Ontological engineering (OE) is the practice of designing an ontology. An OE decision
chooses which terms to mint, where to place and how to separate them, and how to state
what holds of them.

This book teaches OE in a Vaelii KB, and what the engine concludes from each OE decision.
Each chapter takes one kind of decision an author makes. The decisions run from whether
a sentence belongs in the KB, through minting, placing and separating a term and typing its
relations, to where and how strongly a sentence holds and the rules that reason over it.
Each practice is shown twice: as the sentences an author writes, and as a session that
writes them to a KB and reads back what the engine concludes. Every reason is stated in
full in the chapter, so a reader without the rest of the repository can follow each
argument.

The book teaches each inference feature where a modelling decision first calls for it. A
reader meets the taxonomy's closure reads when placing a type, defeat when separating two
types, the definition provers when defining one, and the solver when two defaults leave a
choice open. Two indices after the contents give both paths through the book: the
principles by handle, and the inference features by the chapter that introduces each.

Two [courses](../courses/README.md) work through the book. [Knowledge engineering with
inference](../courses/engineering/README.md) follows the reading order while the reader
builds one theory of a lending library, and closes by auditing and revising it. [The
mathematics of the engine's reasoning](../courses/reasoning/README.md) proves what the
structures behind the engine's answers guarantee.

The book shows only correct forms. Where another way of stating something exists, the
chapter names that way in words and says what it would cost the KB.

The chapters are ordered as an author meets the decisions. Part I says what a KB is for,
and each later part depends on the parts before it. Part VIII covers the harder tasks:
rules, exceptions, dilemmas, definitions, negation and the reasoning built on them. Part
IX covers the vocabularies the shipped KB carries for identity, measures, time, space,
change and written forms, and how to state knowledge in each.

## Who the book is for

The book is for a programmer who will write or review vocabulary for a Vaelii KB. It
assumes two things of the reader:

- **A Clojure REPL with the engine on its classpath.** A session is Clojure code, and a
  sentence in the KB is a Clojure list.
- **Reading introductory Clojure.** The sessions use Clojure's literals: a quoted list
  `'(bird Tweety)`, a vector, a map, a set and a keyword. They call the engine through a
  namespace alias (`v/ask?`). They use the forms `def`, `defn`, `let`, `fn`, `#(…)`,
  `doseq`, `->>` and `try` with `ex-data`, and `clojure.core` functions such as `map`,
  `filter`, `first`, `count`, `select-keys`, `juxt` and `get-in`.

The book assumes no logic, no ontology and no other knowledge representation system. Each
term is defined where the book first uses it. [True and useful](true-and-useful.md), the
first chapter, opens with the terms every later chapter uses: sentence, predicate,
argument, arity, individual, type, context, rule and conclusion. A reader who knows Cyc,
Prolog, answer-set programming, defeasible logic or a production-rule system can read the
engine's comparison pages after Part I: [from Cyc](https://github.com/vaelii/vaelii/blob/main/docs/from-cyc.md),
[from Prolog](https://github.com/vaelii/vaelii/blob/main/docs/from-prolog.md),
[from ASP](https://github.com/vaelii/vaelii/blob/main/docs/from-asp.md),
[from defeasible logic](https://github.com/vaelii/vaelii/blob/main/docs/from-defeasible-logic.md)
and [from production rules](https://github.com/vaelii/vaelii/blob/main/docs/from-production-rules.md).
The book also assumes no discrete mathematics. The companion course
[The mathematics of the engine's reasoning](../courses/reasoning/README.md) assumes it, for
the proofs behind the engine's answers.

## How a chapter is laid out

Each chapter opens with **Covers**, **Not here** and **Assumes**, so three lines decide
whether to read it. A section treats one principle or one practice, in six parts:

- **Practice:** what to state.
- **Example:** a correct form, quoted from the shipped KB where one exists.
- **What the engine concludes:** a session that states the practice in a fresh KB and
  reads back the engine's answers, then makes one change and reads them again.
- **Why:** what the form entails, the mechanism behind the answers the session showed,
  and what happens to the form as the KB grows or a premise is retracted.
- **Why not the other ways:** each alternative, named in words, with its consequence. An
  alternative whose cost shows in an answer gets a short session of its own.
- **Audit:** the step to run on a vocabulary change, and the tool that runs it.

A principle has a short **handle**, set in bold wherever a chapter cites it, and a full
name: an imperative sentence that states the practice. A section on a principle is headed
by its handle in lower case, with the full name in italics below. A section on a practice
that is not a principle is headed in sentence case. The index of principles below lists
each handle beside its full name.

A link into the engine repository's `docs/` leads to the documentation for the mechanism a
chapter relies on. The chapter states the reason itself, and the link adds detail only.

## The examples and the sessions

A `clojure` block is one of three kinds. `scripts/check-examples.py` and `lein test` check
each against the engine checkout:

| Fence | What it is | What is checked |
|---|---|---|
| ```` ```clojure ```` | a quote of the shipped KB or the test-world | each form appears as written at the top level of `resources/kb/` or in `test/vaelii/world*.clj` |
| ```` ```clojure composed ```` | sentences the chapter wrote | every `v/` call names a var `vaelii.core` defines |
| ```` ```clojure run ```` | a session | the block runs in a KB of its own, and every `;=>` value equals the value its form returns |

A session is a program a reader can paste into a REPL with `vaelii.core` aliased `v` and
`vaelii.starter` aliased `starter`. It opens the shipped ontology with
`(def kb (starter/load-into (v/open-kb {})))`, or a bare `(v/open-kb {})` where it needs no
shipped vocabulary. It writes its own individuals into a context of its own, and it states
each answer it relies on as a `;=>` comment. A printed answer names sentences by content
and never by handle, since the engine allocates handles in assertion order. A session calls
only the reads its chapter or an earlier chapter introduces; the reads index below lists
the chapter that introduces each.

## By task

| Task | Chapters |
|---|---|
| decide whether a term or a sentence belongs in the KB at all | [True and useful](true-and-useful.md), [Representation over code over prose](representation.md), [Truth, not provability](truth-not-provability.md) |
| ask the KB a question, and tell a stored sentence from a believed one | [Asking the KB](asking.md) |
| name a query the KB asks often as a predicate | [The economy of statements](economy.md#reify-a-repeated-join) |
| read which of two clashing sentences the KB believes, and why | [Belief and defeat](belief-and-defeat.md) |
| resolve a dilemma, or state a choice the world leaves open and solve it | [Dilemmas and choices](dilemmas.md) |
| add a type | [Search first](search-first.md), [The definitional block](definitional-block.md), [Comments](comments.md), [The kind of term](kind-of-term.md), [The differentia](differentia.md), [The parent](parent.md), [Siblings and intersections](siblings.md), [Identity](identity.md) |
| split a union type or a disjunctive argument | [The differentia](differentia.md#unions-are-a-smell) |
| separate two types, or state that they overlap | [Disjointness](disjointness.md), [Covers and partitions](covers.md), [Overlap](overlap.md) |
| remove or narrow a separation | [Unknown pairs](unknowns.md), [The vocabulary change](vocab-pr.md) |
| add a relation | [The definitional block](definitional-block.md), [The predicate hierarchy](predicate-hierarchy.md), [Argument types](argument-types.md), [Relation properties](relation-properties.md) |
| type a relation over any number of same-type arguments | [Argument types](argument-types.md#unbounded-arity-for-same-type-lists) |
| model a happening and its participants | [Events](events.md) |
| state a claim about a kind | [Claims about kinds](claims-about-kinds.md), [Default or enumerate](default-or-enumerate.md) |
| add a function | [Functions](functions.md) |
| choose the context and the strength of a sentence | [Contexts](contexts.md), [Strength](strength.md) |
| write a rule, or a default with exceptions | [Rules](rules.md), [Exceptions](exceptions.md), [Default or enumerate](default-or-enumerate.md) |
| define a type by a membership condition | [Definitions](definitions.md) |
| state a negation, or reason from what is not known | [Negation](negation.md) |
| state that a filler exists | [Existentials](existentials.md) |
| write a rule that writes rules | [Generators](generators.md) |
| state something that holds over time | [Change over time](change-over-time.md), [Time](time.md) |
| state a fact over the time the source gives, in a time slice | [Time](time.md), [Relation properties](relation-properties.md) |
| state what an agent believes, or what may be hypothesized | [Agents and hypotheses](agents-and-hypotheses.md) |
| state that two names denote one thing, or two things | [Coreference](coreference.md) |
| state a measure, or add a unit or a dimension | [Quantities and units](quantities.md) |
| relate intervals and instants, or date them | [Time](time.md) |
| state how long something lasts | [Durations](durations.md), [Quantities and units](quantities.md) |
| state where something is, or how regions and directions relate | [Space](space.md) |
| state that a quantity rises or falls with no figure known | [Signs and trends](signs-and-trends.md) |
| state something about a sentence, a term or a name | [Reflection](reflection.md), [Comments](comments.md) |
| place the sentences in a file | [File layout](file-layout.md) |
| audit and describe a vocabulary change | [The audit sequence](audit-sequence.md), [The vocabulary change](vocab-pr.md) |
| revise a theory, preview a change, or compare two loads | [Revising a theory](revising.md) |

## Contents

**Part I: What a KB is for, and how to ask it**

A KB holds sentences an engine reasons with. Every modelling choice in this book answers
to two tests: the sentence is true, and it lets the engine conclude something an
application asks. A false sentence enters the support of every conclusion drawn from it. A
true sentence that no rule, query or check reads costs a write and a review, and changes
no answer. Reading the answers takes the same care: `ask?` answering `false` means the
engine proved nothing, and `argue` tells a denial (`:false`) from a KB that says nothing
(`:unknown`). The part states the two tests, where knowledge is stated, why a true
sentence is stated whatever the engine proves from it, which read answers which question,
and how much to state.

1. [True and useful](true-and-useful.md)
2. [Representation over code over prose](representation.md)
3. [Truth, not provability](truth-not-provability.md)
4. [Asking the KB](asking.md)
5. [The economy of statements](economy.md)

**Part II: Minting a term**

Every fact, rule and check names terms. Two names for one kind split its facts: a rule on
`dog` does not fire on a member stated `canine`, and a query for dogs misses it. A term
minted without its definitional block is one the engine checks nothing about. With no
argument declarations, any filler passes, and with no parent, no separation and no
inherited rule reaches the type. The spelling of a name declares its role, and `assert`
refuses a sentence whose spellings break the conventions. The part searches for an
existing term before minting one. It then states the block a new term ships with, its
comment, the kind of term its spelling declares, and the differentia that sets it apart
from its siblings.

6. [Search first](search-first.md)
7. [The definitional block](definitional-block.md)
8. [Comments](comments.md)
9. [The kind of term](kind-of-term.md)
10. [The differentia](differentia.md)

**Part III: Placing a type**

A type's parent decides what its members inherit: every rule and separation stated on an
ancestor reaches them. A parent broader than the tightest true
one withholds the rules of every type between them. A false parent hands the members rules
that do not hold of them. A bat placed under `bird` because both fly receives every rule
stated on birds, and a separation of `bird` from `mammal` makes each bat stated a mammal a
clash. The part chooses the tightest true parent and keeps a type consistent with its
siblings. It names a recurring combination once, as an intersection, and decides whether
two kinds can share an instance by asking what ends a member of each.

11. [The parent](parent.md)
12. [Siblings and intersections](siblings.md)
13. [Identity](identity.md)

**Part IV: Belief, separations and overlaps**

Parts II and III place each type under its parents. A placement states what a type's
members are, and nothing about what they cannot be. A KB with no separations believes
`(dog Rex)` beside `(building Rex)`, fires the rules of animals and of buildings on Rex,
and reports nothing. The shipped upper ontology separates the broad kinds near the top:
`abstract.txt` states `(disjoint animal building)`, and that one sentence reaches every
type below each side. With it, the two memberships of Rex are a clash the engine decides
and reports. A term filed under the wrong parent, an argument filler of the wrong kind and
a rule that fires on the wrong kind all surface the same way, as a member of two separated
types. A separation also answers a denial no sentence states, and a partition concludes
the one part left to a member denied the others. The part opens with how the engine
decides a clash, then states the separations, the covers, the overlaps and the pairs
nobody has decided.

14. [Belief and defeat](belief-and-defeat.md)
15. [Disjointness](disjointness.md)
16. [Covers and partitions](covers.md)
17. [Overlap](overlap.md)
18. [Unknown pairs](unknowns.md)

**Part V: Predicates and relations**

A predicate's declarations are sentences the engine reads at every fact that uses it. The
argument declarations of `tangiblePartOf` conclude `(tangible Wheel1)` from
`(tangiblePartOf Wheel1 Cart1)`. The edge `(genl volunteersFor memberOf)` makes a
`memberOf` query answer every `volunteersFor` fact. The `transitive` mark on `locatedIn`
answers a chain of containments with no rule written. A predicate with none of these
declarations is stored and matched, and nothing more. A filler of the wrong kind passes, a
query by the broader relation misses the narrower facts, and each chain needs a rule of
its own. The part places a predicate in the hierarchy and declares its argument types and
properties. It then gives the patterns for events, claims about kinds and functions.

19. [The predicate hierarchy](predicate-hierarchy.md)
20. [Argument types](argument-types.md)
21. [Relation properties](relation-properties.md)
22. [Events](events.md)
23. [Claims about kinds](claims-about-kinds.md)
24. [Functions](functions.md)

**Part VI: Contexts and strength**

Some sentences hold in one setting and not in another: a story, a hypothesis, a
jurisdiction, one period of time. Stated in one context with the general knowledge, such a
sentence clashes with it, or forces a qualifier into every sentence. A context holds each
setting's sentences apart, and its `genlCx` edges decide what it sees. Strength decides
which of two clashing sentences gives way. In [Strength](strength.md), a known-true `(not
(mortal Rex))` defeats the default `(mortal Rex)` a rule concludes, and every other dog
stays mortal. Without strength, each exception is a contradiction, and the only repair is
to narrow the general rule. The part places sentences in contexts and assigns their
strength. It then decides when a default rule serves and when a list of the known cases
does.

25. [Contexts](contexts.md)
26. [Strength](strength.md)
27. [Default or enumerate](default-or-enumerate.md)

**Part VII: The file, the review and the revision**

A theory is a file that other people read, review and revise. The engine checks no layout,
so a declaration missing among hundreds of sentences is found only when a fact or a query
needs it. One added sentence can change conclusions that no line of the change names. In
[Revising a theory](revising.md), one `exceptWhen` withdraws `(white_feathered Ebony)`,
and `kb-diff` lists the change under `:belief-changed`. The part lays out a theory's file
and runs the audit sequence on a change. It then writes the vocabulary change for review,
and compares two loads with `kb-diff` to list every belief a revision moved.

28. [File layout](file-layout.md)
29. [The audit sequence](audit-sequence.md)
30. [The vocabulary change](vocab-pr.md)
31. [Revising a theory](revising.md)

**Part VIII: Harder tasks**

Parts I–VII state facts and place terms. Some knowledge needs more than a fact or a
placement. It may be a general law, an exception to it, or a choice between options that
cannot both hold. It may be a definition, a denial, a claim that something exists, a rule
that writes rules, change over time, or what an agent believes. Each has a pattern the
engine reads, and the same knowledge in another spelling can conclude less or cost an edit
at every change. An exception written into the general rule as a negated antecedent makes
every new exception an edit of the rule. `exceptWhen` states each exception as its own
sentence. Each chapter gives the pattern, what the engine concludes from it, and the
absences an author works around.

32. [Rules](rules.md)
33. [Exceptions](exceptions.md)
34. [Dilemmas and choices](dilemmas.md)
35. [Definitions](definitions.md)
36. [Negation](negation.md)
37. [Existentials](existentials.md)
38. [Generators](generators.md)
39. [Change over time](change-over-time.md)
40. [Agents and hypotheses](agents-and-hypotheses.md)

**Part IX: The shipped vocabularies**

The engine ships vocabularies for coreference, quantities and units, time, durations,
space, signs and trends, and sentences about sentences, terms and names. Each comes with
provers that answer goals no stored sentence states. `(quantityGreaterThan (QuantityFn 5
Meter) (QuantityFn 300 Centimeter))` is true with no comparison stored, because the
quantity provers convert the units. A theory that mints its own `heightInMeters` loses
every such answer, and cannot be compared with a theory that mints `heightInFeet`. Each
chapter states what its vocabulary means, what the provers conclude from it, and what they
do not conclude.

41. [Coreference](coreference.md)
42. [Quantities and units](quantities.md)
43. [Time](time.md)
44. [Durations](durations.md)
45. [Space](space.md)
46. [Signs and trends](signs-and-trends.md)
47. [Reflection](reflection.md)

## The principles by handle

| Handle | Full name | Chapter |
|---|---|---|
| **abilities factor out** | Represent an ability as the ability to be the doer of a kind of event | [Events](events.md#abilities-are-kinds-of-event) |
| **bank the decision** | Bank a decision not to model something: state the no, with its reason, in the KB | [Representation over code over prose](representation.md#bank-the-decision) |
| **beware entity** | Beware "entity": discreteness and countability are no differentia | [The differentia](differentia.md#beware-entity) |
| **broad under thing** | Place few types directly under `thing`, and only broad ones | [The parent](parent.md#broad-under-thing) |
| **catbus principle** | State a separation monotonic until a real fiction shows a member of both types | [Strength](strength.md#catbus-principle) |
| **classify before you constrain** | Classify before you constrain: walk both types up before writing a `disjoint` | [Disjointness](disjointness.md#classify-before-you-constrain) |
| **content, not handle** | Name a stored sentex by its content, not its handle, except in code that holds the handle | [Reflection](reflection.md#content-not-handle) |
| **consistent at each commit** | Keep the KB consistent at each commit, and land a theory revision as one commit | [Revising a theory](revising.md#consistent-at-each-commit) |
| **the context is the frame** | Let the context be the frame of reference for a direction | [Space](space.md#the-context-is-the-frame) |
| **cut, not false** | Read a search a bound cut short as cut, not as false | [Asking the KB](asking.md#cut-not-false) |
| **date the points** | Date the points: order a thing's start and end when a moment or a date is involved | [Time](time.md#date-the-points) |
| **default or enumerate** | Choose between a default with exceptions and an enumeration of the members | [Default or enumerate](default-or-enumerate.md#default-or-enumerate) |
| **different-type genl** | Beware a `genl` between predicates whose arguments have different types | [The predicate hierarchy](predicate-hierarchy.md#different-type-genl) |
| **differentia from near-misses** | Find a type's differentia from its near-misses | [The differentia](differentia.md#differentia-from-near-misses) |
| **does it have rules?** | Decide whether X belongs in concept Y by whether each side has rules of its own | [True and useful](true-and-useful.md#does-it-have-rules) |
| **don't skip the predicate** | Don't skip the predicate: declare the predicate a function corresponds to | [Functions](functions.md#dont-skip-the-predicate) |
| **DRY** | Don't repeat yourself (DRY): represent each distinction once | [The economy of statements](economy.md#dry) |
| **event arg1** | Put the event in argument 1 of every relation that takes one | [Events](events.md#event-arg1) |
| **factor out commonalities** | Factor out commonalities: name a recurring combination of types once | [Siblings and intersections](siblings.md#factor-out-commonalities) |
| **a figure carries its unit** | Make a figure carry its unit: write an amount as a measure term, and type its position `measure` | [Quantities and units](quantities.md#a-figure-carries-its-unit) |
| **identity, not likeness** | Equate two names for identity, not likeness, and never equate mentions or values | [Coreference](coreference.md#identity-not-likeness) |
| **the known disjunction** | State the known disjunction: the set of relations the source fixes, and no single relation it does not | [Time](time.md#the-known-disjunction) |
| **leave the converse to the algebra** | Leave the converse and the composition to the algebra | [Space](space.md#leave-the-converse-to-the-algebra) |
| **look before you mint** | Look before you mint: search everywhere a definition can live | [Search first](search-first.md#look-before-you-mint) |
| **match the siblings** | Match a type to its siblings | [Siblings and intersections](siblings.md#match-the-siblings) |
| **meaning, not name** | State a term's meaning in its comment, not its name again | [Comments](comments.md#meaning-not-name) |
| **measure a removed separation** | Measure a removed separation before shipping it | [Unknown pairs](unknowns.md#measure-a-removed-separation) |
| **nesting values aren't individuals** | Model values that nest as types, since individuals don't nest | [The kind of term](kind-of-term.md#nesting-values-arent-individuals) |
| **no naked terms** | Propose no naked term: every term comes with its definitional block | [The definitional block](definitional-block.md#no-naked-terms) |
| **no natural-language reading** | Rest no modelling choice on a natural-language reading | [Representation over code over prose](representation.md#no-natural-language-reading) |
| **no OE calligraphy** | Model what is true and useful, not OE calligraphy | [True and useful](true-and-useful.md#no-oe-calligraphy) |
| **no pragmatic literals** | Never add a literal to a rule only to steer the engine | [Truth, not provability](truth-not-provability.md#no-pragmatic-literals) |
| **no silent side effects** | Leave no silent side effect: state a constraint on the term it constrains | [Revising a theory](revising.md#no-silent-side-effects) |
| **no teleology** | No teleology: define a type by what its members are, not by what they are for | [The differentia](differentia.md#no-teleology) |
| **objects in locatedIn, regions in RCC-8** | Place objects with `locatedIn`, and relate regions with RCC-8 | [Space](space.md#objects-in-locatedin-regions-in-rcc-8) |
| **OE over code over text** | Prefer OE over code over text: a KB sentence first, code second, text last | [Representation over code over prose](representation.md#oe-over-code-over-text) |
| **ontology over quirk** | Ship the right ontology over an engine quirk | [Truth, not provability](truth-not-provability.md#ontology-over-quirk) |
| **partition over disjoint** | State a `partition` over a `disjoint` wherever one type covers the pair | [Covers and partitions](covers.md#partition-over-disjoint) |
| **references in seeAlso** | Put references in `seeAlso` or `termsRelated`, not in comment prose | [Comments](comments.md#references-in-seealso) |
| **reify a repeated join** | Reify a query of several literals that gets asked often | [The economy of statements](economy.md#reify-a-repeated-join) |
| **represent the definition** | Represent a new term's definition as rules, not only in its comment | [Representation over code over prose](representation.md#represent-the-definition) |
| **room for theory revision** | Leave room for theory revision: don't weaken a fact for a counterexample nobody has found | [Revising a theory](revising.md#room-for-theory-revision) |
| **state it once** | State it once: don't state what the KB already derives | [The economy of statements](economy.md#state-it-once) |
| **stored, not believed** | Read a write as stored, not believed: a write is stored and believed, stored and not believed, or refused | [Asking the KB](asking.md#stored-not-believed) |
| **strongest form** | State knowledge in its strongest form | [The economy of statements](economy.md#strongest-form) |
| **tightest parent** | Choose the tightest true parent | [The parent](parent.md#tightest-parent) |
| **time from the slice** | Take a fact's time from its time slice | [Time](time.md#time-from-the-slice) |
| **top unknowns** | Report the top unknowns with every disjointness audit | [Unknown pairs](unknowns.md#top-unknowns) |
| **truth, not provability** | State what is true, not what the engine can prove | [Truth, not provability](truth-not-provability.md#truth-not-provability) |
| **unbounded arity for same-type lists** | Unbounded arity suits a list of same-type arguments, not optional arguments | [Argument types](argument-types.md#unbounded-arity-for-same-type-lists) |
| **unions are a smell** | A union type or a disjunctive argument usually marks a needed refactor | [The differentia](differentia.md#unions-are-a-smell) |
| **use by default** | Use a term by default, and mention it only when the sentence is about the term | [Reflection](reflection.md#use-by-default) |
| **walk down** | Walk down from the current parent to tighten a `genl` | [The parent](parent.md#walk-down) |
| **what ends a member** | Ask what ends a member of each before letting one thing be both | [Identity](identity.md#what-ends-a-member) |

Several principles specialize another: **tightest parent**, **partition over disjoint**,
**classify before you constrain** and **the known disjunction** are cases of **strongest
form**, and **look before you mint**, **factor out commonalities** and **state it once**
are cases of **DRY**. **reify a repeated join** is a case of **factor out
commonalities**. **cut, not false** and **no pragmatic literals** are cases of **truth,
not provability**. **room
for theory revision** is a case of **strongest form**, and **consistent at each commit**
is a case of **room for theory revision**. **no silent side effects** overrides **DRY**,
**state it once** and **classify before you constrain** for `arg` and the declarations
like it. Each chapter names the principle a section specializes.

## The inference features by chapter

Each row names the chapter that first shows a feature in a session. A later chapter that
relies on the feature links back to it.

| Feature | Introduced in | Engine page |
|---|---|---|
| an intersection's genl edges, and its arity-guarded membership rule | [Truth, not provability](truth-not-provability.md#truth-not-provability) | [generators.md](https://github.com/vaelii/vaelii/blob/main/docs/generators.md) |
| stored and believed are two states: a stored sentence may be defeated, excepted, inert or superseded, and a refused write stores nothing | [Asking the KB](asking.md#stored-not-believed) | [troubleshooting.md](https://github.com/vaelii/vaelii/blob/main/docs/troubleshooting.md#assert-refused-it) |
| a read reaches an answer by lookup, closure, a rule or a prover; the reasoning levels name which | [Asking the KB](asking.md#the-level-that-answers) | [levels.md](https://github.com/vaelii/vaelii/blob/main/docs/levels.md) |
| the support of an answer: its justifications, the arguments for it, and the nearest reason a sentence is not believed | [Asking the KB](asking.md#the-support-of-an-answer) | [api.md](https://github.com/vaelii/vaelii/blob/main/docs/api.md#choosing-a-query-function) |
| a predicate the asking context has never seen, reported under `:unmentioned` | [Asking the KB](asking.md#the-support-of-an-answer) | [troubleshooting.md](https://github.com/vaelii/vaelii/blob/main/docs/troubleshooting.md#a-query-answers-nothing) |
| a bounded read, and a bound that cut a search, which is not a negative answer | [Asking the KB](asking.md#cut-not-false) | [anytime.md](https://github.com/vaelii/vaelii/blob/main/docs/anytime.md#the-one-idea-bound-a-lazy-stream-keep-the-tail) |
| an argument declaration entails its type, and the KB holds the conclusion once | [The economy of statements](economy.md#strongest-form) | [argtypes.md](https://github.com/vaelii/vaelii/blob/main/docs/argtypes.md#constraint-and-entailment-readings) |
| an inverse and a `genlInverse` answered at the read, with nothing stored | [The economy of statements](economy.md#dry) | [inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md#genlinverse-the-fan-with-the-arguments-swapped) |
| a duplicate type merged into its near match | [Search first](search-first.md#look-before-you-mint) | [api.md](https://github.com/vaelii/vaelii/blob/main/docs/api.md#contract-notes-term-operations) |
| subsumption status and separations read off the genl closure | [Search first](search-first.md#when-the-search-finds-a-near-match) | [taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md#disjointness) |
| the definitional block, and the not-under-thing audit | [The definitional block](definitional-block.md#no-naked-terms) | [integrity.md](https://github.com/vaelii/vaelii/blob/main/docs/integrity.md#what-a-not-under-thing-finding-means) |
| a rename restates every sentence naming the term | [Comments](comments.md#references-in-seealso) | [api.md](https://github.com/vaelii/vaelii/blob/main/docs/api.md#contract-notes-term-operations) |
| spelling decides role, and `check` lists a refusal's `:type` | [The kind of term](kind-of-term.md#spelling-is-role) | [naming.md](https://github.com/vaelii/vaelii/blob/main/docs/naming.md#enforcement-every-literal-and-the-arity-biconditional) |
| a function application is typed by its result once a stored sentence mints it | [The kind of term](kind-of-term.md#choosing-the-kind) | [nat.md](https://github.com/vaelii/vaelii/blob/main/docs/nat.md#write-path) |
| a part's argument declaration entails its membership | [The differentia](differentia.md#beware-entity) | [argtypes.md](https://github.com/vaelii/vaelii/blob/main/docs/argtypes.md#constraint-and-entailment-readings) |
| one-step reads of the hierarchy, and the minimal parents | [The parent](parent.md#walk-down) | [taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md#genl-the-type-hierarchy) |
| the implicit-genl audit: a `genl` edge the KB would conclude anyway | [The parent](parent.md#broad-under-thing) | [integrity.md](https://github.com/vaelii/vaelii/blob/main/docs/integrity.md#what-an-implicit-genl-finding-means) |
| a class metatype's membership separates siblings with nothing stored per pair | [Siblings and intersections](siblings.md#match-the-siblings) | [taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md#disjointness) |
| a diachronic separation clashes only where the two memberships' contexts' times meet | [Siblings and intersections](siblings.md#match-the-siblings) | [time.md](https://github.com/vaelii/vaelii/blob/main/docs/time.md#a-diachronically-disjoint-pair) |
| rigidity carried down genl, and a rigid type under an anti-rigid one refused | [Identity](identity.md#rigid-and-anti-rigid-types) | [inherit.md](https://github.com/vaelii/vaelii/blob/main/docs/inherit.md) |
| strength classes, and the three verdicts when two sentences clash | [Belief and defeat](belief-and-defeat.md#three-verdicts) | [nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#observation-beats-expectation) |
| an undercut removes a conclusion's support; a rebut defeats the conclusion | [Belief and defeat](belief-and-defeat.md#undercut-and-rebut) | [inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md#an-edges-reading) |
| a defeat holds from the vantage it is read from | [Belief and defeat](belief-and-defeat.md#the-vantage) | [nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#a-defeat-is-scoped-to-its-vantage) |
| `argue` answers a sentence `:true` from a placed defeat of its opposite, and `:false` from a defeat of the sentence | [Belief and defeat](belief-and-defeat.md#the-report-of-a-defeat) | [nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#observation-beats-expectation) |
| a dilemma the engine reports and leaves standing | [Belief and defeat](belief-and-defeat.md#a-dilemma-left-standing) | [labeling.md](https://github.com/vaelii/vaelii/blob/main/docs/labeling.md) |
| belief is a function of the stored content, so the same knowledge in any order gives the same beliefs | [Belief and defeat](belief-and-defeat.md#the-same-knowledge-in-any-order) | [reference.md](https://github.com/vaelii/vaelii/blob/main/docs/reference.md#the-function) |
| a separation's denial, its nogood, and the undercut of a `:default` edge's reading | [Disjointness](disjointness.md#what-a-separation-commits-the-kb-to) | [taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md#disjointness) |
| a `disjoint` over two types a `genl` path relates is refused by `try-assert` and placed as one nogood per declaration | [Disjointness](disjointness.md#classify-before-you-constrain) | [nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#declarations-over-related-types) |
| the coverage inference, and the `:cover` clash | [Covers and partitions](covers.md#partition-over-disjoint) | [taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md#the-coverage-inference-is-conditional-on-explicit-negation) |
| a cover's part edges, and a refused cover | [Covers and partitions](covers.md#a-cover-states-the-edges-it-rests-on) | [taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md#a-cover-states-the-specialization-it-rests-on) |
| an orthogonal's verdicts, and the rules `typeOrthogonal` and `orthogonalMetatypes` conclude by | [Overlap](overlap.md#orthogonal) | [nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#declarations-over-related-types) |
| the disjointness audit's statuses and witnesses | [Unknown pairs](unknowns.md#reading-the-audit) | [taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md#auditing-the-hierarchy-for-missing-disjointness) |
| a computed `nonempty`, and a concluded `empty` | [Unknown pairs](unknowns.md#empty-and-nonempty) | [inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md#what-a-computed-answer-rests-on) |
| a predicate `genl` edge answers a goal on the parent predicate, in one direction only | [The predicate hierarchy](predicate-hierarchy.md#placing-a-relation-under-a-more-general-one) | [taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md) |
| an inherited claim under a `negates` declaration clashes with a stored claim of the other side | [The predicate hierarchy](predicate-hierarchy.md#negates-separating-two-relations) | [inherit.md](https://github.com/vaelii/vaelii/blob/main/docs/inherit.md) |
| an argument declaration entails its type, and a convicted argument is held inert | [Argument types](argument-types.md#arg-and-genlarg) | [argtypes.md](https://github.com/vaelii/vaelii/blob/main/docs/argtypes.md) |
| a relation of unbounded arity states its kind class, and `:unstated-unbounded-kind` reports a relation that lacks it | [Argument types](argument-types.md#unbounded-arity-for-same-type-lists) | [integrity.md](https://github.com/vaelii/vaelii/blob/main/docs/integrity.md#what-an-unstated-unbounded-kind-finding-means) |
| a transitive walk stores nothing, and an open goal reports `:unenumerated` | [Relation properties](relation-properties.md#transitive) | [anytime.md](https://github.com/vaelii/vaelii/blob/main/docs/anytime.md) |
| a second value of a functional relation: a refusal, a dilemma or a merge | [Relation properties](relation-properties.md#functional) | [equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md) |
| relation properties hold in every context | [Relation properties](relation-properties.md#the-marks-hold-in-every-context) | [contexts.md](https://github.com/vaelii/vaelii/blob/main/docs/contexts.md) |
| inheritance down `genl`, declared per relation and position, and a nearer claim stopping an inherited one | [Claims about kinds](claims-about-kinds.md#a-nearer-claim-stops-an-inherited-one) | [inherit.md](https://github.com/vaelii/vaelii/blob/main/docs/inherit.md) |
| the predAll audits | [Claims about kinds](claims-about-kinds.md#the-predall-family) | [predall.md](https://github.com/vaelii/vaelii/blob/main/docs/predall.md) |
| a function application as a NAT, and its correspondence to a predicate | [Functions](functions.md#dont-skip-the-predicate) | [nat.md](https://github.com/vaelii/vaelii/blob/main/docs/nat.md) |
| a law with variables between function terms | [Functions](functions.md#a-law-between-function-terms) | [equational.md](https://github.com/vaelii/vaelii/blob/main/docs/equational.md) |
| a context sees its `genlCx` ancestor set, and a theory's rule concludes for a data context only where that context sees both | [Contexts](contexts.md#the-shipped-topology) | [contexts.md](https://github.com/vaelii/vaelii/blob/main/docs/contexts.md#the-context-topology) |
| a `genlCx` edge is stored in CxUniverse whatever context states it, and a cycle or an edge above CxUniverse is refused | [Contexts](contexts.md#adding-a-context-of-your-own) | [contexts.md](https://github.com/vaelii/vaelii/blob/main/docs/contexts.md#forced_decontextualized_predicate-a-canonical-home-in-cxuniverse) |
| `except` hides a sentence and its conclusions in a context and below, and an unresolved reference is refused | [Contexts](contexts.md#except) | [contexts.md](https://github.com/vaelii/vaelii/blob/main/docs/contexts.md#except-removing-belief-down-a-context-subtree) |
| a decontextualized predicate lifts each fact and denial into CxUniverse, where sibling contexts' facts meet | [Contexts](contexts.md#decontextualized_predicate) | [contexts.md](https://github.com/vaelii/vaelii/blob/main/docs/contexts.md#decontextualized_predicate-a-fact-that-belongs-to-the-kb-not-to-one-theory) |
| a sentence's defeat class | [Strength](strength.md#known-true-or-typical) | [nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#strengths-and-the-defeat-class-vaeliiimplstrength) |
| a conclusion's class is the lowest of its rule's and its grounds', edges included, and follows its support | [Strength](strength.md#a-conclusion-is-as-strong-as-what-it-rests-on) | [nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#strength-propagates-from-the-antecedents) |
| the forced-monotonic set, and the `:forced-conclusion` violation | [Strength](strength.md#the-forced-monotonic-set) | [nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#the-forced-monotonic-set) |
| a text KB loads in any order, and throws the refusal left after the last retry round | [File layout](file-layout.md#term-centric-blocks) | [kbs.md](https://github.com/vaelii/vaelii/blob/main/docs/kbs.md#text-you-exported-yourself) |
| `export-text!` writes premises with their strength and inert wrappers, and drops comments | [File layout](file-layout.md#the-two-strength-and-storage-spellings) | [kbs.md](https://github.com/vaelii/vaelii/blob/main/docs/kbs.md#text-you-exported-yourself) |
| `kb-quality`'s census: rules that never fired, and declarations typing `thing` | [The audit sequence](audit-sequence.md#part-i-what-a-kb-is-for) | [quality.md](https://github.com/vaelii/vaelii/blob/main/docs/quality.md#the-result-map) |
| an acknowledged finding moves to its review bucket with its reason, and `declined_rule_macro` concludes one | [The vocabulary change](vocab-pr.md#acknowledged-findings) | [integrity.md](https://github.com/vaelii/vaelii/blob/main/docs/integrity.md#acknowledged-findings) |
| a change previewed as one batch before it lands, and its consequences read after | [Revising a theory](revising.md#no-silent-side-effects) | [preview.md](https://github.com/vaelii/vaelii/blob/main/docs/preview.md#the-mechanism) |
| the difference between two loads of a theory | [Revising a theory](revising.md#comparing-two-loads) | [preview.md](https://github.com/vaelii/vaelii/blob/main/docs/preview.md#the-other-direction-what-a-write-did-mean) |
| a watch on belief as writes settle | [Revising a theory](revising.md#watching-belief-move) | [feed.md](https://github.com/vaelii/vaelii/blob/main/docs/feed.md#one-settle-is-one-event) |
| an exception undercuts its rule, and retracting the exception restores the conclusion | [Exceptions](exceptions.md#the-exception-goes-on-the-rule) | [exceptions.md](https://github.com/vaelii/vaelii/blob/main/docs/exceptions.md#blocking-and-the-tms) |
| two defaults on one case, and a tie the engine believes rather than withholds | [Dilemmas and choices](dilemmas.md#two-rules-one-case) | [from-defeasible-logic.md](https://github.com/vaelii/vaelii/blob/main/docs/from-defeasible-logic.md#a-tie-is-believed-not-withheld) |
| brave and cautious readings of a dilemma | [Dilemmas and choices](dilemmas.md#brave-and-cautious-readings) | [asp.md](https://github.com/vaelii/vaelii/blob/main/docs/asp.md) |
| ambiguity blocking: two exceptions, neither side concluded | [Dilemmas and choices](dilemmas.md#neither-side-wins) | [from-defeasible-logic.md](https://github.com/vaelii/vaelii/blob/main/docs/from-defeasible-logic.md#superiority-compiles-into-exceptwhen) |
| a labeling solve that commits one resolution in a context of its own | [Dilemmas and choices](dilemmas.md#committing-one-resolution) | [labeling.md](https://github.com/vaelii/vaelii/blob/main/docs/labeling.md#the-commitment-is-scoped-to-ctx) |
| an open choice stated with assumptions and hard and soft constraints, and solved | [Dilemmas and choices](dilemmas.md#a-choice-the-world-leaves-open) | [solving.md](https://github.com/vaelii/vaelii/blob/main/docs/solving.md#dolabel-base-into-mode) |
| what a solve writes, and how to inspect it | [Dilemmas and choices](dilemmas.md#what-a-solve-writes) | [solving.md](https://github.com/vaelii/vaelii/blob/main/docs/solving.md#inspecting-a-solve) |
| a sufficient definition concludes membership, and retracting it withdraws the conclusion | [Definitions](definitions.md#necessary-sufficient-or-both) | [defns.md](https://github.com/vaelii/vaelii/blob/main/docs/defns.md#they-expand-into-forward-rules) |
| an `unknown` antecedent is re-checked when the absence is filled | [Negation](negation.md#a-stated-not-or-an-unknown) | [naf.md](https://github.com/vaelii/vaelii/blob/main/docs/naf.md#in-a-rule-antecedent) |
| a closed extent denies an unstated member | [Negation](negation.md#a-closed-extent) | [naf.md](https://github.com/vaelii/vaelii/blob/main/docs/naf.md#a-closed-extent-not-p-a-without-a-stored-negative) |
| a head existential mints the same skolem constant in either order | [Existentials](existentials.md#a-head-existential) | [skolem.md](https://github.com/vaelii/vaelii/blob/main/docs/skolem.md#determinism--why-the-constant-is-a-nat) |
| a generator mints one rule per fill, and retracting the fill removes it | [Generators](generators.md#one-generator-not-a-rule-per-pair) | [generators.md](https://github.com/vaelii/vaelii/blob/main/docs/generators.md#a-mint-is-derived-content) |
| inertia over a narrative, taken back by a terminating event heard of later | [Change over time](change-over-time.md#inertia-and-its-two-directions) | [time.md](https://github.com/vaelii/vaelii/blob/main/docs/time.md#change-over-time-events-fluents-and-inertia) |
| a fluent's stretch measured to an observation watermark: `holdsSince`, `holdsFor` and `observedThrough` | [Change over time](change-over-time.md#how-long-a-fluent-has-held) | [time.md](https://github.com/vaelii/vaelii/blob/main/docs/time.md#how-long-a-fluent-has-held-holdssince-and-holdsfor) |
| one value of a fluent function at an instant | [Change over time](change-over-time.md#one-value-at-an-instant) | [time.md](https://github.com/vaelii/vaelii/blob/main/docs/time.md#functionality-at-an-instant) |
| a type membership carried as a fluent, and a moment where one subject holds two separated types | [Change over time](change-over-time.md#a-membership-carried-as-a-fluent) | [time.md](https://github.com/vaelii/vaelii/blob/main/docs/time.md#membership-fluents) |
| contradictory agents' beliefs coexist under belief projection | [Agents and hypotheses](agents-and-hypotheses.md#an-agents-beliefs-live-in-the-agents-context) | [belief.md](https://github.com/vaelii/vaelii/blob/main/docs/belief.md#the-headline-property-contradictory-agents-coexist) |
| `desires` is a relation between an agent and a proposition, not a modal projection | [Agents and hypotheses](agents-and-hypotheses.md#a-further-modal-predicate) | [belief.md](https://github.com/vaelii/vaelii/blob/main/docs/belief.md#more-than-one-modal-predicate) |
| `abduce` hypothesizes only the predicates granted where the question is asked | [Agents and hypotheses](agents-and-hypotheses.md#what-a-theory-lets-abduce-assume) | [abduction.md](https://github.com/vaelii/vaelii/blob/main/docs/abduction.md#the-abducibility-check) |
| a dead end on an ungranted predicate offers its granted `genl` specs as candidates | [Agents and hypotheses](agents-and-hypotheses.md#what-a-theory-lets-abduce-assume) | [abduction.md](https://github.com/vaelii/vaelii/blob/main/docs/abduction.md#the-abducibility-check) |
| an aggregate's firing is withdrawn when the count drops | [Agents and hypotheses](agents-and-hypotheses.md#a-count-or-a-sum-in-a-rule) | [aggregate.md](https://github.com/vaelii/vaelii/blob/main/docs/aggregate.md#maintenance-when-the-aggregate-is-a-rule-antecedent) |
| a merge answers each name from its representative, and retracting `rewriteOf` splits it | [Coreference](coreference.md#what-a-merge-does-to-matching-and-belief) | [equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md#what-a-merge-does) |
| a symbol a believed `time_point` membership covers is a moment, its points equal to it | [Time](time.md#interval-or-instant) | [time.md](https://github.com/vaelii/vaelii/blob/main/docs/time.md#the-points-of-a-temporal-thing) |
| an Allen network answers `possible-relations`, and an empty set marks it inconsistent | [Time](time.md#the-known-disjunction) | [qcn.md](https://github.com/vaelii/vaelii/blob/main/docs/qcn.md#unsatisfiability-is-per-component) |
| a mixed-dimension `temporalDistance` pair is a placed region that strength decides, and the surviving dimension answers | [Time](time.md#what-the-reasoners-do-with-a-stated-relation) | [stp.md](https://github.com/vaelii/vaelii/blob/main/docs/stp.md#constraints-are-measures) |
| calendar terms answer their endpoints and order at the read | [Time](time.md#calendar-terms) | [time.md](https://github.com/vaelii/vaelii/blob/main/docs/time.md#naming-an-interval-the-calendar-constructors) |
| a duration is computed as bounds from stated lengths, and a stored total is refused | [Durations](durations.md#computed-never-stated) | [duration.md](https://github.com/vaelii/vaelii/blob/main/docs/duration.md#bounds-not-points) |
| RCC-8 composes part chains and answers `partOf` | [Space](space.md#partial-knowledge-of-a-pair) | [space.md](https://github.com/vaelii/vaelii/blob/main/docs/space.md#rcc-8-vaeliiimplspace) |
| a sign is derived from stated inputs, and a clash files `:sign-inconsistency` | [Signs and trends](signs-and-trends.md#state-the-inputs) | [sign.md](https://github.com/vaelii/vaelii/blob/main/docs/sign.md#the-fixpoint) |
| a quoted form's expression kind answers from its spelling and its head's membership | [Reflection](reflection.md#classify-a-form-by-its-kind) | [argtypes.md](https://github.com/vaelii/vaelii/blob/main/docs/argtypes.md#what-a-quoted-form-is) |
| a reference names a stored sentex, and a meta-sentence that follows its target moves with it | [Reflection](reflection.md#content-not-handle) | [canonicalization.md](https://github.com/vaelii/vaelii/blob/main/docs/canonicalization.md#a-reference-to-a-stored-sentex) |

## The reads by chapter

A session calls only the reads its chapter or an earlier chapter introduces. Each read is
`vaelii.core`'s, aliased `v`, except `starter/load-into`.

| Chapter | Reads and writes it introduces |
|---|---|
| [True and useful](true-and-useful.md) | `open-kb`, `starter/load-into`, `assert`, `assert-rule`, `retract!`, `ask?` |
| [Asking the KB](asking.md) | `ask`, `query`, `query?`, `prove`, `provable?`, `escalate`, `explain-levels`, `why`, `handle-of`, `argue`, `why-not`, `contradictions`, `conflicts`, `query-status`, `prove-within`, `ask-within`, `resume` |
| [The economy of statements](economy.md) | `kb-integrity` |
| [Search first](search-first.md) | `isa?`, `subsumption-status`, `describe`, `merge-terms!` |
| [Comments](comments.md) | `rename-terms!` |
| [The kind of term](kind-of-term.md) | `check` |
| [The parent](parent.md) | `direct-specs`, `direct-genls`, `min-genls` |
| [Belief and defeat](belief-and-defeat.md) | `try-assert`, `conflicts`' `:defeats?` option |
| [Disjointness](disjointness.md) | `disjoint?`, `metatype-members`, `disjointness-audit` |
| [Covers and partitions](covers.md) | `covers-of` |
| [Unknown pairs](unknowns.md) | `specs` |
| [Argument types](argument-types.md) | `violations` |
| [Claims about kinds](claims-about-kinds.md) | `exists-violations`, `specified-violations`, `all-specified-violations` |
| [Contexts](contexts.md) | `context-up`, `sees?` |
| [Strength](strength.md) | `defeat-class` |
| [File layout](file-layout.md) | `load-text!`, `export-text!` |
| [The audit sequence](audit-sequence.md) | `kb-quality` |
| [Revising a theory](revising.md) | `preview`, `edit!`, `edit-with-consequences!`, `kb-diff`, `watch`, `unwatch`, `open-kb`'s `:space` option |
| [Dilemmas and choices](dilemmas.md) | `assert-many`, `sentexes-in-context`, `add-reasoner` with `:brave-cautious`, `bravely`, `cautiously`, `do/labeling`, `do/label`, `do/classify` |
| [Change over time](change-over-time.md) | `add-reasoner` with `:point` and `:tightest-start-bound`, `functional-at-instant-violations`, `all-functional-at-instant-violations`, `membership-fluent-violations`, `all-membership-fluent-violations` |
| [Agents and hypotheses](agents-and-hypotheses.md) | `abduce` |
| [Coreference](coreference.md) | `representative`, `deprecated?`, `same-class?` |
| [Time](time.md) | `add-reasoner` with `:allen`, `:point`, `:calendar`, `:includes-instant` and `:metric-time`; `qualitative-network`, `possible-relations` |
| [Durations](durations.md) | `add-reasoner` with `:duration` |
| [Space](space.md) | `add-reasoner` with `:rcc8`, `:cardinal`, `:relative` and `:distance` |
| [Signs and trends](signs-and-trends.md) | `add-reasoner` with `:sign` |
| [Reflection](reflection.md) | `sentexes-naming`, `sentex-handle` |
