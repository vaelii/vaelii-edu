# Revising a theory

- **Covers:** stating a theory at full strength before a counterexample is known; landing
  a revision as one batch, read with `preview` and `edit-with-consequences!`; stating a
  constraint on the term it constrains; `kb-diff` across two loads; `watch` on belief.
- **Not here:** the review a change goes through → [The audit sequence](audit-sequence.md)
  and [The vocabulary change](vocab-pr.md); the two strengths → [Strength](strength.md);
  removing a separation → [Unknown pairs](unknowns.md#measure-a-removed-separation).
- **Assumes:** [Asking the KB](asking.md), [Belief and defeat](belief-and-defeat.md),
  [Strength](strength.md), [The vocabulary change](vocab-pr.md).

The chapters before this one take a vocabulary change through its file, its audit and its
description. This chapter closes Part VII with the change that revises a theory the KB
already holds.

A theory is the set of facts and rules a KB states about one subject. It is revised when a
counterexample turns up, or a distinction it lacked is found. Three principles govern
revision. **room for theory revision** says how strongly to state a theory before any
counterexample is known. **consistent at each commit** says how a revision lands.
**no silent side effects** says which constraints to state so that an edit elsewhere
cannot change them unannounced. The last two sections give the reads a reviser uses:
`kb-diff` across two loads, and `watch` on belief.

The sessions share one theory. Every swan is white-feathered, and white and black plumage
are disjoint. A black swan is the counterexample, and the revision mints the kind it
belongs to.

## room for theory revision

*Leave room for theory revision: don't weaken a fact for a counterexample nobody has found*

**genlPrinciple:** strongest form · **specPrinciple:** consistent at each commit

**Practice.** State a fact or a rule at the strength its author believes and in its most
general true form, while no counterexample is known. A conceivable counterexample is not a
known one. When one is found, revise the theory then.

**Example.** abstract.txt states `hollow` time-varying, known-true:

```clojure
(set/monotonic (time_varying_relation hollow))
```

A hollow box crushed flat is no longer hollow and is still a box, so a thing can stop being
hollow. Nobody has named a thing that is hollow for as long as it exists, and that absence
rests on a search, not a proof. The KB states the classification known-true all the same.

**What the engine concludes.** The session states the swan theory at full strength. A guess
at default strength that Odette is black-feathered meets the theory's conclusion. The
change states a counterexample known-true: Ebony, a black-feathered swan. `conflicts`
lists the clashes between known-true sentences
([Belief and defeat](belief-and-defeat.md#three-verdicts)).

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLake CxWell) 'CxUniverse)
(v/assert kb '(disjoint white_feathered black_feathered) 'CxLake {:strength :monotonic})
(v/assert kb '(set/forwardRule (implies (swan ?x) (white_feathered ?x))) 'CxLake
          {:strength :monotonic})
(v/assert kb '(swan Odette) 'CxLake {:strength :monotonic})
(v/ask? kb '(white_feathered Odette) 'CxLake)                ;=> true

(v/assert kb '(black_feathered Odette) 'CxLake)
(v/ask? kb '(black_feathered Odette) 'CxLake)                ;=> false
(:reason (v/why-not kb '(black_feathered Odette) 'CxLake))   ;=> :defeated

(v/assert kb '(swan Ebony) 'CxLake {:strength :monotonic})
(v/assert kb '(black_feathered Ebony) 'CxLake {:strength :monotonic})
(v/ask? kb '(white_feathered Ebony) 'CxLake)                 ;=> true
(v/ask? kb '(black_feathered Ebony) 'CxLake)                 ;=> true
(count (v/conflicts kb))                                     ;=> 1
(mapv :sentence (:sides (first (v/conflicts kb))))
;=> [(black_feathered Ebony) (white_feathered Ebony)]
```

The strict rule over a known-true fact concludes `(white_feathered Odette)` known-true, so
the guess loses. For Ebony the rule concludes a known-true membership that the stated one
and the separation rule out. Neither side is weaker, both stay believed, and `conflicts`
reports the pair. The report is the occasion to revise the theory, and the next section
lands the revision.

**Why.**

- *Logical.* A theory in its strongest true form entails more. Weakening it in advance
  gives up those entailments now, for a refutation that may never come.
- *Engine.* A conclusion is as strong as the weakest sentence it rests on
  ([Strength](strength.md#a-conclusion-is-as-strong-as-what-it-rests-on)). A strict rule
  over known-true facts concludes `:monotonic` sentences, and each of them defeats every
  contrary default. The same rule stated as a default concludes `:default` sentences, and
  a contrary default then ties with each one as a dilemma
  ([Belief and defeat](belief-and-defeat.md#a-dilemma-left-standing)).
- *Engine.* A counterexample stated known-true meets a known-true conclusion. The
  verdict of a clash between two `:monotonic` sentences is a hard clash: the engine
  believes both and lists the pair in `conflicts`
  ([Belief and defeat](belief-and-defeat.md#three-verdicts)). The counterexample is
  reported where a reviewer reads it.
- *Maintenance.* A strong statement is revised once, by a change that names the
  counterexample. A statement weakened in advance records no reason for its weakness, so
  no later change knows to strengthen it.

**Why not the other ways.** A plumage rule stated as a default against a counterexample
nobody has found turns every contrary guess into a dilemma, where the strict rule defeats
it. Leaving the rule unstated until no counterexample is possible leaves the KB unable to
conclude any swan's plumage.

**Audit.** For each sentence a change writes weaker than its author believes, ask whether
a counterexample is known, and state the sentence at full strength when none is. After a
load, read `conflicts`. Each entry is a pair of known-true sentences, at least one of them
false, and a candidate counterexample to a theory.

## consistent at each commit

*Keep the KB consistent at each commit, and land a theory revision as one commit*

**genlPrinciple:** room for theory revision

**Practice.** Land a revision as one batch, every fact, rule and test it changes together.
Read the batch's consequences before landing it. The KB is consistent at each commit and
need not be partway through one.

**Example.** The black swan calls for a revision in four sentences. The revision mints the
kind, places it under `swan` and `black_feathered`, states the bird, and excepts the
plumage rule for the kind:

```clojure composed
(set/monotonic (genl black_swan swan))
(set/monotonic (genl black_swan black_feathered))
(set/monotonic (black_swan Ebony))
(exceptWhen (black_swan ?x)
  (set/forwardRule (implies (swan ?x) (white_feathered ?x))))
```

**What the engine concludes.** The session introduces `preview` and
`edit-with-consequences!`. `preview` applies a batch, reads the belief it adds and
removes, and takes the batch back. `edit-with-consequences!` lands a batch and returns the
same two lists. Each entry names a stored sentence. The lists also hold the engine's
records of a clash, which name sentexes by handle, so the session's `about` function keeps
the sentences about one individual. The session previews the first three sentences alone,
then the whole revision, and the change lands the whole revision.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLake CxWell) 'CxUniverse)
(v/assert kb '(disjoint white_feathered black_feathered) 'CxLake {:strength :monotonic})
(v/assert kb '(set/forwardRule (implies (swan ?x) (white_feathered ?x))) 'CxLake
          {:strength :monotonic})
(v/assert kb '(swan Odette) 'CxLake {:strength :monotonic})

(defn about [diff term]
  (set (for [{:keys [sentence]} (:believed-added diff)
             :when (= term (second sentence))]
         sentence)))

(def finding
  [['(genl black_swan swan) 'CxLake {:strength :monotonic}]
   ['(genl black_swan black_feathered) 'CxLake {:strength :monotonic}]
   ['(black_swan Ebony) 'CxLake {:strength :monotonic}]])
(about (v/preview kb {:add finding}) 'Ebony)
;=> #{(black_swan Ebony) (white_feathered Ebony)}

(def revision
  {:add (conj finding
              ['(exceptWhen (black_swan ?x)
                  (set/forwardRule (implies (swan ?x) (white_feathered ?x))))
               'CxLake])})
(about (v/preview kb revision) 'Ebony)                       ;=> #{(black_swan Ebony)}
(count (v/conflicts kb))                                     ;=> 0

(about (v/edit-with-consequences! kb revision) 'Ebony)       ;=> #{(black_swan Ebony)}
(count (v/conflicts kb))                                     ;=> 0
(v/ask? kb '(black_feathered Ebony) 'CxLake)                 ;=> true
(:reason (v/why-not kb '(white_feathered Ebony) 'CxLake))    ;=> :excepted
(v/ask? kb '(white_feathered Odette) 'CxLake)                ;=> true
```

Without the exception, the batch would have the KB believe Ebony white-feathered beside
the black plumage its kind states. With it, the batch adds Ebony's membership and no
plumage for Ebony, and both previews leave `conflicts` as it was. The landed batch reports
the same diff its preview did. `(black_feathered Ebony)` is in neither list: the `genl`
edge answers it when it is asked and stores nothing.

**Why.**

- *Logical.* The theory and its revision are each consistent. A state partway between
  them need not be: the kind and the bird without the exception entail a white-feathered
  black swan.
- *Engine.* `preview` asserts the adds, suspends the removes, settles once and reads
  the belief diff off the region the settle relabelled. It then rolls the batch back at
  the same handles, so a handle a caller holds still names the same sentex
  ([preview.md](https://github.com/vaelii/vaelii/blob/main/docs/preview.md#the-mechanism)).
  Each list is in content order, and `:handle` is nil on an entry for content the batch
  created.
- *Engine.* A clash between two defaults is listed under the preview's
  `:contradictions`. A clash between two known-true sentences shows as both sentences in
  `:believed-added`, since both stay believed.
- *Engine.* `edit!`, and `edit-with-consequences!` with it, is all-or-nothing: a batch
  with a refused entry is taken back whole. A batch settles once, so a conclusion derived
  and excepted inside it is never believed
  ([preview.md](https://github.com/vaelii/vaelii/blob/main/docs/preview.md#the-other-direction-what-a-write-did-mean)).
- *Engine.* The diff lists stored sentexes. An answer the engine computes at the read,
  such as a membership through a `genl` edge, is in neither list. The engine does not
  check that a batch holds a whole revision. The authors and the review keep to the
  principle.

**Why not the other ways.** Landing the finding first and the exception later leaves a
commit at which the KB holds a hard clash, and an application reading the KB then acts on
it. The last section shows a listener told of the white-feathered black swan and then of
its withdrawal. Weakening the plumage rule to a default does not fit in one batch. A
re-assert takes the stronger of two strengths, so a batch that adds the rule's default
twin and removes the strict rule finds one stored rule and removes it. Narrowing a
strength is a retraction followed by a re-assert
([Strength](strength.md#known-true-or-typical)).

**Audit.** For a change that revises a theory, preview the whole batch. Read
`:believed-removed` for a conclusion the change did not mean to withdraw, and
`:believed-added` for one it did not mean to draw. After each commit of the change, read
`conflicts` and `contradictions`, and confirm each holds what the change describes.

## no silent side effects

*Leave no silent side effect: state a constraint on the term it constrains*

**overridesPrinciple:** DRY, state it once, classify before you constrain

**Practice.** When an argument constraint should hold however another part of the KB is
later edited, state it on the term it constrains, even where the KB derives it today. The
principle covers `arg` and the declarations like it; a `genl` or `disjoint` the KB derives
follows **classify before you constrain** and is dropped. Every predicate of arity 2 and
up states its own argument types. A unary predicate states none, because its `genl` edges
conclude its argument's types
([argtypes.md](https://github.com/vaelii/vaelii/blob/main/docs/argtypes.md#a-unary-predicate-carries-no-arg-declaration)).

**Example.** life.txt states the argument types of `eats` on `eats`:

```clojure
(arg eats 1 animal)
(arg eats 2 food)
```

**What the engine concludes.** The session places a new predicate, `grazes`, under `eats`
and states no argument types on it. The types `grazes` inherits make Daisy an animal and
Clover food. A preview of removing the `genl` edge lists what the removal would withdraw.
The change states the argument types of `grazes` and previews the same removal.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxFarm CxWell) 'CxUniverse)
(v/assert kb '(genl grazes eats) 'CxFarm)
(v/assert kb '(grazes Daisy Clover) 'CxFarm)
(v/ask? kb '(animal Daisy) 'CxFarm)                          ;=> true
(v/ask? kb '(food Clover) 'CxFarm)                           ;=> true

(def edge (v/handle-of kb '(genl grazes eats) 'CxFarm))
(mapv :sentence (:believed-removed (v/preview kb {:remove [edge]})))
;=> [(alive Daisy) (animal Daisy) (awake Daisy) (breathes_air Daisy) (food Clover)
;    (genl grazes eats) (mortal Daisy) (non_eternal_time_slice_context CxFarm)
;    (predicate grazes)]

(v/assert kb '(arg grazes 1 animal) 'CxFarm)
(v/assert kb '(arg grazes 2 plant) 'CxFarm)
(mapv :sentence (:believed-removed (v/preview kb {:remove [edge]})))
;=> [(food Clover) (genl grazes eats) (predicate grazes)]
```

The edit names one edge and neither Daisy nor Clover. It would withdraw Daisy's animal
membership, the classification of `CxFarm` as a non-eternal time slice that membership
infers, and four conclusions CxBiology's defaults draw from the membership. The
`(predicate eats)` mint the edge supports is withheld while `(binary_predicate eats)`
is believed, so the list omits it. Once
`grazes` states its own argument types, Daisy stays an animal through the same removal.
Clover's food membership still goes, since `grazes` types its second argument `plant` and
the KB concludes no `food` membership from `plant`. The declaration states that difference
on `grazes`, where a reviewer reads it.

**Why.**

- *Logical.* A derived constraint is a consequence of the sentences it follows from. An
  edit to one of them changes the constraint, and the edit mentions neither the constraint
  nor the terms it constrains.
- *Engine.* Under the default reading of argument types
  ([Argument types](argument-types.md#arg-and-genlarg)), an `arg` declaration derives
  the declared type of each argument as a justified sentex. The justification names the
  fact, the declaration and the `genl` edges the declaration descends through
  ([argtypes.md](https://github.com/vaelii/vaelii/blob/main/docs/argtypes.md#the-entailment-as-a-justified-datum)).
  Removing an edge on that route withdraws the membership, and every conclusion that rests
  on it alone.
- *Engine.* A declaration stated on `grazes` gives the membership a second
  justification, which no edge supports, so the membership survives the edge's removal.
- *Maintenance.* A stated constraint changes only through an edit that names it, so the
  change shows in the diff a reviewer reads.

**Why not the other ways.** **state it once** and **DRY** leave unstated what the KB
derives. For argument types **no silent side effects** overrides both, and every predicate
of arity 2 and up states its own. **classify before you constrain** adds a missing `genl`
and drops the constraint it entails; for an argument type it adds the `genl` and keeps
the constraint. A declaration strictly weaker than one the predicate inherits adds
nothing while the inherited one holds, and keeps nothing of the predicate's constraint
once an edit removes it.

**Audit.** For each constraint a change leaves to derivation, ask whether it should hold
after an edit to the sentences it follows from, and state it when it should. For each edit
to a `genl` edge, preview it and list the argument-type memberships it moves on the terms
below it.

## Comparing two loads

**Practice.** Compare two loads of a theory with `kb-diff`. Load it in two orders and
check that the order changes nothing. Load it before and after a revision and list what
the revision moved.

**Example.** One call compares two KBs, the first as `a` and the second as `b`:

```clojure composed
(v/kb-diff before after)
```

**What the engine concludes.** The session introduces `kb-diff`, which compares two KBs by
content and answers four lists: `:added`, `:removed`, `:moved` and `:belief-changed`. The
theory needs none of the shipped vocabulary, so the session opens three bare KBs, each on
an in-memory space of its own, and loads the theory into each. The session's
`names-a-handle?` keeps aside the rows whose sentence names a sentex by handle.

```clojure run
(def theory
  [['(disjoint white_feathered black_feathered) 'CxLake {:strength :monotonic}]
   ['(set/forwardRule (implies (swan ?x) (white_feathered ?x))) 'CxLake {:strength :monotonic}]
   ['(swan Odette) 'CxLake {:strength :monotonic}]
   ['(genl black_swan swan) 'CxLake {:strength :monotonic}]
   ['(genl black_swan black_feathered) 'CxLake {:strength :monotonic}]
   ['(black_swan Ebony) 'CxLake {:strength :monotonic}]])
(def exception
  ['(exceptWhen (black_swan ?x) (set/forwardRule (implies (swan ?x) (white_feathered ?x))))
   'CxLake {}])
(defn load! [kb entries] (doseq [[s c o] entries] (v/assert kb s c o)) kb)

(def before (load! (v/open-kb {:space 1}) theory))
(def after (load! (v/open-kb {:space 2}) (conj theory exception)))
(def reordered (load! (v/open-kb {:space 3}) (reverse (conj theory exception))))

(defn names-a-handle? [row] (boolean (some #{'sentexHandle} (flatten (:sentence row)))))
(def orders (v/kb-diff after reordered))
(remove names-a-handle? (concat (:added orders) (:removed orders)))   ;=> ()
[(:moved orders) (:belief-changed orders)]                    ;=> [[] []]

(:belief-changed (v/kb-diff before after))
;=> [{:sentence (white_feathered Ebony) :context CxLake :strength nil :premise? false
;     :believed-in-a true :believed-in-b false}]
```

The two orders believe the same sentences. `kb-diff` lists the rows whose sentence names
another sentex as removed from one load and added to the other: the exception, the clash
the settle placed and its defeat. Between the theory and its revision one sentence
changes belief. Both loads store the white-feathered conclusion for Ebony, and only the
load without the exception believes it.

**Why.**

- *Logical.* Belief is a function of the stored content, so a theory loaded in two orders
  holds the same beliefs
  ([Belief and defeat](belief-and-defeat.md#the-same-knowledge-in-any-order)).
- *Engine.* `kb-diff` keys a row on its sentence, its context and its strength, never on
  a handle, and compares premises and conclusions alike, each row marked `:premise?`
  ([api.md](https://github.com/vaelii/vaelii/blob/main/docs/api.md#three-reads-for-a-reader-rather-than-a-program)).
  `:belief-changed` lists a sentence both sides store and one side believes, which a
  comparison of stored sentences alone misses.
- *Engine.* A sentence that names another sentex, such as an `exceptWhen`, a placed
  `contradicts` or a `defeat`, stores that sentex's handle. `kb-diff` compares the stored
  handle, not the content of the sentex it names. Two loads allocate handles in their own
  assertion orders, so each such row is listed as removed from one side and added to the
  other.
- *Engine.* `kb-diff` compares no justification, no provenance and no row's own handle.
  `why` reads the first. Either side may be a string naming a text KB, which `kb-diff`
  loads into a KB of its own and closes.

**Why not the other ways.** A comparison by handle reports a reloaded KB as wholly
changed, because handles are allocated in assertion order. A comparison of the answers to
a list of queries checks only the questions somebody thought to ask. A comparison of
stored sentences alone misses a default that one side defeats.

**Audit.** Load the change's files in a second order and compare the two loads with
`kb-diff`. While `kb-diff` compares a sentence that names a sentex by its handle, set
those `:added` and `:removed` rows aside, as the session's `names-a-handle?` does. No
other row is listed, and `:moved` and `:belief-changed` are empty. Diff the KB before and
after the change, and list its `:belief-changed` rows in the change's description.

## Watching belief move

**Practice.** An application that acts on a conclusion registers a standing query with
`watch` and acts on the events it receives. Each revision lands as one batch, so a
listener is told the revision's net effect.

**Example.** One call registers a listener `f` for the plumage of every swan in `CxLake`:

```clojure composed
(v/watch kb '(white_feathered ?x) 'CxLake f)
```

**What the engine concludes.** The session introduces `watch` and `unwatch`.
`(watch kb goal context f)` calls `f` after each settle that moves belief in a sentence
`goal` answers in `context`, and returns a token for `unwatch`. The event lists the
sentences added to belief and removed from it, in the entry shapes `preview` uses. An
event whose settle placed a defeat of a sentence `goal` answers carries the defeat report
under `:defeats`. The session's `moved` function keeps the sentences of each list. The
change lands the revision of the second section with `edit!`, which applies a batch in one
settle as `edit-with-consequences!` does and returns no belief diff.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLake CxWell) 'CxUniverse)
(v/assert kb '(disjoint white_feathered black_feathered) 'CxLake {:strength :monotonic})
(v/assert kb '(set/forwardRule (implies (swan ?x) (white_feathered ?x))) 'CxLake
          {:strength :monotonic})
(v/assert kb '(swan Odette) 'CxLake {:strength :monotonic})

(def events (atom []))
(def token (v/watch kb '(white_feathered ?x) 'CxLake #(swap! events conj %)))
(defn moved [event]
  {:added (mapv :sentence (:believed-added event))
   :removed (mapv :sentence (:believed-removed event))
   :defeated (mapv (comp :sentence :loser) (:defeats event))})

(def finding
  [['(genl black_swan swan) 'CxLake {:strength :monotonic}]
   ['(genl black_swan black_feathered) 'CxLake {:strength :monotonic}]
   ['(black_swan Ebony) 'CxLake {:strength :monotonic}]])
(def exception
  ['(exceptWhen (black_swan ?x) (set/forwardRule (implies (swan ?x) (white_feathered ?x))))
   'CxLake])
(v/edit! kb {:add (conj finding exception)})
(mapv moved @events)                     ;=> [{:added [] :removed [] :defeated [(white_feathered Ebony)]}]
(v/unwatch kb token)                     ;=> true
```

The listener is called once. No plumage entered or left belief. The batch stored the
rule's firing for Ebony, the separation defeated it, and the event reports that defeat.

**Why.**

- *Engine.* An event is computed at the end of a settle, from the region the settle
  relabelled and which of that region was believed before. The diff is the one
  `edit-with-consequences!` returns, and no scan of the KB computes it
  ([feed.md](https://github.com/vaelii/vaelii/blob/main/docs/feed.md#one-settle-is-one-event)).
- *Engine.* A batch settles once and is one event, so a conclusion derived and withdrawn
  inside it is in neither list. A defeat the settle placed arrives as a report
  ([feed.md](https://github.com/vaelii/vaelii/blob/main/docs/feed.md#a-defeat-arrives-as-a-report)).
- *Engine.* A standing query matches the moved entries against its goal through the
  `genl` closure and the predicate hierarchy its context sees, and does not re-run the
  goal. The listener runs on the writing thread, after the settle, inside the write that
  caused it, so the KB it reads is settled.
- *Engine.* Only a stored sentex enters or leaves belief. A goal whose answer is not a
  stored sentence, such as a vector conjunction, an aggregate, `unknown` or an evaluable
  predicate, is refused `:not-watchable`.

**Why not the other ways.** An application that polls re-runs its query, and misses a
change that comes and goes between two polls. A revision landed in two commits tells a
listener of the half state. The contrast session keeps only the rule and lands the
finding and the exception as two batches:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLake CxWell) 'CxUniverse)
(def rule '(set/forwardRule (implies (swan ?x) (white_feathered ?x))))
(v/assert kb rule 'CxLake {:strength :monotonic})
(def events (atom []))
(v/watch kb '(white_feathered ?x) 'CxLake #(swap! events conj %))

;; the finding and the exception as two batches
(v/edit! kb {:add [['(genl black_swan swan) 'CxLake {:strength :monotonic}]
                   ['(black_swan Ebony) 'CxLake {:strength :monotonic}]]})
(v/edit! kb {:add [[(list 'exceptWhen '(black_swan ?x) rule) 'CxLake]]})
(mapv (fn [e] [(mapv :sentence (:believed-added e)) (mapv :sentence (:believed-removed e))])
      @events)
;=> [[[(white_feathered Ebony)] []] [[] [(white_feathered Ebony)]]]
```

The first event tells the listener that Ebony is white-feathered, and an application
acting on it acts on a belief the second commit withdraws.

**Audit.** For each conclusion an application acts on, the application holds a standing
query on it or re-reads it after each write. For each revision, check that it lands as
one batch.
