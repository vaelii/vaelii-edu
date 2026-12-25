# Contexts

- **Covers:** where a sentence goes: `CxUniverse` and the upper files, the middle theories
  one per file, `CxWell`, `CxRealWorld` and fiction; wiring a context with `genlCx`;
  hiding a sentex below a context with `except`; lifting a predicate's facts with
  `decontextualized_predicate`.
- **Not here:** the strength a sentence is stated at → [Strength](strength.md); the
  layout inside one file → [File layout](file-layout.md); contexts named by a function →
  [context-nat.md](https://github.com/vaelii/vaelii/blob/main/docs/context-nat.md); where
  a defeat is placed → [Belief and defeat](belief-and-defeat.md#the-vantage).
- **Assumes:** [Representation over code over prose](representation.md), [The kind of term](kind-of-term.md) (a context is
  spelled `Cx` followed by CapitalCamelCase), [Asking the KB](asking.md#a-context-of-the-sessions-own).

Part VI adds the two choices every stated sentence carries beside its content. This
chapter places a sentence in a context, [Strength](strength.md) sets the strength it is
stated at, and [Default or enumerate](default-or-enumerate.md) chooses between a default
rule and a list of facts.

Every sentex holds in exactly one context. A context sees its own sentences and every
sentence in its `genlCx` ancestor set, and nothing else: facts, rules, taxonomy edges and
the definitional checks all read from that set. Every context but `CxUniverse` and the
three query contexts has `CxUniverse` in its ancestor set with no stored edge
([contexts.md](https://github.com/vaelii/vaelii/blob/main/docs/contexts.md#cxuniverse-is-the-implicit-root)).
A query context, such as `CxEverything`, names a way of reading rather than a place, and
`assert` refuses one. Choosing the context is therefore choosing which readers a sentence
reaches.

## The shipped topology

**Practice.** Put definitional vocabulary, the terms and the claims that hold in every
theory, in an upper file. Put a theory, a set of rules and relations one domain shares, in
a middle file of its own. Put individuals and contingent facts in a context below `CxWell`.

**Example.** Each middle file wires itself in with its first two sentences. `CxBiology.txt`
opens:

```clojure
(genlCx CxBiology CxUniverse)
(genlCx CxWell CxBiology)
```

The first edge adds nothing to what `CxBiology` sees, since every context sees
`CxUniverse`. The second edge makes every context below `CxWell` read the theory.

The shipped files give this layout:

| context | holds | sees |
|---|---|---|
| `CxUniverse` | every file under `resources/kb/upper/` | nothing |
| a middle theory | one file under `resources/kb/middle/` | `CxUniverse` |
| `CxWell` | no content of its own | the seven middle theories that name it |
| `CxRealWorld` | the real world's own restatements | `CxWell` |

Two middle files are opt-in theories and state no `(genlCx CxWell …)` edge: `CxTra.txt`
(computing, perception and narrow relationship vocabulary, which sees `CxSocial` as well as
`CxUniverse`) and `CxNormalPhysicalConditions.txt` (which sees `CxRealWorld`). A context reads an opt-in
theory only by placing itself under it.

**What the engine concludes.** This chapter introduces two reads. `context-up` returns the
set of contexts a context sees, itself included, and `sees?` answers whether one context
sees another. The session reads the shipped layout, places two data contexts below
`CxWell`, and then places one of them under the opt-in theory of room-temperature states.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/context-up kb 'CxWell)
;=> #{CxUniverse CxWell CxAnatomy CxBiology CxChange CxKinship CxMereology CxSize CxSocial}
(v/context-up kb 'CxBiology)                            ;=> #{CxUniverse CxBiology}
(v/sees? kb 'CxWell 'CxNormalPhysicalConditions)        ;=> false

;; two data contexts below CxWell
(v/assert kb '(genlCx CxFarm CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxZoo CxWell) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxFarm)
(v/assert kb '(metal_stuff Lump) 'CxFarm)
(v/ask? kb '(mortal Rex) 'CxFarm)                       ;=> true
(v/ask? kb '(dog Rex) 'CxZoo)                           ;=> false
(v/ask? kb '(mortal Rex) 'CxBiology)                    ;=> false
(v/ask? kb '(solid Lump) 'CxFarm)                       ;=> false

;; one change: the farm opts into the room-temperature theory
(v/assert kb '(genlCx CxFarm CxNormalPhysicalConditions) 'CxUniverse)
(v/ask? kb '(solid Lump) 'CxFarm)                       ;=> true
(v/sees? kb 'CxFarm 'CxRealWorld)                       ;=> true
```

<!-- figure {:term CxWell} -->
![`CxWell` sits below seven middle theories, and `CxRealWorld` and the session's `CxZoo` sit below `CxWell`.](figures/contexts-1.svg)

**Why.**

- *Engine.* The upper files load into `CxUniverse` as one batch, and every context sees
  it, a context no `genlCx` edge names included. `CxUniverse` is in every set
  `context-up` returns, so a type, a separation or an argument declaration stated there
  constrains every context.
- *Engine.* A middle theory sees `CxUniverse` and no other middle theory, as the set for
  `CxBiology` shows. A term defined in one theory and extended from another is invisible
  where it is extended. An edge placing a type under a parent the stating context cannot
  see leaves the type unable to reach `thing` from there, and every `arg` constraint
  written there then convicts nothing. A term two middle theories extend therefore belongs
  in `CxUniverse`.
- *Engine.* A theory's rule concludes for a data context's facts at the data context,
  which sees both ([Asking the KB](asking.md#a-context-of-the-sessions-own)). The theory
  does not see the data context, so `CxBiology` answers nothing about `Rex`, and the
  sibling `CxZoo` answers nothing either.
- *Engine.* `CxWell` does not see `CxNormalPhysicalConditions`, so the metal rule there
  concludes no state for `Lump` until the farm places itself under the theory. The theory
  sees `CxRealWorld`, so the edge also puts `CxRealWorld` in the farm's ancestor set.
- *Engine.* Sync locks the premises of `CxUniverse` and of each shipped middle context
  about the engine's own terms to what the shipped files produce. A premise an author
  writes into one of those contexts naming only shipped terms is retracted at the next
  sync, and a shipped premise held at another strength is restated at the shipped one.
  `assert` does not refuse such a premise, so nothing at the write reports the loss.
- *Maintenance.* The topology is data. A new file under `resources/kb/middle/` adds a
  context with no code change, and its own `genlCx` edges say where it sits.

**Why not the other ways.** A theory written into `CxUniverse` reaches every context,
including the ones that hold a different theory of the same domain. A fact written into a
middle theory reaches every data context below `CxWell`, so the theory stops being a
theory and becomes a dataset every reader inherits:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(doseq [cx '[CxFarm CxZoo CxStory]]
  (v/assert kb (list 'genlCx cx 'CxWell) 'CxUniverse))
(v/assert kb '(dog Max) 'CxBiology)
(map #(v/ask? kb '(dog Max) %) '[CxFarm CxZoo CxStory]) ;=> (true true true)
```

**Audit.** For each new sentence, name the context and the readers that need it. Run
`(v/context-up kb 'CxMy)` for a new context to read its ancestor set, and confirm with
`sees?` that the context stating a term it extends is in that set.

## Adding a context of your own

**Practice.** Write an author's vocabulary into a context of the author's own. Wire it as a
theory with one edge, `(genlCx CxWell CxMy)`, so every data context below `CxWell` reads
it. The context sees `CxUniverse` with no edge. Add an edge to a shipped theory only when
the vocabulary builds on that theory's terms.

**Example.** A theory sees `CxUniverse` and is seen by `CxWell`, as each shipped middle file
does. `CxTra.txt` shows the other pattern, a theory that also sees the theory its
vocabulary builds on, since its relationship terms specialize `CxSocial`'s relations.

```clojure
(genlCx CxTra CxSocial)
```

**What the engine concludes.** The session states a theory of hounds in `CxHounds`, wires
it below `CxWell` with an edge stated in `CxHounds`, and reads a data context. It then
retracts the edge.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWell CxHounds) 'CxHounds)
(v/assert kb '(genl sighthound dog) 'CxHounds {:strength :monotonic})
(v/context-up kb 'CxHounds)                             ;=> #{CxUniverse CxHounds}
(v/ask? kb '(genlCx CxWell CxHounds) 'CxUniverse)       ;=> true

(v/assert kb '(genlCx CxKennel CxWell) 'CxUniverse)
(v/assert kb '(sighthound Rex) 'CxKennel)
[(v/ask? kb '(dog Rex) 'CxKennel) (v/ask? kb '(mortal Rex) 'CxKennel)]
;=> [true true]

;; an edge above CxUniverse, and an edge that closes a cycle
(defn refusal [s]
  (try (v/assert kb s 'CxUniverse) :stored
       (catch clojure.lang.ExceptionInfo e (:type (ex-data e)))))
(refusal '(genlCx CxUniverse CxHounds))                 ;=> :not-well-formed
(refusal '(genlCx CxHounds CxKennel))                   ;=> :not-well-formed

;; one change: without the edge, the kennel reads the theory no more
(v/retract! kb (v/handle-of kb '(genlCx CxWell CxHounds) 'CxHounds))
[(v/ask? kb '(dog Rex) 'CxKennel) (v/ask? kb '(sighthound Rex) 'CxKennel)]
;=> [false true]
```

**Why.**

- *Engine.* `genlCx` is forced-monotonic ([Strength](strength.md#the-forced-monotonic-set)
  defines the set) and is stored in `CxUniverse` whichever context
  states it (`core.txt` declares `(forced_decontextualized_predicate genlCx)`). The edge
  written in `CxHounds` therefore answers from `CxUniverse`, and `handle-of` at
  `CxHounds` finds the record there.
- *Engine.* `wff` refuses `(genlCx CxUniverse CxMy)` with `:not-well-formed`, since no
  context sits above `CxUniverse`. A cycle is refused at assert with the same `:type`, so
  the context hierarchy is a partial order: `CxKennel` already sees `CxHounds`.
- *Engine.* The theory's `genl` edge reaches the kennel through the `CxWell` edge alone.
  Retracting that edge leaves `(sighthound Rex)` stored and believed in the kennel, and
  withdraws every answer read through the theory.
- *Engine.* Sync reads `CxUniverse` and the shipped middle contexts and no other context
  ([above](#the-shipped-topology)), so a context of the author's own holds what the author
  states across restarts and upgrades.
- *Maintenance.* A narrow extension placed under its base theory reaches only the contexts
  that opt in, and leaves every other reader of the base theory unchanged.

**Why not the other ways.** A context with no `genlCx` edge sees itself and `CxUniverse`
and no middle theory, and no other context reads it. A premise written into `CxUniverse`
or a shipped middle context instead is lost at the next sync, as the shipped topology's
last bullet states.

**Audit.** For each new context, state which shipped context it sees and which contexts see
it, and confirm the edges are in the context's own file.

## The real world and fiction

**Practice.** Place a context for an invented setting as a sibling of `CxRealWorld` under
`CxWell`, never below `CxRealWorld`. Restate in `CxRealWorld`, at `:monotonic`, a claim
that holds of the real world and that a fiction may break. In the fiction, deny the
`CxUniverse` claim `:monotonic` to state what the setting breaks.

**Example.** `CxRealWorld.txt`:

```clojure
(genlCx CxRealWorld CxWell)
(set/monotonic (disjoint animal vehicle))
(set/monotonic (disjoint agent vehicle))
```

The Catbus is an animal, and an animal is an agent, so the fiction denies both
separations: `(disjoint animal vehicle)` and `(disjoint agent vehicle)`.

Its header reads "A context representing an invented setting is a sibling under CxWell
instead of a context under CxRealWorld, so an exception a fiction states never reaches what
holds of the real world." `catbus_test` places a fiction context with
`(genlCx CxTotoro CxWell)`.

**What the engine concludes.** The session places `CxTotoro` beside `CxRealWorld`, states
the denial and a term that is a cat and a vehicle, and reads both contexts. It then places
the fiction below `CxRealWorld` as well. The shipped KB has no `bus` type, so the session
states the vehicle membership directly.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxTotoro CxWell) 'CxUniverse)
(v/sees? kb 'CxTotoro 'CxRealWorld)                     ;=> false
(v/assert kb '(not (disjoint animal vehicle)) 'CxTotoro {:strength :monotonic})
(v/assert kb '(not (disjoint agent vehicle)) 'CxTotoro {:strength :monotonic})
(v/assert kb '(cat Catbus) 'CxTotoro {:strength :monotonic})
(v/assert kb '(vehicle Catbus) 'CxTotoro {:strength :monotonic})

;; the fiction holds the overlap, and the real world keeps its separations
[(v/ask? kb '(cat Catbus) 'CxTotoro) (v/ask? kb '(vehicle Catbus) 'CxTotoro)]
;=> [true true]
(v/ask? kb '(disjoint animal vehicle) 'CxTotoro)        ;=> false
(v/ask? kb '(disjoint animal vehicle) 'CxRealWorld)     ;=> true
(v/ask? kb '(disjoint agent vehicle) 'CxRealWorld)      ;=> true
(v/ask? kb '(cat Catbus) 'CxRealWorld)                  ;=> false
[(v/contradictions kb) (v/conflicts kb)]                ;=> [[] []]

;; one change: the fiction placed below CxRealWorld as well
(v/assert kb '(genlCx CxTotoro CxRealWorld) 'CxUniverse)
(v/ask? kb '(disjoint animal vehicle) 'CxTotoro)        ;=> true
(map :sentence (v/conflicts kb))
;=> ((contradicts (cat Catbus) (vehicle Catbus))
;    (contradicts (disjoint agent vehicle) (not (disjoint agent vehicle)))
;    (contradicts (disjoint animal vehicle) (not (disjoint animal vehicle))))
```

**Why.**

- *Engine.* A sentence stated in a fiction is visible at the fiction and below it. A
  sibling of `CxRealWorld` is neither, so `CxRealWorld` reads no catbus and no denial.
- *Engine.* The fiction's `:monotonic` denials defeat the `:default` `CxUniverse`
  separations at the fiction, so neither report lists the catbus. `CxRealWorld` holds its
  own `:monotonic` copies of the separations. [Strength](strength.md#catbus-principle)
  gives the strength of each sentence and the defeat in full.
- *Engine.* Below `CxRealWorld`, the fiction sees the `:monotonic` copies. Each denial
  meets a known-true contrary, and the memberships meet a known-true separation. The
  nogoods are ties of `:monotonic` members, so `conflicts` lists them and the fiction
  believes the separations again ([Belief and defeat](belief-and-defeat.md#three-verdicts)).
- *Maintenance.* `CxNormalPhysicalConditions.txt` sees `CxRealWorld`, and its header says
  this "excludes every fiction". A theory that holds only of the real world goes under
  `CxRealWorld` in the same way.

**Why not the other ways.** A fiction below `CxRealWorld` inherits every real-world
restatement, so the overlap it was written to hold becomes a hard clash, as the session's
last read shows.

**Audit.** For each fiction context `CxF`, confirm `(v/sees? kb 'CxF 'CxWell)` holds and
`(v/sees? kb 'CxF 'CxRealWorld)` does not.

## except

**Practice.** To make a sentex not hold in one context and below, state
`(except (ist Cx S))` in that context, where `S` is the sentence and `Cx` the context it is
stored in. For a sentence stored in the stating context itself, `(except S)` is enough. Do
not retract a shared sentence to remove it from one reader.

**Example.** The shipped files state no `except`. A fiction states an overlap by denying
the separation ([The real world and fiction](#the-real-world-and-fiction)), which a
`:default` separation loses. An `except` is for a sentence the fiction must not read at
all, such as a `CxUniverse` rule whose conclusions the setting does not follow, or a
`:monotonic` sentence a denial cannot defeat.

**What the engine concludes.** A story holds a dog, and a dream below the story hides the
dog. The session then retracts the `except`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStory CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDream CxStory) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxStory)
(v/assert kb '(except (ist CxStory (dog Rex))) 'CxDream)

;; hidden in the dream, with what was concluded from it
[(v/ask? kb '(dog Rex) 'CxDream) (v/ask? kb '(mortal Rex) 'CxDream)]
;=> [false false]
[(v/ask? kb '(dog Rex) 'CxStory) (v/ask? kb '(mortal Rex) 'CxStory)]
;=> [true true]

;; a reference no stored sentex answers
(try (v/assert kb '(except (ist CxStory (cat Rex))) 'CxDream)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :unresolved-reference

;; one change: retracting the except restores the dog and its conclusions
(v/retract! kb (v/handle-of kb '(except (ist CxStory (dog Rex))) 'CxDream))
[(v/ask? kb '(dog Rex) 'CxDream) (v/ask? kb '(mortal Rex) 'CxDream)]
;=> [true true]
```

**Why.**

- *Engine.* An `except` removes the sentex from reads, derivations and rules at the stating
  context and every context that sees it, and leaves the more general contexts untouched.
  The firing that concluded `(mortal Rex)` rests on the hidden sentex, so the firing is
  blocked below the `except`. Retracting the `except` re-derives what it hid, in every
  arrival order.
- *Engine.* An `except` hides a sentex at any strength, a forced-monotonic one included
  (`except_monotonic_test`). `except` is itself forced-monotonic
  ([Strength](strength.md#the-forced-monotonic-set)): no nogood takes it OUT,
  and the hidden sentex comes back when the `except` is retracted or is itself excepted.
- *Engine.* The argument of `except` is a reference. The assert entry point replaces the
  sentence with the stored sentex's `(sentexHandle H)`
  ([canonicalization.md](https://github.com/vaelii/vaelii/blob/main/docs/canonicalization.md#a-reference-to-a-stored-sentex)).
  A bare `S` names the sentex in the context the `except` is stated in. A sentence no
  stored sentex answers is refused `:unresolved-reference`. A text load retries the
  refused form ([File layout](file-layout.md#term-centric-blocks)), and
  [Reflection](reflection.md#content-not-handle) shows the reference written back out by
  an export.
- *Engine.* A `(sentexHandle H)` written directly is kept as written, and `assert` refuses
  one no stored sentex holds as `:unknown-handle`. Handles are allocated in assertion
  order, so an `except` accepted before its target existed would hide whichever sentex
  next took that number.
- *Maintenance.* The hidden sentence stays stored, and every other reader keeps it.

**Why not the other ways.** Retracting the sentence removes it from every reader. A denial
stated in the context is a contradiction with the sentence, and strength decides it
([Belief and defeat](belief-and-defeat.md#three-verdicts)). Against a `:monotonic`
separation, a known-true denial is a hard clash, and the separation stays believed. An
`except` hides the separation with no clash to report:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCastle CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxOtherCastle CxWell) 'CxUniverse)

;; an except hides the known-true separation
(v/assert kb '(except (ist CxUniverse (disjoint building vehicle))) 'CxCastle)
(v/assert kb '(building Hut) 'CxCastle)
(v/assert kb '(vehicle Hut) 'CxCastle)
[(v/contradictions kb) (v/conflicts kb)]                ;=> [[] []]

;; a denial meets it instead
(v/assert kb '(not (disjoint building vehicle)) 'CxOtherCastle {:strength :monotonic})
(v/assert kb '(building Hut) 'CxOtherCastle)
(v/assert kb '(vehicle Hut) 'CxOtherCastle)
(v/ask? kb '(disjoint building vehicle) 'CxOtherCastle) ;=> true
(map :sentence (v/conflicts kb))
;=> ((contradicts (disjoint building vehicle) (not (disjoint building vehicle))))
(map :sentence (v/contradictions kb))
;=> ((contradicts (building Hut) (vehicle Hut)))
```

<!-- figure {:page :vantage :q (disjoint building vehicle) :ctx CxWell} -->
![Every context drawn believes the `CxUniverse` separation except `CxCastle`, where the `except` hides it.](figures/contexts-2.svg)

**Audit.** For each `except`, name the context it is stated in, confirm the target is the
sentex meant, and confirm no reader that should keep the sentex sees that context.

## decontextualized_predicate

**Practice.** Declare `(decontextualized_predicate P)` for a predicate whose every fact is a
claim about the KB's vocabulary and holds for every reader. Do not declare it for a domain
relation whose facts belong to one theory or one dataset.

**Example.** `core.txt` lifts the relation marks:

```clojure
(decontextualized_predicate transitive)
(decontextualized_predicate symmetric)
(decontextualized_predicate functional)
```

`CxTra.txt` states `(set/monotonic (functional toolName))` in an opt-in theory, and the
lift makes the mark visible from every context.

**What the engine concludes.** [Relation properties](relation-properties.md#the-marks-hold-in-every-context)
shows a relation mark read from a sibling context. The session reads the shipped mark from
a context that does not see `CxTra`. It then declares `termCodeOf`, a relation that gives a
type its code in a registry, decontextualized in a schema context of its own, and states a
fact and its denial in two sibling data contexts.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWell CxCodes) 'CxUniverse)
(v/assert kb '(genlCx CxLedger CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxAtlas CxWell) 'CxUniverse)

;; the shipped lift: the mark CxTra states reaches a context that does not see CxTra
(v/sees? kb 'CxLedger 'CxTra)                           ;=> false
(v/ask? kb '(functional toolName) 'CxLedger)            ;=> true

;; before the declaration, a fact stays in its context
(v/assert kb '(termCodeOf dog Code17) 'CxLedger)
(v/ask? kb '(termCodeOf dog Code17) 'CxAtlas)           ;=> false
(v/assert kb '(decontextualized_predicate termCodeOf) 'CxCodes {:strength :monotonic})
[(v/ask? kb '(termCodeOf dog Code17) 'CxAtlas) (v/ask? kb '(termCodeOf dog Code17) 'CxUniverse)]
;=> [true true]

;; a denial in the sibling meets the fact in CxUniverse
(v/assert kb '(not (termCodeOf dog Code17)) 'CxAtlas)
(map (fn [r] (mapv :context (:sides r))) (v/contradictions kb))
;=> ([CxAtlas CxUniverse] [CxUniverse CxLedger] [CxUniverse CxUniverse])

;; one change: retracting the declaration withdraws every copy
(v/retract! kb (v/handle-of kb '(decontextualized_predicate termCodeOf) 'CxCodes))
[(v/ask? kb '(termCodeOf dog Code17) 'CxAtlas) (v/contradictions kb)]
;=> [false []]
```

**Why.**

- *Engine.* Each `(P …)` fact, asserted or concluded, is copied into `CxUniverse`,
  supported by the original and the declaration. Retracting either withdraws the copy. A
  denial `(not (P …))` is copied the same way, so a fact and its denial stated in two
  sibling contexts meet in `CxUniverse`. The session's three dilemmas pair each side with
  the other side's copy, and the two copies with each other. A denial of a permuting mark,
  such as `(not (symmetric R))`, is not copied.
- *Engine.* The mark is read globally. A declaration stated anywhere lifts every `(P …)` in
  the KB, including facts in contexts that cannot see the declaration, so one declaration
  publishes a sibling theory's extent of `P` to every reader.
- *Engine.* The target is fixed at `CxUniverse` because the definitional checks are
  context-scoped. Every context sees `CxUniverse`, so the next write meets the copy and
  the settle weighs any clash where that write is made.
- *Maintenance.* A mark that holds in every context is stated once, in whichever theory
  defines the relation.

**Why not the other ways.** An `ist` rule that copies facts into another context is refused:
a rule may not use `ist` in any position. Restating the mark in every context that needs it
repeats one claim per reader. A domain relation declared decontextualized turns each
dataset's disagreement with another into a dilemma every reader sees, as the denial in
`CxAtlas` does above.

**Audit.** For each new `decontextualized_predicate`, confirm every fact of the predicate is
true for every reader, and confirm the declaration sits in a schema context and not a data
context.
