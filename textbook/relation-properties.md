# Relation properties

- **Covers:** the algebraic marks a relation carries (`transitive`, `symmetric`,
  `asymmetric`, `irreflexive`, `anti_symmetric`, `functional`), what the engine does with
  each, why the marks hold in every context, and how to record a property weighed and
  declined.
- **Not here:** where a relation sits under another → [The predicate hierarchy](predicate-hierarchy.md);
  carrying a claim along `genl` with `transitiveInArg` → [Claims about kinds](claims-about-kinds.md);
  equality and merging in general → [equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md).
- **Assumes:** [Representation over code over prose](representation.md) (**bank the decision**),
  [The predicate hierarchy](predicate-hierarchy.md).

A relation property is a claim about a relation, not about any tuple of it. Each mark
changes what the engine concludes from every tuple, now and later, so each is decided by
asking whether the property holds of every possible tuple, including the hard cases.

## transitive

**Practice.** Declare `(transitive R)` when a chain of two `R` tuples always entails the
third. Do not write the closure as a rule.

**Example.** `abstract.txt` declares containment transitive. The `implementationNote` on
`locatedIn` states the engine's reading ([Comments](comments.md)): "Declared transitive, so
the transitive prover walks a chain of containments at query time and stores no conclusion
of it."

```clojure
(set/monotonic (instance_relation_predicate locatedIn))
(set/monotonic (transitive locatedIn))
```

**What the engine concludes.** The session states a chain of three containments, reads
the containers of its first link, and retracts the middle link.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRel CxWell) 'CxUniverse)
(v/assert kb '(locatedIn Cup1 Box1) 'CxRel)
(v/assert kb '(locatedIn Box1 Room1) 'CxRel)
(v/assert kb '(locatedIn Room1 House1) 'CxRel)

;; the walk answers every container of the cup, and stores no conclusion
(set (v/ask kb '(locatedIn Cup1 ?y) 'CxRel))            ;=> #{{?y Box1} {?y House1} {?y Room1}}
(v/handle-of kb '(locatedIn Cup1 House1) 'CxRel)        ;=> nil
(:level (v/escalate kb '(locatedIn Cup1 House1) 'CxRel)) ;=> 5

;; a goal open at both ends reads the stored tuples, and the report names the closure
(select-keys (v/query-status kb '(locatedIn ?x ?y) 'CxRel {}) [:count :unenumerated :status])
;=> {:count 3, :unenumerated [locatedIn], :status :incomplete}

;; retracting a link withdraws each answer whose chain crossed it
(v/retract! kb (v/handle-of kb '(locatedIn Box1 Room1) 'CxRel))
(set (v/ask kb '(locatedIn Cup1 ?y) 'CxRel))            ;=> #{{?y Box1}}
```

**Why.**

- *Logical.* `(transitive R)` entails `(R a c)` from `(R a b)` and `(R b c)`.
- *Engine.* A declared-transitive relation is metadata only. Nothing about `R` enters a
  cached closure, so asserting an `R` fact is an ordinary assert, and no `(locatedIn Cup1
  House1)` is stored. `TransitivePredicateProver` walks the believed facts at query time.
  `escalate` names level 5, the closure
  ([Asking the KB](asking.md#the-level-that-answers)).
- *Engine.* One hop is a believed `R` fact visible from the asking context, a fact of a
  sub-predicate of `R`, the mirror of a fact when `R` is also symmetric, or a fact of `R`'s
  declared `inverse` read the other way round. Each answer rests on the handles of one
  chain of hops, so retracting a hop withdraws exactly the answers that crossed it: `Box1`
  stays, and `Room1` and `House1` go. A forward rule with an `R` antecedent is answered by
  the same walk.
- *Engine.* A query with both ends open is answered from the stored extent, not from the
  closure, because a closure is quadratic in a chain's length. `query-status` counts the
  three stored tuples, names `locatedIn` under `:unenumerated`, and reports `:status
  :incomplete`: the answer is not the closure
  ([Asking the KB](asking.md#cut-not-false)).
- *Maintenance.* A cycle in a declared-transitive relation is not refused. The walk guards
  with a seen set, and a cycle entails reflexivity around the loop.

**Why not the other ways.** A rule deriving `(R x z)` from `(R x y)` and `(R y z)` is the
closure written out. It stores a sentex for each derivable pair inside the fixpoint, and
each stored pair records one justification for each place its chain splits. The
declaration stores nothing and answers the same pairs. The same chain under a rule:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(set/forwardRule (implies (and (inside ?x ?y) (inside ?y ?z)) (inside ?x ?z))) 'CxRule)
(v/assert kb '(inside Cup1 Box1) 'CxRule)
(v/assert kb '(inside Box1 Room1) 'CxRule)
(v/assert kb '(inside Room1 House1) 'CxRule)
(count (v/ask kb '(inside ?x ?y) 'CxRule))              ;=> 6
(let [g (v/why kb (v/handle-of kb '(inside Cup1 House1) 'CxRule) {:content? true})]
  (set (map :because (get-in g [:nodes (:root g) :support]))))
;=> #{[(ist CxRule (inside Box1 House1)) (ist CxRule (inside Cup1 Box1))]
;     [(ist CxRule (inside Cup1 Room1)) (ist CxRule (inside Room1 House1))]}
```

**Audit.** For each `transitive`, find a chain of three things where the first two links
hold and the third is false; the search for one is the check.

## symmetric

**Practice.** Declare `(symmetric R)` only when every `R` tuple's converse is true.

**Example.** `kinship.txt` declares the family relation symmetric:

```clojure
(set/monotonic (symmetric kinOf))
```

`CxSocial.txt` declines symmetry for `knows`. Its header reads "`knows` is deliberately
not symmetric — a great many people know someone who does not know them". Friendship and
marriage are symmetric, and the header says each yields acquaintance in both directions
"through their own symmetry rather than through a symmetry `knows` does not have."

**What the engine concludes.** The session states a tuple of each relation the example
names, then marks a new relation symmetric after both spellings of one pair are stored.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRel CxWell) 'CxUniverse)

;; a symmetric relation: both spellings are one sentex
(v/assert kb '(kinOf Ann Bob) 'CxRel)
(v/ask? kb '(kinOf Bob Ann) 'CxRel)                     ;=> true
(= (v/handle-of kb '(kinOf Ann Bob) 'CxRel)
   (v/handle-of kb '(kinOf Bob Ann) 'CxRel))
;=> true

;; knows is not symmetric; a friendship reaches it in both directions
(v/assert kb '(knows Ann Cid) 'CxRel)
(v/ask? kb '(knows Cid Ann) 'CxRel)                     ;=> false
(v/assert kb '(friendOf Ann Dan) 'CxRel)
[(v/ask? kb '(knows Ann Dan) 'CxRel) (v/ask? kb '(knows Dan Ann) 'CxRel)]
;=> [true true]

;; a mark arriving after the facts folds the two stored spellings into one sentex
(v/assert kb '(neighbourOf Ann Eve) 'CxRel)
(v/assert kb '(neighbourOf Eve Ann) 'CxRel)
(= (v/handle-of kb '(neighbourOf Ann Eve) 'CxRel)
   (v/handle-of kb '(neighbourOf Eve Ann) 'CxRel))
;=> false
(v/assert kb '(symmetric neighbourOf) 'CxRel)
(= (v/handle-of kb '(neighbourOf Ann Eve) 'CxRel)
   (v/handle-of kb '(neighbourOf Eve Ann) 'CxRel))
;=> true
```

**Why.**

- *Logical.* `(symmetric R)` entails `(R b a)` from `(R a b)`.
- *Engine.* `symmetric` decides storage as well as inference. The entry point sorts a
  symmetric literal's arguments, so the two spellings of a pair look up one handle. A mark
  arriving after the facts re-spells the stored rows and folds a mirrored pair into one,
  as the `neighbourOf` pair shows.
- *Engine.* `friendOf` is symmetric and sits under `knows`, so each friendship is a
  `knows` tuple in both directions. `(knows Ann Cid)` has no converse, because neither
  `knows` nor anything stated about Ann and Cid supplies one.
- *Maintenance.* A symmetry mark on a relation that is not symmetric makes the KB assert
  the converse of every tuple it ever learned. The `CxSocial.txt` header puts the cost of a
  `(symmetric knows)` in those words.

**Why not the other ways.** A rule concluding the converse stores two sentexes for each
pair. The mark stores one:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(set/forwardRule (implies (adjoins ?x ?y) (adjoins ?y ?x))) 'CxRule)
(v/assert kb '(adjoins Ann Eve) 'CxRule)
(v/ask? kb '(adjoins Eve Ann) 'CxRule)                  ;=> true
(= (v/handle-of kb '(adjoins Ann Eve) 'CxRule)
   (v/handle-of kb '(adjoins Eve Ann) 'CxRule))
;=> false
```

**Audit.** For each `symmetric`, name a tuple whose converse is false, or state that none
exists.

## asymmetric, irreflexive, anti_symmetric

**Practice.** Declare `asymmetric` when no two things stand in `R` both ways,
`irreflexive` when nothing stands in `R` to itself, and `anti_symmetric` when two things
standing in `R` both ways are one thing.

**Example.**

```clojure
(set/monotonic (asymmetric originatorOf))
(set/monotonic (asymmetric typeLargerThan))
(set/monotonic (irreflexive properPartOf))
```

The first is from `CxSocial.txt`, the other two from `abstract.txt`. The `comment` on
`typeLargerThan` says that the relation is "Transitive and asymmetric, so a cycle of size
claims is a contradiction the KB reports rather than a chain it walks."

**What the engine concludes.** The session breaks each mark once, with `subsetOf` as a
new relation marked `anti_symmetric`, and then states one side of the asymmetric pair
known-true.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRel CxWell) 'CxUniverse)

;; irreflexive: a thing stated a proper part of itself is defeated
(v/assert kb '(properPartOf Lid1 Lid1) 'CxRel)
(v/ask? kb '(properPartOf Lid1 Lid1) 'CxRel)            ;=> false
(let [r (first (v/conflicts kb {:defeats? true}))]
  [(:kind r) (:sentence (:loser r)) (map :sentence (:winners r))])
;=> [:irreflexive (properPartOf Lid1 Lid1) ()]

;; asymmetric: two :default tuples running both ways are a dilemma
(v/assert kb '(originatorOf Ann Bob) 'CxRel)
(v/assert kb '(originatorOf Bob Ann) 'CxRel)
(map (juxt :kind :sentence) (v/contradictions kb))
;=> ([:asymmetric (contradicts (originatorOf Ann Bob) (originatorOf Bob Ann))])

;; anti_symmetric: two :monotonic tuples running both ways make one term of two symbols
(v/assert kb '(anti_symmetric subsetOf) 'CxRel)
(v/assert kb '(subsetOf SetA SetB) 'CxRel {:strength :monotonic})
(v/assert kb '(subsetOf SetB SetA) 'CxRel {:strength :monotonic})
(v/ask? kb '(equals SetA SetB) 'CxRel)                  ;=> true

;; one side of the asymmetric pair stated known-true decides the dilemma
(v/assert kb '(originatorOf Bob Ann) 'CxRel {:strength :monotonic})
(v/contradictions kb)                                   ;=> []
(:reason (v/why-not kb '(originatorOf Ann Bob) 'CxRel)) ;=> :defeated
```

**Why.**

- *Engine.* The three marks are in the forced-monotonic set
  ([Strength](strength.md#the-forced-monotonic-set)). A tuple and its converse under an
  `asymmetric` mark are a nogood, and the strengths of the two tuples decide it
  ([Belief and defeat](belief-and-defeat.md#three-verdicts)). Two `:default` tuples are
  the dilemma `contradictions` reports with `:kind :asymmetric`, and the known-true
  re-assert defeats the `:default` side.
- *Engine.* `irreflexive` makes a tuple `(R a a)` a nogood of one member. The defeat report
  names the tuple as the loser and no winner, and no other report lists it
  ([Belief and defeat](belief-and-defeat.md#the-report-of-a-defeat)).
- *Engine.* `anti_symmetric` merges. Two `:monotonic` tuples `(R a b)` and `(R b a)` over
  two symbols derive that `a` and `b` are one term. Any other collision is a nogood, and
  two `:default` tuples are a dilemma reported with `:kind :anti-symmetric`.
- *Maintenance.* Each mark turns a modelling error in the data into a reported clash
  instead of a silent cycle.

**Why not the other ways.** An `anti_symmetric` mark on a relation where two distinct
things can stand in it both ways merges distinct things. `abstract.txt` declines the mark
for `partOf`, because two coextensive regions stay two regions
([below](#banking-a-declined-property)). A session context that states the mark anyway
merges the two regions:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRel CxWell) 'CxUniverse)
(v/assert kb '(anti_symmetric partOf) 'CxRel)
(v/assert kb '(partOf RegionA RegionB) 'CxRel {:strength :monotonic})
(v/assert kb '(partOf RegionB RegionA) 'CxRel {:strength :monotonic})
(v/ask? kb '(equals RegionA RegionB) 'CxRel)            ;=> true
```

**Audit.** For each mark, name the case it rules out and confirm the case is false of
every pair, not only of the examples at hand.

## functional

**Practice.** Declare `(functional R)` when each first argument has at most one second
argument. Declare `(functionalInArg R n)` when position `n` is the determined one. A
relation whose value changes over time takes the mark too when it has one value at a
time: state each value in the time slice it holds in
([Time](time.md#time-from-the-slice)), so that the values of two times are never
compared.

**Example.** `life.txt`:

```clojure
(set/monotonic (functional birthYearOf))
```

The `birthYearOf` contract admits one integer year per organism in a context;
a second, different year conflicts with that constraint.

**What the engine concludes.** The session gives Ann two birth years, then marks a new
relation, `birthplaceOf`, functional and gives two people two birthplaces each: Ann at
`:monotonic`, Bob at `:default`. The one change retracts one of Ann's.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRel CxWell) 'CxUniverse)

;; two numbers: try-assert refuses the second, and assert stores a dilemma
(v/assert kb '(birthYearOf Ann 1950) 'CxRel)
(try (v/try-assert kb '(birthYearOf Ann 1951) 'CxRel)
     (catch clojure.lang.ExceptionInfo e (select-keys (ex-data e) [:type :violation])))
;=> {:type :definitional-clash, :violation :functional}
(v/assert kb '(birthYearOf Ann 1951) 'CxRel)
(map (juxt :kind :sentence) (v/contradictions kb))
;=> ([:functional (contradicts (birthYearOf Ann 1950) (birthYearOf Ann 1951))])

;; two known-true symbols: the mark merges them, and why names the three supports
(v/assert kb '(functional birthplaceOf) 'CxRel)
(v/assert kb '(birthplaceOf Ann Dover) 'CxRel {:strength :monotonic})
(v/assert kb '(birthplaceOf Ann DoverTown) 'CxRel {:strength :monotonic})
(v/ask? kb '(equals Dover DoverTown) 'CxRel)            ;=> true
(let [g (v/why kb (v/handle-of kb '(equals Dover DoverTown) 'CxRel) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxRel (birthplaceOf Ann Dover)) (ist CxRel (birthplaceOf Ann DoverTown))
;    (ist CxRel (functional birthplaceOf))]

;; two :default symbols: no merge
(v/assert kb '(birthplaceOf Bob Leeds) 'CxRel)
(v/assert kb '(birthplaceOf Bob York) 'CxRel)
(v/ask? kb '(equals Leeds York) 'CxRel)                 ;=> false

;; retracting one of Ann's birthplaces withdraws the merge
(v/retract! kb (v/handle-of kb '(birthplaceOf Ann DoverTown) 'CxRel))
(v/ask? kb '(equals Dover DoverTown) 'CxRel)            ;=> false
```

**Why.**

- *Engine.* Two `:monotonic` facts naming two different determinate symbols for one
  subject derive `(equals V1 V2)`, justified by both facts and the declaration. A
  `proxy_term` filler, such as a skolem witness, merges with a lone determinate constant
  at either strength ([Coreference](coreference.md#a-functional-collision)). Every other
  collision is a nogood the settle decides by strength
  ([Belief and defeat](belief-and-defeat.md#three-verdicts)): two numbers, two strings, a
  compound, or two determinate symbols with a `:default` fact. A merge of two determinate
  names is never defeated, so it rests on `:monotonic` evidence alone, and Bob's two
  `:default` birthplaces stay two places.
- *Engine.* `try-assert` refuses a second number as a `:definitional-clash`, and `assert`
  stores it. `try-assert` stores a second distinct symbol at either strength: two
  `:default` symbols are a dilemma, and two `:monotonic` symbols merge.
- *Engine.* The mark is read up the predicate hierarchy, so `(functional parentOf)` would
  also judge two `fatherOf` values.
- *Engine.* The mark compares the values one context sees. Two time slices of one monad
  at sibling times see nothing of each other, so a value in each is never compared, and two
  status stretches that meet at an instant report no clash
  (`pr_status_true_when_test/adjacent-statuses-meet-without-a-functional-clash`).
- *Maintenance.* One wrong `functional` declaration merges two individuals across the KB.
  The merge is a justified derivation, so `why` names the declaration and the two facts,
  and retracting any one of them un-merges.

**Why not the other ways.** A rule concluding `equals` from two values merges what the
mark merges, and reports nothing for the collisions no merge resolves, such as two
numbers. A relation that changes over time, left unmarked, reports nothing when two
values are stated for one time. Its values stated in one context with no time compare the
values of every time, and the mark then reads a value that changed as a second value: a
reported dilemma, or a merge of two `:monotonic` symbols.

A slice sees its monad and `CxUniverse`, so a `functional` mark is read inside a slice,
and two values in one slice are compared. A slice at an instant inside two overlapping
stretches reads the value of each, and reports the two as one `:functional` clash
(`pr_status_true_when_test/overlapping-statuses-clash-at-a-second-inside-both`).

**Audit.** For each `functional`, name the subject that could have two values. Where the
values can change over time, confirm that each value sits in the slice of the time it
holds in. Where they cannot, confirm the two names would denote one thing.

## The marks hold in every context

**Practice.** State a relation property in the upper files or in the theory that defines
the relation, once.

**Example.** `core.txt` lifts each mark into `CxUniverse`:

```clojure
(decontextualized_predicate transitive)
(decontextualized_predicate symmetric)
(decontextualized_predicate functional)
```

**What the engine concludes.** The session states a mark in one context and reads it from
a sibling that does not see the first.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRel CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxOther CxWell) 'CxUniverse)

;; a mark stated in CxRel is read in CxOther and in CxUniverse
(v/assert kb '(symmetric neighbourOf) 'CxRel)
[(v/ask? kb '(symmetric neighbourOf) 'CxOther) (v/ask? kb '(symmetric neighbourOf) 'CxUniverse)]
;=> [true true]
(v/assert kb '(neighbourOf Fay Gus) 'CxOther)
(v/ask? kb '(neighbourOf Gus Fay) 'CxOther)             ;=> true

;; the copy in CxUniverse rests on the stated mark, with the lift as its informant
(let [g (v/why kb (v/handle-of kb '(symmetric neighbourOf) 'CxUniverse) {:content? true})]
  (select-keys (first (get-in g [:nodes (:root g) :support])) [:because :informant]))
;=> {:because [(ist CxRel (symmetric neighbourOf))], :informant decontextualized_predicate}

;; retracting the stated mark withdraws the copy
(v/retract! kb (v/handle-of kb '(symmetric neighbourOf) 'CxRel))
(v/ask? kb '(symmetric neighbourOf) 'CxOther)           ;=> false
(v/ask? kb '(neighbourOf Gus Fay) 'CxOther)             ;=> false
```

**Why.**

- *Engine.* `(decontextualized_predicate P)` copies every `(P …)` fact and denial,
  asserted or concluded, into `CxUniverse`. The copy names the original as its antecedent
  and the lift as its informant, and holds at the weaker of the two strengths. Every
  context sees `CxUniverse`, so a `(symmetric P)` stated in one theory is the KB's claim
  about `P`, and `CxOther` reads a mark stated in a context it does not see.
- *Engine.* Canonicalization, the property tables and the definitional checks all key on
  the predicate. Two theories that disagree about whether a relation composes cannot be
  represented by a mark; such a KB states the closure as a rule in the theory that holds
  it, or uses two predicates.

**Why not the other ways.** A property stated per context would let one relation sort its
arguments in one theory and not in another, and the definitional checks would disagree
about one tuple.

**Audit.** For each new mark, confirm the relation means the same thing in every context
that can see it. Where it does not, the change needs two predicates.

## Banking a declined property

**Practice.** When a property is weighed and declined, state its negation in the KB beside
the relation, with a `;;` note giving the counterexample (**bank the decision**).

**Example.** `abstract.txt` declines antisymmetry for parthood:

```clojure
(set/monotonic (transitive partOf))
(set/monotonic (reflexive partOf))
(not (anti_symmetric partOf))
```

The note above the denial reads "Antisymmetry was weighed and declined: two coextensive
regions stay two regions, so two things each part of the other are not thereby one."

**What the engine concludes.** The session reads the stated decision, asserts the
declined mark in a context of its own, and retracts it. A second session states a
declined `transitive` beside its denial.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRel CxWell) 'CxUniverse)
(v/ask? kb '(not (anti_symmetric partOf)) 'CxRel)       ;=> true

;; a later mark meets the stated decision, and the defeat report names it
(v/assert kb '(anti_symmetric partOf) 'CxRel)
(v/ask? kb '(anti_symmetric partOf) 'CxRel)             ;=> true
(:reason (v/why-not kb '(not (anti_symmetric partOf)) 'CxRel)) ;=> :defeated
(map (fn [r] [(:sentence (:loser r)) (:placed-in r)]) (v/conflicts kb {:defeats? true}))
;=> ([(not (anti_symmetric partOf)) [CxRel]] [(not (anti_symmetric partOf)) [CxUniverse]])

;; retracting the mark restores the decision
(v/retract! kb (v/handle-of kb '(anti_symmetric partOf) 'CxRel))
(v/ask? kb '(not (anti_symmetric partOf)) 'CxRel)       ;=> true
```

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRel CxWell) 'CxUniverse)
(v/assert kb '(not (transitive knows)) 'CxRel)
(v/assert kb '(transitive knows) 'CxRel)
(:verdict (v/argue kb '(transitive knows) 'CxRel))      ;=> :contradiction
(count (v/contradictions kb))                           ;=> 4
(set (map :sentence (v/contradictions kb)))
;=> #{(contradicts (transitive knows) (not (transitive knows)))}
```

**Why.**

- *Logical.* `(not (anti_symmetric partOf))` records a decision. A missing
  `(anti_symmetric partOf)` records only that nobody stated it.
- *Engine.* `anti_symmetric` is forced-monotonic, so the denial is believed while no
  `(anti_symmetric partOf)` is, and loses to one that is. A later change asserting the mark
  meets the stated decision, and the defeat report names the denial as the loser. The
  report holds two entries, one placed in `CxRel` and one in `CxUniverse`, where the
  mark's copy holds.
- *Engine.* For a property outside the forced-monotonic set, such as `transitive`, a mark
  stated beside its denial is an ordinary negation pair, decided by strength
  ([Belief and defeat](belief-and-defeat.md#three-verdicts)). Two `:default` sentences
  are a dilemma. The mark and the denial each hold in `CxRel` and, lifted, in
  `CxUniverse`, so `contradictions` reports the one pair four times, once for each pair
  of contexts.
- *Maintenance.* The next reviewer sees the decision and its reason in the file, where a
  review thread or a code comment outside the KB would not reach them.

**Why not the other ways.** Silence leaves the question open for the next author to answer
again, and nothing reports a reversal. A mark on a relation with no stated decision
appears in no report:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRel CxWell) 'CxUniverse)
(v/assert kb '(anti_symmetric subsetOf) 'CxRel)
[(v/contradictions kb) (v/conflicts kb) (v/conflicts kb {:defeats? true})]
;=> [[] [] []]
```

A `(not …)` stated for a property nobody weighed claims a decision that was not made.

**Audit.** For each property a change weighed and declined, the KB states its negation,
and behind each `(not …)` stands a decision with its counterexample in a `;;` note.
`kb-integrity` with `:categories #{:undecided-relation-property}` reports each binary
predicate that carries no mark and no stated denial of one.
