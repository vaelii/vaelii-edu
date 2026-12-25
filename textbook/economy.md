# The economy of statements

- **Covers:** stating the strongest true sentence; representing each distinction once;
  reifying a query of several literals that is asked often; and leaving unstated what the
  KB already derives, with the two marked exceptions.
- **Not here:** the strongest form applied to parents → [The parent](parent.md), to
  separations → [Disjointness](disjointness.md) and [Covers and partitions](covers.md), and to argument
  types → [Argument types](argument-types.md); searching for an existing representation →
  [Search first](search-first.md).
- **Assumes:** [True and useful](true-and-useful.md), [Representation over code over prose](representation.md).

Four principles keep a KB economical. **strongest form** picks the sentence, **DRY**
(don't repeat yourself) picks the representation, **reify a repeated join** names a
recurring query once, and **state it once** decides whether a sentence that follows from
others is written at all. Each keeps a sentence, a representation or a query from being
stated twice. Vaelii derives a great deal from little, through the `genl` closure,
inherited separations and argument-type entailment, so a sentence the engine could have
derived is a second source for the same belief.

## strongest form

*State knowledge in its strongest form*

**specPrinciple:** tightest parent, partition over disjoint, classify before you constrain, room for theory revision

**Practice.** If you are about to assert P, and Q is also true and Q implies P, assert Q.

- **Instances.** Use the most specific true type. If it does not exist, mint it, with its
  `genl`, rather than settle for the general one.
- **Argument types.** Type each argument position as tightly as the truth allows. If only
  one kind of thing can fill a position, the declaration names that kind.
- **Disjointness.** State a separation at the highest level at which it is true. Once
  `(disjoint A B)` holds, a separation of a subtype of A from B is not stated as well.

**Example.** A dog in the test world is stated a `dog`, and `(mammal Muffet)` and
`(animal Muffet)` follow:

```clojure
(dog Muffet)
```

Argument positions name the one kind that fills them (life.txt, society.txt):

```clojure
(arg eats 2 food)
(arg birthDate 2 uninterrupted_time)
(arg speaks 2 language)
```

Separations sit at the top of what they separate, as
[Disjointness](disjointness.md#a-separation-at-its-highest-level) shows for abstract.txt's separations of
`mechanism`.

**What the engine concludes.** The session states one dog and one meal, and reads the
weaker sentences each one entails, with the level `escalate` answers one of them at
([Asking the KB](asking.md#the-level-that-answers)). The change adds a kind below `dog`
with one edge, and one member of it. A last term is stated only `animal`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEco CxWell) 'CxUniverse)
(v/assert kb '(dog Muffet) 'CxEco)

;; the weaker memberships, and a separation from above, follow from the strongest one
(map #(v/ask? kb (list % 'Muffet) 'CxEco) '[mammal animal organism])    ;=> (true true true)
(:level (v/escalate kb '(mammal Muffet) 'CxEco))                         ;=> 4
(v/ask? kb '(not (building Muffet)) 'CxEco)                              ;=> true

;; a tight argument type concludes its filler's type
(v/assert kb '(eats Muffet Bone1) 'CxEco)
(v/ask? kb '(food Bone1) 'CxEco)                                         ;=> true

;; a kind added below dog gets all of it from one edge
(v/assert kb '(genl sheepdog dog) 'CxEco)
(v/assert kb '(sheepdog Shep) 'CxEco)
(map #(v/ask? kb (list % 'Shep) 'CxEco) '[mammal animal organism])      ;=> (true true true)
(v/ask? kb '(not (building Shep)) 'CxEco)                                ;=> true

;; a term stated only animal gets what is stated above animal, and nothing below it
(v/assert kb '(animal Rover) 'CxEco)
(map #(v/ask? kb (list % 'Rover) 'CxEco) '[mammal mortal])              ;=> (false true)
```

**Why.**

- *Logical.* Q entails P, so a KB holding Q holds P as well, and a KB holding only P has
  lost Q.
- *Engine.* `(mammal Muffet)` answers at level 4, the `genl` walk up from the one stated
  membership, and no weaker membership is stored. The denial of `building` comes from a
  separation stated far above `dog`, inherited by every subtype of each side.
  `(food Bone1)` comes from the entailing reading of argument types, which derives the
  declared type for each argument that fills the position. The tighter the declaration,
  the more each fact concludes.
- *Engine.* Matching a unary antecedent fans out over the `specs` closure
  ([True and useful](true-and-useful.md#no-oe-calligraphy)). The converse does not hold: a
  rule or a claim on `dog` or `mammal` never reaches a term stated only `animal`. `Rover`
  is concluded mortal by CxBiology's default on `organism`, and is not concluded a mammal.
- *Maintenance.* A strong statement keeps working as the KB grows. `sheepdog` above got
  every membership and the separation from one edge. A weak statement needs a companion
  statement for each new member, and the companion an author forgets is a pair the KB
  cannot rule out.

**Why not the other ways.**

- **A general instance type.** A term stated `bird` when it is a penguin misses every
  penguin rule. CxBiology concludes `(not (able ?x flying))` from `(penguin ?x)`, and
  that conclusion never reaches it.
- **An argument type broader than the truth.** The declaration derives a weaker membership
  than the facts support, and a declaration of `thing` derives none, so it rules out
  nothing and types nothing.
- **An argument type narrower than the truth.** The declaration derives a false
  membership for each filler outside the narrow type, as `agent` at `doneBy`'s doer
  position does ([True and useful](true-and-useful.md#no-oe-calligraphy)).
- **A separation low in the hierarchy.** Each sibling then needs its own line, and a kind
  added later is unseparated until someone writes another.

The session states one penguin `bird` and one `penguin`. The term stated `bird` gets the
flight default, which is false of it:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEco CxWell) 'CxUniverse)
(v/assert kb '(bird Pingu) 'CxEco)
(v/assert kb '(penguin Percy) 'CxEco)
[(v/ask? kb '(able Pingu flying) 'CxEco) (v/ask? kb '(not (able Pingu flying)) 'CxEco)]
;=> [true false]
[(v/ask? kb '(able Percy flying) 'CxEco) (v/ask? kb '(not (able Percy flying)) 'CxEco)]
;=> [false true]
```

**Audit.** For every line of a change, ask whether a more specific true fact entails it.
`kb-integrity` with `:categories #{:derivable-stated-edge}` reports each stated `genl` or
`disjoint` that still holds with that statement removed, with the path or the other
separation that derives it. `kb-quality`'s `:declarations` reading
([The audit sequence](audit-sequence.md)) lists under `:typed-thing` each declaration that
types a position `thing`, with its predicate's stored extent, so a reviewer can ask
whether a narrower type is true of every filler.

## DRY

*Don't repeat yourself (DRY): represent each distinction once*

**specPrinciple:** factor out commonalities, look before you mint, state it once

**Practice.** Represent each distinction once at the vocabulary level. When the same thing
has two representations, merge them where feasible. Merging is infeasible when the two
encodings put some dimension (time, modality, provenance) in structurally different
places. Then keep both, bridge them with explicit rules, and say why in a comment.
Instance-level duplication can be correct: two sources asserting one fact, kept apart for
provenance, are two claims.

**Example.** `parentOf` is the primitive of the kinship theory, and `childOf` is declared
its inverse rather than asserted beside it (life.txt):

```clojure
(inverse parentOf childOf)
```

`fatherOf` and `motherOf` are narrower relations, not second encodings, and CxKinship
places each under the primitive with its arguments exchanged:

```clojure
(genlInverse fatherOf parentOf)
```

**What the engine concludes.** The session states one `parentOf` fact and one `fatherOf`
fact, and reads `childOf` from both. The change retracts the `parentOf` fact.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEco CxWell) 'CxUniverse)
(def ann-tom (v/assert kb '(parentOf Ann Tom) 'CxEco))
(v/assert kb '(fatherOf Tom Bob) 'CxEco)

;; the inverse answers childOf, and the narrower relation answers parentOf
(v/ask? kb '(childOf Tom Ann) 'CxEco)                    ;=> true
(v/handle-of kb '(childOf Tom Ann) 'CxEco)               ;=> nil
(v/ask? kb '(parentOf Bob Tom) 'CxEco)                   ;=> true
(set (v/ask kb '(childOf Tom ?p) 'CxEco))                ;=> #{{?p Ann} {?p Bob}}

;; retracting the one fact withdraws its other reading
(v/retract! kb ann-tom)
(set (v/ask kb '(childOf Tom ?p) 'CxEco))                ;=> #{{?p Bob}}
```

A Davidsonian event encoding and an n-ary predicate for the same happening are the
standard case where a merge is infeasible: the event encoding states the time as a fact
about the event, and the n-ary predicate takes it from the context the fact holds in.
[Events](events.md) states the bridge.

**Why.**

- *Logical.* Two encodings of one thing are two predicates that the KB does not know to be
  equivalent. Nothing asserts that a fact in one has a counterpart in the other, so the
  two can contradict each other with no sentence in the KB saying so.
- *Engine.* `(childOf Tom Ann)` has no handle: the inverse prover answers it from the
  `parentOf` fact at the read, so retracting the fact withdraws the answer with no second
  retraction. The `fatherOf` fact answers both readings through `genlInverse`, so a query
  on `childOf` reaches facts stated in three predicates.
- *Engine.* A query matches one functor, a rule fires on the predicates its antecedents
  name, and an argument declaration or a separation constrains the predicate it is stated
  on. Each mechanism therefore reads one encoding and misses the other. With one
  representation, every query, rule and declaration reaches every fact.
- *Maintenance.* Authors add facts to one encoding and rules to the other, and the two
  drift apart. A reader cannot tell which encoding is current, and a change to one leaves
  the other stale.

**DRY** loses to **no silent side effects**
([Revising a theory](revising.md#no-silent-side-effects)) when the two conflict.

**Why not the other ways.** Two independent predicates kept in step by a pair of copying
rules restate a declaration the engine implements. `kb-integrity` takes a candidate set, a
context and a set of categories, returns the findings of each category, and stores
nothing. Its `:rule-macro` pass reads the pair `(P ?a ?b) ⇒ (Q ?a ?b)` and
`(Q ?a ?b) ⇒ (P ?a ?b)` as the two `genl` declarations it repeats, and the pair
`(P ?a ?b) ⇒ (Q ?b ?a)` and `(Q ?a ?b) ⇒ (P ?b ?a)` as the `inverse` declaration. The
session writes the copying pair:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEco CxWell) 'CxUniverse)
(v/assert kb '(binary_predicate residesIn) 'CxEco)
(v/assert-rule kb '[(residesIn ?a ?b)] '(livesIn ?a ?b) 'CxEco {:direction :forward})
(v/assert-rule kb '[(livesIn ?a ?b)] '(residesIn ?a ?b) 'CxEco {:direction :forward})
(map (juxt :sentence :declaration)
     (:rule-macro (v/kb-integrity kb #{} 'CxEco {:categories #{:rule-macro}})))
;=> ([(implies (livesIn ?a ?b) (residesIn ?a ?b)) (genl livesIn residesIn)]
;    [(implies (residesIn ?a ?b) (livesIn ?a ?b)) (genl residesIn livesIn)])
```

A merge across a dimension the two encodings place differently loses that dimension for
one of them, which is why the bridge with its comment is the form there.

**Audit.** For each new term, search for an existing representation of the same
distinction ([Search first](search-first.md)). `kb-integrity`'s `:rule-macro` category
reports rules that restate an engine declaration, and `kb-quality`'s `:subsumption`
reading lists each rule that another stored rule already covers. Each kept pair of
encodings has a comment naming the dimension that blocks the merge.

## reify a repeated join

*Reify a query of several literals that gets asked often*

**genlPrinciple:** factor out commonalities

**Practice.** When a query of two or more literals is asked in several places, or a rule
concludes something from that join, state the join once as a predicate of its own, with a
defining rule. Decide separately whether the defining rule runs forward or backward. A
rule whose antecedent restates another rule's antecedent, or the body of a definition,
copies a decision the KB already makes in one place. Name the concept the copied literals
join and derive it once, or read the existing rule that owns the decision. Where the
engine cannot read that rule from the copy's position, the gap is an engine limitation to
file as an issue. Keeping the copy weakens the ontology, so it needs an explicit decision
(**ontology over quirk**) and a comment naming the rule it restates and the issue that
tracks the gap.

**Example.** `CxKinship.txt` names grandparenthood once, over two `parentOf` literals:

```clojure
(set/forwardRule (implies (and (parentOf ?x ?y) (parentOf ?y ?z)) (grandparentOf ?x ?z)))
```

**What the engine concludes.** The session states the rule in its context, states two
`parentOf` facts, and reads the conclusion. The change retracts the middle link.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEco CxWell) 'CxUniverse)
(v/assert kb '(set/forwardRule (implies (and (parentOf ?x ?y) (parentOf ?y ?z))
                                        (grandparentOf ?x ?z))) 'CxEco)
(v/assert kb '(parentOf Ann Tom) 'CxEco)
(v/assert kb '(parentOf Tom Bob) 'CxEco)
(v/ask? kb '(grandparentOf Ann Bob) 'CxEco)              ;=> true

;; the change: retract the middle link
(v/retract! kb (v/handle-of kb '(parentOf Tom Bob) 'CxEco))
(v/ask? kb '(grandparentOf Ann Bob) 'CxEco)              ;=> false
```

A rule concluded that a noticed defect had a cause on record at the time it was noticed.
Its antecedent restated, literal for literal, the inertia test that concludes `holdsAt`:
an initiating event before the noticing, and no terminating event the KB does not place
at or before that event or at or after the noticing. A change to how a terminating event
takes effect would then need edits to both rules. The decision belongs to the inertia
rules alone.

**Why.**

- *Logical.* The reified predicate names the join the source states, so a sentence about a
  grandparent is one sentence rather than a query nobody wrote down.
- *Engine.* A query matches one functor, so a goal on `grandparentOf` reads the stored
  conclusion instead of joining two `parentOf` literals at every call site. A rule or a
  declaration stated on `grandparentOf` reads the same conclusion.
- *Engine.* A forward defining rule stores each conclusion with its own justification, so
  retracting a `parentOf` fact withdraws the `grandparentOf` conclusion.
- *Maintenance.* The join has one definition. A change to the definition reaches every
  caller, where a join copied into each query would be edited in each place. When the
  decision changes, every copy has to change with it, and a copy nobody finds still gives
  an answer the KB no longer gives anywhere else.

**Why not the other ways.** A join left in each query duplicates the condition, and a rule
that concludes something from a grandparent restates the join in its antecedent. A
backward defining rule answers the same goal without storing a conclusion; choose it when
no rule needs the conclusion as a stored fact, and the forward rule when one does.

**Audit.** For each predicate queried as a join of two or more literals in several places,
state it once as a reified predicate with a defining rule. `git grep` the literals to find
the call sites. For every new or changed rule whose antecedent restates another rule's
antecedent or a definition's body, name the existing rule that owns the decision, or a
case where the two should answer differently. Ask how many rules a change to the decision
would edit: more than one means the decision was copied. For every new domain-specific
term, ask how much a sibling for another domain would duplicate; anything more than the
sibling's own kind term and its own defining facts and rules needs a stated reason.

## state it once

*State it once: don't state what the KB already derives*

**genlPrinciple:** DRY

**Practice.** Leave unstated a fact that follows from facts already stated: a `genl`
implied by an intersection, a cover or a chain of edges, or a `disjoint` implied by a
partition ([Covers and partitions](covers.md)) or by two types' placements. An argument
declaration is not dropped for being derivable: each relation declares each of its
positions, even where a `genl` parent's declaration gives the type
([Argument types](argument-types.md#each-position-declared-on-the-relation)). Two
exceptions apply. A stated `genl` or `disjoint` kept under one is marked with an
`(acknowledgedFinding :derivable-stated-edge S "reason")` record naming the sentence and
the exception ([The vocabulary change](vocab-pr.md#acknowledged-findings)), and any other
kept sentence with a `;;` note saying which one:

- **Implementation.** The engine needs the fact stated, for one of two reasons:
  - The engine does not derive the fact. The fact is stated as a workaround while that
    absence holds, and its `;;` note names the absence: the issue, or the
    `implementationNote` that records it.
  - The fact must hold in a context that cannot see the facts it follows from.
- **Documentation.** Stating the fact makes the KB easier to read or browse, such as the
  parent edges an intersection implies.

The rule holds for comments too. A comment does not restate a definitional assertion: no
"the complement of X", no "with Y it partitions Z" and no bare member list when a
`partition`, `intersection` or `genl` says it. The comment says what membership means, and
leaves the examples to the term's example lines (`positiveExample`, `negativeExample`,
`borderlineExample` or their `…ExampleComment` siblings) and the structure to the
assertions.

**Example.** abstract.txt states the partition and leaves the part edges unstated, and its
note says so:

```clojure
;; Every tangible is made or natural, and no tangible is both.  The partition installs
;; the genl edges from made and from natural to tangible, so neither edge is stated.  A
;; tangible denied made is concluded natural.  The partition is a default: a beaver's dam
;; is listed under made, and a context that classes it natural excepts the partition.
(partition tangible made natural)
```

abstract.txt states `(genl spatial_event spatiotemporal)` because nothing entails the edge:
its note says `spatiotemporal` is no intersection. core.txt states `(genl situation
intangible)` although `(disjoint tangible situation)` and the partition of `thing` entail
it. The engine applies no cover to a type, so the second edge is a workaround under the
implementation exception, and its note names that absence:

```clojure
(set/monotonic (genl spatial_event spatiotemporal))
(set/monotonic (genl situation intangible))
```

For the documentation exception, space.txt writes each converse pair inert, so a reader
finds the pair while the spatial algebra computes converses itself and the inert sentence
supports no belief:

```clojure
(set/inert (inverse eastOf westOf))
```

**What the engine concludes.** The session states a partition and one of the edges it
installs, reads the `:derivable-stated-edge` finding for the stated edge, and then
retracts the partition.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEco CxWell) 'CxUniverse)
(def cover (v/assert kb '(partition craft boat aircraft) 'CxEco))
(v/assert kb '(genl aircraft craft) 'CxEco)

;; the partition installs both edges, and one is also stated by hand
(map #(v/ask? kb (list 'genl % 'craft) 'CxEco) '[boat aircraft])         ;=> (true true)
(->> (v/kb-integrity kb #{} 'CxEco {:categories #{:derivable-stated-edge}})
     :derivable-stated-edge
     (filter #(= 'CxEco (:context (:stated %))))
     (map (fn [f] [(:sentence (:stated f)) (map :sentence (:also-stated-by f))])))
;=> ([(genl aircraft craft) ((partition craft aircraft boat))])

;; retracting the partition: its edges go, and the stated copy stays
(v/retract! kb cover)
(map #(v/ask? kb (list 'genl % 'craft) 'CxEco) '[boat aircraft])         ;=> (false true)
```

**Why.**

- *Logical.* A derivable sentence adds no content: the KB with it and the KB without it
  have the same consequences.
- *Engine.* A stated sentence is a premise, and a premise is its own support under truth
  maintenance. A `partition` installs each part's `genl` edge supported by the partition
  sentex, so retracting or defeating the partition drops the edges with it. The stated
  `(genl aircraft craft)` above stays believed after the partition left, and asserts an
  edge nobody chose any more. The same holds for a `disjoint` stated below a separation
  that later moves: the restated pair keeps the separation alive where its source has
  gone.
- *Maintenance.* A reader of a redundant line cannot tell which line is the source and
  which the copy. When the source is revised, the copy is left behind. A marked exception
  tells the next reviewer that the redundancy was chosen and why, so they keep it or drop
  it on purpose.
- *Maintenance.* An argument declaration is a constraint on its own relation. Stated on
  the relation, it does not change when a parent's declaration is revised.

**state it once** loses to **no silent side effects**
([Revising a theory](revising.md#no-silent-side-effects)) for `arg` and the declarations
like it. An arg constraint is stated on every predicate of arity 2 and up, even where the
predicate's `genl` edges derive it.

**Why not the other ways.** Stating every derivable fact for completeness doubles the
premises that a single change must find and revise. Stating nothing for a reader, where an
inert or marked restatement would help, makes a term hard to browse. The two marked
exceptions keep both needs apart: the inert form documents without supporting belief, and
a marked premise is a known second source.

**Audit.** For every new `genl` or `disjoint`, ask whether the rest of the KB already
entails it, and drop it or mark which exception applies. Keep every `arg`, `genlArg` and
`quotedArg` that types a position of its own relation, under **no silent side effects**.
`kb-integrity` with
`:categories #{:derivable-stated-edge}` reports each stated `genl` or `disjoint` with
another supporter, as `:path` (an edge chain that reaches the same pair), `:also-stated-by`
or `:separated-by`, and carries the reason of its acknowledgment as `:acknowledged`. For
every comment, delete each clause that a definitional assertion already states.
