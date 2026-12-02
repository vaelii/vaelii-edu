# Functions

- **Covers:** declaring a function beside the predicate that states the same relationship;
  `functionCorrespondingPredicate` and `functionCorrespondingBinaryPredicate`; choosing
  `reifiable_function` or `unreifiable_function`; the result type of an application; a
  law between two function terms, stated as one `equals` with variables.
- **Not here:** spelling a function and telling it from an individual →
  [The kind of term](kind-of-term.md); constants a rule mints for an existential →
  [Existentials](existentials.md); context terms built from a function →
  [context-nat.md](https://github.com/vaelii/vaelii/blob/main/docs/context-nat.md).
- **Assumes:** [The kind of term](kind-of-term.md), [Argument types](argument-types.md),
  [Relation properties](relation-properties.md) (`functional`).

A function application `(F a…)` that denotes something is a NAT, a non-atomic term.
`(TimeOfFn Lecture1)` names the time a lecture occupies whether or not the KB knows when
it is. A NAT is useful for naming a thing before it has a name, and a KB that has only the
function can state nothing about the relationship the function computes. This chapter is
about keeping both.

## don't skip the predicate
*Don't skip the predicate: declare the predicate a function corresponds to*

**Practice.** When you declare a function, also declare the predicate that relates its
arguments to its value, state the correspondence with `functionCorrespondingPredicate`
or, for a binary predicate with the value second, `functionCorrespondingBinaryPredicate`,
and write rules in terms of the predicate. Skipping the predicate is a decision, and the
file says so in a `;;` note when it is made.

**Example.** `time.txt` declares `TimeOfFn` and `timeOf` together:

```clojure
(reifiable_function TimeOfFn)
(unary_function TimeOfFn)
(functionCorrespondingBinaryPredicate TimeOfFn timeOf)
(arg TimeOfFn 1 temporal)
(result TimeOfFn time)
```

```clojure
(binary_predicate timeOf)
(instance_relation_predicate timeOf)
(set/monotonic (eternal_predicate timeOf))
(arg timeOf 1 temporal)
(arg timeOf 2 time)
```

`functionCorrespondingBinaryPredicate` puts the value at the second argument of `timeOf`.
The thing comes first. A predicate that relates one argument to several values, such as
`motherOf`, has no corresponding function, since a function has one value for each
argument: `life.txt` states `(not (functional motherOf))`, and the KB ships no function
naming a mother.

**What the engine concludes.** The session names a lecture's time by the application
before the KB knows when it is, then states the value known-true and retracts it.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxFn CxWell) 'CxUniverse)

;; the application names the time, and the correspondence answers the predicate
(v/assert kb '(before (TimeOfFn Lecture1) (TimeOfFn Lunch1)) 'CxFn)
(v/ask? kb '(time (TimeOfFn Lecture1)) 'CxFn)           ;=> true
(v/ask? kb '(timeOf Lecture1 (TimeOfFn Lecture1)) 'CxFn) ;=> true
(v/ask? kb '(functionalInArg timeOf 2) 'CxFn)           ;=> true

;; a known-true value merges with the application's constant
(v/assert kb '(timeOf Lecture1 Morning1) 'CxFn {:strength :monotonic})
(v/ask? kb '(equals (TimeOfFn Lecture1) Morning1) 'CxFn) ;=> true
(v/ask? kb '(before Morning1 (TimeOfFn Lunch1)) 'CxFn)  ;=> true

;; retracting the value withdraws the restatement and keeps the original use
(v/retract! kb (v/handle-of kb '(timeOf Lecture1 Morning1) 'CxFn))
(v/ask? kb '(before Morning1 (TimeOfFn Lunch1)) 'CxFn)  ;=> false
(v/ask? kb '(before (TimeOfFn Lecture1) (TimeOfFn Lunch1)) 'CxFn) ;=> true
```

**Why.**

- *Logical.* `(functionCorrespondingPredicate F P N)` says `(F a…)` is `V` exactly when
  `P` holds of `a…` with `V` at argument `N`, and
  `(functionCorrespondingBinaryPredicate F P)` is
  `(functionCorrespondingPredicate F P 2)`. The function and the predicate state one
  relationship, and the declaration tells the KB so. The function has one value for each
  argument tuple, so a `core.txt` rule concludes `(functionalInArg P N)` from the
  declaration: `(functionalInArg timeOf 2)` in the session.
- *Engine.* The correspondence is read both ways. A write or firing naming
  `(TimeOfFn Lecture1)` stores the application's own constant `K`, typed `time` from the
  `result` declaration. When no value is known, the constant is projected onto
  `(timeOf Lecture1 K)`, so it answers `timeOf` questions.
- *Engine.* A single visible `:monotonic` `(timeOf Lecture1 Morning1)` reaches `K`
  through a supported `rewriteOf` merge, so a read sees its uses as `Morning1`. Retracting the
  value's premise withdraws those restatements and leaves the original uses of `K`. A
  `:default` value supplies supported copies instead of a merge. Whichever of the
  application, the fact and the declaration arrives last, the KB ends in the same state.
- *Engine.* The engine does not match a function application inside a rule. A rule whose
  antecedents name an open application of a reifiable function is stored with the
  application replaced by a variable and the corresponding literal added to its
  antecedents. A rule whose antecedents apply a reifiable function its context sees no
  correspondence for is stored as written and held: it is not believed and fires nothing.
  Nothing on the write path refuses the rule.
- *Maintenance.* Declare a correspondence only for a predicate with one value for each
  argument tuple. The declaration makes the predicate `functionalInArg` at the value
  position, so a second value for the same arguments collides with the first.

**Why not the other ways.** A function with no predicate forces every statement about
the relationship to be written with the NAT in it, so the representation depends on how
the term is spelled, and a fact stated with a plain name for the value never meets a rule
written over the application. A predicate with no function gives up naming the value
before it is known; the correspondence costs one sentence and keeps both. A new function,
`BossFn`, shows the held rule and the correspondence that releases it:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxFn CxWell) 'CxUniverse)
(v/assert kb '(reifiable_function BossFn) 'CxFn)
(v/assert kb '(set/forwardRule (implies (respects ?x (BossFn ?x)) (loyal ?x))) 'CxFn)
(:reason (v/why-not kb '(set/forwardRule (implies (respects ?x (BossFn ?x)) (loyal ?x)))
                    'CxFn))
;=> :inert
(v/assert kb '(bossOf Ann Bob) 'CxFn)
(v/assert kb '(respects Ann Bob) 'CxFn)
(v/ask? kb '(loyal Ann) 'CxFn)                          ;=> false

;; the correspondence restates the rule over bossOf, and it fires
(v/assert kb '(functionCorrespondingBinaryPredicate BossFn bossOf) 'CxFn)
(v/ask? kb '(loyal Ann) 'CxFn)                          ;=> true
```

**Audit.** Run `kb-integrity` and read `:uncorresponded-function`. Each finding is
`{:function F :rules [h …]}`, naming a function the held rules apply with no
correspondence visible from the audit context. A rule the audit context cannot see is not
read, so run the audit from the context the change targets. For each new function, name
its corresponding predicate or the `;;` note that records the decision not to have one.

## Reifiable or structural

**Practice.** Mark a function `reifiable_function` when its applications denote objects
and the set of distinct applications is bounded. Mark it `unreifiable_function` when the
arguments range over a continuous or open-ended domain, or when a prover reads the
arguments inside the term.

**Example.** `measure.txt` and `time.txt` mark the measure and calendar constructors
structural, and `time.txt` marks the time of a thing reifiable:

```clojure
(unreifiable_function QuantityFn)
(unreifiable_function DayFn)
(reifiable_function TimeOfFn)
```

The `implementationNote` on `QuantityFn` reads "it stays structural instead of being
minted into an opaque constant, so the magnitude and the unit are still readable inside
the sentence".
The `comment` on `TimeOfFn` reads "A reifiable_function, one value per temporal thing".

**What the engine concludes.** The session states a mast's height as a structural
measure and reads it back, then gives a new function, `ScoreFn`, both marks.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxFn CxWell) 'CxUniverse)

;; a structural measure keeps its magnitude and unit readable
(v/assert kb '(heightOf Mast1 (QuantityFn 5 Meter)) 'CxFn)
(v/ask kb '(heightOf Mast1 ?h) 'CxFn)                   ;=> ({?h (QuantityFn 5 Meter)})
(v/ask? kb '(measure (QuantityFn 5 Meter)) 'CxFn)       ;=> true
(v/ask? kb '(quantityGreaterThan (QuantityFn 5 Meter) (QuantityFn 300 Centimeter)) 'CxFn)
;=> true
(v/ask? kb '(measureInUnit 5 Meter (QuantityFn 5 Meter)) 'CxFn) ;=> false

;; two marks on one function: a hard clash, and both stay believed
(v/assert kb '(reifiable_function ScoreFn) 'CxFn)
(v/assert kb '(unreifiable_function ScoreFn) 'CxFn)
(map :sentence (v/conflicts kb))
;=> ((contradicts (reifiable_function ScoreFn) (unreifiable_function ScoreFn)))
(v/ask? kb '(reifiable_function ScoreFn) 'CxFn)         ;=> true
```

**Why.**

- *Engine.* A ground application of a reifiable function becomes an opaque `nat/`
  constant before it reaches the index, recorded by a `(natFormula K E)` fact, and is then
  indexed, retrieved and retracted as any symbol is. The declared `result` types are
  materialized on the constant at the mint. A structural application is never minted. The
  session's height is read back as written, typed `measure` from `(result QuantityFn
  measure)`, and the quantity prover compares it with a measure in another unit.
- *Engine.* The two marks are exclusive: `core.txt` states `(partition function
  reifiable_function unreifiable_function)` at `:monotonic`. Both marks are in the
  forced-monotonic set ([Strength](strength.md#the-forced-monotonic-set)), and the note
  above them gives the reason: "no context makes an evaluated function denote an object".
  Two marks stated of one function are therefore a hard clash `conflicts` lists, and
  neither is defeated ([Belief and defeat](belief-and-defeat.md#three-verdicts)).
- *Engine.* An `except` ([Contexts](contexts.md#except)) can still hide a
  `reifiable_function` mark from a context and below. The settle then re-spells the stored
  uses of the function's applications for the readers that do not believe the mark
  ([nat.md](https://github.com/vaelii/vaelii/blob/main/docs/nat.md#a-reifiable-mark-moving)).
- *Engine.* Both directions of the correspondence run through the minted constant. The
  engine answers no corresponding predicate for an application of an unreifiable
  function, because the respell does not read one
  ([nat.md](https://github.com/vaelii/vaelii/blob/main/docs/nat.md#what-reification-does-not-cover)).
  The session's `measureInUnit` goal therefore answers `false`. `measure.txt` and
  `time.txt` state the correspondences for `QuantityFn` (`measureInUnit`) and `DayFn`
  (`calendarDay`). The `implementationNote` on each predicate records the absence: the
  prover "reads the … term and does not answer this predicate".
- *Maintenance.* Reifying keeps one constant per distinct application. `nat.md` gives the
  bound: `(CapitalFn Freedonia)` is one constant per country, where `(QuantityFn 5 Meter)`,
  `(QuantityFn 5.001 Meter)` and every magnitude between them would be a constant apiece
  with nothing to bound the store.

**Why not the other ways.** A measure function marked reifiable hides the magnitude and
the unit inside an opaque constant, and the quantity provers then have nothing to compare.
An object-denoting function left unmarked is a raw compound the reify pass never visits:
its applications get no constant, no materialized result type and no correspondence.

**Audit.** For each new function, state which mark it takes and why the application space
is bounded or not. Confirm it has a `result` declaration, so its value has a type.

## When the values want an order

**Practice.** When the values of a function, or a set of named individuals, start to need
"this one implies that one", represent the distinctions as predicates or types, and give
the function its corresponding predicates. [The kind of term](kind-of-term.md) states this as **nesting values
aren't individuals**.

**Example.** `oe-principles.md` gives the case of access kinds named as individuals: "admin
implies write" has no place to be stated, since an individual takes no `genl`. As
predicates the implication is one edge. The two names below are temporaries for the
illustration:

```clojure composed
(genl hasAdminAccess hasWriteAccess)
```

**What the engine concludes.** The session states the composed edge in a context of its
own, and removes it.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxFn CxWell) 'CxUniverse)
(v/assert kb '(genl hasAdminAccess hasWriteAccess) 'CxFn)
(v/assert kb '(hasAdminAccess Ann Repo1) 'CxFn)
(v/ask? kb '(hasWriteAccess Ann Repo1) 'CxFn)           ;=> true
(v/handle-of kb '(hasWriteAccess Ann Repo1) 'CxFn)      ;=> nil
(v/retract! kb (v/handle-of kb '(genl hasAdminAccess hasWriteAccess) 'CxFn))
(v/ask? kb '(hasWriteAccess Ann Repo1) 'CxFn)           ;=> false
```

**Why.**

- *Logical.* An implication between two kinds of access is a subsumption, and subsumption
  holds between predicates or types, not between individuals.
- *Engine.* A predicate `genl` is a closure edge: a `hasAdminAccess` fact answers a
  `hasWriteAccess` goal with no rule and no stored copy ([The predicate hierarchy](predicate-hierarchy.md)).
- *Maintenance.* With individuals, each implication between access kinds becomes a rule
  over a variable access argument, and every rule that reads access has to repeat the
  ordering.

**Why not the other ways.** A rule per pair of individuals restates the hierarchy as rules
and has to be extended for each new kind. A function whose values are individuals keeps
the same problem one level down. An edge between two individuals is refused:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxFn CxWell) 'CxUniverse)
(v/assert kb '(accessLevel Bob AdminAccess) 'CxFn)
(try (v/assert kb '(genl AdminAccess WriteAccess) 'CxFn)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-well-formed
(v/ask? kb '(accessLevel Bob WriteAccess) 'CxFn)        ;=> false
```

**Audit.** For each enumeration of individuals, ask whether any one of them implies
another. A yes means the enumeration is a set of predicates or types.

## A law between function terms

**Practice.** When two function terms denote one thing for every value of their
variables, state the law once, as an `equals` between the two terms with the variables
they share. A schematic law does not reach a ground application of a
`reifiable_function`. While that absence holds, write the law over functions whose
applications stay terms, such as an `unreifiable_function`.

**Example.** The shipped files state no law with variables. `kinship.txt` states the
ground form, which rewrites one application to one term:

```clojure
(rewriteOf geneticRelativeOf (GeneticKinFn kinOf))
```

A law for two new calendar functions, composed for the chapter, says that the day after
the day before a day is that day:

```clojure composed
(equals (DayAfterFn (DayBeforeFn ?d)) ?d)
```

**What the engine concludes.** The session marks the two functions structural, states the
law, and dates a meeting with the long term. The one change retracts the law.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEq CxWell) 'CxUniverse)
(v/assert kb '(unreifiable_function DayAfterFn) 'CxEq)
(v/assert kb '(unreifiable_function DayBeforeFn) 'CxEq)
(v/assert kb '(equals (DayAfterFn (DayBeforeFn ?d)) ?d) 'CxEq)
(v/assert kb '(heldOn Meeting1 (DayAfterFn (DayBeforeFn Monday1))) 'CxEq)

;; the stored term and every goal meet at the normal form
(v/ask kb '(heldOn Meeting1 ?d) 'CxEq)                  ;=> ({?d Monday1})
(v/ask? kb '(heldOn Meeting1 (DayAfterFn (DayBeforeFn Monday1))) 'CxEq) ;=> true

;; the normal form is a twin justified by the original and the law
(let [g (v/why kb (v/handle-of kb '(heldOn Meeting1 Monday1) 'CxEq) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxEq (equals (DayAfterFn (DayBeforeFn ?d)) ?d))
;    (ist CxEq (heldOn Meeting1 (DayAfterFn (DayBeforeFn Monday1))))]

;; retracting the law collects the twin, and the original is believed again
(v/retract! kb (v/handle-of kb '(equals (DayAfterFn (DayBeforeFn ?d)) ?d) 'CxEq))
(v/ask kb '(heldOn Meeting1 ?d) 'CxEq)                  ;=> ({?d (DayAfterFn (DayBeforeFn Monday1))})
```

**Why.**

- *Logical.* An `equals` with variables states every instance of the identity, so one
  sentence covers each day and each predicate that names one.
- *Engine.* The engine orients the law by the Knuth-Bendix order into a rewrite from the
  heavier side to the lighter, here from three symbols to one. Each stored sentex the
  heavier side reaches gets a twin in normal form, justified by the original and the law,
  and the original is superseded. Every query path normalizes its goal, so both spellings
  answer ([equational.md](https://github.com/vaelii/vaelii/blob/main/docs/equational.md#the-write-path--cache-migrate-supersede)).
- *Engine.* The twin is a justified derivation, so retracting the law collects it and the
  original is believed again.
- *Engine.* Rewriting does not search an open `(equals ?x ?y)` goal. Two laws that
  rewrite one term two ways are reported in `violations` as `:non-confluent`, and the
  engine does not complete the set. No order orients a permutation, so `assert` refuses a
  commutative law
  ([equational.md](https://github.com/vaelii/vaelii/blob/main/docs/equational.md#what-is-not-built)).
- *Maintenance.* One law replaces a rule for each predicate that names the long term.

**Why not the other ways.** The engine applies no schematic law to a ground application
of a `reifiable_function`. The application is minted into a constant before rewriting
reads it, so the session's `livesIn` goal answers nothing. While that absence holds, two
reifiable applications that denote one thing take a ground `equals` between them, which
merges the two constants. The engine has no AC-rewriting, so `assert` refuses a
commutative law, which no term order orients
([equational.md](https://github.com/vaelii/vaelii/blob/main/docs/equational.md#what-is-not-built)):

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEq CxWell) 'CxUniverse)
(v/assert kb '(reifiable_function BossFn) 'CxEq)
(v/assert kb '(reifiable_function GrandBossFn) 'CxEq)
(v/assert kb '(equals (BossFn (BossFn ?x)) (GrandBossFn ?x)) 'CxEq)
(v/assert kb '(livesIn (BossFn (BossFn Tom)) Dover) 'CxEq)
(v/ask kb '(livesIn (GrandBossFn Tom) ?c) 'CxEq)       ;=> ()

(try (v/assert kb '(equals (PairFn ?x ?y) (PairFn ?y ?x)) 'CxEq)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-well-formed
```

**Audit.** For each law, confirm that every function in it is structural and name a
stored term it rewrites. After a change adds a law, read `violations` and account for each
`:non-confluent` entry.
