# Space

- **Covers:** which places are objects and which are regions; `locatedIn` and
  `tangiblePartOf` beside the RCC-8 region relations; where a part is located; choosing
  a base or a derived spatial relation when knowledge is partial; cardinal and relative
  direction, and the context as a frame of reference; qualitative distance; what the
  four qualitative-constraint provers do with the stated relations, and what an author
  leaves to them.
- **Not here:** parthood as a general theory, `partType` and the kinds of part →
  [Claims about kinds](claims-about-kinds.md) and [inherit.md](https://github.com/vaelii/vaelii/blob/main/docs/inherit.md); a location
  that changes over time → [Change over time](change-over-time.md) and
  [Time](time.md); two names for one place → [Coreference](coreference.md); a measured
  length → [Quantities and units](quantities.md); the composition tables and the path-consistency
  engine → [space.md](https://github.com/vaelii/vaelii/blob/main/docs/space.md) and [qcn.md](https://github.com/vaelii/vaelii/blob/main/docs/qcn.md).
- **Assumes:** [The definitional block](definitional-block.md), [Argument types](argument-types.md),
  [Relation properties](relation-properties.md), [Contexts](contexts.md),
  [Negation](negation.md).

`space.txt` ships fifty spatial predicates in four calculi. RCC-8 topology says whether
two regions touch, overlap or nest, and cardinal direction says which way one lies on the
map. Relative direction says which way one lies from a point of view, and qualitative
distance says how far apart two lie, in classes. Each calculus is a set of base relations
of which exactly one holds of any two things, plus derived relations that each name a
disjunction of base ones. A registered prover reads the stated relations of its calculus
into one constraint network per context, tightens the network by composition, and
answers a goal by entailment. Beside the calculi, `abstract.txt` ships `locatedIn` and
`tangiblePartOf` for physical objects. This chapter says which of these an author
states, and in what form.

## objects in locatedIn, regions in RCC-8
*Place objects with `locatedIn`, and relate regions with RCC-8*

**Practice.** Decide for each place term whether it has mass. A building, a box, a car
or a cave wall has mass: it is `tangible`, and an object inside it is stated with
`locatedIn`. A parish, a parking zone, a square of a board or the area a fence encloses
has no mass: it is a region, and it is related to other places with the four calculi
only. Declare a region of the world `spatiotemporal` and `intangible`; declare a region
of an abstract space `spatial`.

**Example.** `abstract.txt` types both positions of `locatedIn` tangible, and
`space.txt` types every position of the calculi at `spatial`:

```clojure
(arg locatedIn 1 tangible)
(arg locatedIn 2 tangible)
(arg partOfRegion 1 spatial)
(arg partOfRegion 2 spatial)
```

A composed declaration of a region of the world, and of a region of an abstract plane:

```clojure composed
(spatiotemporal TmpParish)
(intangible TmpParish)
(spatial TmpSquareA1)
(atemporal TmpSquareA1)
```

**What the engine concludes.** This chapter introduces four reasoners that `add-reasoner`
registers, one per calculus: `:rcc8`, `:cardinal`, `:relative` and `:distance`. The
session registers `:rcc8`, declares two regions of the world and states a cup in a box. It
reads the regions' types with `describe` ([Search first](search-first.md)), asks which
relation answers for each pair, and writes a region as a container. The RCC8 relation's
argument declaration entails `(spatial Parish1)`. The KB already believes
`(spatiotemporal Parish1)`, which is more specific, so pruning withholds the minted
record and `describe`'s `:types` answers the two stored types. The one change writes a
region declared only `spatial` as a container.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :rcc8))
(v/assert kb '(genlCx CxSpace CxWell) 'CxUniverse)
(doseq [s '[(spatiotemporal Parish1) (intangible Parish1)
            (spatiotemporal County1) (intangible County1)
            (nonTangentialProperPart Parish1 County1)
            (locatedIn Cup1 Box1)]]
  (v/assert kb s 'CxSpace))
(set (:types (v/describe kb 'Parish1 'CxSpace)))         ;=> #{intangible spatiotemporal}
[(v/ask? kb '(partOfRegion Parish1 County1) 'CxSpace)
 (v/ask? kb '(locatedIn Parish1 County1) 'CxSpace)]       ;=> [true false]
[(v/ask? kb '(tangible Box1) 'CxSpace)
 (v/ask? kb '(partOfRegion Cup1 Box1) 'CxSpace)]          ;=> [true false]

;; a region declared intangible, written as a container
(try (v/try-assert kb '(locatedIn Cup1 Parish1) 'CxSpace)
     (catch clojure.lang.ExceptionInfo e (select-keys (ex-data e) [:type :violation])))
;=> {:type :definitional-clash, :violation :arg-type}

;; a region declared only spatial, written as a container
(v/assert kb '(spatial Square1) 'CxSpace)
(v/assert kb '(locatedIn Cup1 Square1) 'CxSpace)
[(v/ask? kb '(tangible Square1) 'CxSpace) (v/contradictions kb)] ;=> [true []]
```

**Why.**

- *Logical.* `core.txt` cuts `thing` into `tangible` and `intangible` with a monotonic
  partition, and states `(orthogonal intangible spatial)`: a region has a location and no
  mass. `tangible` is below `spatiotemporal`, so every object is `spatial` and can stand
  in an RCC-8, direction or distance relation as a region can.
- *Engine.* Under the entailing reading, `(arg locatedIn 2 tangible)` derives `(tangible
  X)` for every `X` written in the second position ([Argument types](argument-types.md)),
  so the box is `tangible` with no fact stating it. A region declared `intangible` and
  written there clashes with the derived type, and `try-assert` refuses the write. A
  region declared only `spatial` is made `tangible`, and no read reports it.
- *Engine.* The shipped KB states no rule between `locatedIn` and any RCC-8 predicate,
  so the parish answers `partOfRegion` and no `locatedIn`, and the cup the reverse. The
  comment on `locatedIn` names the division: "a region is the spatial calculi's
  business, and partOfRegion is the relation to reach for there."
- *Maintenance.* `locatedIn` says one object sits within another. A cup in a box sits
  within the box whether the box's extent is read as its cardboard alone or as the
  cardboard and the hollow. An RCC-8 relation between the two needs that reading fixed,
  so a rule from `locatedIn` to `nonTangentialProperPart` would fix one reading for every
  container in the KB.

**Why not the other ways.** A region used as a container in `locatedIn` acquires mass in
the KB, and every rule over `tangible` then applies to it. An object related only by
RCC-8 answers no `locatedIn` question, and its parts receive no location from
`CxMereology`. A region related by a new containment predicate of its own repeats what
`partOfRegion` already states and what the RCC-8 prover already composes.

**Audit.** For each new place term, `describe` it and confirm it holds `tangible` or
`intangible` and not both. For each `locatedIn` fact naming a region, `try-assert` it; a
`:definitional-clash` marks a region written as a container.

## A part is where its whole is

**Practice.** State the location of a whole and the parthood of its parts, and let
`CxMereology` carry the location to the parts. Make the context the facts sit in see
`CxMereology`; CxWell sees it. Do not state the location of each part, and do not write a
second join rule.

**Example.** `CxMereology.txt` states the join as a forward rule, and records the
declaration that kb-integrity suggests in its place, with the reason it is not stated:

```clojure
(genlCx CxMereology CxUniverse)
(genlCx CxWell CxMereology)
(set/forwardRule (implies (and (tangiblePartOf ?part ?whole) (locatedIn ?whole ?place))
                          (locatedIn ?part ?place)))
(acknowledgedFinding :rule-macro (Quote (transitiveInArgInverse locatedIn 1 tangiblePartOf))
                     "An open locatedIn query reads the stored conclusions; the declaration answers no goal open at the part.")
```

The test world states a whole's location and two parthood steps below it:

```clojure
(tangiblePartOf Engine1 Car1)
(tangiblePartOf Piston1 Engine1)
(locatedIn Car1 Garage1)
```

**What the engine concludes.** The session states the test world's facts in a context of
its own under CxWell, with the garage inside a house, and asks where the piston is and
what the garage holds. The one change retracts the engine's parthood edge.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSpace CxWell) 'CxUniverse)
(doseq [s '[(tangiblePartOf Engine1 Car1) (tangiblePartOf Piston1 Engine1)
            (locatedIn Car1 Garage1) (locatedIn Garage1 House1)]]
  (v/assert kb s 'CxSpace))
(set (v/ask kb '(locatedIn Piston1 ?w) 'CxSpace))  ;=> #{{?w Garage1} {?w House1}}
(set (v/ask kb '(locatedIn ?x Garage1) 'CxSpace))  ;=> #{{?x Car1} {?x Engine1} {?x Piston1}}

;; the engine is no longer part of the car
(v/retract! kb (v/handle-of kb '(tangiblePartOf Engine1 Car1) 'CxSpace))
(set (v/ask kb '(locatedIn ?x Garage1) 'CxSpace))  ;=> #{{?x Car1}}
(v/ask kb '(locatedIn Piston1 ?w) 'CxSpace)        ;=> ()
```

**Why.**

- *Logical.* A part of a car parked in a garage is in the garage. The rule concludes
  `(locatedIn A P)` from `(tangiblePartOf A W)` and `(locatedIn W P)`.
- *Engine.* The rule stores one conclusion per part per place, each resting on the
  parthood edge and the location fact it joined. Retracting the `tangiblePartOf` edge
  withdraws the conclusion. A stored conclusion answers a goal open at either position
  (`ontology_rules_test/a-part-is-located-and-owned-where-its-whole-is-for-an-open-query`).
- *Engine.* `locatedIn` is declared `transitive`, so the piston is also located in the
  house that holds the garage.
- *Engine.* The rule names `tangiblePartOf` and nothing else. `partOfRegion` sits below
  `partOf`, not below `tangiblePartOf`, so a region inside a region carries no
  `locatedIn` claim. A context that does not see `CxMereology` carries no location to
  any part.
- *Engine.* kb-integrity's `:rule-macro` check suggests `(transitiveInArgInverse locatedIn
  1 tangiblePartOf)` for the rule. The `acknowledgedFinding` moves the suggestion to the
  `:rule-macro-review` bucket with its reason beside it, so the sweep shows it and
  reports no gap.
- *Maintenance.* A car moved to another garage moves every part with one retraction and
  one assertion.

**Why not the other ways.** A location stated for each part is one sentence per part per
place, and each one goes stale when the whole moves. The `transitiveInArgInverse`
declaration stores nothing and answers a goal bound at the part at query time. It leaves
a goal open at the part to the fact and rule provers, because enumerating it reads the
whole relation, so a question about what a garage holds misses every part. In a context
that does not see `CxMereology`, the declaration alone answers the wheel's location and
not the barn's contents:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxBarn CxUniverse) 'CxUniverse)
(doseq [s '[(transitiveInArgInverse locatedIn 1 tangiblePartOf)
            (tangiblePartOf Wheel1 Cart1) (locatedIn Cart1 Barn1)]]
  (v/assert kb s 'CxBarn))
(v/ask? kb '(locatedIn Wheel1 Barn1) 'CxBarn)       ;=> true
(v/handle-of kb '(locatedIn Wheel1 Barn1) 'CxBarn)  ;=> nil
(v/ask kb '(locatedIn ?x Barn1) 'CxBarn)            ;=> ({?x Cart1})
```

A second
join rule over the same two predicates states the join twice and gives each conclusion a
second justification (**state it once**, [The economy of statements](economy.md)).

**Audit.** From the context the change targets, `ask?` `(locatedIn P Place)` for one part
`P` two steps below a located whole, and confirm that `query` of `(locatedIn ?x Place)`
returns `P`. `kb-integrity` lists the suggestion for the CxMereology rule under
`:rule-macro-review` and in no gap category.

## Partial knowledge of a pair

*The case of **the known disjunction** ([Time](time.md)) for regions*

**Practice.** When one base relation is known, state it. When only a disjunction is known,
state the derived relation that names the disjunction, and never a base relation picked
from it. When two partial facts about one pair are known, state both. When a relation is
known not to hold, state its negation.

**Example.** `space.txt` declares the derived relations beside the base ones, and links
the region relations to generic parthood:

```clojure
(set/monotonic (reflexive partOfRegion))
(genl partOfRegion permanentPartOf)
(set/monotonic (irreflexive properPartOfRegion))
(genl properPartOfRegion properPartOf)
```

The comment on `northwardOf` says what a derived relation commits to: "Derived, so it is
entailed by any of the three and asserts none of them." Two composed single-axis facts
about one pair:

```clojure composed
(northwardOf TmpMill TmpVillage)
(eastwardOf TmpMill TmpVillage)
```

**What the engine concludes.** The session reads the pair's relations with
`possible-relations` ([Time](time.md#the-known-disjunction)) after each of the two facts,
then states a negative fact and an NTPP chain. The one change states a base relation
picked from a disjunction, and the true fact after it.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :rcc8 :cardinal))
(v/assert kb '(genlCx CxSpace CxWell) 'CxUniverse)
(v/assert kb '(northwardOf Mill1 Village1) 'CxSpace)
(v/possible-relations kb :cardinal 'CxSpace 'Mill1 'Village1) ;=> #{:n :ne :nw}
[(v/ask? kb '(northeastOf Mill1 Village1) 'CxSpace)
 (v/ask? kb '(not (northeastOf Mill1 Village1)) 'CxSpace)]    ;=> [false false]
(v/assert kb '(eastwardOf Mill1 Village1) 'CxSpace)
(v/possible-relations kb :cardinal 'CxSpace 'Mill1 'Village1) ;=> #{:ne}
(v/ask? kb '(northeastOf Mill1 Village1) 'CxSpace)            ;=> true

;; a negative fact entails a positive goal
(v/assert kb '(not (regionConnectedTo Pond1 Field1)) 'CxSpace)
(v/possible-relations kb :rcc8 'CxSpace 'Pond1 'Field1)       ;=> #{:dc}
(v/ask? kb '(spatiallyDisconnected Pond1 Field1) 'CxSpace)    ;=> true

;; an NTPP chain answers generic parthood
(v/assert kb '(nonTangentialProperPart Bed1 Garden1) 'CxSpace)
(v/assert kb '(nonTangentialProperPart Garden1 Estate1) 'CxSpace)
[(v/ask? kb '(partOf Bed1 Estate1) 'CxSpace)
 (v/ask? kb '(properPartOf Bed1 Estate1) 'CxSpace)]          ;=> [true true]

;; north picked from northward, then the true eastward
(v/assert kb '(northOf Mill2 Village2) 'CxSpace)
(v/assert kb '(eastwardOf Mill2 Village2) 'CxSpace)
(v/possible-relations kb :cardinal 'CxSpace 'Mill2 'Village2) ;=> #{}
(v/ask? kb '(northwardOf Mill2 Village2) 'CxSpace)            ;=> false
```

**Why.**

- *Logical.* The base relations of a calculus are jointly exhaustive and pairwise
  disjoint, so a set of them is the constraint "one of these". A derived relation states
  that set: `partOfRegion` is TPP, NTPP or EQ, `regionConnectedTo` is everything but DC,
  `northwardOf` is N, NE or NW.
- *Engine.* Each fact intersects its pair's constraint with its relation's denotation, so
  two derived facts entail a base relation neither states. A believed negative fact
  intersects with the complement of the denotation, so it can entail a positive goal
  ([qcn.md](https://github.com/vaelii/vaelii/blob/main/docs/qcn.md#negation-refutation-and-negative-facts-as-constraints)).
- *Engine.* A goal is answered when every relation still possible between the pair
  satisfies it, so a derived goal is entailed by more networks than a base one. A pair
  left open answers neither a goal nor its negation.
- *Engine.* `(genl partOfRegion permanentPartOf)` makes an entailed `partOfRegion` tuple answer a
  `partOf` goal, and `(genl properPartOfRegion properPartOf)` does the same for
  `properPartOf`. An NTPP chain therefore answers generic parthood questions
  (`space_test/an-entailed-region-part-answers-generic-parthood`).
- *Maintenance.* A guessed base relation narrows the network further than the knowledge
  does. A later true fact that disagrees with the guess empties a constraint, and the
  whole component then answers nothing, not even the `northwardOf` the source gave.

**Why not the other ways.** A base relation stated for a disjunction asserts what nobody
knows, and every composition through the pair carries the guess on. A derived relation
stated where a base one is known gives up entailments: two `partOfRegion` facts compose to
`partOfRegion`, where two `nonTangentialProperPart` facts compose to
`nonTangentialProperPart` and refute contact with the boundary:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :rcc8))
(v/assert kb '(genlCx CxSpace CxWell) 'CxUniverse)
(doseq [s '[(partOfRegion Bed1 Garden1) (partOfRegion Garden1 Estate1)
            (nonTangentialProperPart Bed2 Garden2)
            (nonTangentialProperPart Garden2 Estate2)]]
  (v/assert kb s 'CxSpace))
(v/possible-relations kb :rcc8 'CxSpace 'Bed1 'Estate1)   ;=> #{:eq :tpp :ntpp}
(v/possible-relations kb :rcc8 'CxSpace 'Bed2 'Estate2)   ;=> #{:ntpp}
(mapv #(:verdict (v/argue kb % 'CxSpace))
      '[(tangentialProperPart Bed1 Estate1) (tangentialProperPart Bed2 Estate2)])
;=> [:unknown :false]
```

<!-- figure {:page :network :calc rcc8 :ctx CxSpace} -->
![Two `partOfRegion` facts leave `Bed1` three relations to `Estate1`, and two `nonTangentialProperPart` facts leave `Bed2` only `ntpp` to `Estate2`.](figures/space-1.svg)

Leaving a known exclusion unstated loses the constraint its negation would add.

**Audit.** For each stated pair, read `possible-relations` and compare the set with what
the source knows. A singleton the source does not support marks a guess; a set wider than
the source's knowledge marks a fact left unstated.

## the context is the frame
*Let the context be the frame of reference for a direction*

**Practice.** State cardinal direction for places on a shared map: `northOf`, `eastOf`
and the rest name the map's own axes, whoever looks. State relative direction (`leftOf`,
`inFrontOf`, `behindRightOf` and the rest) in a context whose content is one viewpoint,
and give each viewpoint its own context. Put the located thing first and the reference
second in every direction relation.

**Example.** A composed pair of viewpoints on one bridge, each stated in its own
context:

```clojure composed
(genlCx CxTmpFromNorthBank CxWell)
(genlCx CxTmpFromSouthBank CxWell)
(leftOf TmpMill TmpBridge)
(rightOf TmpMill TmpBridge)
```

The `leftOf` fact sits in `CxTmpFromNorthBank`, and the `rightOf` fact sits in
`CxTmpFromSouthBank`.

**What the engine concludes.** The session states the two viewpoints in two contexts and
two cardinal facts on a shared map, and reads each. The one change adds a context that
sees both viewpoints.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :cardinal :relative))
(v/assert kb '(genlCx CxFromNorthBank CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxFromSouthBank CxWell) 'CxUniverse)
(v/assert kb '(leftOf Mill1 Bridge1) 'CxFromNorthBank)
(v/assert kb '(rightOf Mill1 Bridge1) 'CxFromSouthBank)
[(v/ask? kb '(leftOf Mill1 Bridge1) 'CxFromNorthBank)
 (v/ask? kb '(rightOf Mill1 Bridge1) 'CxFromSouthBank)
 (v/ask? kb '(rightOf Bridge1 Mill1) 'CxFromNorthBank)]  ;=> [true true true]

;; on a shared map, north and east compose to northeast
(v/assert kb '(genlCx CxMap CxWell) 'CxUniverse)
(v/assert kb '(northOf Bridge1 Ford1) 'CxMap)
(v/assert kb '(eastOf Mill1 Bridge1) 'CxMap)
(v/possible-relations kb :cardinal 'CxMap 'Mill1 'Ford1) ;=> #{:ne}

;; a context that sees both viewpoints
(v/assert kb '(genlCx CxBothBanks CxFromNorthBank) 'CxUniverse)
(v/assert kb '(genlCx CxBothBanks CxFromSouthBank) 'CxUniverse)
(:consistent? (v/qualitative-network kb :relative 'CxBothBanks)) ;=> false
[(v/ask? kb '(leftOf Mill1 Bridge1) 'CxBothBanks)
 (v/ask? kb '(leftOf Mill1 Bridge1) 'CxFromNorthBank)]   ;=> [false true]
```

<!-- figure {:page :network :calc cardinal :ctx CxMap} -->
![In `CxMap`, the `n` edge from `Bridge1` to `Ford1` and the `w` edge from `Bridge1` to `Mill1` compose to `sw` from `Ford1` to `Mill1`.](figures/space-2.svg)

**Why.**

- *Logical.* Relative direction is ternary: A is left of B from viewpoint C. A
  constraint network is binary. `space.txt` takes the context as the viewpoint, so
  `(leftOf A B)` states A left of B in the frame that context is.
- *Engine.* A network is built per context from the facts that context sees. Two
  viewpoint contexts holding opposite facts each answer their own way, and each answers
  the converse of its own fact.
- *Engine.* A context that sees both viewpoint contexts reads both facts into one network.
  `:left` and `:right` share no relation, so the pair's constraint empties and the network
  is unsatisfiable. The KB reports the merge of two frames as an inconsistency, and the
  viewpoint contexts still answer.
- *Engine.* Both direction calculi compose each axis separately. A chain that disagrees on
  one axis keeps the other, and a derived relation (`northwardOf`, `leftwardOf`) states
  what survives.
- *Logical.* `sameLocationAs`, `sameRelativePositionAs` and `coLocatedWith` are three
  claims: the same compass position, the same offset in a frame, and zero distance apart.
  `spatiallyEqual` makes a fourth claim, the same extent. None of the four is `sameAs`: two
  coextensive regions are still two regions ([Coreference](coreference.md)).

**Why not the other ways.** A viewpoint written into the predicate name multiplies the
vocabulary by the number of viewpoints. A viewpoint written as a third argument leaves
the binary network engine. Relative facts from two viewpoints in one context make the
network unsatisfiable, and the component then answers nothing about the things it
relates. Cardinal facts used for "on the left" state a compass bearing nobody measured.

**Audit.** For each context that sees two viewpoint contexts, read `qualitative-network`
under `:relative`; `:consistent? false` marks two frames merged without a translation.

## Distance is for ruling out

**Practice.** State qualitative distance with the seven classes, from `coLocatedWith`
through `veryFarFrom`, or with a derived range (`withinNearDistanceOf`,
`beyondFarDistanceFrom`, `atSomeDistanceFrom`) when only the range is known. Expect the
calculus to refute an arrangement more often than it determines a class. For a measured
length, state the measure ([Quantities and units](quantities.md)).

**Example.** Two composed very-close hops:

```clojure composed
(veryCloseTo TmpNest TmpBranch)
(veryCloseTo TmpBranch TmpTrunk)
```

**What the engine concludes.** The session states the two hops, reads the classes left
between the nest and the trunk, and adds a hop through `coLocatedWith`. The one change
states that the nest is very far from the trunk.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :distance))
(v/assert kb '(genlCx CxSpace CxWell) 'CxUniverse)
(v/assert kb '(veryCloseTo Nest1 Branch1) 'CxSpace)
(v/assert kb '(veryCloseTo Branch1 Trunk1) 'CxSpace)
(v/possible-relations kb :distance 'CxSpace 'Nest1 'Trunk1) ;=> #{:co :very-close :close}
[(v/ask? kb '(withinNearDistanceOf Nest1 Trunk1) 'CxSpace)
 (v/ask? kb '(veryCloseTo Nest1 Trunk1) 'CxSpace)]          ;=> [true false]
(:verdict (v/argue kb '(farFrom Nest1 Trunk1) 'CxSpace))    ;=> :false
(v/ask? kb '(veryCloseTo Trunk1 Branch1) 'CxSpace)          ;=> true

;; a chain through coLocatedWith determines a class
(v/assert kb '(coLocatedWith Egg1 Nest1) 'CxSpace)
(v/possible-relations kb :distance 'CxSpace 'Egg1 'Branch1) ;=> #{:very-close}

;; the nest is stated very far from the trunk
(v/assert kb '(veryFarFrom Nest1 Trunk1) 'CxSpace)
(:consistent? (v/qualitative-network kb :distance 'CxSpace)) ;=> false
(v/ask? kb '(veryCloseTo Nest1 Branch1) 'CxSpace)          ;=> false
```

<!-- figure {:page :network :calc distance :ctx CxSpace} -->
![The `very-far` edge between `Nest1` and `Trunk1` contradicts the two `very-close` hops that join them through `Branch1`.](figures/space-3.svg)

**Why.**

- *Logical.* Each class denotes an interval of distance, and the seven tile every
  distance once. The bounds fix the ratio between neighbouring classes and not a length
  in metres.
- *Engine.* Composition follows the triangle inequality, so two very-close hops leave
  three classes and entail no single one. The derived range that covers the three is
  entailed, and a class outside it is refuted. A stated class outside it empties the pair,
  and no goal over the component is answered, the stated hops included.
- *Engine.* Distance is symmetric in the algebra: the converse of every class is itself.
  Only a chain through `coLocatedWith` determines a class.

**Why not the other ways.** A class guessed for a pair whose distance is unknown is a
guess that composition carries to every pair the chain reaches. A number written into a
class name invents a unit the calculus does not have.

**Audit.** After a change to distance facts, read `qualitative-network` under `:distance`
in each changed context and check `:consistent?`.

## leave the converse to the algebra
*Leave the converse and the composition to the algebra*

**Practice.** Register the prover for each calculus the application reads. State each
relation once, in one direction, and do not add a second predicate as an alias for one.
An `inverse` between two calculus predicates is true, and the algebra already computes it,
so `space.txt` states each one inert, for a reader. When the network reports an
inconsistency, retract or correct a stated fact.

**Example.** Each prover is opt-in, and a composed call registers all four:

```clojure composed
(v/add-reasoner kb :rcc8 :cardinal :relative :distance)
```

`space.txt` writes each converse pair down for a reader, and holds it inert:

```clojure
(set/inert (inverse partOfRegion hasRegionPart))
(set/inert (inverse nonTangentialProperPart nonTangentialProperPartInverse))
```

**What the engine concludes.** The session states an NTPP chain and reads a converse and a
composition before and after registering `:rcc8`. A forward rule joins on the network. The
one change states a fact that clashes with the chain, adds a second fact beside it, and
then retracts the clashing fact.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSpace CxWell) 'CxUniverse)
(v/assert kb '(nonTangentialProperPart Bed1 Garden1) 'CxSpace)
(v/assert kb '(nonTangentialProperPart Garden1 Estate1) 'CxSpace)
[(v/ask? kb '(nonTangentialProperPartInverse Garden1 Bed1) 'CxSpace)
 (v/ask? kb '(nonTangentialProperPart Bed1 Estate1) 'CxSpace)]  ;=> [false false]

(def kb (v/add-reasoner kb :rcc8))
[(v/ask? kb '(nonTangentialProperPartInverse Garden1 Bed1) 'CxSpace)
 (v/ask? kb '(nonTangentialProperPart Bed1 Estate1) 'CxSpace)]  ;=> [true true]
(v/handle-of kb '(nonTangentialProperPart Bed1 Estate1) 'CxSpace) ;=> nil
(v/assert kb '(set/forwardRule (implies (partOfRegion ?x Estate1) (on_estate ?x))) 'CxSpace)
(set (v/ask kb '(on_estate ?x) 'CxSpace))  ;=> #{{?x Bed1} {?x Garden1} {?x Estate1}}

;; the bed is stated to touch the estate from outside
(v/assert kb '(externallyConnected Bed1 Estate1) 'CxSpace)
(:consistent? (v/qualitative-network kb :rcc8 'CxSpace))  ;=> false
(set (map :violation (v/violations kb)))                   ;=> #{:qualitative-inconsistency}
(set (v/ask kb '(on_estate ?x) 'CxSpace))                  ;=> #{}
[(v/ask? kb '(nonTangentialProperPart Bed1 Garden1) 'CxSpace)
 (:believed? (v/why-not kb '(nonTangentialProperPart Bed1 Garden1) 'CxSpace))
 (v/contradictions kb)]                                    ;=> [false true []]

;; a second fact beside the clash, then the clash retracted
(v/assert kb '(regionOverlaps Bed1 Estate1) 'CxSpace)
(:consistent? (v/qualitative-network kb :rcc8 'CxSpace))  ;=> false
(v/retract! kb (v/handle-of kb '(externallyConnected Bed1 Estate1) 'CxSpace))
(:consistent? (v/qualitative-network kb :rcc8 'CxSpace))  ;=> true
(set (v/ask kb '(on_estate ?x) 'CxSpace))  ;=> #{{?x Bed1} {?x Garden1} {?x Estate1}}
```

**Why.**

- *Engine.* Without the prover, a calculus fact is an ordinary stored fact: it answers
  itself, and nothing composes. With it, `ask`, rule antecedents, `exceptWhen` and
  `unknown` all reach the network, and a forward rule with a positive calculus antecedent
  fires on an entailed relation and rests on the facts behind the entailment.
- *Engine.* The prover claims completeness for its own predicates and answers their goals
  alone. A believed `(inverse P Q)` between two predicates of one calculus is a pair the
  algebra's converse table implies, and the prover reads both predicates, so the prover
  still answers alone
  (`space_test/a-believed-inverse-the-converse-table-implies-leaves-the-prover-answering-alone`).
  A believed `inverse` naming a predicate outside the calculus is a source the prover
  does not read, and the engine takes the union of every prover
  (`space_test/a-believed-inverse-of-a-spatial-predicate-shadows-its-prover`).
  The inert copies in `space.txt` are not believed and move no answer
  (`space_test/an-inert-converse-fact-leaves-the-calculus-prover-answering-alone`).
- *Engine.* An unsatisfiable component answers no goal naming its nodes, a stated fact
  included. The settle of the write stores one `(contradicts …)` naming the three facts
  the component rests on, with no `defeat`, so each fact stays believed and
  `contradictions` lists nothing. The KB files a `:qualitative-inconsistency` entry in
  `violations` naming the calculus, the context, the pairs and the stored sentence
  ([qcn.md](https://github.com/vaelii/vaelii/blob/main/docs/qcn.md#support-what-an-entailed-relation-rests-on)).
- *Maintenance.* Composition and converse come from the algebra's table, so a fact stated
  in one direction answers both, and a fact added later narrows every pair it reaches.

**Why not the other ways.** A stated converse doubles the facts and adds nothing the
algebra does not compute. A rule writing out a composition stores a sentex per derived
pair and covers the table entries the author remembered. A fact added beside a clash, in
place of a correction to one of the clashing facts, leaves the network unsatisfiable.

**Audit.** `git grep -nE '\((inverse|genlInverse) '` over the changed files. A hit that
pairs a calculus predicate with a predicate outside its calculus is reported: that
calculus prover no longer answers alone. Read `violations` for
`:qualitative-inconsistency` entries in each context the change writes to.
