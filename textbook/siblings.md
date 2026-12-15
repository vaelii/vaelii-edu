# Siblings and intersections

- **Covers:** keeping a type consistent with its siblings; naming a recurring combination
  of two types once, as an intersection; and the checks to run before minting one.
- **Not here:** choosing the parent the siblings share → [The parent](parent.md); separating
  the siblings → [Disjointness](disjointness.md); siblings that overlap →
  [Overlap](overlap.md).
- **Assumes:** [The economy of statements](economy.md), [Comments](comments.md), [The parent](parent.md).

A type's siblings are the types a reader compares it with: the other specs of its parent,
the types it is separated from, and its `seeAlso` and `termsRelated` partners. Siblings
that are described alike let a reader learn one and predict the rest, and they let the
engine treat them alike through the same metatype, the same separations and the same rules.

## match the siblings

*Match a type to its siblings*

**Practice.** When ontologizing a type, check its siblings: everything it is `disjoint`
with, and its `seeAlso` and `termsRelated` partners. Place siblings at the same level and
describe them in the same terms. An asymmetry between siblings is either a finding or a
comment, never an accident.

**Example.** organism.txt states each vertebrate class with the same two sentences, a
`genl` to `vertebrate` and a membership in the `vertebrate_class` metatype:

```clojure
(set/monotonic (genl mammal vertebrate))
(set/monotonic (vertebrate_class mammal))
(set/monotonic (genl bird vertebrate))
(set/monotonic (vertebrate_class bird))
(set/monotonic (genl fish vertebrate))
(set/monotonic (vertebrate_class fish))
```

The stages of a lepidopteran are siblings under `lepidopteran`, and each is stated with the
companion relation for its stage:

```clojure
(set/monotonic (genl caterpillar lepidopteran))
(larvalFormOf caterpillar lepidopteran)
(set/monotonic (genl butterfly lepidopteran))
(adultFormOf butterfly lepidopteran)
(diachronicallyDisjoint caterpillar butterfly)
```

`caterpillar` differs from the species beside it in one respect, and its comment records
the asymmetry as a decision: "Not a species of its own, so not a folk_species, and
diachronicallyDisjoint from butterfly rather than disjoint: the same organism is a
caterpillar and later a butterfly."

**What the engine concludes.** The session uses the invertebrate classes, which
organism.txt states as it states the vertebrate classes: a `genl` to `invertebrate` and a
membership in `invertebrate_class`. It mints `crustacean` with the `genl` alone, and states
one animal both a `crustacean` and an `insect`. The change adds the membership the other
classes have. The helper `siblings` reads the `:siblings` rows of `describe`'s
`:definitional-block`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSib CxWell) 'CxUniverse)
(defn siblings [t]
  (-> (into {} (map (juxt :part :value)) (:definitional-block (v/describe kb t 'CxSib)))
      :siblings :rows))
(v/assert kb '(unary_predicate crustacean) 'CxSib)
(v/assert kb '(genl crustacean invertebrate) 'CxSib {:strength :monotonic})
(v/assert kb '(crustacean Crab1) 'CxSib)
(v/assert kb '(insect Crab1) 'CxSib)
(siblings 'arachnid)
;=> [{:term crustacean, :separation :missing} {:term insect, :separation :disjoint}]
(siblings 'crustacean)
;=> [{:term arachnid, :separation :missing}
;    {:term insect, :separation :overlaps, :witness :shared-instance, :via Crab1}]
(v/contradictions kb 'CxSib)                            ;=> []

;; the membership the other classes have
(v/assert kb '(invertebrate_class crustacean) 'CxSib)
(siblings 'crustacean)
;=> [{:term arachnid, :separation :disjoint} {:term insect, :separation :disjoint}]
(map :sentence (v/contradictions kb 'CxSib))
;=> ((contradicts (crustacean Crab1) (insect Crab1)))
```

The second session reads the two lepidopteran stages, which organism.txt states
`diachronicallyDisjoint`, with one larva a caterpillar in 2026 and a butterfly in 2027.
The change states the butterfly in the caterpillar's own slice.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSib CxWell) 'CxUniverse)
(v/ask? kb '(diachronicallyDisjoint caterpillar butterfly) 'CxSib)  ;=> true
(v/subsumption-status kb 'caterpillar 'butterfly 'CxSib)            ;=> :unknown
(def larva (list 'CxTimeFn 'CxSib (list 'YearFn 2026)))
(def adult (list 'CxTimeFn 'CxSib (list 'YearFn 2027)))
(v/assert kb '(caterpillar Larva1) larva)
(v/assert kb '(butterfly Larva1) adult)
(v/contradictions kb larva)                                        ;=> []

;; the same slice holds both memberships, so their times meet
(v/assert kb '(butterfly Larva1) larva)
(map :sentence (v/contradictions kb larva))
;=> ((contradicts (butterfly Larva1) (caterpillar Larva1)))
```

**Why.**

- *Logical.* Siblings divide their parent along one distinction. When one sibling is
  described in other terms, it is either divided along another distinction, and so
  belongs at another level, or the description of one of them is wrong.
- *Engine.* A `disjoint_metatype` separates its members pairwise, and every kind below a
  member is separated from every kind below another, with nothing stored per pair.
  organism.txt's opening note says the metatype is consulted for the five vertebrate
  classes "rather than by ten `disjoint` sentences", so retracting one class's membership
  releases exactly that class's pairs.
- *Engine.* A sibling stated without the membership is outside the metatype, and no
  separation reaches it. `describe` reads its pairs with the other classes as `:missing`,
  and the crab's two memberships as an overlap witnessed by a shared instance, with no
  clash. The membership turns each pair `:disjoint` and the crab's memberships into a
  nogood. Both sides are `:default`, so `contradictions` reports a dilemma
  ([Belief and defeat](belief-and-defeat.md#three-verdicts)).
- *Engine.* A stage stated `diachronicallyDisjoint` from its sibling places a clash only
  where one term holds both memberships in contexts whose times meet. The larva is a
  caterpillar in 2026 and a butterfly in 2027, and the two slices share no time, so the
  pair places no clash. The butterfly membership in the larva's own slice meets the
  caterpillar membership, and the pair places a nogood. A `disjoint` between the stages
  reads no time: it places a clash wherever one context sees both memberships, whatever
  their times. The comment on `caterpillar` tells a reader why the stage has no
  `folk_species` membership and no `disjoint` separation.
- *Maintenance.* A sibling block that matches the others is checked by comparing it with
  them. An unexplained asymmetry makes every later reviewer decide again whether the
  difference was intended.

**Why not the other ways.** Placing a sibling one level higher or lower than the others,
for instance a vertebrate class stated directly under `animal`, gives it a different set of
inherited separations and rules from the other classes with no sentence saying why.
Stating the siblings' separations as individual `disjoint` sentences instead of one
metatype makes each new sibling a set of new sentences, one per existing sibling, where a
membership is one.

**Audit.**

- `direct-specs` on the parent lists the siblings, including those a cover installed.
- `describe` on the new type and on each sibling answers `:genls`, `:disjoint` and
  `:comment`. Compare the answers, and for each difference find the comment that states it.
- `disjointness-audit` ([Disjointness](disjointness.md)) after the change shows the new
  type's pairs with its siblings. A pair that reads `:unknown` where the other siblings
  read `:disjoint` is a missing membership or a missing separation.

## factor out commonalities

*Factor out commonalities: name a recurring combination of types once*

**genlPrinciple:** DRY

**Practice.** If facts keep stating `(A P)` and `(B P)` for the same `P`, and neither `A`
nor `B` is a `genl` of the other, mint the intersection of `A` and `B` and state one
membership in it. A recurring query of several literals is the other case: name the join
once as a predicate of its own ([The economy of statements](economy.md#reify-a-repeated-join)).

**Check first.** If one type is a `genl` of the other, stating both is a case of
**strongest form** ([The economy of statements](economy.md)): drop the weaker fact. core.txt states this
edge:

```clojure
(set/monotonic (genl instance_relation_predicate binary_predicate))
```

`(instance_relation_predicate P)` therefore entails `(binary_predicate P)`, and the
second membership beside the first is redundant, not a reason to mint an intersection.

**Example.** abstract.txt names the events located in some space as an intersection, and
core.txt names a relation that is reflexive, symmetric and transitive at once:

```clojure
(set/monotonic (intersection spatial_event event spatial))
(set/monotonic (intersection equivalence_relation reflexive symmetric transitive))
```

**What the engine concludes.** The session runs the check first, then mints
`storage_furniture` as the intersection of `furniture` and `container`, and states a chest
a member of both. The change states the combined kind's arity class.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSib CxWell) 'CxUniverse)
;; check first: is one type a genl of the other?
(v/subsumption-status kb 'instance_relation_predicate 'binary_predicate 'CxSib)  ;=> :genl
(v/subsumption-status kb 'furniture 'container 'CxSib)                           ;=> :unknown

(v/assert kb '(intersection storage_furniture furniture container) 'CxSib {:strength :monotonic})
(map #(v/subsumption-status kb 'storage_furniture % 'CxSib) '[furniture container made])
;=> (:genl :genl :genl)
(v/assert kb '(furniture Chest1) 'CxSib)
(v/assert kb '(container Chest1) 'CxSib)
(v/ask? kb '(storage_furniture Chest1) 'CxSib)          ;=> false

;; the combined kind's arity class
(v/assert kb '(unary_predicate storage_furniture) 'CxSib)
(v/ask? kb '(storage_furniture Chest1) 'CxSib)          ;=> true
(let [g (v/why kb (v/handle-of kb '(storage_furniture Chest1) 'CxSib) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxSib (container Chest1)) (ist CxSib (furniture Chest1))]
```

<!-- figure {:page :closure :term storage_furniture :ctx CxSib} -->
![`storage_furniture` sits below both `container` and `furniture`, and through each of them below `made`.](figures/siblings-1.svg)

**Why.**

- *Logical.* An intersection is a definition: a thing is a member of the combined kind
  exactly when it is a member of each intersected type. It names a combination once, and
  the name says what the two repeated facts said together.
- *Engine.* The intersection's forward rules install a `genl` edge from the combined kind
  to each type ([Truth, not provability](truth-not-provability.md#truth-not-provability)),
  so the combined kind inherits every rule and separation of each type. `storage_furniture`
  reads `:genl` against both types, and against `made`, which is above `furniture`.
- *Engine.* A generator reads each intersection fact and generates a concrete membership
  rule, so a thing that is each type is concluded a member of the combined kind. Each
  membership rule is guarded by the combined kind's arity: a combined kind declared
  `unary_predicate` takes the unary rule, a binary one takes the binary rule, and one of no
  known arity takes neither. The chest is therefore not a `storage_furniture` until the
  arity class is stated. The conclusion is then stored, and `why` names the two
  memberships it rests on. The generated rule confers `:monotonic`, and its conclusion is
  capped at its weakest antecedent.
- *Engine.* An intersection of four or more types derives neither its `genl` edges nor
  its memberships ([Truth, not provability](truth-not-provability.md#ontology-over-quirk)),
  so such a combination needs its edges stated.
- *Maintenance.* One membership in the intersection replaces two facts on each term, and
  a rule on the combination is written once on the combined kind instead of with both
  antecedents in every rule that needs them.

**Why not the other ways.**

- **An intersection nothing reads.** The membership rule stores a membership for every
  term that is each type, so an intersection whose members no rule, argument declaration
  or query reads adds stored conclusions and nothing else. core.txt places `spatiotemporal`
  below `physical` and `temporal` by `genl` edges for this reason
  ([Truth, not provability](truth-not-provability.md#ontology-over-quirk)). Apply **does it
  have rules?** ([True and useful](true-and-useful.md)) to the combined kind before minting it.
- **Repeating the two facts.** Each term states both memberships, each rule over the
  combination repeats both antecedents, and a term stated with one of the two and not the
  other is not found by a query for the combination.

**Audit.**

- For each pair of memberships that recurs across terms in a change, check first whether
  one type is a `genl` of the other (`subsumption-status` answers it), and drop the weaker
  membership when it is.
- `kb-integrity` with `:categories #{:twin-genls}` reports two or more types whose direct
  `genl` sets are identical and name at least two types besides `thing`. The finding
  suggests a missing common parent: the intersection of the shared parents, or a named
  type the twins belong under.
- The engine derives neither the `genl` edges nor the memberships of an intersection of
  four or more types. For each such intersection, the change states the combined kind's
  edges as a workaround while that absence holds.
- For each new intersection, the combined kind's block states its arity class, such as
  `(unary_predicate spatial_event)`. Without one, no membership rule is generated.
