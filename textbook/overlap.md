# Overlap

- **Covers:** stating that two types overlap with `orthogonal`, and stating many overlaps
  at once with `typeOrthogonal` and `orthogonalMetatypes`; why an overlap is not inherited
  along `genl`; what counts as a witness; when `siblingDisjointException` is the right form.
- **Not here:** the identity criteria that decide whether two kinds can share a member →
  [Identity](identity.md); separations → [Disjointness](disjointness.md),
  [Covers and partitions](covers.md); pairs nobody has decided → [Unknown pairs](unknowns.md).
- **Assumes:** [Identity](identity.md) (**what ends a member**),
  [Disjointness](disjointness.md).

Two types stand in one of four relations: one subsumes the other, they are disjoint, they
overlap without either subsuming the other, or nobody knows. The KB states the first two
with `genl` and the separations. This chapter is about the third, which `core.txt` lists
beside the other two in `(termsRelated genl disjoint orthogonal)`.

An `orthogonal` declaration concludes nothing about any member: the engine derives no
sentence from it. It does two things. The disjointness audit reads a declared pair as
settled, so the pair leaves the audit's `:unknown` list. The **top unknowns** the audit
reports then name open pairs, whose `genl` or separation settles the most other pairs
([Unknown pairs](unknowns.md#top-unknowns)). A separation stated later over the pair, or
over a supertype of each, is a clash with the declaration at its write, so a wrong
separation is caught where it is written.

## orthogonal

**Practice.** When two types are known to share an instance and neither subsumes the
other, state `(orthogonal A B)`. Put a `;;` note beside it naming a member of both and what
ends that member under each kind. State `(orthogonal A B)` also to bank a separation
weighed and declined ([Representation over code over prose](representation.md#bank-the-decision)); it needs no
witness, and the note names one when one is known.

**Example.** `abstract.txt` states that electronic devices and machines cut across each
other, and attaches the three cases as a comment sentex:

```clojure
(set/monotonic (orthogonal electronic_device machine))
(comment (orthogonal electronic_device machine) "A fan-cooled desktop computer is both, a wind-up clock is a machine but not electronic, and a single-board computer is electronic but not a machine.")
```

`CxSocial.txt` states two overlaps of `dwelling` and names what ends each witness:

```clojure
(orthogonal dwelling building)
(orthogonal dwelling vehicle)
```

The note above them reads "A detached house is a dwelling and a building, and a motorhome
a dwelling and a vehicle. Demolition ends the house as both, and scrapping ends the
motorhome as both."

**What the engine concludes.** The session reads the shipped overlap with a member of
both kinds. It then states an overlap over a separated pair three times, each in a
context of its own: `:default` against a `:monotonic` separation, `:monotonic` against
it, and `:default` against a `:default` separation.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(doseq [cx '[CxOver CxHard CxDil]]
  (v/assert kb (list 'genlCx cx 'CxWell) 'CxUniverse))

;; a stated overlap: a member of both clashes with nothing
(v/subsumption-status kb 'electronic_device 'machine 'CxOver)   ;=> :orthogonal
(v/assert kb '(machine Fan1) 'CxOver)
(v/assert kb '(electronic_device Fan1) 'CxOver)
(v/contradictions kb)                                           ;=> []

;; a default overlap against a monotonic separation is defeated
(v/assert kb '(orthogonal animal building) 'CxOver)
(v/ask? kb '(orthogonal animal building) 'CxOver)               ;=> false
(:reason (v/why-not kb '(orthogonal animal building) 'CxOver))  ;=> :defeated
(v/subsumption-status kb 'animal 'building 'CxOver)             ;=> :disjoint

;; a monotonic overlap against it is a hard clash
(v/assert kb '(orthogonal animal building) 'CxHard {:strength :monotonic})
(v/ask? kb '(orthogonal animal building) 'CxHard)               ;=> true
(let [c (first (v/conflicts kb))]
  [(map :sentence (:sides c)) (map :sentence (:grounds c))])
;=> [((orthogonal animal building)) ((disjoint agent building) (disjoint agent container) (disjoint animal building) (disjoint container organism))]
(v/subsumption-status kb 'animal 'building 'CxHard)             ;=> :inconsistent

;; a default overlap against a default separation is a dilemma
(v/assert kb '(orthogonal dwelling clothing) 'CxDil)
(map :sentence (v/contradictions kb))
;=> ((contradicts (disjoint clothing dwelling) (orthogonal clothing dwelling)))
```

<!-- figure {:term electronic_device :ctx CxOver} -->
![`electronic_device` is orthogonal to `machine`, and neither sits below the other.](figures/overlap-1.svg)

**Why.**

- *Logical.* `(orthogonal A B)` states three things together: `A` and `B` are not
  disjoint, `A` is not a `genl` of `B`, and `B` is not a `genl` of `A`. The declaration
  does not assert that any particular term is a member of both, and it exempts the pair
  from no separation.
- *Engine.* `orthogonal` is symmetric, so the two spellings of a pair are one sentex. It
  derives nothing and fills no taxonomy cache. A separation the reader sees over the pair
  or over a supertype of each, a `genl` path between the two, or one type named twice is
  placed against the declaration as a nogood.
- *Engine.* core.txt states `(not (forced_monotonic_predicate orthogonal))`, so the
  declaration's written strength decides the nogood's verdict, as the three contexts
  show ([Belief and defeat](belief-and-defeat.md#three-verdicts),
  [nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#declarations-over-related-types)).
  A path of `:monotonic` `genl` edges between the pair defeats a `:default` declaration
  as a `:monotonic` separation does. The defeated declaration leaves `subsumption-status`
  reading the pair `:disjoint`. The hard clash in CxHard has the `:monotonic` declaration
  as its one member and the four separations that reach the pair as its grounds. Every member stays believed, so
  `subsumption-status` reads the pair `:inconsistent` there.
- *Engine.* `disjointness-audit` reads a declared pair as `:orthogonal` with `:witness
  :declared`, never as `:unknown`. Without the declaration, the pair reads `:orthogonal`
  only when the audit finds a shared instance by a facts-only query or a shared subtype.
- *Maintenance.* Left unstated, a settled overlap reads `:unknown` beside the pairs that
  are open questions. `oe-defenses.md` puts the effect in one sentence: `orthogonal`
  records the settled overlap, so the audit's unknowns are the real open questions.

**Why not the other ways.** A `disjoint` over an overlapping pair is false and turns every
real member of both into a defeated membership. Silence leaves the pair `:unknown`. A
stated overlap records a decision and lets the audit report only what is undecided.

**Audit.** Every `orthogonal` between kinds names a witness when one is known and says
what ends it under each kind (**what ends a member**, [Identity](identity.md)); one that
banks a declined separation with no witness says so in its note. Run `kb-integrity` and read
`:orthogonal-over-separation`: each finding is an overlap declaration that a stated
separation divides, named by handle, sentence and context on both sides, so the author
drops whichever is wrong. The pass reads believed declarations only, so a defeated one is
not reported, and `why-not` reads it.

## An overlap is not inherited

**Practice.** State each overlapping pair the KB means. Do not expect an `orthogonal`
between two types to reach their subtypes or supertypes.

**Example.** `abstract.txt` says why it writes the pairs one by one: "An orthogonal is not
inherited along genl, so each overlapping pair is stated or derived." Below `made`, it
states the overlaps it means:

```clojure
(orthogonal made vertebrate)
(orthogonal made invertebrate)
(orthogonal made solid)
```

`core.txt` banks the decision that the relation preserves nothing along `genl`, at either
position, in either direction:

```clojure
(not (transitiveInArgInverse orthogonal 1 genl))
(not (transitiveInArgInverse orthogonal 2 genl))
(not (transitiveInArg orthogonal 1 genl))
(not (transitiveInArg orthogonal 2 genl))
```

The comment above them gives the reason: "a subtype of one side may be disjoint from the
other, and a supertype of one side may subsume the other."

**What the engine concludes.** The session reads the three stated overlaps of `made`, and
the pairs one step below and above them. The change places a new kind below `made`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxOver CxWell) 'CxUniverse)

;; the three stated overlaps of made
(map #(v/subsumption-status kb 'made % 'CxOver) '[vertebrate invertebrate solid])
;=> (:orthogonal :orthogonal :orthogonal)

;; below vertebrate, above it, and below made, nothing is carried
(v/subsumption-status kb 'made 'mammal 'CxOver)                 ;=> :unknown
(v/ask? kb '(orthogonal made mammal) 'CxOver)                   ;=> false
(v/subsumption-status kb 'tangible 'vertebrate 'CxOver)         ;=> :spec
(v/subsumption-status kb 'machine 'vertebrate 'CxOver)          ;=> :disjoint
(v/assert kb '(genl topiary_kind made) 'CxOver)
(v/subsumption-status kb 'topiary_kind 'vertebrate 'CxOver)     ;=> :unknown
```

**Why.**

- *Logical.* Two overlapping types can have subtypes that share no instance. `made` and
  `vertebrate` overlap in a cloned sheep, and a subtype of `made` such as `machine` shares
  no instance with `vertebrate`. Upward, a supertype of one side can subsume the other, as
  `tangible` subsumes `vertebrate`, and `orthogonal` denies subsumption.
- *Engine.* The engine reads no preservation for `orthogonal`, so `made` against
  `mammal` and `topiary_kind` against `vertebrate` read `:unknown`. The four stated
  denials make the decision visible to the next author (**bank the decision**,
  [Representation over code over prose](representation.md)).
- *Maintenance.* Each stated pair is a decision someone made about two named kinds. An
  inherited overlap would be a decision about kinds nobody looked at.

**Why not the other ways.** A rule that carried an overlap down `genl` would conclude
overlaps between kinds that share no instance, and each one would then clash with the
separation that is true of them.

**Audit.** For each overlap the change relies on, confirm the KB states it for the pair
itself or derives it through `typeOrthogonal` or `orthogonalMetatypes`. A pair that reads
`:unknown` in `disjointness-audit` has neither.

## typeOrthogonal

**Practice.** When every member of a classifier metatype overlaps one type, state
`(typeOrthogonal Classifier Type)` once instead of one `orthogonal` per member.

**Example.** `abstract.txt` states that both origins, `made` and `natural`, overlap each
of seven kinds. One rule in `core.txt` turns each `typeOrthogonal` fact into an
`orthogonal` fact per member of the classifier.

```clojure
(typeOrthogonal origin_type organism)
(typeOrthogonal origin_type body_part)
(typeOrthogonal origin_type plant)
```

The comment above the block gives a witness on each side: "A cloned sheep is a made
organism and a wild sheep a natural one. A lab-grown bladder is a made body part and a
heart a natural one." Beside `(typeOrthogonal origin_type plant)` it gives "A bonsai or a
grafted apple tree is a made plant".

**What the engine concludes.** The session states a classifier of its own with two
members, and two `typeOrthogonal` facts over it. The change adds a third member.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxOver CxWell) 'CxUniverse)
(v/assert kb '(metatype habitat_type) 'CxOver)
(v/assert kb '(habitat_type aquatic_kind) 'CxOver)
(v/assert kb '(habitat_type terrestrial_kind) 'CxOver)
(v/assert kb '(typeOrthogonal habitat_type plant) 'CxOver)
(v/assert kb '(typeOrthogonal habitat_type animal) 'CxOver)

;; one rule per fact concludes an orthogonal per member, stored under a handle
(map #(v/ask? kb (list 'orthogonal % 'plant) 'CxOver) '[aquatic_kind terrestrial_kind])
;=> (true true)
(some? (v/handle-of kb '(orthogonal aquatic_kind plant) 'CxOver))   ;=> true

;; a third member overlaps both kinds with one membership
(v/assert kb '(habitat_type aerial_kind) 'CxOver)
(map #(v/ask? kb (list 'orthogonal 'aerial_kind %) 'CxOver) '[plant animal])   ;=> (true true)
[(v/contradictions kb) (v/conflicts kb)]                        ;=> [[] []]
```

**Why.**

- *Logical.* `(typeOrthogonal M T)` means that every instance of `M` is orthogonal to `T`.
- *Engine.* `core.txt` reads the declaration with a generator that writes one rule per
  fact, concluding `(orthogonal T x)` from `(M x)`. `orthogonal` is not forced-monotonic
  ([Strength](strength.md#the-forced-monotonic-set)), so a firing from a `:default`
  membership is believed and reported as no violation. The concluded `orthogonal` takes
  the weaker class of the `typeOrthogonal` fact and the membership. `origin_type`'s
  memberships and its `typeOrthogonal` facts are written bare, so each concluded
  `orthogonal` is `:default`, and a `:monotonic` separation over its pair defeats it
  (**orthogonal**, above).
- *Maintenance.* A third member added to a classifier overlaps every kind its
  `typeOrthogonal` facts name with one membership, as `aerial_kind` does above.

**Why not the other ways.** Fourteen `orthogonal` sentences state the same seven decisions
twice, once per origin, and a third origin needs seven more.

**Audit.** For each `typeOrthogonal`, name a member of the type on each side of the
classifier. After the change, `contradictions` and `conflicts` name no concluded
`orthogonal` of the classifier's members.

## orthogonalMetatypes

**Practice.** When every member of one metatype overlaps every member of another, state
`(orthogonalMetatypes M1 M2)`.

**Example.** `core.txt` crosses the spatial division of `thing` with the temporal one:

```clojure
(spatiality_type spatial)
(spatiality_type aspatial)
(temporality_type temporal)
(temporality_type atemporal)
(orthogonalMetatypes spatiality_type temporality_type)
```

The `comment` on `orthogonalMetatypes` gives the reading: each of `spatial` and `aspatial`
overlaps each of `temporal` and `atemporal` without either side subsuming the other, and
two members of one metatype are not made orthogonal.

**What the engine concludes.** The session reads `core.txt`'s cross, and then states four
metatypes of its own with two members each. It crosses two of them, and all four in one
fact. The change crosses three.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxOver CxWell) 'CxUniverse)

;; core.txt's cross of space with time
(map #(v/ask? kb (list 'orthogonal 'spatial %) 'CxOver) '[temporal atemporal])   ;=> (true true)
(v/ask? kb '(orthogonal spatial aspatial) 'CxOver)              ;=> false

;; four metatypes of the session's own, two members each
(doseq [[m ts] '{hue_type [red_kind blue_kind] size_type [big_kind small_kind]
                 mood_type [calm_kind wild_kind] age_type [new_kind old_kind]}]
  (v/assert kb (list 'metatype m) 'CxOver)
  (doseq [t ts] (v/assert kb (list m t) 'CxOver)))
(v/assert kb '(orthogonalMetatypes hue_type size_type) 'CxOver)
(v/assert kb '(orthogonalMetatypes hue_type size_type mood_type age_type) 'CxOver)
(map #(v/ask? kb % 'CxOver)
     '[(orthogonal red_kind big_kind) (orthogonal red_kind blue_kind)
       (orthogonal red_kind calm_kind) (orthogonal calm_kind new_kind)])
;=> (true false false false)

;; the cross of three metatypes concludes, and age_type stays outside it
(v/assert kb '(orthogonalMetatypes hue_type size_type mood_type) 'CxOver)
(map #(v/ask? kb % 'CxOver) '[(orthogonal red_kind calm_kind) (orthogonal calm_kind new_kind)])
;=> (true false)
```

**Why.**

- *Engine.* `core.txt` states a generator per pair of positions, each writing one strict
  rule over two memberships. As with `typeOrthogonal`, a firing takes the weakest class
  of the fact and its two memberships. `core.txt` writes the `spatiality_type` and `temporality_type`
  memberships at `:default` strength, and the `implementationNote` on `spatiality_type`
  gives the reason ([Truth, not provability](truth-not-provability.md#ontology-over-quirk)).
  The rules are stated for two and for three metatypes, so a fact naming four or more
  metatypes is stored and concludes nothing
  ([#170](https://github.com/vaelii/vaelii/issues/170)). The `implementationNote` on
  `orthogonalMetatypes` records that absence.
- *Maintenance.* The two partitions of `thing` by space and by time are independent axes,
  and one sentence records that.

**Why not the other ways.** Four `orthogonal` sentences over the members state the cross
product by hand. As a workaround while the absence above holds, state a cross of four or
more metatypes as several facts of two or three metatypes each.

**Audit.** For each `orthogonalMetatypes`, count its metatypes; four or more derive
nothing.

## siblingDisjointException

**Practice.** Use `(siblingDisjointException A B)` only when a separation *mark* — a
`sibling_disjoint` parent, a shared `disjoint_metatype`, or a `partition` or `separating`
declaration naming both — separates a pair that does overlap. Prefer a narrower mark when
the overlap shows the mark is wrong.

**Example.** The case the relation exists for is a Braille reading, which is both a
reading event and a touch perception under a mark that separates the two kinds as
siblings. The shipped ontology has neither type and states no exception.

**What the engine concludes.** The session places three kinds below a `sibling_disjoint`
parent, states the exception for one pair in a context below the mark, and states one
Braille reading there. It reads the `:orthogonal-over-separation` finding. The change
states a plain `orthogonal` over the same pair in a third context.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxOver CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxBraille CxOver) 'CxUniverse)
(v/assert kb '(genlCx CxPlain CxOver) 'CxUniverse)
(v/assert kb '(sibling_disjoint sensing_kind) 'CxOver)
(doseq [t '[reading_kind touching_kind hearing_kind]]
  (v/assert kb (list 'genl t 'sensing_kind) 'CxOver))

;; the exception lifts one pair at the context that sees it
(v/assert kb '(siblingDisjointException reading_kind touching_kind) 'CxBraille)
(map #(v/disjoint? kb 'reading_kind 'touching_kind %) '[CxOver CxBraille])   ;=> (true false)
(v/disjoint? kb 'reading_kind 'hearing_kind 'CxBraille)         ;=> true
(v/ask? kb '(orthogonal reading_kind touching_kind) 'CxBraille) ;=> true
(v/assert kb '(reading_kind BrailleReading1) 'CxBraille)
(v/assert kb '(touching_kind BrailleReading1) 'CxBraille)
[(v/contradictions kb) (v/conflicts kb)]                        ;=> [[] []]

;; the audit names the exception and the mark it lifts
(->> (v/kb-integrity kb #{} 'CxBraille {:categories #{:orthogonal-over-separation}})
     :orthogonal-over-separation
     (map (fn [f] [(:sentence (:orthogonal f)) (map :sentence (:separated-by f))]))
     distinct)
;=> ([(siblingDisjointException reading_kind touching_kind) ((sibling_disjoint sensing_kind))])

;; a plain orthogonal beside the mark is a dilemma
(v/assert kb '(orthogonal reading_kind touching_kind) 'CxPlain)
(map :sentence (v/contradictions kb))
;=> ((contradicts (orthogonal reading_kind touching_kind) (sibling_disjoint sensing_kind)))
(v/disjoint? kb 'reading_kind 'touching_kind 'CxPlain)          ;=> true
```

**Why.**

- *Logical.* `core.txt` states `(genl siblingDisjointException orthogonal)`, so an
  exception entails the orthogonal of its pair.
- *Engine.* The exception exempts its one pair from the marks and leaves each type
  separated from everything else, as `hearing_kind` stays separated in CxBraille. The
  engine reads the exception at the reader: a context that sees the exception reads the
  pair apart, and a context above it or beside it, such as CxOver, reads the pair
  separated. A stated `disjoint` is no mark: a `disjoint` over the pair or over a
  supertype of each separates it whatever exception is stated. The exception then
  clashes through the orthogonal it entails, and the clash's verdict is read by strength
  as a stated `orthogonal`'s is.
- *Maintenance.* An exception silently undoes a separation the mark states. `kb-integrity`'s
  `:orthogonal-over-separation` category exists because `disjoint?` reads the exempted
  pair apart and `conflicts` has nothing to report. `kb-integrity` lists each such finding
  twice, as two equal maps, and the session removes the copy with `distinct`.

**Why not the other ways.** A plain `orthogonal` beside a mark that separates the pair is
placed against the mark as a nogood, because `orthogonal` exempts nothing, and the nogood's
verdict is read by strength ([Belief and defeat](belief-and-defeat.md#three-verdicts)). The
session's mark and `orthogonal` are both `:default`, so CxPlain holds a dilemma and reads
the pair separated.
Retracting the mark gives up the separation of every other pair it covers.

**Audit.** Every `siblingDisjointException` appears in `kb-integrity`'s
`:orthogonal-over-separation` findings with the mark it lifts. Confirm the mark is meant,
and name the witness the exception rests on.
