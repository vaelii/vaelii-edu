# Identity

- **Covers:** deciding whether two kinds can share an instance by asking what ends a member
  of each; rigid and anti-rigid types; and when a kind may sit below a property.
- **Not here:** stating the separation once the answer is no →
  [Disjointness](disjointness.md); stating the overlap once the answer is yes →
  [Overlap](overlap.md); a thing that changes kind over time →
  [Change over time](change-over-time.md).
- **Assumes:** [The differentia](differentia.md), [The parent](parent.md).

Two kinds share an instance only if one thing can satisfy both kinds' conditions for
staying in existence. The question "can one thing be both?" is therefore a question about
identity: what makes a member the same member over time, and what event ends it.

## what ends a member

*Ask what ends a member of each before letting one thing be both*

**Practice.** Before stating an `orthogonal` between two kinds, or removing a `disjoint`
between them, ask what ends a member of each. An artifact survives breakage as a defective
one: a sunk ship is still a ship. Kinds whose members persist under incompatible
conditions share no instance, and a case that seems to be both is one kind plus a relation
or a classification. Being made on purpose does not change what a thing is.

**Example.** abstract.txt defines a mechanism by its construction, so a mechanism persists
while its construction does, running or not. An organism, in core.txt's comment, is
"Something alive in its own right: it is born, grows, reproduces, and (by default) dies."
The two persist under different conditions, and abstract.txt separates them with a note
saying how far the separation reaches:

```clojure
(set/monotonic (disjoint mechanism organism))
(set/monotonic (disjoint container organism))
```

A cloned sheep looks like a case of both a made thing and an organism. abstract.txt does
not make it a member of a made kind with its own identity. The file classifies tangibles by
where their form came from, with `origin_type`, and crosses that classification with
`organism`:

```clojure
(comment origin_type "A type of tangible by where its form came from: made or natural.")
(origin_type made)
(origin_type natural)
(typeOrthogonal origin_type organism)
```

The note above the block gives the witness: "A cloned sheep is a made organism and a wild
sheep a natural one." The sheep is one kind, `organism`, plus an origin, and
`mechanism`'s negative examples list it: "a cloned sheep".

Where two kinds do share instances, the `orthogonal` carries its witnesses as a comment on
the declaration itself:

```clojure
(set/monotonic (orthogonal electronic_device machine))
(comment (orthogonal electronic_device machine) "A fan-cooled desktop computer is both, a wind-up clock is a machine but not electronic, and a single-board computer is electronic but not a machine.")
```

**What the engine concludes.** The session reads the separations the example states,
then states a cloned sheep. The change states a thing both a `machine` and an `organism`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxId CxWell) 'CxUniverse)
(map #(v/subsumption-status kb % 'organism 'CxId) '[machine container made])
;=> (:disjoint :disjoint :orthogonal)
(v/assert kb '(made Dolly) 'CxId)
(v/assert kb '(sheep Dolly) 'CxId)
(v/ask? kb '(not (mechanism Dolly)) 'CxId)              ;=> true
(v/contradictions kb 'CxId)                             ;=> []

;; a thing stated both a machine and an organism
(v/assert kb '(machine Robot1) 'CxId)
(v/assert kb '(organism Robot1) 'CxId)
(map :sentence (v/contradictions kb 'CxId))
;=> ((contradicts (alive Robot1) (machine Robot1))
;    (contradicts (machine Robot1) (mortal Robot1))
;    (contradicts (machine Robot1) (organism Robot1)))
```

<!-- figure {:term mechanism :ctx CxId} -->
![The separations of `mechanism` from `organism` and `substance` reach `machine` and `electronic_device` below it.](figures/identity-1.svg)

**Why.**

- *Logical.* A thing has one set of persistence conditions. If one kind's members survive
  an event that ends the other kind's members, a thing in both kinds would both survive
  the event and not survive it, so no thing is in both. A case that seems to be both is
  one thing under one kind, and the second description is a relation it stands in or a
  classification that crosses the kind.
- *Engine.* A `disjoint` reaches every type below each side through the `genl` closure,
  so `(disjoint mechanism organism)` separates `machine`, `electronic_device` and every
  kind below them from every organism kind. The thing stated a `machine` and an
  `organism` is placed as a membership nogood instead of believed in both. CxBiology's
  default rules conclude `alive` and `mortal` of every organism, and each of those
  conclusions clashes with `machine` too. The sheep is an `organism` and `made`, which
  `typeOrthogonal` lets overlap, so the sheep meets no clash, and the separation still
  denies it `mechanism`.
- *Engine.* An `orthogonal` stated over a separated pair is placed against the
  separation as a nogood, and the `orthogonal`'s written strength decides the verdict
  ([Overlap](overlap.md#orthogonal)). An `orthogonal` is not inherited along `genl`, so
  each overlapping pair is stated
  ([Overlap](overlap.md#an-overlap-is-not-inherited)).
- *Maintenance.* An `orthogonal` banks a decision
  ([Representation over code over prose](representation.md#bank-the-decision)). With a
  witness stated, the reviewer of a later separation over the pair finds the
  counterexample in the KB.

**Why not the other ways.** Removing a `disjoint` because one case seems to be both kinds
gives up the separation for every instance of both kinds, and the case usually turns out
to be one kind plus an origin or a role. Stating an `orthogonal` from a vague sense that
the kinds overlap, without asking what ends a member of each, banks a decision nobody
weighed. Over a separated pair, such an `orthogonal` is defeated or clashes, by its
strength ([Overlap](overlap.md#orthogonal)).

**Audit.**

- Every `orthogonal` between kinds names a witness when one is known, a thing that is
  both, and says what ends it under each kind. The witness goes in a `comment` on the
  `orthogonal` sentence or in a `;;` note beside it.
- `kb-integrity`'s `:orthogonal-over-separation` pass reports a believed `orthogonal`
  that a separation over its pair contradicts ([Overlap](overlap.md#orthogonal)).
- `disjointness-audit` reports each overlapping pair with its `:witness`
  ([Unknown pairs](unknowns.md#reading-the-audit)).

## Rigid and anti-rigid types

**Practice.** For each new type, decide whether it is rigid or anti-rigid, and state the
decision as a membership in one of core.txt's three rigidity kinds:

- `time_invariant_relation` for a rigid type, which holds of a member for as long as the
  member exists: nothing stops being a mechanism while it exists;
- `time_varying_relation` for an anti-rigid type, which every member could lose and go on
  existing: a thing can stop being hollow;
- `time_agnostic_relation` for a semi-rigid type, which some members could lose and others
  could not.

Write the case that decides the kind into the comment. Where every member of a metatype
has one rigidity kind, state it once, as a `genl` from the metatype to the kind.

A rigid type whose membership does not depend on time at all is also an
`eternal_predicate`, core.txt's spec of `time_invariant_relation`: the type of a number, of
a kind of context or of a property of a relation. Where that is true, state
`eternal_predicate` in place of `time_invariant_relation` (**strongest form**). A rigid
type whose members exist in time, such as `person`, stays `time_invariant_relation`.

**Example.** abstract.txt's `electronic_device` states its rigidity kind and the case that
shows it, and `hollow` states the opposite:

```clojure
(comment electronic_device "A mechanism built around an electronic circuit: the circuit and the parts that carry it make up the whole object. An organism with an implanted circuit contains an electronic device but is not one. Defined by how it is built, not by what it does, so it is rigid: a dead phone or an unplugged board is still one.")
(set/monotonic (time_invariant_relation electronic_device))
(comment hollow "Has, at that time, an interior space that other things can occupy. A thing can stop being hollow and still exist: a box crushed flat stops being hollow, and a hand is hollow only while it is cupped. What a thing is shaped like, not what it is for, and a container is made to be hollow. Spatiotemporal rather than tangible, since a cave is a space in rock and is made of nothing.")
(set/monotonic (time_varying_relation hollow))
```

A thing that passes through two kinds in turn, as a caterpillar becomes a butterfly, is
one organism under a rigid kind, `lepidopteran`, with each stage an anti-rigid type below
it. organism.txt states the stages as `diachronicallyDisjoint`, not `disjoint`. The file
gives each its rigidity kind through its metatype: `lepidopteran` is a `folk_species`, and
`caterpillar` and `butterfly` are each a `life_stage_type`.

```clojure
(set/monotonic (genl folk_species time_invariant_relation))
(set/monotonic (genl life_stage_type time_varying_relation))
```

time.txt states the type of a context that covers a time, `time_slice_context`, as
eternal, and core.txt places `eternal_predicate` below the rigid kind:

```clojure
(set/monotonic (eternal_predicate time_slice_context))
(set/monotonic (genl eternal_predicate time_invariant_relation))
```

**What the engine concludes.** The session reads the rigidity kind of each type the
example names. It then mints `cupped_hand`, a hand while it is cupped, with no rigidity
kind. The change places `cupped_hand` under `hollow`. The helper `rigidity` lists the
rigidity kinds `ask` answers of a type.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxId CxWell) 'CxUniverse)
(defn rigidity [t]
  (filter #(v/ask? kb (list % t) 'CxId)
          '[time_invariant_relation time_varying_relation time_agnostic_relation]))
(map rigidity '[electronic_device hollow lepidopteran caterpillar])
;=> ((time_invariant_relation) (time_varying_relation) (time_invariant_relation) (time_varying_relation))
(v/assert kb '(unary_predicate cupped_hand) 'CxId)
(rigidity 'cupped_hand)                                 ;=> ()

;; placed under hollow
(v/assert kb '(genl cupped_hand hollow) 'CxId {:strength :monotonic})
(rigidity 'cupped_hand)                                 ;=> (time_varying_relation)
```

A second session states one rigid type as eternal and another as rigid only, and states a
member of each in a time slice of `CxId`:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxId CxWell) 'CxUniverse)
(v/assert kb '(eternal_predicate prime_number) 'CxId)
(v/assert kb '(time_invariant_relation odd_number) 'CxId)
(v/ask? kb '(time_invariant_relation prime_number) 'CxId)              ;=> true

;; the eternal type's fact is copied out of the slice into CxId
(v/assert kb '(ist (CxTimeFn CxId (YearFn 2026)) (prime_number Seven)) 'CxUniverse)
(v/assert kb '(ist (CxTimeFn CxId (YearFn 2026)) (odd_number Seven)) 'CxUniverse)
(map #(v/ask? kb (list % 'Seven) 'CxId) '[prime_number odd_number])  ;=> (true false)
```

**Why.**

- *Logical.* A rigid type gives its members their identity, so it decides what counts as
  the same member over time. An anti-rigid type is a phase or a role a member of some
  rigid kind passes through. A type defined by structure is rigid (**no teleology**,
  [The differentia](differentia.md)); a type defined by a shape, a state or a stage is anti-rigid.
- *Engine.* core.txt partitions `relation` into the three kinds, and its
  `(typeAllSpecified rigidity_kind relation)` requires the KB to know which kind each
  relation is. `kb-integrity` reports each relation no kind is believed of under
  `:type-specified-violations`. A membership counts when `ask` answers it, so a kind
  reached through a metatype's `genl` counts as a stated one does: `lepidopteran` and
  `caterpillar` take their kinds from `folk_species` and `life_stage_type`.
  `(transitiveInArgInverse time_varying_relation 1 genl)` gives every spec of an anti-rigid
  type the same kind, so `cupped_hand` is `time_varying_relation` once it is below
  `hollow`.
- *Engine.* A fact of an `eternal_predicate` stated in a time slice is deduced into the
  context the slice slices, so every slice of that context sees it
  ([Time](time.md)). A fact of a type that is only `time_invariant_relation` stays in its
  slice, as `odd_number`'s does above. The narrower kind therefore states more, and the
  `genl` from `eternal_predicate` keeps the rigidity kind `kb-integrity` reads.
- *Engine.* A type membership carries the time of the context it holds in, and
  `diachronicallyDisjoint` reads the times of the two memberships' contexts: the pair
  places a clash only where the times meet. A `disjoint` between two
  anti-rigid stages of one kind makes the organism that passes through both a membership
  nogood wherever one context sees both memberships
  ([Siblings](siblings.md#match-the-siblings) shows the clash), so the stages take
  `diachronicallyDisjoint`. The engine stores and answers `diachronicallyDisjoint`, and a
  membership in a slice the other does not meet places no clash. A `disjoint`
  between two rigid kinds is true at every time, so the engine's timeless check is
  correct for it.
- *Maintenance.* A stated rigidity kind with its deciding case in the comment settles
  each later question of whether a separation over the type is true.

**Why not the other ways.** Leaving rigidity unstated lets a reviewer separate an
anti-rigid type from a kind its members pass into, and the separation then makes every
member that changes a clash. Stating rigidity in the comment alone gives the engine
nothing to read: the type stays a `:type-specified-violations` finding, and a
time-varying type placed above it is no clash. A crate whose comment calls it rigid,
placed under `hollow`, is concluded `time_varying_relation` from its parent, the opposite
of what its comment says, and `conflicts` stays empty:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxId CxWell) 'CxUniverse)
(v/assert kb '(unary_predicate crate) 'CxId)
(v/assert kb '(comment crate "A box of slats. Rigid: a broken crate is still a crate.") 'CxId)
(v/assert kb '(genl crate hollow) 'CxId {:strength :monotonic})
(v/ask? kb '(time_varying_relation crate) 'CxId)        ;=> true
(v/conflicts kb)                                        ;=> []
```

[A kind may sit below a property](#a-kind-may-sit-below-a-property) states the crate's
rigidity kind and reads the clash.

**Audit.** `kb-integrity` over the change's new types reports none of them under
`:type-specified-violations`. Each new type's comment says whether a member can stop being
one and go on existing, with an example. Each separation the change states between two
types is between rigid types, or between types whose members can never pass from one to
the other.

## A kind may sit below a property

**Practice.** A kind may be placed under a property it always has. Whether a name is
spelled as a noun or as an adjective is a style hint, not a rule of the hierarchy. The
constraint is OntoClean's: an anti-rigid type cannot subsume a rigid one, because a
property a thing can stop having cannot subsume a kind a thing never stops being. State
the property's rigidity kind, so the engine checks the constraint.

**Example.** CxBiology states the warm-blooded classes by `genl` edges, and denies the
property of the cold-blooded classes by rules, with the reason in a note: "Every bird and
every mammal is warm-blooded, so each is placed under warm_blooded by a genl edge; the
three cold-blooded classes deny it by a rule, since a genl edge states no denial."

```clojure
(set/monotonic (genl bird warm_blooded))
(set/monotonic (genl mammal warm_blooded))
(set/forwardRule (implies (and (amphibian ?x)) (not (warm_blooded ?x))))
(set/forwardRule (implies (and (fish ?x)) (not (warm_blooded ?x))))
(set/forwardRule (implies (and (reptile ?x)) (not (warm_blooded ?x))))
```

life.txt states `(set/monotonic (time_invariant_relation warm_blooded))`, and `bird` and
`mammal` are time-invariant through `vertebrate_class`, so the edges place a rigid kind
below a rigid property.

**What the engine concludes.** The session states a bird and a fish and reads their
warm-bloodedness. The change mints the crate as a rigid kind and places it below `hollow`,
an anti-rigid property.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxId CxWell) 'CxUniverse)
(v/assert kb '(bird Tweety) 'CxId)
(v/assert kb '(fish Nemo) 'CxId)
(v/ask? kb '(warm_blooded Tweety) 'CxId)                ;=> true
(v/handle-of kb '(warm_blooded Tweety) 'CxId)           ;=> nil
(v/ask? kb '(not (warm_blooded Nemo)) 'CxId)            ;=> true
(some? (v/handle-of kb '(not (warm_blooded Nemo)) 'CxId))  ;=> true
(map #(v/ask? kb (list 'time_invariant_relation %) 'CxId) '[bird warm_blooded])
;=> (true true)
(v/conflicts kb)                                        ;=> []

;; a rigid kind placed below an anti-rigid property
(v/assert kb '(unary_predicate crate) 'CxId)
(v/assert kb '(time_invariant_relation crate) 'CxId {:strength :monotonic})
(v/assert kb '(genl crate hollow) 'CxId {:strength :monotonic})
(map :sentence (v/conflicts kb))
;=> ((contradicts (possibly_time_invariant_relation hollow) (time_varying_relation hollow))
;    (contradicts (time_invariant_relation crate) (time_varying_relation crate)))
```

<!-- figure {:term warm_blooded :ctx CxId} -->
![The kinds `bird` and `mammal` sit below the property `warm_blooded`, and so does every species below them.](figures/identity-2.svg)

**Why.**

- *Logical.* "Every bird is warm-blooded" is a subsumption from `bird` to `warm_blooded`,
  and nothing in it makes `warm_blooded` a kind that birds are a sort of. OntoClean allows
  a non-sortal above a sortal. A bird does not stop being warm-blooded while it is a bird,
  so the property does not change under the kind.
- *Engine.* A type is any unary predicate, and the `genl` closure reads a property and a
  kind the same way. The edges make every bird and every mammal a member of `warm_blooded`
  by the closure, with nothing stored per animal. The bird's membership has no handle,
  and `warm_blooded`'s comment in life.txt says the membership is "never asserted of any
  particular animal".
  The rules place `(not (warm_blooded ?x))` on each fish, amphibian and reptile, and each
  denial is stored. The five vertebrate classes are pairwise disjoint through
  `vertebrate_class`, so no typed animal reaches both the membership and the denial.
- *Engine.* core.txt checks OntoClean's constraint through two preservation
  declarations. `(transitiveInArg possibly_time_invariant_relation 1 genl)` carries possible
  invariance up `genl`, and `(transitiveInArgInverse time_varying_relation 1 genl)` carries
  time variance down it. The two are halves of a `:monotonic` partition of `relation`. A
  `genl` from a time-invariant type to a time-varying one is therefore placed as two
  clashes, which `conflicts` lists. Time variance reaches the crate, and possible
  invariance reaches `hollow`.
- *Maintenance.* The property is stated once per class, and a new species placed under a
  class inherits it with no further sentence.

**Why not the other ways.** Forbidding any spec below a property leaves "every bird is
warm-blooded" with only a rule to state it, and a forward rule's conclusion is a stored
membership per bird where the edge stores nothing per bird. Placing a rigid kind under an anti-rigid
property, a property its members can lose, makes the kind's members leave the property
while staying in the kind, which the edge says cannot happen.

**Audit.** For each `genl` from a kind to a property in a change, check that no member of
the kind can stop having the property while it remains a member: the property is rigid
over the kind, or the property's comment says how a member keeps it. Both ends of the edge
carry a rigidity kind, and neither `conflicts` nor `contradictions` after the change lists
a clash between two rigidity kinds of one type.
