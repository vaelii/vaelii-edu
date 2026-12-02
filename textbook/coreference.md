# Coreference

- **Covers:** stating that two names denote one thing with `rewriteOf`, `sameAs` or
  `equals`; what a merge does to matching and belief; guarding a rule with `different`;
  why a quoted term and a value stay out of a merge; what a `functional` collision
  concludes; retracting or hiding a merge.
- **Not here:** a schematic `equals` with variables, oriented into a rewrite rule →
  [equational.md](https://github.com/vaelii/vaelii/blob/main/docs/equational.md); a `(rewriteOf T E)` whose `E` is a function
  application, which makes the application reify to `T` → [Functions](functions.md),
  [nat.md](https://github.com/vaelii/vaelii/blob/main/docs/nat.md); the relation marks themselves → [Relation properties](relation-properties.md);
  equality of two measures → [quantity.md](https://github.com/vaelii/vaelii/blob/main/docs/quantity.md); a skolem witness →
  [Existentials](existentials.md); the mechanism in full → [equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md).
- **Assumes:** [The kind of term](kind-of-term.md), [Relation properties](relation-properties.md)
  (`functional`), [Contexts](contexts.md) (`except`), [Strength](strength.md) (the
  forced-monotonic set).

Part IX adds the vocabularies the shipped KB carries for identity, measures, time, space,
change and written forms. Each chapter says what an author states in its vocabulary and
what the engine computes from it.

The KB treats two distinct symbols as two things until an equality sentence says
otherwise. Facts arrive under several names for one thing: two sources spell a town
differently, an import brings its own predicate for a relation the KB already has, and a
`functional` slot receives a second name for its one value. Three relations state the
identity, and one query relation reads it.

## Choosing the relation

**Practice.** State `(rewriteOf Kept Retired)` when one spelling is to stop being used: a
duplicate term minted by mistake, or an imported predicate or type aligned onto the KB's
own. State `(sameAs A B)` when two names for one individual both stay in use. State
`(equals A B)` for any two terms where neither name is to be preferred. Write both sides
as symbols.

**Example.** A composed block aligns an imported predicate and identifies two names for
one town:

```clojure composed
(rewriteOf livesIn residesIn)
(sameAs Dover DoverKent)
```

**What the engine concludes.** The session states the two equalities in a context of its
own and reads each class with `representative` and `deprecated?`, two reads this chapter
introduces. A fact arrives under the retired predicate, a chain of two equalities follows,
and four equalities meet a refusal. The one change retracts the `rewriteOf`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCoref CxWell) 'CxUniverse)
(v/assert kb '(rewriteOf livesIn residesIn) 'CxCoref)
(v/assert kb '(sameAs Dover DoverKent) 'CxCoref)

;; rewriteOf names the kept spelling; sameAs elects the smallest symbol and retires neither
[(v/representative kb 'residesIn 'CxCoref) (v/deprecated? kb 'residesIn)] ;=> [livesIn true]
[(v/representative kb 'DoverKent 'CxCoref) (v/deprecated? kb 'DoverKent)] ;=> [Dover false]

;; a fact under the retired predicate answers a goal on the kept one
(v/assert kb '(residesIn Ann DoverKent) 'CxCoref)
(v/ask kb '(livesIn Ann ?w) 'CxCoref)                   ;=> ({?w Dover})
(v/ask? kb '(different livesIn residesIn) 'CxCoref)     ;=> false

;; a stated preference outranks the smallest symbol along a chain
(v/assert kb '(rewriteOf A1 B1) 'CxCoref)
(v/assert kb '(sameAs B1 Aardvark) 'CxCoref)
(v/representative kb 'Aardvark 'CxCoref)                ;=> A1

;; a self-edge, a cycle, two roles and a compound are refused
(mapv #(try (v/assert kb % 'CxCoref) (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
      '[(rewriteOf Dover Dover) (rewriteOf B1 A1) (rewriteOf Dover livesIn)
        (sameAs Dover (PairFn Ann Bob))])
;=> [:not-well-formed :not-well-formed :not-well-formed :not-well-formed]

;; retracting the rewriteOf returns residesIn to use
(v/retract! kb (v/handle-of kb '(rewriteOf livesIn residesIn) 'CxCoref))
[(v/representative kb 'residesIn 'CxCoref) (v/deprecated? kb 'residesIn)] ;=> [residesIn false]
(v/ask kb '(livesIn Ann ?w) 'CxCoref)                   ;=> ()
```

**Why.**

- *Logical.* All three state that two terms denote one thing. They feed one equivalence
  partition and differ only in what they say about the names.
- *Engine.* Each class has one representative, and every believed answer names it. A
  `rewriteOf` names its first argument preferred and its second deprecated. A `sameAs` or
  `equals` deprecates neither name, and the representative is the lexicographically
  smallest symbol in the class. A reified `nat/` or `cx/` constant represents a class only
  when every candidate is one. The election reads content and never arrival order, and
  a preference reaches along the class: `A1` represents `Aardvark`, though `Aardvark`
  sorts first.
- *Engine.* A goal naming a retired term is rewritten before lookup, so the `livesIn`
  goal reads the fact written under `residesIn`, and the two predicates are not
  `different`. Retracting the `rewriteOf` splits the class: `residesIn` represents itself
  again, and the `livesIn` goal finds nothing.
- *Engine.* `assert` refuses a `rewriteOf` self-edge, a `rewriteOf` that closes a cycle
  over the stated preferences, and a `rewriteOf` whose two sides have different roles
  (an individual with a predicate, a predicate with a type). A bare lowercase word such
  as `dog` is accepted beside a predicate or a type, and a namespaced symbol beside
  anything. A compound argument is refused for all three relations, apart from the two
  forms *Not here* routes elsewhere and a ground application of a reifiable function,
  which reifies to a constant before the check.
- *Engine.* The three relations are forced-monotonic. A merge is never the loser of a
  nogood, whatever strength it is written at.

**Why not the other ways.** No check holds `sameAs` to individuals: `core.txt` types both
arguments `thing`, so `(sameAs dog canine)` is stored and merges two types without
retiring either name. The session states the merge, and a dog is then a member under the
elected name:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCoref CxWell) 'CxUniverse)
(v/assert kb '(sameAs dog canine) 'CxCoref)
[(v/representative kb 'dog 'CxCoref) (v/deprecated? kb 'dog)] ;=> [canine false]
(v/assert kb '(dog Rex) 'CxCoref)
(v/ask kb '(canine ?x) 'CxCoref)                        ;=> ({?x Rex})
```

Vocabulary alignment uses `rewriteOf`, which records the retired name. A rule copying each
`residesIn` fact to `livesIn` stores two sentences per fact, leaves the two predicates
distinct, and leaves `(different livesIn residesIn)` provable. An author who wants a
particular name to represent a `sameAs` class adds a `rewriteOf`; the smallest symbol is
the default only.

**Audit.** For each equality in a change, ask `representative` and `deprecated?` of every
name in the context the change targets, and confirm the representative is the name new
content uses.

## What a merge does to matching and belief

**Practice.** State the merge in the context where the identity holds: `CxUniverse` for an
identity every context accepts, a story's context for an identity only the story makes.
Ask under either name, and read answers under the representative.

**Example.** A composed story: the fact arrives under one name, the merge under the
other, both in `CxStory`.

```clojure composed
(livesIn Ann DoverKent)
(sameAs Dover DoverKent)
```

**What the engine concludes.** The session states the fact in two sibling stories and the
merge in one of them, then reads the fact under both names, the reason the original is
not believed, and the twin's support. The one change merges a dog with a cat.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStory CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxOtherStory CxWell) 'CxUniverse)
(v/assert kb '(livesIn Ann DoverKent) 'CxStory)
(v/assert kb '(livesIn Ann DoverKent) 'CxOtherStory)
(v/assert kb '(sameAs Dover DoverKent) 'CxStory)

;; a goal under the retired name succeeds, and an open goal binds the representative
(v/ask? kb '(livesIn Ann DoverKent) 'CxStory)           ;=> true
(v/ask kb '(livesIn Ann ?town) 'CxStory)                ;=> ({?town Dover})

;; the original stays stored, superseded by a twin that rests on it and the equality
(let [r (v/why-not kb '(livesIn Ann DoverKent) 'CxStory)]
  [(:reason r) (:sentence (:superseded-by r))])
;=> [:superseded (livesIn Ann Dover)]
(let [g (v/why kb (v/handle-of kb '(livesIn Ann Dover) 'CxStory) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxStory (livesIn Ann DoverKent)) (ist CxStory (sameAs Dover DoverKent))]

;; the sibling story keeps two names for two things
(v/ask kb '(livesIn Ann ?town) 'CxOtherStory)           ;=> ({?town DoverKent})
(v/ask? kb '(different Dover DoverKent) 'CxOtherStory)  ;=> true

;; a merge of a dog with a cat makes one individual a member of two disjoint types
(v/assert kb '(dog Rex) 'CxStory)
(v/assert kb '(cat Fluffy) 'CxStory)
(v/assert kb '(sameAs Fluffy Rex) 'CxStory)
(map (juxt :kind :sentence) (v/contradictions kb))
;=> ([:disjoint (contradicts (cat Fluffy) (dog Fluffy))])
```

**Why.**

- *Engine.* The merge restates every stored sentence naming a retired term, at any
  nesting depth, as a twin under the representative. The twin `(livesIn Ann Dover)` is
  derived, and `why` names the original and the equality as its support. When the
  restated sentence is already stored, the stored sentex gains a second justification
  and keeps its handle.
- *Engine.* The original stays stored and its handle stays valid, but the original is not
  believed and fires no forward rule. `why-not` reports `:superseded` and names the twin.
  A rule naming a retired term is restated the same way and fires under the
  representative.
- *Engine.* A goal naming a retired term is rewritten before lookup, so the closed goal
  under `DoverKent` succeeds and the open goal binds `Dover`. `handle-of` reads storage
  and does not rewrite.
- *Context.* A merge applies in its own context and in every context that sees it through
  `genlCx`. `CxOtherStory` does not see `CxStory`, so its fact keeps `DoverKent` and the
  two names stay `different` there. A story can therefore merge two characters without
  merging them in another story.
- *Maintenance.* A merge can create a clash. The twins of `(dog Rex)` name `Fluffy`, the
  representative, and `Fluffy` is then a member of two disjoint types. The clash is
  reported as any other is ([Belief and defeat](belief-and-defeat.md#three-verdicts)).

**Why not the other ways.** A merge stated in `CxUniverse` for an identity one source
asserts applies in every context, including one that holds the other source's account. A
fact restated by hand under the representative is a second premise that stays after the
merge is retracted.

**Audit.** After a merge, run `contradictions` and `conflicts` and account for each clash
naming a member of the class. Run `why` on one twin and confirm it names the
original and the equality.

## different

**Practice.** Guard a rule with `(different ?x ?y)` when two bindings must be two things.
Write it in rule antecedents and goals only, with every argument bound by the time it is
read.

**Example.** `CxSocial.txt`:

```clojure
(set/forwardRule
  (implies (and (dwellsIn ?x ?d) (dwellsIn ?y ?d) (different ?x ?y))
           (roommateOf ?x ?y)))
```

**What the engine concludes.** The session places two people in one flat and reads the
roommate rule's conclusion and its guard. It then tries the three forms the prover does not
take: an open goal, a stored `different`, and a rule concluding an equality from the guard.
The one change merges the two people, and a retraction splits them again.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStory CxWell) 'CxUniverse)
(v/assert kb '(dwellsIn Ann Flat1) 'CxStory)
(v/assert kb '(dwellsIn Bea Flat1) 'CxStory)
(v/ask? kb '(different Ann Bea) 'CxStory)               ;=> true
(v/ask? kb '(roommateOf Ann Bea) 'CxStory)              ;=> true
(v/ask? kb '(roommateOf Ann Ann) 'CxStory)              ;=> false

;; an open goal is not answered, and a different sentence is not stored
(v/ask kb '(different Ann ?x) 'CxStory)                 ;=> ()
(try (v/assert kb '(different Ann Bea) 'CxStory)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-well-formed
(try (v/assert kb '(set/forwardRule
                    (implies (and (namesake ?x ?y) (different ?x ?y)) (sameAs ?x ?y)))
               'CxStory)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-stratified

;; a merge withdraws the firing the guard licensed, and its retraction restores it
(v/assert kb '(sameAs Ann Bea) 'CxStory)
(v/ask? kb '(different Ann Bea) 'CxStory)               ;=> false
(v/ask? kb '(roommateOf Ann Bea) 'CxStory)              ;=> false
(v/retract! kb (v/handle-of kb '(sameAs Ann Bea) 'CxStory))
(v/ask? kb '(roommateOf Ann Bea) 'CxStory)              ;=> true
```

**Why.**

- *Logical.* `different` is the unique-name assumption read as a relation. A goal holds
  when no two of its arguments share an equivalence class visible from the asking
  context. It takes two or more arguments and is pairwise.
- *Engine.* The guard keeps the rule from making Ann her own roommate. A merge reaching the
  conclusion's context withdraws a firing the guard licensed, and retracting the merge
  brings the firing back. Belief therefore does not depend on whether the merge or the
  facts arrived first.
- *Engine.* A prover answers `different`, and nothing stores it, so `assert` refuses the
  sentence as `:not-well-formed`. A goal with an unbound argument is not answered, since
  it would enumerate every other term in the KB.
- *Engine.* A rule concluding an equality from a `different` antecedent is refused as
  `:not-stratified`, because the conclusion would remove the antecedent it rests on. Two
  `different` literals in one rule stay two literals: `(different ?a ?b)` and
  `(different ?b ?c)` say nothing about `?a` and `?c`.
- *Engine.* The unique-name assumption is suspended for an unmerged indeterminate term,
  a skolem witness included ([Existentials](existentials.md)): neither `different` nor
  `equals` is provable between it and a determinate term until a `rewriteOf` or a merge
  identifies it.

**Why not the other ways.** A stated `(not (sameAs A B))` loses to any merge of the two
([below](#retracting-or-hiding-a-merge)), and the prover does not read it.

**Audit.** For each rule whose conclusion is wrong when two bindings name one thing,
confirm a `different` guard is present. For each such rule, `ask?` the guard over a pair
the change merges and confirm the answer is `false`.

## identity, not likeness

*Equate two names for identity, not likeness, and never equate mentions or values*

**Practice.** Use an equality relation only between two names whose referents are one
thing. Name a term as syntax with `Quote`. Compare measures, positions and extents with
the predicates their vocabularies define, and keep the equality relations away from
numbers, strings and compound terms.

**Example.** `(Quote Muffet)` names the symbol `Muffet` and not the dog
([Reflection](reflection.md#use-by-default) gives `core.txt`'s example of `Quote`). The
`comment` on `sameQuantity`, the agreement of two measures that [Quantities and
units](quantities.md#comparing-measures-in-a-rule) introduces, states the boundary for
values in `measure.txt`: "Never an equality: it says two measures agree and not that two
names denote one thing." Its `implementationNote` gives the engine's side: "The equality
closure is a partition over symbols and holds no numbers or compounds." The `comment` on
`spatiallyEqual` in `space.txt` states it for regions: "two coextensive regions are still
two regions."

**What the engine concludes.** The session merges two names of one dog and reads the
quoted names and an agent's belief about the dog. It then compares two measures and two
coextensive regions with their vocabularies' own predicates.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCoref CxWell) 'CxUniverse)
(v/assert kb '(believes Ann (dog Muffet)) 'CxCoref)
(v/assert kb '(sameAs Muffet Fluffet) 'CxCoref)

;; the names merge; the quoted symbols and the agent's proposition stay as written
(v/ask? kb '(different Muffet Fluffet) 'CxCoref)        ;=> false
(v/ask? kb '(different (Quote Muffet) (Quote Fluffet)) 'CxCoref) ;=> true
(v/ask kb '(believes Ann ?p) 'CxCoref)                  ;=> ({?p (dog Muffet)})

;; two measures agree, and an equality between them is refused
(v/ask? kb '(sameQuantity (QuantityFn 1 Kilogram) (QuantityFn 1000 Gram)) 'CxCoref) ;=> true
(try (v/assert kb '(equals (QuantityFn 1 Kilogram) (QuantityFn 1000 Gram)) 'CxCoref)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-well-formed

;; two coextensive regions stay two regions
(v/assert kb '(spatiallyEqual RegionA RegionB) 'CxCoref)
(v/ask? kb '(different RegionA RegionB) 'CxCoref)       ;=> true
```

**Why.**

- *Logical.* `(Quote Muffet)` names the symbol, and a merge of `Muffet` with another name
  of the dog does not make the two symbols one symbol. A proposition inside
  `(believes Agent P)` is what the agent holds, and an identity the asker knows is not
  one the agent knows.
- *Engine.* A mention is exempt from the merge: the arguments of `Quote` and
  `Quasiquote`, and the proposition of a `modal_predicate`. A `sameAs` or `equals` does
  not rewrite them, so Ann's belief still names `Muffet`. A `rewriteOf` does rewrite them,
  because a `rewriteOf` renames a spelling. The agent's own merges rewrite the proposition
  in the agent's context ([Agents and hypotheses](agents-and-hypotheses.md)).
- *Engine.* The partition holds symbols. `assert` refuses a structural compound, such as
  a `QuantityFn` application, as an argument to the three relations, and `sameQuantity`
  states the agreement. A `functional` collision between two numbers is a nogood, and an
  `interArgEqual` trigger compares values that no merge changes.
- *Maintenance.* A predicate stating agreement keeps two things two. Two coextensive
  regions keep their own facts, and a later fact about one does not move to the other.

**Why not the other ways.** A `sameAs` between two regions that occupy one extent merges
the regions. Every fact about either is restated about the representative, `different`
fails between them, and a region stated part of one is part of the representative:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCoref CxWell) 'CxUniverse)
(v/assert kb '(partOfRegion RegionC RegionB) 'CxCoref)
(v/assert kb '(sameAs RegionA RegionB) 'CxCoref)
(v/ask? kb '(different RegionA RegionB) 'CxCoref)       ;=> false
(set (v/ask kb '(partOfRegion RegionC ?r) 'CxCoref))    ;=> #{{?r RegionA} {?r RegionC}}
```

**Audit.** For each equality in a change, name the one thing both sides denote. If the
sides agree in a measure, a position or an extent, the change uses the vocabulary's own
predicate.

## A functional collision

**Practice.** Declare `functional` where a subject has one value, in each time slice for
a value that changes over time ([Relation properties](relation-properties.md#functional)). State
facts `:monotonic` only where a second name for the value is to merge with the first. State
a value whose second value is a distinct thing, such as a status, at `:default`, so that
two values in one context are a reported dilemma and not a merge. State an identity that
may be wrong with a predicate that does not merge.

**Example.** `life.txt`:

```clojure
(set/monotonic (functional birthYearOf))
```

A birth year has one integer value; two distinct years conflict rather than becoming one
integer. Generic parenthood is not a uniqueness constraint: several mothers can remain
distinct. `signOf` relates a quantity to its sign ([Signs and
trends](signs-and-trends.md#state-the-inputs) introduces it). The `comment` and the
`implementationNote` on `signOf` in `measure.txt` record the opposite decision. A quantity
has one sign, and the predicate is not declared `functional`. A functional predicate merges
two distinct known-true symbol values, and the engine reports no clash for a known-true
denial of their equality. While that absence holds, `signOf` carries no mark, so
`SignPositive` and `SignNegative` stay two terms.

**What the engine concludes.** The session states two known-true capitals for one county
before any mark, then marks the relation `functional` and reads the merge, its support,
and a stated denial of it. Two known-true signs for one quantity follow, under a relation
with no mark. The one change retracts the mark.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCoref CxWell) 'CxUniverse)
(v/assert kb '(capitalOf Kent Maidstone) 'CxCoref {:strength :monotonic})
(v/assert kb '(capitalOf Kent MaidstoneTown) 'CxCoref {:strength :monotonic})
(v/ask? kb '(equals Maidstone MaidstoneTown) 'CxCoref)  ;=> false

;; a mark arriving after the facts merges the two values, and why names the three supports
(v/assert kb '(functional capitalOf) 'CxCoref)
(v/ask kb '(capitalOf Kent ?c) 'CxCoref)                ;=> ({?c Maidstone})
(let [g (v/why kb (v/handle-of kb '(equals Maidstone MaidstoneTown) 'CxCoref) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxCoref (capitalOf Kent Maidstone)) (ist CxCoref (capitalOf Kent MaidstoneTown))
;    (ist CxCoref (functional capitalOf))]

;; a stated denial of the merge is defeated, and no report names the pair
(v/assert kb '(not (equals Maidstone MaidstoneTown)) 'CxCoref)
(:reason (v/why-not kb '(not (equals Maidstone MaidstoneTown)) 'CxCoref)) ;=> :defeated
[(v/contradictions kb) (v/conflicts kb)]                ;=> [[] []]

;; signOf carries no mark, so two signs of one quantity merge nothing
(v/assert kb '(signOf Q1 SignPositive) 'CxCoref {:strength :monotonic})
(v/assert kb '(signOf Q1 SignNegative) 'CxCoref {:strength :monotonic})
(v/ask? kb '(equals SignPositive SignNegative) 'CxCoref) ;=> false

;; retracting the mark withdraws the merge, and the denial is believed again
(v/retract! kb (v/handle-of kb '(functional capitalOf) 'CxCoref))
(v/ask? kb '(equals Maidstone MaidstoneTown) 'CxCoref)  ;=> false
(v/ask? kb '(not (equals Maidstone MaidstoneTown)) 'CxCoref) ;=> true
```

**Why.**

- *Engine.* Two `:monotonic` facts naming two symbols for one subject derive
  `(equals V1 V2)`. The derivation is justified by both facts, every declaration of the
  mark, the `genl` edges the facts descended through, and the `genlCx` edges that make the
  pair visible together. The relation is `equals` because a value need not be an
  individual. The derived merge goes when any support goes, as the retracted mark shows.
- *Engine.* A filler that is a `proxy_term`, such as a reified `nat/` constant or a skolem
  witness, merges with a determinate constant whatever the facts' strength while that
  constant is the one determinate filler of the slot the reader sees. A second constant
  in the slot withdraws the merge
  ([equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md#functional-infers-equality-instead-of-throwing)).
- *Engine.* Every other collision is a nogood: two numbers, two strings, a compound, or
  two determinate symbols with a `:default` fact, decided by strength
  ([Relation properties](relation-properties.md#functional) shows each case). A merge of
  two determinate names is never defeated, so it rests on `:monotonic` evidence only.
- *Engine.* The mark is read up the predicate hierarchy, and a mark arriving after the
  facts merges them as a fact arriving after the mark does. `anti_symmetric` and
  `functionalInArg` derive merges by the same rule.
- *Engine.* `equals` is forced-monotonic, so a stated `(not (equals V1 V2))` at either
  strength loses to the derived merge, and neither `contradictions` nor `conflicts` names
  the pair. The denial keeps two `:default` values apart only, since no merge forms
  between them.
- *Engine.* `signOf` is not `functional`, so the two known-true signs stay two terms, and
  no nogood forms between them. With the sign prover registered, the write of the second
  sign files a `:sign-inconsistency` entry naming `Q1`
  ([Signs and trends](signs-and-trends.md#state-the-inputs)).

**Why not the other ways.** A `functional` mark on a relation whose values are distinct
things, such as the three signs, turns each clash between two `:monotonic` facts into a
merge of two terms the KB uses everywhere. The engine has no clash for a second value
under a known-true denial of the equality, so a stated denial does not prevent the merge.
While that absence holds, leave such a relation unmarked. A `:monotonic` fact stated for
an uncertain value merges on a guess, and every fact about either name moves to the
representative.

`try-assert` stores a second distinct symbol value of a functional predicate at either
strength, where it refuses a second number. Two tests marked `^:red` state the refusal and
the clash for a known-true denial that the engine does not make
(`functional_clash_test/try-assert-refuses-a-second-symbol-value-of-a-functional-predicate`,
`functional_clash_test/a-monotonic-denial-of-equality-makes-a-second-value-a-clash`).

**Audit.** For each `functional`, `functionalInArg` or `anti_symmetric` mark, name two
symbols a collision would merge. Confirm they could denote one thing, or that the facts
are stated `:default` so that the collision is reported. After loading a change, run
`why` on each derived `equals` and confirm the facts it names.

## Retracting or hiding a merge

**Practice.** Undo a stated merge by retracting the equality. Undo a derived merge by
retracting one of the facts or the declaration it rests on. Hide a merge in one context
and below it with an `except` ([Contexts](contexts.md)). Do not state a denial.

**Example.** A sequel to the story of the previous section hides the story's merge, written
in `CxSequel`:

```clojure composed
(except (ist CxStory (sameAs Dover DoverKent)))
```

**What the engine concludes.** The session states the story's fact and merge, places a
sequel below the story, and hides the merge in the sequel. The one change retracts the
equality in the story.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStory CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxSequel CxStory) 'CxUniverse)
(v/assert kb '(livesIn Ann DoverKent) 'CxStory)
(v/assert kb '(sameAs Dover DoverKent) 'CxStory)
(v/ask kb '(livesIn Ann ?town) 'CxSequel)               ;=> ({?town Dover})

;; the except hides the merge in the sequel and leaves it standing in the story
(v/assert kb '(except (ist CxStory (sameAs Dover DoverKent))) 'CxSequel)
(v/ask kb '(livesIn Ann ?town) 'CxSequel)               ;=> ({?town DoverKent})
(v/ask? kb '(different Dover DoverKent) 'CxSequel)      ;=> true
(v/ask kb '(livesIn Ann ?town) 'CxStory)                ;=> ({?town Dover})

;; retracting the equality splits the class, and the original is believed again
(v/retract! kb (v/handle-of kb '(sameAs Dover DoverKent) 'CxStory))
(v/same-class? kb 'Dover 'DoverKent 'CxStory)           ;=> false
(select-keys (v/why-not kb '(livesIn Ann DoverKent) 'CxStory) [:believed? :reason])
;=> {:believed? true}
```

**Why.**

- *Engine.* An `except` of the equality hides it from the excepting context and every
  context below. A goal there is not rewritten by the hidden merge, so the sequel answers
  under `DoverKent`, and `different` holds there between two names only the hidden merge
  joined. The story above the sequel does not see the `except`.
- *Engine.* Retracting the equality collects every twin it justified, and the originals
  are believed again under their own names. The class splits into what its remaining
  equalities still connect, and `same-class?`, a read this chapter introduces, answers
  `false`.
- *Engine.* A derived `equals` has no premise of its own, and retracting any fact, mark,
  `genl` edge or `genlCx` edge in its justification un-merges the pair.
- *Engine.* A late `rewriteOf` can move a representative. Every sentence already restated
  under the old one is restated again under the new one.

**Why not the other ways.** The equality relations are forced-monotonic, so a stated
`(not (sameAs Dover DoverKent))` loses to the merge at either strength and leaves it
standing. A known-true denial beside a `:default` merge is the loser of the defeat report:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStory CxWell) 'CxUniverse)
(v/assert kb '(sameAs Dover DoverKent) 'CxStory)
(v/assert kb '(not (sameAs Dover DoverKent)) 'CxStory {:strength :monotonic})
(v/ask? kb '(different Dover DoverKent) 'CxStory)       ;=> false
(let [r (first (v/conflicts kb {:defeats? true}))]
  [(:sentence (:loser r)) (map :sentence (:winners r))])
;=> [(not (sameAs Dover DoverKent)) ((sameAs Dover DoverKent))]
```

A twin is not a premise: the twin rests on the original and the equality, and retracting
either of those withdraws it.

**Audit.** After a retraction, ask `same-class?` of the two names in each context the
merge reached and confirm `false`, and run `why-not` on an original handle and confirm the
reason is no longer `:superseded`.
