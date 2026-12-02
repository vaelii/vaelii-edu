# Truth, not provability

- **Covers:** stating a sentence in its natural form whatever the engine proves from it;
  a rule's antecedent as a condition; shipping the right ontology when it collides with
  an engine limit; and order independence.
- **Not here:** negation as failure and when a closed extent turns "not proved" into
  "false" → [Negation](negation.md); strength classes → [Strength](strength.md).
- **Assumes:** [True and useful](true-and-useful.md), [Representation over code over prose](representation.md).

An author writes what is true. The engine decides how to prove it. The two jobs stay
separate in Vaelii: the engine canonicalizes a sentence before it stores it, plans its
own search, and computes belief from the stored content alone. The KB therefore gains
nothing when an author shapes a sentence for the prover, and it loses whatever the
reshaping gave up.

## truth, not provability

*State what is true, not what the engine can prove*

**specPrinciple:** cut, not false

**Practice.** State true facts and rules in their natural form, without knowledge of the
inference engine. Write conjuncts in any order. Where the natural form costs too much or
proves less than it should, record the gap as an engine limitation and keep the form
(**ontology over quirk**, below). Read a failure to prove a sentence as "unknown", never
as evidence that the sentence is false.

**Example.** A type defined as the overlap of two others is stated with `intersection`
(abstract.txt):

```clojure
(set/monotonic (intersection causal_event causal event))
(set/monotonic (intersection spatial_event event spatial))
```

core.txt's rules for `intersection` derive both directions of the definition. Forward
rules install the edges `(genl causal_event causal)` and `(genl causal_event event)`, and a
generated rule concludes `(causal_event X)` from `(causal X)` and `(event X)`. The
generated rule needs the combined kind's arity, as
[Siblings and intersections](siblings.md#factor-out-commonalities) shows. A rule's
antecedents are written in the order a reader finds natural, as in abstract.txt's rule
that a tangible output of an intentionally initiated event is made:

```clojure
(set/forwardRule (implies (and (tangibleOutput ?e ?x) (performedBy ?e ?d)) (made ?x)))
```

**What the engine concludes.** The session defines `electromechanical_device` as the
intersection of `machine` and `electronic_device`, and declares the kind
`unary_predicate`, since the membership rule is generated only for a kind of known arity.
It writes one rule twice, with its antecedents in two orders, and compares the two
returned handles with `=`. It states a clock a machine and reads its membership in the
defined kind. The change states the clock's electronics.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxTruth CxWell) 'CxUniverse)
(v/assert kb '(unary_predicate electromechanical_device) 'CxTruth)
(v/assert kb '(set/monotonic (intersection electromechanical_device machine electronic_device))
          'CxTruth)

;; both directions of the definition
(v/ask? kb '(genl electromechanical_device machine) 'CxTruth)           ;=> true
(v/assert kb '(machine Fan1) 'CxTruth)
(v/assert kb '(electronic_device Fan1) 'CxTruth)
(v/ask? kb '(electromechanical_device Fan1) 'CxTruth)                   ;=> true

;; one rule, written with its antecedents in two orders, is stored once
(= (v/assert-rule kb '[(machine ?x) (powers ?x ?y)] '(powered ?y) 'CxTruth)
   (v/assert-rule kb '[(powers ?x ?y) (machine ?x)] '(powered ?y) 'CxTruth))   ;=> true

;; a machine with no electronics stated: neither the sentence nor its denial
(v/assert kb '(machine Clock1) 'CxTruth)
(v/ask? kb '(electromechanical_device Clock1) 'CxTruth)                 ;=> false
(v/ask? kb '(not (electromechanical_device Clock1)) 'CxTruth)           ;=> false

;; a later fact establishes it
(v/assert kb '(electronic_device Clock1) 'CxTruth)
(v/ask? kb '(electromechanical_device Clock1) 'CxTruth)                 ;=> true
```

**Why.**

- *Logical.* A conjunction is true or false whatever order its conjuncts are written in,
  and a sentence's truth is fixed by what it says about the world, not by the path a proof
  takes. A definition stated as two `genl` edges says that each member of the defined type
  is a member of both parents. It says nothing about a member of both parents, so the
  converse, which the definition asserts, is lost.
- *Engine.* The intersection's forward rules stored both `genl` edges at its write. The
  membership rule its generator wrote concluded `(electromechanical_device Fan1)` from the
  two memberships. Vaelii canonicalizes a rule's antecedents at storage, so the second
  `assert-rule` returns the first one's handle. The written order is not recoverable and
  cannot steer anything. A conjunctive goal is ordered by a cost-based planner, and
  `query-plan` shows the order it chose. Sentences identical up to variable names,
  antecedent order, symmetric argument order or comparison direction store as one handle.
- *Engine.* The engine reads open-world. For Clock1 it answers neither the membership
  nor its denial, so the sentence is unknown until the clock's electronics are stated. A
  negation is answered from a stated denial or from a mechanism that proves one, such as a
  separation the reader sees or a granted closed extent, never from a failed proof. A
  cover ([Covers and partitions](covers.md#partition-over-disjoint)), for example,
  concludes the remaining part of a whole only from believed denials of the other parts,
  never from parts that merely cannot be proved.
- *Maintenance.* A sentence shaped to one engine's search records a property of that
  engine. When the engine improves, the KB still says the weaker or stranger thing, and
  nothing reports it. A sentence in natural form keeps its meaning across engine versions,
  and a reader takes it at face value.

**Why not the other ways.**

- **Reshaping for proof.** Splitting a definition into the half the engine proves fastest,
  or reordering antecedents so a solver finds answers sooner, gives up meaning and buys no
  speed in Vaelii, since the planner and canonical form ignore the authored shape.
- **Reading failure as falsity.** Asserting `(not S)` because `S` was not derived states
  a negation nobody established. A later fact establishing `S` then meets a clash with a
  denial that rests on nothing.

The session writes each alternative into a context of its own. In `CxSplit` the
definition is reshaped as its two `genl` edges, and a thing of both types is not concluded
the defined kind. In `CxGuess` a denial is written because no proof was found, and the
later fact leaves the membership and its denial both believed, a dilemma
([Belief and defeat](belief-and-defeat.md#a-dilemma-left-standing)).

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSplit CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxGuess CxWell) 'CxUniverse)

;; the definition reshaped as the two genl edges the engine proves first
(v/assert kb '(unary_predicate split_device) 'CxSplit)
(v/assert kb '(set/monotonic (genl split_device machine)) 'CxSplit)
(v/assert kb '(set/monotonic (genl split_device electronic_device)) 'CxSplit)
(v/assert kb '(machine Fan1) 'CxSplit)
(v/assert kb '(electronic_device Fan1) 'CxSplit)
(v/ask? kb '(split_device Fan1) 'CxSplit)                               ;=> false

;; a denial written because no proof was found
(v/assert kb '(unary_predicate electromechanical_device) 'CxGuess)
(v/assert kb '(set/monotonic (intersection electromechanical_device machine electronic_device))
          'CxGuess)
(v/assert kb '(machine Clock1) 'CxGuess)
(v/assert kb '(not (electromechanical_device Clock1)) 'CxGuess)
(v/assert kb '(electronic_device Clock1) 'CxGuess)
[(v/ask? kb '(electromechanical_device Clock1) 'CxGuess)
 (v/ask? kb '(not (electromechanical_device Clock1)) 'CxGuess)]        ;=> [true true]
```

**Audit.** For each definition, ask whether it is stated in full (an `intersection`, a
`partition`, a defining rule) or only in the direction the engine proves. For each
expected conclusion that does not derive, find which mechanism stops it before changing
any sentence: `escalate` names the level that answers, `query-plan` shows the search, and
`why` and `why-not` show the support of a stored sentex or the reason it is not believed
([Asking the KB](asking.md#the-level-that-answers)). A conclusion that should follow and
does not is an engine finding, recorded with an `implementationNote` on the term.

## no pragmatic literals

*Never add a literal to a rule only to steer the engine*

**genlPrinciple:** truth, not provability

**Practice.** A rule's antecedent states the conditions under which its conclusion is
true. A literal added only to suppress a false positive, prune a search or order a proof
makes the rule state a condition its author does not believe. When a rule fires where the
rule should not, find the missing fact, declaration or check, and state that instead.

**Example.** The condition that keeps a penguin from flying is the absence of a penguin
membership, not a list of exceptions:

```clojure composed
(set/forwardRule (implies (and (bird ?x) (unknown (penguin ?x))) (flies ?x)))
```

**What the engine concludes.** The session states the rule, two birds and one penguin. The
change retracts the penguin membership.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxTN CxWell) 'CxUniverse)
(v/assert kb '(unary_predicate flies) 'CxTN)
(v/assert kb '(set/forwardRule (implies (and (bird ?x) (unknown (penguin ?x)))
                                        (flies ?x))) 'CxTN)
(v/assert kb '(bird Tweety) 'CxTN)
(v/assert kb '(bird Pingu) 'CxTN)
(def pingu-penguin (v/assert kb '(penguin Pingu) 'CxTN))
[(v/ask? kb '(flies Tweety) 'CxTN) (v/ask? kb '(flies Pingu) 'CxTN)] ;=> [true false]

;; the change: retract the penguin membership
(v/retract! kb pingu-penguin)
(v/ask? kb '(flies Pingu) 'CxTN)                        ;=> true
```

**Why.**

- *Logical.* The antecedent is a claim about when the conclusion holds. A literal that
  steers the engine makes the rule claim something the author does not believe, and a
  reader who retracts the literal's fact changes the rule's meaning.
- *Engine.* The planner orders a conjunctive goal by cost, and a rule's antecedents are
  stored in canonical order, so a literal added to order the search changes nothing.
  `query-plan` shows the order the planner chose.
- *Maintenance.* The real condition is a fact the KB holds and an audit can read. A
  steering literal names one case and leaves every other case to the same defect.

**Why not the other ways.** A rule that names the exception constant, such as
`(different ?x Pingu)`, stops one penguin flying and leaves every other penguin flying.
`exceptWhen` states an exception as a condition on the rule
([Exceptions](exceptions.md)), and negation states the absent condition
([Negation](negation.md#a-stated-not-or-an-unknown)).

**Audit.** For every literal in a new rule, ask whether the conclusion is false when the
literal fails. A literal whose only job is steering the engine comes out, and the fact the
literal stood in for goes in.

## ontology over quirk

*Ship the right ontology over an engine quirk*

**Practice.** When the right form collides with an engine quirk, a fragile test or extra
work, ship the right form and fix the engine or the test. A workaround that weakens the
ontology needs an explicit decision, recorded beside the sentence it weakens, with an
`implementationNote` naming the limit. Surface a real engine bug that would corrupt
answers. Never work around it in silence.

**Example.** core.txt keeps `intersection` the right form for a definition and records
where the engine stops: an `implementationNote` on `intersection` says that the defining
rules are stated for two and for three intersected types, so an intersection of four or
more derives neither its `genl` edges nor its memberships. A second note records an
explicit workaround. The memberships that classify `spatial` and `aspatial` by location
in space are written at default strength, and the note on `spatiality_type` says why:
written monotonic, the orthogonals derived from them carry justifications that differ
between the authored load order and a reloaded text export.

```clojure
(spatiality_type spatial)
(spatiality_type aspatial)
(orthogonalMetatypes spatiality_type temporality_type)
```

core.txt makes one more explicit decision of this kind. It places `spatiotemporal` below
`physical` and `temporal` by `genl` edges, and a `;;` note states the definition,
`(intersection spatiotemporal physical temporal)`, as documentation rather than as a
premise: the intersection's membership rule would store a membership for every term under
both types, and nothing reads one. The note says that the converse is not concluded.

**What the engine concludes.** The session states an intersection of three types and one
of four, and one thing that is a member of all four types. It reads the note that records
the limit, and the placement core.txt chose for `spatiotemporal`. The change states the
definition core.txt keeps as a comment, in the session's own context.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxQuirk CxWell) 'CxUniverse)
(v/assert kb '(unary_predicate triple_kind) 'CxQuirk)
(v/assert kb '(unary_predicate quad_kind) 'CxQuirk)
(v/assert kb '(intersection triple_kind machine electronic_device solid) 'CxQuirk)
(v/assert kb '(intersection quad_kind machine electronic_device solid made) 'CxQuirk)
(doseq [t '[machine electronic_device solid made]]
  (v/assert kb (list t 'Fan3) 'CxQuirk))

;; three intersected types derive both directions, and four derive neither
[(v/ask? kb '(genl triple_kind machine) 'CxQuirk) (v/ask? kb '(triple_kind Fan3) 'CxQuirk)]
;=> [true true]
[(v/ask? kb '(genl quad_kind machine) 'CxQuirk) (v/ask? kb '(quad_kind Fan3) 'CxQuirk)]
;=> [false false]

;; the note on intersection records the limit
(v/ask? kb '(implementationNote intersection ?text) 'CxUniverse)        ;=> true

;; spatiotemporal is placed by genl edges, so the converse is not concluded
(v/assert kb '(physical Rock1) 'CxQuirk)
(v/assert kb '(temporal Rock1) 'CxQuirk)
(v/ask? kb '(spatiotemporal Rock1) 'CxQuirk)                            ;=> false

;; the definition core.txt keeps as a comment, stated in the session's context
(v/assert kb '(intersection spatiotemporal physical temporal) 'CxQuirk)
(v/ask? kb '(spatiotemporal Rock1) 'CxQuirk)                            ;=> true
```

**Why.**

- *Logical.* A workaround changes what the KB says. The weakened sentence may be true and
  entail less, or it may be false in the cases the quirk does not reach.
- *Engine.* The intersection of three types derives its edge and its member. The
  intersection of four derives neither, and the `implementationNote` on `intersection`
  records the limit. core.txt's note on `spatiotemporal` gives up the converse: a thing that is
  `physical` and `temporal` is concluded `spatiotemporal` only once the intersection is
  stated.
- *Engine.* Vaelii's correctness claims are stated over the stored knowledge, and
  [Order independence](#order-independence) is one of them. A quirk is a place where one
  of those claims fails. Shipping the right form keeps the test suite pointed at the
  failure. Weakening the ontology to dodge it hides the failure from every test that would
  have found it, and from every other KB that meets the same quirk.
- *Maintenance.* A workaround outlives the quirk it was written for unless something
  records it. The `implementationNote`s, kept apart from the comments
  ([Comments](comments.md#meaning-not-name)), are the list of workarounds to revisit when
  the engine moves.

**Why not the other ways.** A silent workaround leaves the next author two bad choices:
copy it without knowing why, or restate the right form and break whatever the workaround
was protecting. An unreported bug that corrupts answers corrupts them for every KB, and the
workaround protects only the one KB that has it.

**Audit.** Each workaround in a change carries an `implementationNote` on the term it
affects, naming the limit. `(v/ask kb '(implementationNote ?term ?text) 'CxUniverse)`
lists the notes. A test made to pass by weakening the ontology is a finding for review.

## Order independence

**Practice.** Write sentences so that their meaning does not depend on the order they are
written or loaded in, or on which file loads first. A KB file is loaded through `assert`,
which stores a clashing sentence. `try-assert` refuses one, so it belongs to a caller that
wants arrival order to decide, not to a KB file
([Belief and defeat](belief-and-defeat.md#the-same-knowledge-in-any-order)).

**Example.** CxBiology states a claim about birds and the more specific claim about
penguins, and the result is the same in either order:

```clojure
(abilityType bird flying)
(not (abilityType penguin flying))
```

A cover asserted before any facts about its parts settles to the state it reaches when
asserted after them, because the cover installs its part edges itself and reads the
memberships already stored:

```clojure
(partition tangible made natural)
```

**What the engine concludes.** The session needs no shipped vocabulary, so it opens a
bare KB. Two contexts receive a cover and the facts about `Ark` in opposite orders. The
change retracts the denial in each.

```clojure run
(def kb (v/open-kb {}))

;; CxCoverFirst: the cover, then the facts
(v/assert kb '(partition craft boat aircraft) 'CxCoverFirst)
(v/assert kb '(craft Ark) 'CxCoverFirst)
(def denial-1 (v/assert kb '(not (boat Ark)) 'CxCoverFirst))

;; CxFactsFirst: the facts, then the cover
(v/assert kb '(craft Ark) 'CxFactsFirst)
(def denial-2 (v/assert kb '(not (boat Ark)) 'CxFactsFirst))
(v/assert kb '(partition craft boat aircraft) 'CxFactsFirst)

(map #(v/ask? kb '(aircraft Ark) %) '[CxCoverFirst CxFactsFirst])        ;=> (true true)
(map #(v/ask? kb '(genl boat craft) %) '[CxCoverFirst CxFactsFirst])     ;=> (true true)

;; retracting the denial in each context withdraws the conclusion in each
(v/retract! kb denial-1)
(v/retract! kb denial-2)
(map #(v/ask? kb '(aircraft Ark) %) '[CxCoverFirst CxFactsFirst])        ;=> (false false)
```

**Why.**

- *Logical.* A set of sentences has one meaning, and the order they arrive in is not part
  of it. A common-sense KB learns generalities and specifics in whatever order the world
  supplies them, so an answer that depends on order answers a question nobody asked.
- *Engine.* The two contexts answer alike. The cover installs its part edges whenever it
  arrives, and the coverage inference reads the memberships and denials stored at the
  read, so neither depends on what was stored before the cover. Belief is a function of
  the current stored content, and no tie-break reads a handle
  ([Belief and defeat](belief-and-defeat.md#the-same-knowledge-in-any-order)).
- *Maintenance.* The upper and middle files are discovered on the classpath, a merge or
  a rebase reorders lines, and an import from another system arrives in that system's
  order. A KB whose meaning survives every order survives all of these.

**Why not the other ways.** Relying on a definition being loaded before its facts makes
the KB's content a record of its load history, as `try-assert` in a loader does. The next
load in another order holds a different KB.

**Audit.** Load the change's files in a second order and compare the answers to the
change's queries, `contradictions` and `conflicts`. A difference is an order dependence,
and it is reported as an engine finding under **ontology over quirk**.
