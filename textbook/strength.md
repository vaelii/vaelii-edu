# Strength

- **Covers:** the two strengths, `:monotonic` and `:default`; how a text file states each;
  how a conclusion's strength follows from what it rests on; the forced-monotonic set; the
  strength of a separation a fiction may break.
- **Not here:** what strength decides when two sentences clash → [Belief and
  defeat](belief-and-defeat.md); where a fiction context sits → [Contexts](contexts.md); choosing a default
  rule over a list of cases → [Default or enumerate](default-or-enumerate.md); exceptions to a rule →
  [Exceptions](exceptions.md).
- **Assumes:** [Belief and defeat](belief-and-defeat.md), [Disjointness](disjointness.md), [Contexts](contexts.md).

Every assertion carries one of two strengths. `:monotonic` is known-true and is never
defeated. `:default` is defeasible, and most of a common-sense KB is stated at it. The
order is total, `:monotonic` above `:default`, and derivation adds no third class.

This chapter introduces one read, `defeat-class`. Given a believed handle, it returns the
handle's defeat-class, `:monotonic` or `:default`: the class belief is computed with
([Belief and defeat](belief-and-defeat.md#three-verdicts)).

## Known-true or typical

**Practice.** State a sentence `:monotonic` when it is true of every case the KB will ever
hold: a definition, a classification fixed by the meaning of the terms, a relation mark.
State it `:default` when it holds typically and an exception is possible. In a text file,
wrap a known-true sentence in `set/monotonic`; a sentence with no wrapper is `:default`.

**Example.** `abstract.txt` states the marks of `typeLargerThan` known-true, and `CxBiology.txt`
states mortality as a default rule:

```clojure
(set/monotonic (transitive typeLargerThan))
(set/defaultRule (set/forwardRule (implies (and (organism ?x)) (mortal ?x))))
```

The `comment` on `mortal` in `life.txt` reads "Asserted as a default of every organism, so
it is defeasible: something known not to die defeats it instead of contradicting the KB."

**What the engine concludes.** A dog's mortality meets a known-true denial. The session
re-asserts the denial at `:default`, and then narrows it by retracting it first.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStr CxWell) 'CxUniverse)
(defn class-of [s] (v/defeat-class kb (v/handle-of kb s 'CxStr)))

;; the typical claim: mortality concluded at :default
(v/assert kb '(dog Rex) 'CxStr)
(class-of '(mortal Rex))                                ;=> :default

;; a known-true contrary defeats it
(v/assert kb '(not (mortal Rex)) 'CxStr {:strength :monotonic})
(v/ask? kb '(mortal Rex) 'CxStr)                        ;=> false

;; a re-assert at :default keeps the stronger strength
(v/assert kb '(not (mortal Rex)) 'CxStr)
(class-of '(not (mortal Rex)))                          ;=> :monotonic

;; one change: narrowing is a retraction and a re-assert
(v/retract! kb (v/handle-of kb '(not (mortal Rex)) 'CxStr))
(v/assert kb '(not (mortal Rex)) 'CxStr)
(class-of '(not (mortal Rex)))                          ;=> :default
[(v/ask? kb '(mortal Rex) 'CxStr) (v/ask? kb '(not (mortal Rex)) 'CxStr)]
;=> [true true]
```

**Why.**

- *Logical.* A `:monotonic` sentence is a claim with no exceptions. A `:default` one is a
  claim the KB gives up when a stronger sentence contradicts it.
- *Engine.* A clash is a nogood, and its members' defeat-classes give its verdict
  ([Belief and defeat](belief-and-defeat.md#three-verdicts)). The known-true denial
  defeats the `:default` mortality, and the `:default` denial leaves a dilemma.
- *Engine.* A re-assert takes the stronger of the two strengths
  ([Belief and defeat](belief-and-defeat.md#a-dilemma-left-standing)), so the second
  write of the denial leaves it `:monotonic`. Narrowing a sentence to `:default` is a
  retraction and a re-assert.
- *Maintenance.* A sentence stated `:monotonic` turns every later contrary sentence into
  a loser or a hard clash, so the author who writes it commits every later author to it.

**Why not the other ways.** Stating everything `:monotonic` turns each exception into a
hard clash nobody can resolve by adding knowledge
([Belief and defeat](belief-and-defeat.md#three-verdicts)). Stating a definition `:default`
lets a mistaken fact defeat it with no report, where a `:monotonic` definition holds and the
mistake is reported. The session states one `genl` edge at each strength and contradicts
each with a mistaken `:default` denial:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStr CxWell) 'CxUniverse)
(v/assert kb '(genl puppy dog) 'CxStr)
(v/assert kb '(genl kitten cat) 'CxStr {:strength :monotonic})
(v/assert kb '(puppy Rex) 'CxStr)
(v/assert kb '(kitten Tom) 'CxStr)
(v/assert kb '(not (dog Rex)) 'CxStr)
(v/assert kb '(not (cat Tom)) 'CxStr)
[(v/ask? kb '(dog Rex) 'CxStr) (v/ask? kb '(cat Tom) 'CxStr)]
;=> [false true]
(map :sentence (v/contradictions kb))
;=> ((contradicts (kitten Tom) (not (cat Tom))))
```

The denial stops what the `:default` edge reads off `(puppy Rex)`, and nothing reports
the undercut ([Belief and defeat](belief-and-defeat.md#undercut-and-rebut)).

**Audit.** For each `set/monotonic` in a change, name the case that would break it and say
why the case cannot exist. Read `conflicts` after the load: each entry is a pair of
known-true sentences, and at least one of them is false.

## A conclusion is as strong as what it rests on

**Practice.** Decide the strength of a rule's conclusions by the rule's form. A bare rule
passes on the strength of its antecedents. Use `set/defaultRule` when the rule itself is
the defeasible step.

**Example.** `CxKinship.txt` states grandparenthood from two parenthood facts as a bare
rule, so two `:monotonic` `parentOf` facts conclude a `:monotonic` `grandparentOf`, and a
`:default` one among them concludes a `:default` `grandparentOf`:

```clojure
(set/forwardRule (implies (and (parentOf ?x ?y) (parentOf ?y ?z)) (grandparentOf ?x ?z)))
```

**What the engine concludes.** The session reads the class of each conclusion: from two
known-true facts, from one default fact among them, from a known-true fact through a
`set/defaultRule`, and through a `:default` predicate edge. It then restates the default
fact known-true.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStr CxWell) 'CxUniverse)
(defn class-of [s] (v/defeat-class kb (v/handle-of kb s 'CxStr)))

;; a bare rule over two known-true facts
(v/assert kb '(parentOf Ann Bob) 'CxStr {:strength :monotonic})
(v/assert kb '(parentOf Bob Cid) 'CxStr {:strength :monotonic})
(class-of '(grandparentOf Ann Cid))                     ;=> :monotonic

;; a :default fact among the antecedents
(v/assert kb '(parentOf Cid Dan) 'CxStr)
(class-of '(grandparentOf Bob Dan))                     ;=> :default

;; a set/defaultRule over a known-true fact
(v/assert kb '(dog Max) 'CxStr {:strength :monotonic})
(class-of '(mortal Max))                                ;=> :default

;; a :default predicate edge the match climbed
(v/assert kb '(genl fosterParentOf parentOf) 'CxStr)
(v/assert kb '(fosterParentOf Eve Ann) 'CxStr {:strength :monotonic})
(class-of '(grandparentOf Eve Bob))                     ;=> :default

;; one change: the default fact restated known-true raises its conclusion
(v/assert kb '(parentOf Cid Dan) 'CxStr {:strength :monotonic})
(class-of '(grandparentOf Bob Dan))                     ;=> :monotonic
```

**Why.**

- *Engine.* A firing confers the lower of the rule's own strength and the weakest of its
  antecedents' classes. A bare rule confers `:monotonic`, so its conclusion is capped by
  what it rests on. A `set/defaultRule` confers `:default`. A guarded rule, one with an
  `(unknown S)` antecedent ([Negation](negation.md)) or an `exceptWhen` stored against it
  ([Exceptions](exceptions.md)), confers `:default`
  whatever its antecedents, since a blocker arriving takes the conclusion OUT.
- *Engine.* The taxonomy edges a firing names are grounds as the facts are. The
  `:default` edge from `fosterParentOf` to `parentOf` caps the conclusion over Eve at
  `:default`.
- *Engine.* The class follows the support as it changes. The re-assert of
  `(parentOf Cid Dan)` at `:monotonic` relabels the firing that rests on it, and the
  conclusion's class rises with no new write.
- *Maintenance.* A known-true premise reaches its conclusions as known-true with no
  wrapper on the rule, and a default premise reaches them as a default. A denial of
  either strength stops what a `:default` `genl` edge reads off one membership
  ([Belief and defeat](belief-and-defeat.md#undercut-and-rebut)).

**Why not the other ways.** A `set/defaultRule` over known-true facts makes every
conclusion defeasible, including ones that follow by definition, as `(mortal Max)` is. A
bare rule whose step is itself only typical concludes `:monotonic` from known-true
premises, and a later exception then meets a hard clash.

**Audit.** For each rule, say whether the step from antecedents to consequent can fail when
the antecedents hold. If it can, the rule is a `set/defaultRule` or carries an
`exceptWhen`.

## The forced-monotonic set

**Practice.** Know which predicates the engine holds forced-monotonic before choosing a
strength for one of their sentences. A forced-monotonic sentence written `:default` is
stored at `:default`, and the strength does not let it lose a nogood.

**Example.** `core.txt` declares the set in the `comment` on `forced_monotonic_predicate`.
The comment lists `genlCx`, the relation marks, the function classes, the arity bindings
and policies, the term kinds, the numeric comparators and their quantity twins, the
argument declarations, the correspondence premises, `except`, `exceptWhen`, the equality
relations and `inverse`. The file states each member, and states that `orthogonal` is not
one:

```clojure
(forced_monotonic_predicate genlCx)
(not (forced_monotonic_predicate orthogonal))
```

**What the engine concludes.** The session writes the forced-monotonic mark `irreflexive`
at `:default` and denies it known-true. A rule then concludes the mark from an antecedent
outside the set, and the one change declares that antecedent's predicate forced-monotonic.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStr CxWell) 'CxUniverse)

;; a forced-monotonic mark written :default keeps its written strength
(v/assert kb '(irreflexive outranks) 'CxStr)
(v/defeat-class kb (v/handle-of kb '(irreflexive outranks) 'CxStr))   ;=> :default

;; a known-true denial loses to it
(v/assert kb '(not (irreflexive outranks)) 'CxStr {:strength :monotonic})
[(v/ask? kb '(irreflexive outranks) 'CxStr) (v/ask? kb '(not (irreflexive outranks)) 'CxStr)]
;=> [true false]
(:reason (v/why-not kb '(not (irreflexive outranks)) 'CxStr))         ;=> :defeated

;; a rule whose antecedent is outside the set concludes the mark with no support
(v/assert-rule kb '[(ranking_relation ?r)] '(irreflexive ?r) 'CxStr {:direction :forward})
(v/assert kb '(ranking_relation precedes) 'CxStr {:strength :monotonic})
(v/ask? kb '(irreflexive precedes) 'CxStr)              ;=> false
(map :sentence (filter #(= :forced-conclusion (:violation %)) (v/violations kb)))
;=> ((irreflexive precedes))

;; one change: the antecedent's predicate declared forced-monotonic
(v/assert kb '(forced_monotonic_predicate ranking_relation) 'CxStr)
(v/ask? kb '(irreflexive precedes) 'CxStr)              ;=> true
(filter #(= :forced-conclusion (:violation %)) (v/violations kb))     ;=> ()
```

**Why.**

- *Engine.* A forced-monotonic sentence is never the loser of a nogood, and a denial of it
  loses to it at either strength. The mark written `:default` reads back `:default` and
  still defeats the known-true denial. A forced-monotonic sentence goes OUT only by
  retraction.
- *Engine.* A rule concludes a forced-monotonic sentence with support only when every
  antecedent is forced-monotonic and the rule carries no `unknown`, `exceptWhen` or
  `set/defaultRule`. Any other firing that concludes one supports nothing and is reported
  as a `:forced-conclusion` violation, whatever the strength of its antecedent.
  `(forced_monotonic_predicate P)` is a switch: asserting it recomputes belief over what
  `P` reaches, so the firing over `precedes` gains its support.
- *Engine.* A forced-monotonic sentence keeps its written strength as a cap on what is
  derived from it. A firing of a rule whose antecedent is a `:default` declaration is
  `:default`. A `genlCx` edge is the one exception and confers `:monotonic` at any
  strength.
- *Engine.* The separations, `disjoint`, `covering`, `partition`, `sibling_disjoint` and
  `siblingDisjointException`, are not in the set. A separation keeps its written strength
  and is a ground of the membership nogood, never a member, so the verdict weighs the
  memberships alone. A stronger denial defeats a separation at the denial's context and
  below, and every membership nogood resting on it is hidden there
  ([catbus principle](#catbus-principle)).
- *Engine.* `orthogonal` keeps its written strength, and the strength decides its own
  clash with a separation or a `genl` path between the pair
  ([Identity](identity.md#what-ends-a-member)).
- *Maintenance.* The written strength of a forced-monotonic sentence still records the
  author's claim, and a reader of the file sees it.

**Why not the other ways.** A denial stated to defeat a forced-monotonic sentence loses,
as the session shows. To remove one from a context and below, state an `except`
([Contexts](contexts.md#except)); to remove it everywhere, retract it.

**Audit.** For each `:default` sentence of a forced-monotonic predicate, confirm the
author means the strength as a record of the claim, and does not expect a nogood to defeat
the sentence. Read `violations` for `:forced-conclusion` entries after a change adds a rule
concluding a member of the set.

## catbus principle
*State a separation monotonic until a real fiction shows a member of both types*

**Practice.** State a separation `:monotonic` in `CxUniverse` unless an existing fictional
work shows a member of both types. One such work is enough: state the `CxUniverse`
separation at `:default`, restate it `:monotonic` in `CxRealWorld`, which fiction contexts
do not see, and deny it `:monotonic` in the fiction's context. When one type is a `genl` of
another, a separation of the supertype reaches the pair as well, so the fiction denies
each separation over a supertype of the two types. A hypothetical example is
not enough. A type may be a theory's own term, in a context `CxRealWorld` does not see.
Restate such a separation in a context below both `CxRealWorld` and the theory, and place
the real-world contexts that use the theory below that one.

**Example.** The Catbus in *My Neighbor Totoro* is both a cat and a bus. `abstract.txt`
states the two separations it breaks at `:default`, between two that are `:monotonic`:

```clojure
(disjoint animal vehicle)
(disjoint agent vehicle)
(set/monotonic (disjoint building furniture))
(set/monotonic (disjoint building vehicle))
```

The note above the first reads "animal and vehicle are disjoint at the default strength
rather than monotonic: the Catbus in My Neighbor Totoro is both a cat and a bus". The note
continues that a context for that film below CxWell may deny the default monotonic, and
that CxRealWorld restates the separation monotonic. An animal is an agent, so
`(disjoint agent vehicle)` reaches the Catbus too, and the fiction denies it as well.
`CxRealWorld.txt` states `(set/monotonic (disjoint animal vehicle))` and
`(set/monotonic (disjoint agent vehicle))`. The fiction's context states the overlap:

```clojure composed
;; in CxTotoro, a context under CxWell beside CxRealWorld
(set/monotonic (not (disjoint animal vehicle)))
(set/monotonic (not (disjoint agent vehicle)))
(set/monotonic (cat Catbus))
(set/monotonic (bus Catbus))
```

**What the engine concludes.** The session reads the two copies of the separation, states
the fiction, a second fiction with no denial, and a real-world case. The shipped KB has no
`bus` type, so the session states each vehicle membership directly. The one change states
the `CxUniverse` separation `:monotonic`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/defeat-class kb (v/handle-of kb '(disjoint animal vehicle) 'CxUniverse))    ;=> :default
(v/defeat-class kb (v/handle-of kb '(disjoint animal vehicle) 'CxRealWorld))   ;=> :monotonic
(v/defeat-class kb (v/handle-of kb '(disjoint agent vehicle) 'CxUniverse))     ;=> :default
(v/defeat-class kb (v/handle-of kb '(disjoint agent vehicle) 'CxRealWorld))    ;=> :monotonic

;; the fiction denies the separations and holds the overlap
(v/assert kb '(genlCx CxTotoro CxWell) 'CxUniverse)
(v/assert kb '(not (disjoint animal vehicle)) 'CxTotoro {:strength :monotonic})
(v/assert kb '(not (disjoint agent vehicle)) 'CxTotoro {:strength :monotonic})
(v/assert kb '(cat Catbus) 'CxTotoro {:strength :monotonic})
(v/assert kb '(vehicle Catbus) 'CxTotoro {:strength :monotonic})
[(v/ask? kb '(cat Catbus) 'CxTotoro) (v/ask? kb '(vehicle Catbus) 'CxTotoro)]
;=> [true true]
[(v/contradictions kb) (v/conflicts kb)]                ;=> [[] []]
(let [r (first (v/conflicts kb {:defeats? true}))]
  [(:sentence (:loser r)) (:placed-in r)])
;=> [(disjoint agent vehicle) [CxTotoro]]

;; a fiction with no denial: two :default memberships are a dilemma
(v/assert kb '(genlCx CxNovel CxWell) 'CxUniverse)
(v/assert kb '(cat Kitbus) 'CxNovel)
(v/assert kb '(vehicle Kitbus) 'CxNovel)
(:verdict (v/argue kb '(vehicle Kitbus) 'CxNovel))      ;=> :contradiction

;; the real world: a known-true cat beside a :default vehicle membership
(v/assert kb '(genlCx CxCity CxRealWorld) 'CxUniverse)
(v/assert kb '(cat Tram) 'CxCity {:strength :monotonic})
(v/assert kb '(vehicle Tram) 'CxCity)
[(v/ask? kb '(cat Tram) 'CxCity) (v/ask? kb '(vehicle Tram) 'CxCity)]
;=> [true false]

;; one change: the CxUniverse separation stated :monotonic
(v/assert kb '(disjoint animal vehicle) 'CxUniverse {:strength :monotonic})
(v/ask? kb '(disjoint animal vehicle) 'CxTotoro)        ;=> true
(map :sentence (v/conflicts kb))
;=> ((contradicts (cat Catbus) (vehicle Catbus))
;    (contradicts (disjoint animal vehicle) (not (disjoint animal vehicle))))
```

<!-- figure {:term CxWell} -->
![The fictions `CxTotoro` and `CxNovel` sit beside `CxRealWorld` below `CxWell`, and the real-world `CxCity` sits below `CxRealWorld`.](figures/strength-1.svg)

**Why.**

- *Logical.* The default strength says the separation holds of the real world and of
  ordinary cases and that a fiction may break it. The `CxRealWorld` copy says the real
  world never does.
- *Engine.* The fiction's `:monotonic` denials and the `:default` `CxUniverse` separations
  are nogoods, and each separation loses at the fiction's context and below. The
  membership nogood over the catbus rests on the separations, so it is hidden there: both
  memberships stay believed, and neither report lists them. `CxRealWorld` does not see the
  fiction, and its `:monotonic` copies are never defeated.
- *Engine.* A fiction that states both memberships and no denial leaves the separation
  standing. The membership verdict then reads the members' strengths alone, and two
  `:default` memberships are a dilemma. Below `CxRealWorld`, a `:monotonic` cat membership
  beside a `:default` vehicle membership defeats the vehicle membership
  ([Belief and defeat](belief-and-defeat.md#three-verdicts)). The default strength also
  caps at `:default` a firing whose antecedent is the separation.
- *Engine.* A `:monotonic` separation in `CxUniverse` meets the fiction's `:monotonic`
  denial as a tie, so the fiction holds hard clashes and believes the separation again.
- *Engine.* A copy is read where it is stored, and `CxRealWorld` sees no opt-in theory. A
  copy there that names the theory's own term names a term with no comment and no
  rigidity kind in that context, and the Specified audits report it
  ([Claims about kinds](claims-about-kinds.md#the-predall-family)). A copy in a context
  below both sees the term's block.
- *Maintenance.* The strength and the restatement record, in the KB, which separations a
  known fiction breaks. A reader of `abstract.txt` sees the decision and its reason beside
  the sentence.

**Why not the other ways.** A hypothetical member of two types exists for nearly every
separation, so accepting one would weaken every separation in the KB. A fiction placed
below `CxRealWorld` holds no overlap the real world rules out
([Contexts](contexts.md#the-real-world-and-fiction)). A copy in `CxRealWorld` of a
separation an opt-in theory states names a term `CxRealWorld` does not see. The session
states a toy theory in a context of its own:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(doseq [s '[(unary_predicate plush_toy)
            (comment plush_toy "A soft toy stuffed with filling and covered in fabric.")]]
  (v/assert kb s 'CxToys))
(v/assert kb '(time_invariant_relation plush_toy) 'CxToys {:strength :monotonic})
(v/assert kb '(genl plush_toy made) 'CxToys {:strength :monotonic})
(v/assert kb '(disjoint plush_toy person) 'CxToys)

;; the known-true copy in CxRealWorld names a term CxRealWorld does not see
(v/assert kb '(disjoint plush_toy person) 'CxRealWorld {:strength :monotonic})
(v/ask kb '(comment plush_toy ?c) 'CxRealWorld)          ;=> ()
(let [r (v/kb-integrity kb #{'plush_toy} 'CxToys
                        {:categories #{:all-specified-violations :type-specified-violations}})]
  (set (keys (merge (:all-specified-violations r) (:type-specified-violations r)))))
;=> #{[predAllQuotedSpecified comment symbol] [typeAllSpecified rigidity_kind relation]}
```

**Audit.** For every `:default` separation in `CxUniverse` with a `:monotonic` copy in
`CxRealWorld`, name the fictional work and the member that justify it. For every
`:default` separation without a copy, either name the work and add the copy, or restate
the separation `:monotonic`. For each copy that names a theory's own term, confirm with
`sees?` that the copy's context sees the theory.
