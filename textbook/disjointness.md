# Disjointness

- **Covers:** what a separation between two types says and what the engine does with
  one; why a missing `genl` is fixed before a `disjoint` is written; why a separation is
  stated at the highest level at which it is true; how to choose among `disjoint`,
  `disjoint_metatype` and `sibling_disjoint`.
- **Not here:** declarations that say the parts exhaust a whole (`covering`, `partition`,
  `separating`) → [Covers and partitions](covers.md); stating that two types overlap →
  [Overlap](overlap.md); the pairs nobody has decided, and removing a separation →
  [Unknown pairs](unknowns.md); the strength a separation is written at →
  [Strength](strength.md).
- **Assumes:** [The economy of statements](economy.md) (**strongest form**, **state it once**),
  [The parent](parent.md) (**tightest parent**), [Identity](identity.md) (**what ends a
  member**).

A separation says that two types share no instance. The KB uses separations for three
things: to catch a term filed under two incompatible kinds, to answer a denial that no
sentence states, and to tell the disjointness audit which type pairs are settled. Each
section below is one decision an author makes before writing a separation.

## What a separation commits the KB to

**Practice.** Write a separation only for two types that share no instance in any context
that sees the declaration, except a context that states the overlap by denying the
separation. Choose the pair from the kind each type names, not from the examples at hand.
Write the separation `:monotonic` when no context may deny it, and `:default` when a
fiction or a theory below may ([Strength](strength.md#catbus-principle)).

**Example.** `abstract.txt` separates animals from the made things a person lives in,
wears or sits on:

```clojure
(set/monotonic (disjoint animal building))
(set/monotonic (disjoint animal clothing))
(set/monotonic (disjoint animal furniture))
```

**What the engine concludes.** The session states a dog, and reads the denial the
separation of `animal` from `building` answers. It then states a second dog a `building`
at `:monotonic`, reads the verdict, and retracts the `building` membership.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSep CxWell) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxSep)

;; a denial no sentence states, from the separation of animal and building
(v/ask? kb '(not (building Rex)) 'CxSep)                 ;=> true
(:verdict (v/argue kb '(building Rex) 'CxSep))           ;=> :false

;; a monotonic membership against a default one
(v/assert kb '(dog Hall) 'CxSep)
(def hall (v/assert kb '(building Hall) 'CxSep {:strength :monotonic}))
(map #(v/ask? kb (list % 'Hall) 'CxSep) '[dog animal alive building])   ;=> (false false false true)
(:reason (v/why-not kb '(dog Hall) 'CxSep))              ;=> :defeated
(v/contradictions kb)                                    ;=> []
(let [r (first (v/conflicts kb {:defeats? true}))]
  [(:verdict r) (:sentence (:loser r)) (map :sentence (:winners r))])
;=> [:defeat (dog Hall) ((building Hall))]

;; retracting the monotonic membership: the dog is believed again
(v/retract! kb hall)
(map #(v/ask? kb (list % 'Hall) 'CxSep) '[dog animal alive building])   ;=> (true true true false)
```

A second session places a new type below `animal` by a `:default` edge, and states one
of its members a building:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSep CxWell) 'CxUniverse)
(v/assert kb '(genl mascot animal) 'CxSep)

;; a default edge: the separation undercuts the edge's reading, and nothing clashes
(v/assert kb '(building Tower1) 'CxSep {:strength :monotonic})
(v/assert kb '(mascot Tower1) 'CxSep)
[(v/ask? kb '(mascot Tower1) 'CxSep) (v/ask? kb '(animal Tower1) 'CxSep)]   ;=> [true false]
(:reason (v/why-not kb '(animal Tower1) 'CxSep))         ;=> :unsupported
(v/contradictions kb)                                    ;=> []

;; the denial climbs monotonic edges only
(v/assert kb '(building Tower2) 'CxSep)
(map #(v/ask? kb (list 'not (list % 'Tower2)) 'CxSep) '[animal dog mascot])   ;=> (true true false)
```

**Why.**

- *Logical.* `(disjoint A B)` entails, for every term `x`, that `(A x)` and `(B x)` are not
  both true. A separation is closed under `genl`: every subtype of `A` is disjoint from
  every subtype of `B`. The declaration says nothing about any particular term until a
  membership arrives.
- *Engine.* `(not (building Rex))` is stored nowhere. The separation answers the denial
  from the believed `(dog Rex)` and the `:monotonic` edges from `dog` up to `animal`.
- *Engine.* `assert` stores a membership that clashes with a separation, and the next
  settle places the two memberships as a nogood. The nogood over Hall's two memberships
  pairs a `:monotonic` member with a `:default` one, so the `:monotonic` member defeats the
  other ([Belief and defeat](belief-and-defeat.md#three-verdicts)). The memberships the
  `dog` membership carried go with it. Retracting the winner restores the loser and the
  memberships it carries.
  `try-assert` refuses the second membership instead of storing it (`:definitional-clash`).
- *Engine.* The nogood is placed only where the reader sees a path of `:monotonic` `genl`
  edges from each held type up to the type the separation names. Tower1's one path holds
  the `:default` edge from `mascot`, so the separation undercuts that edge's reading of the
  term instead
  ([inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md#an-edges-reading)).
  The `mascot` membership stays believed, `(animal Tower1)` is answered false, and
  `contradictions` reports nothing. The denial of Tower2 climbs only `genl` edges held at
  `:monotonic`, because a `:default` edge does not contrapose.
- *Engine.* A separation keeps the strength it is written at. It is a ground of the
  membership nogood and never a member, so the verdict weighs the two memberships alone.
  A `:default` separation answers a denial while it is believed at the reader. A
  `(not (disjoint A B))` forms a nogood with the declaration, and a `:monotonic` denial
  defeats a `:default` separation, as in the session below. A `:monotonic` separation is
  never defeated, so it stays until someone retracts it.
- *Maintenance.* A false separation costs more as the KB grows. Every term that really is
  both kinds becomes a nogood, and the settle defeats whichever membership is weaker. The
  defeated membership is a true fact the KB no longer believes.

**Why not the other ways.** Leaving a true separation unstated gives up the clash check
and the denial for every term of the two kinds, and the disjointness audit reports the
pair `:unknown`. Writing a separation the author is unsure of turns each real overlap into
a defeated membership or a dilemma. When the pair might share an instance, the question
belongs to **what ends a member** ([Identity](identity.md)) and to `orthogonal`
([Overlap](overlap.md)).

CxSocial separates `dwelling` from `clothing` at `:default`, so a fiction may deny it. The
session states one thing of both kinds in a context of its own, and one more in a context
whose `:monotonic` denial defeats the separation there. `disjoint?` takes two types and a
context, and answers whether a separation the context sees keeps the two apart:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSep CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxTale CxWell) 'CxUniverse)

;; CxSocial's default separation: a cloak that is a dwelling is a dilemma
(v/assert kb '(dwelling Cloak1) 'CxSep)
(v/assert kb '(clothing Cloak1) 'CxSep)
(map :sentence (v/contradictions kb))   ;=> ((contradicts (clothing Cloak1) (dwelling Cloak1)))

;; a monotonic denial of the separation in a tale
(v/assert kb '(not (disjoint dwelling clothing)) 'CxTale {:strength :monotonic})
(v/assert kb '(dwelling Cloak2) 'CxTale)
(v/assert kb '(clothing Cloak2) 'CxTale)
(count (v/contradictions kb))                                          ;=> 1
(map #(v/disjoint? kb 'dwelling 'clothing %) '[CxSep CxTale])          ;=> (true false)
```

The tie of two `:default` memberships stays a dilemma
([Belief and defeat](belief-and-defeat.md#a-dilemma-left-standing)). The denial in CxTale
defeats the separation at CxTale and below, so the pair there clashes with nothing.

**Audit.** For each new separation, name one term that would be a member of each side and
say why no such term can be both. `disjointness-audit` takes a context and answers the
`subsumption-status` of every pair of types the context sees. Run it from `CxWell` and
read the new pair's `:status`; a status of `:inconsistent` means the pair is also
genl-related or declared `orthogonal`.

## classify before you constrain
*Classify before you constrain: walk both types up before writing a `disjoint`*

**Practice.** Before writing a `disjoint`, walk both types up their `genl` chains. When a
true `genl` edge is missing and adding it would make the separation follow from one
already stated, add the edge and do not write the `disjoint`.

**Example.** `CxSocial.txt` places `dwelling` under `container` and states two separations
of its own:

```clojure
(set/monotonic (genl dwelling container))
(disjoint dwelling clothing)
(disjoint dwelling furniture)
```

`abstract.txt` already separates `container` from three kinds:

```clojure
(set/monotonic (disjoint container organism))
(set/monotonic (disjoint container person))
(set/monotonic (disjoint container substance))
```

The comment above `dwelling` in `CxSocial.txt` says that container's disjoints carry it
clear of organism, substance and person. The one `genl` edge separates `dwelling` from
those three kinds, and from every kind below them, with no `disjoint` naming `dwelling`.
The two `disjoint` sentences beside it name the separations that no supertype of
`dwelling` carries.

**What the engine concludes.** The session reads `dwelling`'s separations, places a new
kind under `container` by one edge, and states one separation the edge already gives. It
reads the `kb-integrity` finding for the stated separation, and then retracts the edge.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSep CxWell) 'CxUniverse)

;; dwelling is separated from three kinds by its one edge to container
(map #(v/disjoint? kb 'dwelling % 'CxSep) '[organism person substance clothing])
;=> (true true true true)

;; a new kind placed under container gets the same separations
(def edge (v/assert kb '(genl kennel container) 'CxSep {:strength :monotonic}))
(map #(v/disjoint? kb 'kennel % 'CxSep) '[organism person substance dog])
;=> (true true true true)

;; a separation over two genl-related types: try-assert refuses it
(try (v/try-assert kb '(disjoint kennel container) 'CxSep)
     (catch clojure.lang.ExceptionInfo e (select-keys (ex-data e) [:type :violation])))
;=> {:type :definitional-clash, :violation :disjoint-related}

;; a hand-written separation the edge already gives
(v/assert kb '(disjoint kennel organism) 'CxSep)
(->> (v/kb-integrity kb #{} 'CxSep {:categories #{:derivable-stated-edge}})
     :derivable-stated-edge
     (filter #(= 'CxSep (:context (:stated %))))
     (map (fn [f] [(:sentence (:stated f)) (map :sentence (:separated-by f))]))
     distinct)
;=> ([(disjoint kennel organism) ((disjoint container organism))])

;; retracting the edge: the stated copy keeps one separation, and the rest go
(v/retract! kb edge)
(map #(v/disjoint? kb 'kennel % 'CxSep) '[organism person substance dog])
;=> (true false false true)
```

<!-- figure {:term container :ctx CxSep} -->
![`dwelling` sits below `container`, whose separations from `organism`, `person` and `substance` reach it with no `disjoint` naming `dwelling`.](figures/disjointness-1.svg)

**Why.**

- *Logical.* `(genl X P)` with `(disjoint P Y)` entails `(disjoint X Y)`. The `genl` edge is
  the stronger claim: it entails the separation and also every other fact true of `P`'s
  members.
- *Engine.* The separation check walks each type's supertypes, cut to the types that some
  separation names, so a separation stated on `container` is found from `dwelling` with no
  sentence about `dwelling` or `kennel`. Every argument constraint, rule and inherited
  claim on `container` reaches `kennel` through the same edge. The hand-written `(disjoint
  kennel organism)` adds no separation, and the `:derivable-stated-edge` finding names the
  declaration that already separates the pair under `:separated-by`. `kb-integrity` lists
  each such finding twice, as two equal maps, and the session removes the copy with
  `distinct`.
- *Engine.* A `disjoint` over two types a `genl` path relates is one nogood per
  declaration at each reader. Its members are the declaration and every believed `genl`
  edge on a route between the two types. `try-assert` refuses the second-arriving sentence
  of the shape with `:violation :disjoint-related`, and `assert` stores it for the settle
  ([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#declarations-over-related-types)).
- *Maintenance.* One `genl` keeps doing the work as the KB grows: a separation added to
  `container` later reaches `dwelling` without an edit. The edge also records the reason
  for the separation. A reader who asks why a dwelling is no organism finds the answer in
  the type's placement, where a bare `disjoint` gives no reason.

**classify before you constrain** covers `genl` and the declarations like it, `disjoint`
among them. It loses to **no silent side effects**
([Revising a theory](revising.md#no-silent-side-effects)) for `arg` and the declarations
like it: an arg constraint is stated on every predicate of arity 2 and up, even where a
better classification entails it.

**Why not the other ways.** A hand-written `disjoint` for a pair the classification would
separate is a second source for one fact (**state it once**). When the classification
changes, the stated pair stays behind and asserts a separation nobody chose: after the
edge is retracted, `kennel` is still separated from `organism` and from `dog`, and from
nothing else `container` carried. The missing
`genl` also costs everything else the parent carries: the argument types, the rules and
the separations stated on the parent never reach the type. A `disjoint` written in place
of the edge treats the symptom and leaves the gap.

**Audit.** For every `disjoint`, `arg` or `genlArg` in the change, walk both terms up with
`direct-genls`. Run `kb-integrity` with `:categories #{:derivable-stated-edge}` over the
change. Each finding is a stated separation another declaration already gives; drop it, or
mark the exception of **state it once** that applies ([File layout](file-layout.md)).

## A separation at its highest level
*The separation form of **strongest form***

**Practice.** State a separation at the highest level at which it is true. When `(disjoint
A B)` holds and `A′` is a subtype of `A`, do not also state `(disjoint A′ B)`. Before
writing a separation between two narrow types, try it one level up on each side.

**Example.** `abstract.txt` separates the whole of `mechanism` from organisms and from
stuff, and the comment beside the two sentences names the kinds they reach:

```clojure
(set/monotonic (disjoint mechanism organism))
(set/monotonic (disjoint mechanism substance))
```

The comment reads "Stated once of mechanism, each reaches machine, electronic_device and
every kind below them." The same file states `(set/monotonic (disjoint biological
substance))` once of `biological`, and the comment beside it says the separation reaches
both parts of `biological` and every kind below them.

**What the engine concludes.** The session reads the separation of `machine` from `dog`
and of a new kind below `machine`, with `subsumption-status` beside `disjoint?`
([Search first](search-first.md)). It reads the pair where the climb stops, and then
retracts the shipped declaration.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSep CxWell) 'CxUniverse)

;; one separation of mechanism reaches every kind below it, on both sides
[(v/disjoint? kb 'machine 'dog 'CxSep) (v/subsumption-status kb 'machine 'dog 'CxSep)]
;=> [true :disjoint]
(v/assert kb '(genl drone machine) 'CxSep {:strength :monotonic})
(map #(v/disjoint? kb 'drone % 'CxSep) '[dog organism bird])           ;=> (true true true)

;; the climb stops at a pair that shares an instance
(v/subsumption-status kb 'food 'body_part 'CxSep)                       ;=> :orthogonal
(v/assert kb '(food LegOfLamb1) 'CxSep)
(v/assert kb '(body_part LegOfLamb1) 'CxSep)
(v/contradictions kb)                                                    ;=> []

;; retracting the one declaration releases every pair below it
(v/retract! kb (v/handle-of kb '(disjoint mechanism organism) 'CxUniverse))
(map #(v/subsumption-status kb % 'dog 'CxSep) '[machine drone])        ;=> (:unknown :unknown)
```

**Why.**

- *Logical.* `(disjoint A B)` entails `(disjoint A′ B)` for every subtype `A′` of `A`. The
  weaker sentence stays derivable, so stating the stronger one loses nothing.
- *Engine.* The engine reads one declaration per separation and holds no sentence per
  separated pair. `drone` was separated from three kinds by its one edge, and retracting
  the declaration released `machine` and `drone` from `dog` at once.
- *Maintenance.* A kind added below `mechanism` is separated from `organism` the moment its
  `genl` edge arrives. A separation stated at the leaves reaches only the leaves written
  so far, and each new kind needs a new line that someone has to remember.

**Why not the other ways.** A separation stated lower than its true level needs one
sentence per pair of subtypes, misses every subtype added later, and repeats itself:
`kb-integrity`'s `:derivable-stated-edge` reports each lower copy. A separation stated
higher than its true level separates a pair that shares an instance. `abstract.txt`
states `(orthogonal food body_part)` for that reason: a leg of lamb is food and a body
part, and the session's leg of lamb clashes with nothing. A separation of `food` from
`body_part`, or from any supertype of `body_part`, would make every such membership a
nogood. The highest *true* level is the target, and
each step up needs its own check for a shared instance.

**Audit.** For every line, ask whether a more specific true fact entails it, and for every
`disjoint`, ask whether the pair one level up on either side is still disjoint. Read the
parent pairs with `subsumption-status` from the vantage the separation is stated for. A
parent pair reading `:orthogonal` stops the climb on that side.

## Choosing the separation form

**Practice.** Use `disjoint` for one pair. Use `disjoint_metatype` when a family of types
is pairwise disjoint by the same criterion and each member is classified into the family
by a membership. Use `sibling_disjoint` when every type placed below a parent is to be
separated from every other one that is not its own `genl` or spec. When the separated types
also exhaust a whole, use a cover ([Covers and partitions](covers.md)).

**Example.** `abstract.txt` separates the states of matter through one metatype:

```clojure
(set/monotonic (disjoint_metatype stuff_type_by_state_of_matter))
(stuff_type_by_state_of_matter gas)
(stuff_type_by_state_of_matter liquid)
(stuff_type_by_state_of_matter plasma)
(stuff_type_by_state_of_matter solid)
```

`organism.txt` separates every two species with `(set/monotonic (disjoint_metatype
folk_species))`, and its header comment says that `folk_species` separates every two
species, so no organism is a cat and a dog.

**What the engine concludes.** `metatype-members` takes a disjoint metatype and answers
its member types. The session adds a fifth state of matter by one membership, states one
sample of it, and then retracts the membership.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSep CxWell) 'CxUniverse)
(set (v/metatype-members kb 'stuff_type_by_state_of_matter))           ;=> #{gas liquid plasma solid}

;; one membership separates a new state from the other four
(def m (v/assert kb '(stuff_type_by_state_of_matter supercritical_fluid) 'CxSep))
(map #(v/disjoint? kb 'supercritical_fluid % 'CxSep) '[gas liquid plasma solid])
;=> (true true true true)

;; a default membership separates, and answers no denial
(v/assert kb '(supercritical_fluid Co2Sample) 'CxSep)
(v/ask? kb '(not (gas Co2Sample)) 'CxSep)                               ;=> false
(v/assert kb '(dog Rex) 'CxSep)
(v/ask? kb '(not (cat Rex)) 'CxSep)                                     ;=> true

;; retracting the membership releases that member's pairs and leaves the rest
(v/retract! kb m)
(map #(v/disjoint? kb 'supercritical_fluid % 'CxSep) '[gas liquid plasma solid])
;=> (false false false false)
(v/disjoint? kb 'gas 'liquid 'CxSep)                                    ;=> true
```

**Why.**

- *Logical.* A disjoint metatype says that any two of its members share no instance. Four
  members carry six pairs, and the five vertebrate classes `organism.txt` separates
  through `vertebrate_class` carry ten.
- *Engine.* The members of a disjoint metatype are recorded and consulted when the
  separation check runs. No `(disjoint …)` sentex is written per pair. Retracting the
  metatype mark releases every pair, and retracting one membership released
  `supercritical_fluid`'s four pairs and left `gas` and `liquid` separated. A membership
  stated before or after the mark produces the same separation.
- *Engine.* A metatype membership is an ordinary fact. A separation through a member
  answers a denial only when both memberships hold at `:monotonic`, as the `folk_species`
  memberships in `organism.txt` do. The session's membership is `:default`, so
  `Co2Sample` is not denied `gas`, while Rex is denied `cat`.
- *Maintenance.* A new state of matter needs one membership, and the separation from the
  other four follows. With `disjoint` per pair, the same addition needs four new sentences.

**Why not the other ways.** A list of `disjoint` sentences over a family states one
criterion many times, and a member added later is separated from only the members someone
remembered to pair it with.

`sibling_disjoint` records only the mark on the parent and reads the parent's spec
closure. The session needs no shipped vocabulary, so it opens a bare KB.
`disjointness-audit` counts the pairs by status under `:by-status`. The change places a
fourth type below the parent:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(sibling_disjoint instrument) 'CxBand)
(doseq [t '[drum flute]]
  (v/assert kb (list 'genl t 'instrument) 'CxBand))
(v/assert kb '(genl kettle_drum drum) 'CxBand)

;; siblings are separated, and a type is not separated from its own genl
(map #(apply v/disjoint? kb (conj % 'CxBand)) '[[drum flute] [kettle_drum drum] [kettle_drum flute]])
;=> (true false true)
(:by-status (v/disjointness-audit kb 'CxBand))   ;=> {:disjoint 2, :genl 2, :spec 2}

;; a type placed below the parent later is separated from every sibling
(v/assert kb '(genl harp instrument) 'CxBand)
(map #(v/disjoint? kb 'harp % 'CxBand) '[drum flute kettle_drum])  ;=> (true true true)
(:by-status (v/disjointness-audit kb 'CxBand))   ;=> {:disjoint 5, :genl 3, :spec 2}
```

A type below the parent later is separated from its siblings once its `genl` edge is
believed, and `kettle_drum` is not separated from `drum`, its own `genl`. The count of
`:disjoint` pairs rose from 2 to 5 with one edge. `sibling_disjoint` on a parent whose
specs are not all separated by one criterion separates two specs that share an instance,
and the mark says nothing about which specs it was meant for.

**Audit.** For each family of three or more types separated pair by pair, ask whether one
criterion separates all of them. If it does, replace the pairs with a disjoint metatype and
its memberships, and confirm with `disjointness-audit` that the count of `:disjoint` pairs
did not fall.
