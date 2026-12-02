# Covers and partitions

- **Covers:** the three part-list declarations `covering`, `separating` and `partition`,
  the higher-order `partitionedByType`, when a set of `disjoint` sentences is a partition
  in disguise, and what the engine concludes from a cover.
- **Not here:** a single separated pair and the metatype forms → [Disjointness](disjointness.md);
  overlapping types → [Overlap](overlap.md); a stated `not` and negation as failure →
  [Negation](negation.md).
- **Assumes:** [The economy of statements](economy.md) (**strongest form**, **state it once**),
  [Disjointness](disjointness.md).

A whole and a named list of parts support two independent claims. The parts can exhaust
the whole, so every member of the whole is a member of some part. The parts can be
pairwise disjoint, so no member of the whole is in two parts. Three spellings make the
claims:

| | the parts exhaust the whole | no two parts share an instance |
|---|---|---|
| `(covering W A B …)` | yes | no claim |
| `(separating W A B …)` | no claim | yes |
| `(partition W A B …)` | yes | yes |

All three take a whole followed by two or more distinct parts, and the part list is
unordered: `(commutativeInArgAndRest covering 2)` makes a list written in another order
the same sentex.

## partition over disjoint
*State a `partition` over a `disjoint` wherever one type covers the pair*

**Practice.** For every `(disjoint A B)`, look for a type `C` whose members are exactly
the members of `A` and `B`, together with any other pairwise-disjoint siblings. When the
parts cover `C`, state `(partition C A B …)` and drop the `disjoint` sentences the
partition implies.

**Example.** `organism.txt` divides `animal` by backbone, and the comment above the
sentence names both claims:

```clojure
(set/monotonic (partition animal vertebrate invertebrate))
```

The comment reads "Every animal has a backbone or lacks one. The partition installs both
genl edges to animal." `abstract.txt` divides `tangible` by origin the same way, and its
comment says "A tangible denied made is concluded natural.":

```clojure
(partition tangible made natural)
```

The same comment says why the partition is written `:default`: "a beaver's dam is listed
under made, and a context that classes it natural excepts the partition."

**What the engine concludes.** The session states a tangible denied `made`, and reads the
part the cover concludes, its handle and the level that answers it
([Asking the KB](asking.md#the-level-that-answers)). The change states a second tangible
denied both parts.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCov CxWell) 'CxUniverse)

;; a tangible denied made is concluded natural, at the read
(v/assert kb '(tangible Dam1) 'CxCov)
(v/assert kb '(not (made Dam1)) 'CxCov)
(v/ask? kb '(natural Dam1) 'CxCov)                       ;=> true
(v/handle-of kb '(natural Dam1) 'CxCov)                  ;=> nil
(:level (v/escalate kb '(natural Dam1) 'CxCov))          ;=> 6

;; a tangible denied both parts is a contradiction of kind :cover
(v/assert kb '(tangible Rock2) 'CxCov)
(v/assert kb '(not (made Rock2)) 'CxCov)
(v/assert kb '(not (natural Rock2)) 'CxCov)
(map (juxt :sentence :kind) (v/contradictions kb))
;=> ([(contradicts (not (made Rock2)) (not (natural Rock2)) (tangible Rock2)) :cover])
```

**Why.**

- *Logical.* `(partition C A B)` entails `(disjoint A B)`, `(genl A C)`, `(genl B C)` and
  the coverage claim that every `C` is an `A` or a `B`. The `disjoint` alone entails none
  of the other three. The partition is the stronger form (**strongest form**).
- *Engine.* The coverage half licenses a conclusion. With `(partition tangible made
  natural)`, the believed `(tangible Dam1)` and `(not (made Dam1))` prove `(natural
  Dam1)` at level 6, and no handle stores it. `CoveringProver` answers that goal with one
  bounded subquery per premise and no enumeration of a part's extent. Denying every part
  of a cover for a member of the whole is a contradiction of kind `:cover`, stored and
  placed as a nogood in every arrival order. A denial of a supertype of a part denies the part, and a separation's denial
  rules a part out as a stated denial does.
- *Engine.* The separation half is recorded the way a disjoint metatype's members are: no
  `(disjoint …)` sentex is written per pair, and retracting the partition releases every
  pair at once.
- *Maintenance.* The partition states the two `genl` edges, so the file holds one sentence
  where the weaker form needs three. A reader who asks what an animal can be gets the
  answer from one line.

**Why not the other ways.** A `disjoint` between two parts of a covered whole states half
of what is true, so the KB cannot conclude the remaining part from a denied one. The
session states the separation and the two edges a partition would install, in a bare KB,
and reads the `:disjoint-could-be-partition` finding. The change states the coverage:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(genl boat craft) 'CxCraft)
(v/assert kb '(genl aircraft craft) 'CxCraft)
(v/assert kb '(disjoint boat aircraft) 'CxCraft)
(v/assert kb '(craft Ark) 'CxCraft)
(v/assert kb '(not (boat Ark)) 'CxCraft)

;; the separation alone concludes nothing from a denied part
(v/ask? kb '(aircraft Ark) 'CxCraft)                     ;=> false
(defn could-be-partition []
  (map (juxt :basis :suggest)
       (:disjoint-could-be-partition
        (v/kb-integrity kb #{} 'CxCraft {:categories #{:disjoint-could-be-partition}}))))
(could-be-partition)                                     ;=> ([:sole-specs (partition craft aircraft boat)])

;; with the coverage stated, the separation and the cover divide craft
(v/assert kb '(covering craft boat aircraft) 'CxCraft)
(v/ask? kb '(aircraft Ark) 'CxCraft)                     ;=> true
(could-be-partition)                                     ;=> ([:covering (partition craft aircraft boat)])
```

With the separation alone, the finding's `:basis :sole-specs` says the pair are `craft`'s
only direct specs. With the coverage stated, `:basis :covering` says the stated cover and
the separation already make the suggested partition. A
`covering` beside a `separating` over the same part list is a partition logically, and
`core.txt`'s comment on `partition` notes that no rule concludes a `partition` from the
two. The KB answers `(covering W A B)` and `(separating W A B)` from a stated `(partition
W A B)`, through `partition`'s two `genl` edges, but not the converse.

**Audit.** Run `kb-integrity` with `:categories #{:disjoint-could-be-partition}`. A
finding with `:basis :covering` names a cover whose parts the separations already divide,
and the suggested partition is then entailed. A finding with `:basis :sole-specs` names a
parent whose only direct specs are the pair, and coverage is then a guess the author
confirms by asking whether the parent has a member in neither part. The finding never
suggests a parent a visible `partition` already divides into the pair.

## Covering, separating or partition

**Practice.** Decide the two claims one at a time. Ask whether every member of the whole
belongs to some part; ask whether any member belongs to two. Write `partition` when both
hold, `covering` when only the first does, and `separating` when only the second does.

**Example.** `organism.txt` separates animals from plants without claiming that every
organism is one of the two:

```clojure
(set/monotonic (separating organism animal plant))
```

A mushroom is an organism and neither an animal nor a plant, so a partition of `organism`
into the two would be false. The comment on `plant_class` in the same file records the
same decision for the folk classes of plant: "Not a partition of plant, since a fern or a
moss is none of the three."

**What the engine concludes.** The session reads the shipped `separating` with a
mushroom, and then states a `covering` of `craft`. `covers-of` takes a whole and answers
its believed covers in every context, each as its kind and its sorted part list.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCov CxWell) 'CxUniverse)

;; separating: no coverage, so a mushroom denied animal is not concluded a plant
(v/assert kb '(organism Mushroom1) 'CxCov)
(v/assert kb '(not (animal Mushroom1)) 'CxCov)
(map #(v/ask? kb % 'CxCov) '[(plant Mushroom1) (not (plant Mushroom1))])   ;=> (false false)
(v/assert kb '(not (plant Mushroom1)) 'CxCov)
(v/contradictions kb)                                    ;=> []

;; covering: coverage, and no separation
(v/assert kb '(covering craft boat aircraft) 'CxCov)
(v/covers-of kb 'craft)                                  ;=> #{[:covering [aircraft boat]]}
(v/disjoint? kb 'boat 'aircraft 'CxCov)                  ;=> false
(v/assert kb '(boat Seaplane1) 'CxCov)
(v/assert kb '(aircraft Seaplane1) 'CxCov)
(v/contradictions kb)                                    ;=> []
(v/assert kb '(craft Ark) 'CxCov)
(v/assert kb '(not (boat Ark)) 'CxCov)
(v/ask? kb '(aircraft Ark) 'CxCov)                       ;=> true
```

<!-- figure {:term craft :ctx CxCov} -->
![The box around `aircraft` and `boat` marks them as a `covering` of `craft`, and no `disjoint` edge joins them.](figures/covers-1.svg)

**Why.**

- *Logical.* `separating` claims the separation and nothing about coverage, so an
  instance of the whole that belongs to no part violates nothing. `covering` claims the
  coverage and lets two parts overlap.
- *Engine.* Only a declaration that claims coverage, `covering` or `partition`, reaches
  `CoveringProver` and the `:cover` refutation. A `separating` declaration proves no
  membership and no set of denials falsifies it, so the mushroom denied both parts
  clashes with nothing. A bare `covering` records no separation, so `disjoint?` answers
  false for two of its parts, and `Seaplane1` is a boat and an aircraft with no clash.
- *Engine.* Each of the three installs a `genl` edge from each part to the whole,
  supported by the declaring sentex and carrying its context. The edges therefore leave
  with the declaration when it is retracted.

**Why not the other ways.** A `partition` over a whole that has members outside the parts
makes the coverage inference conclude a false membership. A `partition` over parts that
overlap places a nogood on every member of two parts. `separating` and `covering` exist so
an author states exactly the claim that is true and no more.

**Audit.** For each new part list, name a member of the whole that is in no part, or
state that none exists; name a member that is in two parts, or state that none exists. The
two answers pick the spelling.

## A cover states the edges it rests on

**Practice.** Do not write `(genl Part Whole)` beside a cover that names the part. Where a
file states the edge anyway, an `(acknowledgedFinding :derivable-stated-edge (genl Part
Whole) "reason")` record says which exception of **state it once** applies
([The vocabulary change](vocab-pr.md#acknowledged-findings)).

**Example.** The header of `organism.txt` says that `(separating organism animal plant)`
states both `genl` edges and the separation, so no `(genl plant organism)` or `(disjoint
animal plant)` sentence is written beside it. The same comment notes that `core.txt` also
stores `(genl animal organism)` as a sentence.

**What the engine concludes.** The session states a partition and one of its edges by
hand, in a bare KB, and reads the `:derivable-stated-edge` finding. The change records an
`acknowledgedFinding` for the edge.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(partition craft boat aircraft) 'CxCraft)
(v/assert kb '(genl boat craft) 'CxCraft)
(defn stated-edges []
  (map (fn [f] [(:sentence (:stated f)) (map :sentence (:also-stated-by f)) (:acknowledged f)])
       (:derivable-stated-edge
        (v/kb-integrity kb #{} 'CxCraft {:categories #{:derivable-stated-edge}}))))

;; the edge the partition installs, stated by hand as well
(stated-edges)                       ;=> ([(genl boat craft) ((partition craft boat aircraft)) nil])

;; the record names the exception the edge is kept under
(v/assert kb '(acknowledgedFinding :derivable-stated-edge (Quote (genl boat craft))
                                   "kept for the browser")
          'CxCraft)
(stated-edges)
;=> ([(genl boat craft) ((partition craft boat aircraft)) "kept for the browser"])
```

**Why.**

- *Engine.* Every reader that asks which edges a sentex put into the `genl` closure reads
  one edge per part for a cover, so a rule on the whole fires on a fact about a part with
  no edge stated by hand. The cover's edges do not depend on the order the cover and the
  facts about its parts arrive in
  ([Truth, not provability](truth-not-provability.md#order-independence)).
- *Engine.* `kb-integrity` reads the record and reports the finding with `:acknowledged`
  set to its reason, so the finding stays visible with the decision beside it.
- *Maintenance.* A separately stated edge outlives the cover: when the cover is retracted,
  the stated edge stays and asserts a placement nobody chose
  ([The economy of statements](economy.md#state-it-once) shows the retraction). The
  record tells the next reviewer the edge was kept on purpose.

**Why not the other ways.** `wff` refuses a cover that states nothing or cannot hold:
fewer than two parts, a repeated part, an individual in any position, a part equal to the
whole, and a part the closure already places above the whole. Each is refused as
`:not-well-formed`. A part disjoint from its whole is stored, and the settle places the
cover and the `disjoint` as a two-member nogood whose verdict is read by strength
([Belief and defeat](belief-and-defeat.md#three-verdicts),
[nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#declarations-over-related-types)).
The session writes each refused cover, and then a `:monotonic` separation of a part from
its whole beside a `:default` partition:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(genl craft vessel) 'CxCraft)
(defn refusal [s]
  (try (v/assert kb s 'CxCraft) :stored
       (catch clojure.lang.ExceptionInfo e (:type (ex-data e)))))

;; covers that state nothing or cannot hold
(map refusal '[(partition craft boat)
               (partition craft boat boat)
               (partition craft craft boat)
               (partition craft Ark boat)
               (partition craft vessel boat)])
;=> (:not-well-formed :not-well-formed :not-well-formed :not-well-formed :not-well-formed)

;; a part separated from its whole: the monotonic separation defeats the default partition
(v/assert kb '(partition craft boat aircraft) 'CxCraft2)
(v/assert kb '(disjoint aircraft craft) 'CxCraft2 {:strength :monotonic})
(let [r (first (v/conflicts kb {:defeats? true}))]
  [(:verdict r) (:sentence (:loser r)) (map :sentence (:winners r))])
;=> [:defeat (partition craft boat aircraft) ((disjoint aircraft craft))]
(v/ask? kb '(genl boat craft) 'CxCraft2)                 ;=> false
```

The defeated partition takes its edges with it, so `boat` is not under `craft` in
CxCraft2.

**Audit.** Run `kb-integrity` with `:categories #{:derivable-stated-edge}`. A stated
`genl` that a cover also installs is reported with `:also-stated-by` naming the cover, and
with `:acknowledged` when a record names its exception. A finding with no `:acknowledged`
is an edge to drop or to acknowledge.

## partitionedByType

**Practice.** When the parts of a partition are exactly the members of a classifier
metatype, state `(partitionedByType Whole Classifier)` and the classifier's memberships.
The engine draws two of the declaration's three halves, and has no inference for the
coverage half ([#171](https://github.com/vaelii/vaelii/issues/171)). While that absence holds, also state the plain `partition` over the
whole and the classifier's members, with a `;;` note naming the absence.

**Example.** `abstract.txt` classifies tangibles by origin:

```clojure
(metatype origin_type)
(origin_type made)
(origin_type natural)
(partitionedByType tangible origin_type)
```

`(partition tangible made natural)` stands in the same file. `core.txt` divides `thing`
by spatiality the same way, with `(partitionedByType thing spatiality_type)` beside
`(set/monotonic (partition thing spatial aspatial))`.

**What the engine concludes.** The session states a classifier of its own, with two
members and a `partitionedByType`, and reads what the two rules in `core.txt` conclude.
The change states the plain `partition` beside it.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCov CxWell) 'CxUniverse)
(v/assert kb '(metatype propulsion_type) 'CxCov)
(v/assert kb '(propulsion_type sail_craft) 'CxCov)
(v/assert kb '(propulsion_type motor_craft) 'CxCov)
(v/assert kb '(partitionedByType craft propulsion_type) 'CxCov)

;; the two rules place the members and separate them
(map #(v/ask? kb (list 'genl % 'craft) 'CxCov) '[sail_craft motor_craft])   ;=> (true true)
(v/ask? kb '(disjoint_metatype propulsion_type) 'CxCov)  ;=> true
(v/disjoint? kb 'sail_craft 'motor_craft 'CxCov)         ;=> true

;; no rule draws the coverage half
(v/assert kb '(craft Ark) 'CxCov)
(v/assert kb '(not (sail_craft Ark)) 'CxCov)
(v/ask? kb '(motor_craft Ark) 'CxCov)                    ;=> false

;; the plain partition beside it carries the coverage
(v/assert kb '(partition craft sail_craft motor_craft) 'CxCov)
(v/ask? kb '(motor_craft Ark) 'CxCov)                    ;=> true
```

**Why.**

- *Logical.* `(partitionedByType W M)` says each member of `M` is a subtype of `W`, no two
  members share an instance, and every instance of `W` is an instance of some member. The
  classifier names the criterion, so a reader sees why the parts divide the whole.
- *Engine.* `core.txt` reads the declaration with two rules. A generator places each
  member of the classifier under the whole, and skips a `thing` whole, since every type is
  under `thing` already. A forward rule concludes `(disjoint_metatype Classifier)`, so the
  separation is the metatype's recorded clique. The engine has no inference for the
  coverage half, so `Ark` denied `sail_craft` is not concluded `motor_craft` until the
  plain `partition` is stated. A KB rule cannot state that half: its parts are the
  classifier's current members, not an argument list, so the coverage inference has to
  read the member set itself. `core.txt`'s `implementationNote` on `partitionedByType`
  records the absence and links [#171](https://github.com/vaelii/vaelii/issues/171).
- *Maintenance.* The classifier gives the criterion a name that other declarations can
  use. `abstract.txt` states seven `typeOrthogonal` facts over `origin_type`
  ([Overlap](overlap.md)), each of which reaches both `made` and `natural`.

**Why not the other ways.** A bare `partition` states the division without naming its
criterion, and a classifier with no `partitionedByType` states the criterion without the
division.

**Audit.** For each `partitionedByType`, confirm a plain `partition` over the same whole
and the classifier's members is stated beside it, with a `;;` note naming the absence of
the coverage inference ([#171](https://github.com/vaelii/vaelii/issues/171)).

## The coverage a type inherits

**Practice.** When a type under a covered whole is disjoint from every part but one, state
its `genl` edge to the remaining part. The stated edge is a workaround while the engine
applies no cover to a type.

**Example.** `kb-integrity`'s `:implicit-genl` category finds such a type
([The parent](parent.md#broad-under-thing)). A seaplane hull
placed under `craft`, with `craft` divided into `boat` and `aircraft` and the hull
separated from `boat`, is an aircraft in each of its members. The chapter writes the
three sentences:

```clojure composed
(partition craft boat aircraft)
(genl seaplane_hull craft)
(disjoint seaplane_hull boat)
```

**What the engine concludes.** The session states the three sentences, a member of the
hull type, and a forward rule on `aircraft`. It reads the member's membership and the
rule's conclusion. The change states the edge the `:implicit-genl` finding names.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCov CxWell) 'CxUniverse)
(v/assert kb '(partition craft boat aircraft) 'CxCov)
(v/assert kb '(genl seaplane_hull craft) 'CxCov)
(v/assert kb '(disjoint seaplane_hull boat) 'CxCov)
(v/assert-rule kb '[(aircraft ?x)] '(needsAirspace ?x Sky) 'CxCov {:direction :forward})
(v/assert kb '(seaplane_hull Hull1) 'CxCov)

;; the cover concludes the individual an aircraft, and the type stays outside aircraft
(v/ask? kb '(aircraft Hull1) 'CxCov)                     ;=> true
(v/ask? kb '(needsAirspace Hull1 Sky) 'CxCov)            ;=> false
(v/subsumption-status kb 'seaplane_hull 'aircraft 'CxCov)   ;=> :unknown

;; the stated edge
(v/assert kb '(genl seaplane_hull aircraft) 'CxCov)
(v/ask? kb '(needsAirspace Hull1 Sky) 'CxCov)            ;=> true
(v/subsumption-status kb 'seaplane_hull 'aircraft 'CxCov)   ;=> :genl
```

<!-- figure {:term craft :ctx CxCov} -->
![The box around `aircraft` and `boat` marks them as a `partition` of `craft`, and the stated edge places `seaplane_hull` below `aircraft`.](figures/covers-2.svg)

**Why.**

- *Logical.* The coverage argument holds of a type as of an individual: every instance of
  the type is an instance of the whole, none is in the excluded parts, so all are in the
  remaining part.
- *Engine.* The engine applies no cover to a type, so the `genl` closure does not hold
  the edge. `CoveringProver` answers `(aircraft Hull1)` at the read. The forward rule on
  `aircraft` matches stored memberships of `aircraft` and of its specs, and `Hull1`'s
  membership is neither until the edge is stated. Without the stated
  edge, the type's members miss every forward rule and argument constraint on the
  remaining part, and `subsumption-status` answers `:unknown` for the pair.

**Why not the other ways.** A rule concluding the remaining part for each member reaches
the individuals the rule fires on and leaves the type outside the remaining part in the
hierarchy, where the disjointness audit and every subsumption read look.

**Audit.** Run `kb-integrity` with the new types as candidates, and state the edge each
`:implicit-genl` finding names ([The parent](parent.md#broad-under-thing)).
