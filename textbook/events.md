# Events

- **Covers:** the argument position an event takes; the participant relations
  (`doneBy`, `performedBy`, `input`, `output`, …); keeping an event encoding and an n-ary
  relation for the same happening, and the rule that bridges them; abilities as kinds of
  event.
- **Not here:** fluents, `holdsAt` and inertia → [Change over time](change-over-time.md);
  a rule whose consequent names a new event → [Existentials](existentials.md); claims about a
  kind of event → [Claims about kinds](claims-about-kinds.md).
- **Assumes:** [The economy of statements](economy.md) (**DRY**), [Argument types](argument-types.md).

`core.txt` partitions `situation` into `fluent` and `happening`, and states `(intersection
event uninterrupted happening)`: an event is a happening with no gap in it. It also states
`(genl situation causal)`: every situation, an event included, can be a cause. An event is
a term of its own, so the KB can say who did
it, what went into it, what it left behind and when it happened, each as a separate
sentence.

## event arg1
*Put the event in argument 1 of every relation that takes one*

**Practice.** Every relation of arity 2 or more that takes an event takes it as argument
1. The participant comes second. The practice follows Donald Davidson's analysis of an
action sentence: the sentence states that an event happened, and the event is a term other
sentences describe.

**Example.** `abstract.txt` states each participant relation with the happening first:

```clojure
(arg doneBy 1 happening)
(arg doneBy 2 causal)   ;; whatever brings a happening about is a cause of it: a person, a machine, a storm
(arg input 1 happening)
(arg output 1 happening)
(arg tangibleOutput 2 tangible)
```

The comment above `input` and `output` reads "Each relation takes the happening first."
The rule that concludes an artifact from its making joins two of them on argument 1:

```clojure
(set/forwardRule (implies (and (tangibleOutput ?e ?x) (performedBy ?e ?d)) (made ?x)))
```

**What the engine concludes.** The session states one making with three participant
relations, reads its participants and the rule's conclusion, and retracts the performer.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEv CxWell) 'CxUniverse)
(v/assert kb '(performedBy Ev1 Ann) 'CxEv)
(v/assert kb '(input Ev1 Clay1) 'CxEv)
(v/assert kb '(tangibleOutput Ev1 Pot1) 'CxEv)

;; every participant relation sits under actor, with the event first
(set (v/ask kb '(actor Ev1 ?x) 'CxEv))                  ;=> #{{?x Ann} {?x Clay1} {?x Pot1}}
(v/ask? kb '(happening Ev1) 'CxEv)                      ;=> true

;; the making rule joins two participant relations on argument 1
(v/ask? kb '(made Pot1) 'CxEv)                          ;=> true
(let [g (v/why kb (v/handle-of kb '(made Pot1) 'CxEv) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxEv (performedBy Ev1 Ann)) (ist CxEv (tangibleOutput Ev1 Pot1))]

;; retracting the performer withdraws the making and Ann's role
(v/retract! kb (v/handle-of kb '(performedBy Ev1 Ann) 'CxEv))
(v/ask? kb '(made Pot1) 'CxEv)                          ;=> false
(set (v/ask kb '(actor Ev1 ?x) 'CxEv))                  ;=> #{{?x Clay1} {?x Pot1}}
```

<!-- figure {:term actor :ctx CxEv} -->
![The participant relations `doneBy`, `input`, `output` and `thingPerceived` sit below `actor`, and `performedBy` sits below `doneBy`.](figures/events-1.svg)

**Why.**

- *Logical.* Each participant relation is a statement about the event, and the event is
  its subject. With the subject in one place, `(output ?e ?x)` and `(doneBy ?e ?d)` read
  the same way, and a reader predicts the position of the event in a relation they have
  not opened.
- *Engine.* The participant relations sit in one predicate hierarchy: `doneBy`,
  `thingPerceived`, `input` and `output` are each under `actor`, and `performedBy` is under
  `doneBy`. A predicate `genl` makes each child tuple a parent tuple with the arguments in
  the same order, so one `actor` goal reads the performer, the input and the output. The
  hierarchy holds together only when every member puts the event in the same position.
- *Engine.* The making rule's two antecedents share `?e` in argument 1, and `why` names the
  two facts it joined. The `arg` declarations on argument 1 type `Ev1` a `happening`.
- *Maintenance.* A rule over several participant relations joins on the event variable,
  and with one convention every such rule is written the same way. A relation added with
  the event second needs every rule that touches it written differently.

**Why not the other ways.** A relation spelled with the participant first, such as a
"product of" relation from a thing to the event that made it, says what `output` says
with the arguments reversed. The KB then holds two spellings of one relationship, and
**DRY** asks for one. Until a `genlInverse` edge relates the two spellings, the rules
written over `output` do not read the reversed one:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEv CxWell) 'CxUniverse)
(v/assert kb '(performedBy Ev2 Bob) 'CxEv)
(v/assert kb '(productOf Pot2 Ev2) 'CxEv)
(set (v/ask kb '(output Ev2 ?x) 'CxEv))                 ;=> #{}
(v/ask? kb '(made Pot2) 'CxEv)                          ;=> false

;; an edge reading the reversed relation as tangibleOutput
(v/assert kb '(genlInverse productOf tangibleOutput) 'CxEv)
(v/ask? kb '(made Pot2) 'CxEv)                          ;=> true
```

**Audit.** For every relation with an argument typed `happening`, `event` or a spec of
either, the event is argument 1.

## Event encodings beside n-ary relations

**Practice.** Represent a happening once when one encoding serves. When an event term and
a direct n-ary relation are both needed, keep both, bridge them with an explicit rule, and
say in a `;;` note which dimension forced two encodings and which direction the bridge
runs.

**Example.** `CxTra.txt` states `seeImage` as a direct relation between a seer and an
image, and `image_viewing` as a kind of event; its note says "image_viewing pairs with
seeImage the way flying pairs with flies: the relation states who is looking, the event
kind states the ability to be its doer." A bridge from the event encoding to the direct
relation, written in the vocabulary `abstract.txt` and `CxTra.txt` ship, is:

```clojure composed
(set/forwardRule
  (implies (and (image_viewing ?e) (doneBy ?e ?x) (thingPerceived ?e ?y))
           (seeImage ?x ?y)))
```

This rule is composed for the chapter; the shipped files state no bridge.

**What the engine concludes.** The session states the composed bridge in a context under
`CxTra`, which states `seeImage` and `image_viewing`, and describes one viewing as an
event.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSee CxTra) 'CxUniverse)
(v/assert kb '(set/forwardRule
                (implies (and (image_viewing ?e) (doneBy ?e ?x) (thingPerceived ?e ?y))
                         (seeImage ?x ?y)))
          'CxSee)
(v/assert kb '(image_viewing Look1) 'CxSee)
(v/assert kb '(doneBy Look1 Ann) 'CxSee)
(v/assert kb '(thingPerceived Look1 Img1) 'CxSee)

;; the bridge concludes the direct relation from the event's three facts
(v/ask? kb '(seeImage Ann Img1) 'CxSee)                 ;=> true
(let [g (v/why kb (v/handle-of kb '(seeImage Ann Img1) 'CxSee) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxSee (doneBy Look1 Ann)) (ist CxSee (image_viewing Look1))
;    (ist CxSee (thingPerceived Look1 Img1))]

;; retracting a participant fact withdraws the conclusion
(v/retract! kb (v/handle-of kb '(thingPerceived Look1 Img1) 'CxSee))
(v/ask? kb '(seeImage Ann Img1) 'CxSee)                 ;=> false
```

**Why.**

- *Logical.* The two encodings put time in different places. A `(seeImage Ann Img)` fact
  holds in the context it is asserted in, and the context fixes when. An event's time is
  stated about the event itself, through `timeOf` or `TimeOfFn`, so two viewings in one
  context can have two times. A merge of the two encodings would lose one of the two
  placements, which is why **DRY** keeps both and bridges them.
- *Engine.* The bridge's conclusions rest on the event facts, and `why` names all three.
  Retracting the event's membership or a participant fact withdraws the `seeImage` it
  supported. The reverse bridge, from `seeImage` to an event, needs a new event term for
  each fact, which is an existential consequent ([Existentials](existentials.md)).
- *Maintenance.* Two encodings with no bridge drift: a query in one encoding misses every
  fact stated in the other, and the two can contradict each other with nothing to report
  the clash.

**Why not the other ways.** Keeping only the direct relation gives up the event's own
time, its other participants, and the event hierarchy's rules. Keeping only the event
encoding makes every simple statement of who saw what into four sentences. Keeping both
without a bridge stores the same knowledge twice with no link between the copies, and
each encoding answers only the facts stated in it:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSee CxTra) 'CxUniverse)
(v/assert kb '(image_viewing Look1) 'CxSee)
(v/assert kb '(doneBy Look1 Ann) 'CxSee)
(v/assert kb '(thingPerceived Look1 Img1) 'CxSee)
(v/assert kb '(seeImage Bob Img1) 'CxSee)
(set (v/ask kb '(seeImage ?x Img1) 'CxSee))             ;=> #{{?x Bob}}
(set (v/ask kb '(thingPerceived ?e Img1) 'CxSee))       ;=> #{{?e Look1}}
```

**Audit.** For each pair of encodings, the file states the bridge rule and a `;;` note
naming the dimension that forced two encodings.

## Abilities are kinds of event

**Practice.** Represent an ability as the ability to be the doer of a kind of event. Use
the event hierarchy for the hierarchy of abilities. Do not mint a separate type of ability.

**Example.** `abstract.txt` places flying under travelling, and `life.txt` types the second
argument of `able` as a kind of happening and carries the claim up that
hierarchy:

```clojure
(set/monotonic (genl flying travelling))
(set/monotonic (genl travelling event))
(genlArg able 2 happening)
(transitiveInArg able 2 genl)
```

`CxBiology.txt` states the consequence in a note: "(transitiveInArg able 2 genl)
with (genl flying travelling) answers (able ?x travelling) at retrieval for
anything believed to fly, and stores no record."

**What the engine concludes.** The session states a bird, reads its two abilities, and
then states that the bird is a penguin.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEv CxWell) 'CxUniverse)
(v/assert kb '(bird Tweety) 'CxEv)

;; the flight rule concludes flying, and the declaration carries it up to travelling
(v/ask? kb '(able Tweety flying) 'CxEv)                 ;=> true
(v/ask? kb '(able Tweety travelling) 'CxEv)             ;=> true
(v/handle-of kb '(able Tweety travelling) 'CxEv)        ;=> nil
(:level (v/escalate kb '(able Tweety travelling) 'CxEv)) ;=> 6

;; a penguin: the exception stops the flight rule, and the travelling answer goes with it
(v/assert kb '(penguin Tweety) 'CxEv)
(:reason (v/why-not kb '(able Tweety flying) 'CxEv))    ;=> :excepted
(v/ask? kb '(able Tweety travelling) 'CxEv)             ;=> false
```

**Why.**

- *Logical.* An ability is an ability to take part in a kind of event as its doer, so the
  structure abilities need is the structure of the event kinds.
- *Engine.* The preservation declaration carries a believed `able` claim up the `genl`
  hierarchy of happening kinds at query time
  ([Claims about kinds](claims-about-kinds.md#preservation-is-declared-per-relation-and-per-position)),
  so the travelling answer has no handle, and `escalate` names level 6
  ([Asking the KB](asking.md#the-level-that-answers)).
- *Engine.* The penguin's exception undercuts the flight rule's firing
  ([Belief and defeat](belief-and-defeat.md#undercut-and-rebut)), so the travelling
  answer has no believed claim to reach from and is not answered.
- *Maintenance.* `(genl flying travelling)` serves the events and the abilities together,
  and `travelling` being an `event` is stated once for both. A separate ability type
  would need a parallel hierarchy kept in step with the events by hand.

**Why not the other ways.** `oe-defenses.md` weighs an `ability` type whose instances are
abilities, related to their holders by `able`, and rejects it: every "can fly
implies can travel" would need a second edge in the ability hierarchy that copies the
event edge.

**Audit.** For each new ability, name the event kind it is the ability to do, and confirm
that kind sits under the right parent in the event hierarchy.
