# The parent

- **Covers:** choosing a type's parent as the tightest true one; finding it by walking down
  from a known parent; and keeping the direct specs of `thing` few and broad.
- **Not here:** relating the new type to its siblings → [Siblings and intersections](siblings.md); the
  separations a parent's position decides → [Disjointness](disjointness.md); a cover that
  installs a parent edge → [Covers and partitions](covers.md).
- **Assumes:** [The definitional block](definitional-block.md), [The differentia](differentia.md).

A type's `genl` edges place it in the closure, and the closure decides what the engine
does with the type: which rules fire on its members, which separations reach it, and which
argument declarations it satisfies. The parent is therefore the edge that carries most of
a type's meaning, and every edge above it follows from it. Part III places a new type: its
parent, its relation to its siblings, and the identity conditions that decide whether it
can share an instance with another kind.

## tightest parent

*Choose the tightest true parent*

**genlPrinciple:** strongest form · **specPrinciple:** walk down, broad under thing

**Practice.** Choose the closest existing parent, not a broad one that happens to be true.
If nothing closer exists and the type settles on a broad parent, say so in the type's
comment or in a `;;` note beside the edge, and name the parent it is waiting for. The KB
has no marker for a provisional edge, so the note is the record.

**Example.** abstract.txt places `hollow` under `spatiotemporal` and `mechanism` under
`tangible`, and each comment says why the parent is not one level lower:

```clojure
(set/monotonic (genl hollow spatiotemporal))
(set/monotonic (genl mechanism tangible))
```

`hollow`'s comment ends "Spatiotemporal rather than tangible, since a cave is a space in
rock and is made of nothing." `mechanism`'s comment ends "Most mechanisms are made, but
not all: a juvenile Issus planthopper grows interlocking gears on its hind legs." Each
names the counterexample that rules out the spec below the chosen parent.

**What the engine concludes.** The session mints `cavity` and places it as `hollow` is
placed, under `spatiotemporal`. It states a cave a `cavity` and `intangible`. The
change moves `cavity` directly under `thing`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxPar CxWell) 'CxUniverse)
(defn statuses []
  (map #(v/subsumption-status kb 'cavity % 'CxPar) '[aspatial atemporal tangible]))
(v/assert kb '(unary_predicate cavity) 'CxPar)
(v/assert kb '(genl cavity spatiotemporal) 'CxPar {:strength :monotonic})
(v/assert kb '(cavity Cave1) 'CxPar)
(v/assert kb '(intangible Cave1) 'CxPar)
(statuses)                                              ;=> (:disjoint :disjoint :unknown)
(:level (v/escalate kb '(spatial Cave1) 'CxPar))        ;=> 4
(v/ask? kb '(not (aspatial Cave1)) 'CxPar)              ;=> true
(v/contradictions kb 'CxPar)                            ;=> []

;; placed directly under thing
(v/retract! kb (v/handle-of kb '(genl cavity spatiotemporal) 'CxPar))
(v/assert kb '(genl cavity thing) 'CxPar {:strength :monotonic})
(statuses)                                              ;=> (:unknown :unknown :unknown)
(v/ask? kb '(spatial Cave1) 'CxPar)                     ;=> false
```

**Why.**

- *Logical.* Every supertype of the tightest parent is a supertype of the type, so the
  tightest true edge entails every looser one. A looser edge entails less: it leaves out
  the properties of the parents between, and each of those is a true claim the KB does not
  hold.
- *Engine.* The `genl` closure carries every supertype of the parent to the type's
  members: the cave is `spatial` at level 4, the `genl` walk
  ([Asking the KB](asking.md#the-level-that-answers)). A separation declared on a parent
  reaches every type below it, so core.txt's partitions of `thing` separate `cavity` from
  `aspatial` and `atemporal`, and the cave is denied `aspatial`. `tangible` reads
  `:unknown`: the parent neither requires nor forbids mass, so the cave's stated
  `intangible` meets no clash.
- *Engine.* A type placed too high misses the rules and the separations of the parents it
  was not placed under. Under `thing`, `cavity` is separated from nothing, and the cave is
  no longer `spatial`. A rule on a parent fires on every member of every type below it,
  so the same edge decides which rules reach the cave.
- *Maintenance.* A tight parent is where a later reviewer looks for the type. A broad one
  makes the type an outlier among the specs of a broad node, where nobody compares it with
  its real siblings.

**Why not the other ways.** A broad parent chosen because it is safely true trades every
rule and separation of the parents in between for the certainty of the one edge, as the
`:unknown` pairs above show. A parent chosen one level too low, for the typical member,
breaks on the counterexample the comment should have named. Under `tangible`, the cave's
membership in `cavity` clashes with its statement that it is `intangible`:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxPar CxWell) 'CxUniverse)
(v/assert kb '(unary_predicate cavity) 'CxPar)
(v/assert kb '(genl cavity tangible) 'CxPar {:strength :monotonic})
(v/assert kb '(cavity Cave1) 'CxPar)
(v/assert kb '(intangible Cave1) 'CxPar)
(map :sentence (v/contradictions kb 'CxPar))
;=> ((contradicts (cavity Cave1) (intangible Cave1)))
```

**Audit.** For each new type, run **walk down** from its stated parent, and check that the
comment or a note names the counterexample that rules out each direct spec of the parent.
`min-genls` answers the type's position from below after the change: a stated parent that
`min-genls` leaves out has a tighter parent beside it, and the stated edge restates the
closure (**state it once**, [The economy of statements](economy.md)).

## walk down

*Walk down from the current parent to tighten a `genl`*

**genlPrinciple:** tightest parent

**Practice.** Start at the type's current parent and read that parent's direct specs from
the KB. For each, ask whether every member of the type is a member of that spec, in the
real world. If one passes, the type moves under it, and the walk recurses from there. Stop
when no direct spec passes. Query the direct specs from the KB rather than recalling them.

**Example.** The walk for `hollow` starts at `thing`. Every hollow thing has a location in
the physical space of our universe and in time, so the walk passes `spatial`, then
`physical`, and reaches `spatiotemporal`, which core.txt places below `physical` and
`temporal`:

```clojure
(set/monotonic (genl physical spatial))
(set/monotonic (genl spatiotemporal physical))
(set/monotonic (genl spatiotemporal temporal))
(set/monotonic (genl tangible spatiotemporal))
```

The next direct spec is `tangible`, and a cave fails it: the walk stops at
`spatiotemporal`. The KB answers each step:

```clojure
(v/direct-specs kb 'spatiotemporal 'CxUniverse)
(v/direct-genls kb 'hollow 'CxUniverse)
(v/min-genls kb 'hollow 'CxUniverse)
```

**What the engine concludes.** The session reads each step of the walk, and the
direct specs of `tangible`, the spec the cave fails. The change gives `cavity` a second
stated parent that the first already entails. This chapter introduces three reads:
`direct-specs` and `direct-genls` answer one `genl` step down and up, and `min-genls`
answers the direct parents no other parent stands between.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxPar CxWell) 'CxUniverse)
(v/direct-specs kb 'spatial 'CxPar)                     ;=> #{person physical spatial_event}
(v/direct-specs kb 'physical 'CxPar)                    ;=> #{spatiotemporal}
(v/direct-specs kb 'spatiotemporal 'CxPar)              ;=> #{hollow spatial_event tangible}
(v/direct-specs kb 'tangible 'CxPar)
;=> #{biological food formation made mechanism natural substance}
(v/direct-genls kb 'hollow 'CxPar)                      ;=> #{causal spatiotemporal}

;; a second stated parent, which the first entails
(v/assert kb '(unary_predicate cavity) 'CxPar)
(v/assert kb '(genl cavity spatiotemporal) 'CxPar {:strength :monotonic})
(v/assert kb '(genl cavity physical) 'CxPar {:strength :monotonic})
(v/direct-genls kb 'cavity 'CxPar)                      ;=> #{physical spatiotemporal}
(v/min-genls kb 'cavity 'CxPar)                         ;=> #{spatiotemporal}
```

<!-- figure {:page :closure :term cavity :ctx CxPar} -->
![Every supertype of `cavity`, `physical` included, lies above `spatiotemporal`.](figures/parent-1.svg)

**Why.**

- *Logical.* The question at each step is a universal claim about the type's members: every
  member of the type is a member of the spec. The counterexample that fails a step is a
  real member outside the spec, and it is the case the comment records.
- *Engine.* `direct-specs` and `direct-genls` read one `genl` edge in the closure, from
  the context given, whatever installed the edge: a stated `genl`, or a `covering`,
  `separating` or `partition` that names the type as a part. `made`, `natural` and
  `formation` are direct specs of `tangible` though no `(genl … tangible)` sentence names
  them: abstract.txt's `(partition tangible made natural)` and
  `(separating tangible formation biological)` install the edges. A text search of the
  files misses them.
- *Engine.* `min-genls` reads every believed edge and drops a direct parent that another
  direct parent sits below. `physical` is above `spatiotemporal`, so `min-genls` leaves it
  out, and the stated edge to `physical` restates the closure.
- *Maintenance.* The specs of a node change as the KB grows. A walk run from memory finds
  the specs of an older KB, and a walk run from the KB finds the current ones.

**Why not the other ways.** Choosing the parent by searching for a term with a similar
name finds a term with a similar name, not the tightest true parent. Choosing it by
walking up from a typical member finds the typical member's types, which include
properties the atypical members lack.

**Audit.** The change records the walk for each new type: each direct spec tried and the
counterexample that failed it. A reviewer reruns `direct-specs` on the stated parent and
checks that each spec in the answer appears in the record.

## broad under thing

*Place few types directly under `thing`, and only broad ones*

**genlPrinciple:** tightest parent

**Practice.** Very few types should be direct specs of `thing`, and those should be very
broad. A narrow type directly under `thing` usually means a missing intermediate parent,
and the missing parent also hides separations the type would inherit. Tighten it with
**walk down**. Every unary predicate is a type, whether or not a `genl` path reaches
`thing`. A type with no such path inherits no separation and no rule stated on `thing`'s
parts, so each new type is given a path to `thing`.

**Example.** core.txt divides `thing` by four partitions, each along one axis:

```clojure
(set/monotonic (partition thing tangible intangible))
(set/monotonic (partition thing spatial aspatial))
(set/monotonic (partition thing temporal atemporal))
(set/monotonic (partition thing causal acausal))
```

| axis | parts | the note in core.txt |
|---|---|---|
| mass | `tangible`, `intangible` | "A thing has mass or it does not" |
| location in some space | `spatial`, `aspatial` | "A thing either has a location in some space or is aspatial" |
| location in time | `temporal`, `atemporal` | "and is either in time or atemporal" |
| ability to be a cause | `causal`, `acausal` | "A thing either can be a cause or cannot, and a cause is in time" |

The parts cross: a region of space is `intangible` and `spatial`, and a number is `aspatial`
and `atemporal`. core.txt also states `(genl situation causal)`: every situation, an
event included, can be a cause, so every situation is in the causal part. Below the axes,
core.txt partitions `temporal` once more, into `uninterrupted` and `intermittent`:

```clojure
(set/monotonic (partition temporal uninterrupted intermittent))
```

A new type is placed under one part on each axis it decides, as `hollow` is under
`spatiotemporal`, and so below `spatial` and `temporal`.

**What the engine concludes.** The session reads the direct specs of `thing`, then
mints `melody` with an arity class, places it under `thing`, separated from `tangible`,
and states one individual known a `thing` and denied `tangible`. The change states the
edge the cover forces.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxPar CxWell) 'CxUniverse)
(defn audit []
  (select-keys (v/kb-integrity kb #{'melody} 'CxPar {:categories #{:not-under-thing :implicit-genl}})
               [:status :not-under-thing :implicit-genl]))
(v/direct-specs kb 'thing 'CxPar)
;=> #{acausal aspatial atemporal causal intangible reify spatial tangible temporal}

(v/assert kb '(unary_predicate melody) 'CxPar)
(v/assert kb '(genl melody thing) 'CxPar {:strength :monotonic})
(v/assert kb '(disjoint melody tangible) 'CxPar {:strength :monotonic})
(audit)
;=> {:status :gap,
;    :implicit-genl [{:term melody, :genl intangible,
;                     :cover [(partition thing intangible tangible)],
;                     :disjoint-from [{:part tangible, :grounds [(disjoint melody tangible)]}]}]}
(v/subsumption-status kb 'melody 'aspatial 'CxPar)      ;=> :unknown

;; the cover inference on an individual
(v/assert kb '(thing Echo1) 'CxPar)
(v/assert kb '(not (tangible Echo1)) 'CxPar)
(v/ask? kb '(intangible Echo1) 'CxPar)                  ;=> true

;; the edge the cover forces
(v/assert kb '(genl melody intangible) 'CxPar {:strength :monotonic})
(audit)                                                 ;=> {:status :audited}
```

<!-- figure {:term melody :ctx CxPar} -->
![`melody` sits below `intangible` and is disjoint from `tangible`, the other part of the partition of `thing` by mass.](figures/parent-2.svg)

**Why.**

- *Logical.* A direct spec of `thing` claims nothing except that its members exist. Each
  partition part claims one fact about every member, and a type under a part inherits the
  fact.
- *Engine.* `thing`'s direct specs are the eight parts of core.txt's four partitions,
  and `reify`. A member of `reify` is what a term of the KB denotes. The note in core.txt
  gives the reason for its placement: "A term of the KB can denote a thing of any type, so
  no type below thing holds of every member of reify". A partition records the separation
  and the coverage both. The separation makes the two parts of each axis disjoint, and the
  disjointness reaches every type below each part, so a type under `tangible` is separated
  from every type under `intangible` with no declaration of its own. A type placed directly
  under `thing` inherits no separation, so `melody`'s pair with `aspatial` reads
  `:unknown`.
- *Engine.* The coverage is what the cover inference reads
  ([Covers and partitions](covers.md#partition-over-disjoint)): an individual known a
  `thing` and denied `tangible` is concluded `intangible`. The same argument holds of a
  type, and the engine does not apply it: no rule or closure derives the edge.
  `kb-integrity` reports the edge as `:implicit-genl`, with the cover that forces it and
  the declaration that separates the type from the other part. The author states the edge
  as a workaround while that absence holds, and the finding clears.
- *Maintenance.* A short list of broad direct specs of `thing` makes the top of the
  hierarchy readable as a set of axes. A long list of narrow ones is a list of types whose
  placement nobody finished.

**Why not the other ways.** A narrow type under `thing` is true, since every member of a
type is a `thing`, and that edge entails nothing else about its members. A type left with no
parent at all is outside the closure: rules on `thing`'s parts never reach it, and the
audits that read the closure cannot place it.

**Audit.**

- `kb-integrity` over the new types reports `:not-under-thing` for a type declared
  `unary_predicate` with no `genl` path to `thing`, read from the audit context
  ([The definitional block](definitional-block.md#no-naked-terms)). The pass reads
  only the candidate set it is given.
- `kb-integrity` reports `:implicit-genl` for an edge a cover forces: a type under the
  whole that is separated from every part but one belongs under the remaining part. core.txt
  states one such edge with the reason beside it: "The partition of thing into tangible and
  intangible does not derive a genl edge from the disjointness, so the edge is stated."

  ```clojure
  (set/monotonic (genl situation intangible))
  ```

- `kb-quality`'s `:taxonomy` reading counts the type names with any `genl` edge
  (`:edged`) and the ones that reach the root (`:rooted`); `:islands` is the difference,
  the types whose edges lead into a disconnected part of the hierarchy. `kb-integrity` with
  `:categories #{:taxonomy-island}` names each such type with the root it fails to reach.
- `direct-specs` on `thing` lists its direct specs, and each new entry in the list needs a
  reason it is as broad as the four axes.
