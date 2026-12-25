# Change over time

- **Covers:** choosing between a fluent and a time slice for a state that changes;
  stating a state that holds over some stretches of time as a fluent; the four sentences a
  narrative states; the inertia rules of `CxChange` and the direction each one runs; the
  ordering of instants a narrative writes down; how long a fluent has held, measured to an
  observation watermark; the per-instant functionality a fluent-valued function declares;
  and a type membership carried as a fluent, audited at a moment.
- **Not here:** the event types and their participant roles →
  [Events](events.md); a reified function and its result type →
  [Functions](functions.md); the `unknown` literal inertia is built from →
  [Negation](negation.md); the context a theory lives in →
  [Contexts](contexts.md); stating a fact in a time slice →
  [Time](time.md#time-from-the-slice).
- **Assumes:** [Asking the KB](asking.md), [Events](events.md), [Functions](functions.md),
  [Negation](negation.md).

`CxChange.txt` is a simple event calculus over the vocabulary `time.txt` declares. It is a
middle theory: CxWell sees it, and its rules are KB sentences, read and edited as any
others are. A KB that states change in this vocabulary gets inertia from those rules. A
time slice ([Time](time.md#time-from-the-slice)) is the other way to state a fact
that holds at some times and not at others, and the first section says which to use.

## A fluent or a time slice

**Practice.** When the source gives the time a fact holds over, state the fact in the time
slice for that time. When the source gives the events that start and end a state, and an
application asks whether the state holds at a moment between them, state the state as a
fluent and the events as a narrative. State one state one way.

**Example.** A status the source dates by month goes in two slices, as
[Time](time.md#time-from-the-slice) states it. A cat that falls asleep at three and
wakes at five is a narrative: the source names the two events, and the question is
whether the cat sleeps at four.

**What the engine concludes.** The session states a cat asleep in the slice of one day,
`(CxTimeFn CxCat (DayFn 2026 9 1))`, which [Time](time.md#time-from-the-slice)
introduces with the calendar terms. It then states a narrative in which the cat falls
asleep at three. The change states the waking at five.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCat CxWell) 'CxUniverse)

;; a slice states the day it holds on, and carries nothing to the next day
(v/assert kb '(asleep Whiskers) '(CxTimeFn CxCat (DayFn 2026 9 1)))
(v/ask? kb '(asleep Whiskers) '(CxTimeFn CxCat (DayFn 2026 9 1)))           ;=> true
(:verdict (v/argue kb '(asleep Whiskers) '(CxTimeFn CxCat (DayFn 2026 9 2))))  ;=> :unknown

;; a narrative carries the state forward from the event that starts it
(doseq [s '[(reifiable_function AsleepFn) (unary_function AsleepFn) (result AsleepFn fluent)
            (happens FallsAsleep Three) (initiates FallsAsleep (AsleepFn Whiskers) Three)
            (instantBefore Three Four) (instantBefore Four Five) (instantBefore Five Six)]]
  (v/assert kb s 'CxCat))
[(v/provable? kb '(holdsAt (AsleepFn Whiskers) Four) 'CxCat)
 (v/provable? kb '(holdsAt (AsleepFn Whiskers) Six) 'CxCat)]
;=> [true true]

;; the event that ends the state
(v/assert kb '(happens Wakes Five) 'CxCat)
(v/assert kb '(terminates Wakes (AsleepFn Whiskers) Five) 'CxCat)
[(v/provable? kb '(holdsAt (AsleepFn Whiskers) Four) 'CxCat)
 (v/provable? kb '(holdsAt (AsleepFn Whiskers) Six) 'CxCat)]
;=> [true false]
```

**Why.**

- *Logical.* A slice states what holds during a time the source bounds. A narrative
  states what starts and ends a state, and inertia concludes that the state holds at every
  moment between its start and the next event that ends it.
- *Engine.* A slice carries nothing forward, so a read at a time no slice covers is
  `:unknown`. Inertia carries a fluent forward to every moment the narrative orders after
  its start, until an event ordered between its start and that moment ends it. Before the
  waking was stated, `holdsAt` at six was proved.
- *Engine.* A narrative goes in a context under CxWell, which sees `CxChange` and its
  inertia rules. A slice of such a context sees the context it slices, so a narrative
  written into the slice gets the same rules
  (`temporal_capability_test/a-narrative-in-a-time-slice-gets-the-event-calculus`).
- *Engine.* `time.txt` marks `happens`, `initiates`, `terminates`, `initially` and
  `holdsAt` `eternal_predicate`, so a narrative stated in a time slice is copied into the
  context the slice slices. Each of these facts carries its own moment, and the slice that
  states it adds nothing to when it holds. A narrative stated in the 2000 slice of
  `CxRealWorld` therefore answers `holdsAt` from the present slice
  (`temporal_capability_test/a-fluent-started-in-a-past-slice-holds-at-w`).

**Why not the other ways.** A state stated both ways has two sources, and the two
disagree when one is revised (**state it once**, [The economy of statements](economy.md#state-it-once)). A dated status
written as a narrative needs an event per boundary that the source does not name, and a
narrative written as slices loses the inertia an application asks for.

**Audit.** For each state in the change that holds at some times, name what the source
gives: a time, or the events. Confirm the change states the state in the matching form,
and in one form only.

## A state that changes is a fluent

**Practice.** When a state holds over some stretches of time and not others, and an
application asks when, and the source gives the events that start and end the state,
state the state as a fluent: a term built by a reifiable function whose result is
`fluent`. Ask whether it holds at a moment with `holdsAt`. When no
application asks when, a timeless default with an exception states the state without a
time ([Exceptions](exceptions.md)).

**Example.** A composed fluent function over temporaries:

```clojure composed
(reifiable_function TmpAsleepFn)
(unary_function TmpAsleepFn)
(result TmpAsleepFn fluent)
```

`(TmpAsleepFn TmpWhiskers)` is one constant: the state of that cat being asleep.

**What the engine concludes.** The session states two timeless snapshots of one cat. The
change retracts them and states the same two snapshots as a fluent and its events.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCat CxWell) 'CxUniverse)
(def asleep (v/assert kb '(asleep Whiskers) 'CxCat))
(def awake (v/assert kb '(not (asleep Whiskers)) 'CxCat))
(map :sentence (v/contradictions kb))
;=> ((contradicts (asleep Whiskers) (not (asleep Whiskers))))

;; the snapshots as a fluent: asleep at four, not at six, and nothing clashes
(v/retract! kb asleep)
(v/retract! kb awake)
(doseq [s '[(reifiable_function AsleepFn) (unary_function AsleepFn) (result AsleepFn fluent)
            (happens FallsAsleep Three) (initiates FallsAsleep (AsleepFn Whiskers) Three)
            (happens Wakes Five) (terminates Wakes (AsleepFn Whiskers) Five)
            (instantBefore Three Four) (instantBefore Four Five) (instantBefore Five Six)]]
  (v/assert kb s 'CxCat))
[(v/provable? kb '(holdsAt (AsleepFn Whiskers) Four) 'CxCat)
 (v/provable? kb '(holdsAt (AsleepFn Whiskers) Six) 'CxCat)]
;=> [true false]
(v/contradictions kb)                                       ;=> []
```

**Why.**

- *Logical.* A bare `(asleep Whiskers)` states the cat asleep with no time, and its
  denial states the cat awake with no time. The two are a contradiction, though each was
  true at some moment. A fluent separates the state from the moments it holds at, so the
  KB holds both truthful snapshots.
- *Engine.* A fluent is a term, not a quoted sentence. The reified NAT is one constant per
  subject, so `holdsAt` is an ordinary binary predicate over two terms, and `initiates`
  and `terminates` index on the fluent constant like any argument.
- *Engine.* `functional` closes over a predicate's bare literals. A value carried as a
  fluent never becomes a bare literal, so two values that hold at different instants are
  never merged or reported as a clash ([below](#one-value-at-an-instant)).

**Why not the other ways.** `CxBiology.txt` states the timeless reading, "an animal is
awake unless it is known to be asleep", and it answers no question about when. Neither
reading derives the other. A time argument added to each state predicate makes every
state a new relation that needs its own persistence rules, where a fluent reuses the two
`holdsAt` rules for every state.

**Audit.** For each predicate in the change whose truth depends on the moment, name the
application question that asks when. With such a question, state the state as a fluent
or in time slices, as [the first section](#a-fluent-or-a-time-slice) chooses; without
one, leave it timeless.

## The narrative states four things

**Practice.** State a narrative with `happens`, `initiates`, `terminates` and
`initially`, and state each ordering of its moments that the source gives with
`instantBefore` or `instantEqual`. Register `:point`, the point network
[Time](time.md#interval-or-instant) describes, so that the orderings those entail are
read. Do not state `holdsAt`, `clipped` or `clippedBefore`.

**Example.** A composed narrative over temporaries:

```clojure composed
(happens TmpFallsAsleep TmpThree)
(initiates TmpFallsAsleep (TmpAsleepFn TmpWhiskers) TmpThree)
(happens TmpWakes TmpFive)
(terminates TmpWakes (TmpAsleepFn TmpWhiskers) TmpFive)
(instantBefore TmpThree TmpFour)
(instantBefore TmpFour TmpFive)
(instantBefore TmpFive TmpSix)
```

`(holdsAt (TmpAsleepFn TmpWhiskers) TmpFour)` is proved: an event started the fluent at
three and nothing ended it before four. The same goal at six is not, because the waking
at five clipped it.

**What the engine concludes.** The session registers `:point` with `add-reasoner`, which
[Dilemmas and choices](dilemmas.md#brave-and-cautious-readings) introduces for
`:brave-cautious`. It states the example's narrative for Whiskers, an `initiates` with no
`happens` for Tom, and an `initially` for Max. The change states an `instantEqual`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/add-reasoner kb :point)
(v/assert kb '(genlCx CxCat CxWell) 'CxUniverse)
(doseq [s '[(reifiable_function AsleepFn) (unary_function AsleepFn) (result AsleepFn fluent)
            (happens FallsAsleep Three) (initiates FallsAsleep (AsleepFn Whiskers) Three)
            (happens Wakes Five) (terminates Wakes (AsleepFn Whiskers) Five)
            (initiates Purrs (AsleepFn Tom) Three) (initially (AsleepFn Max))
            (instantBefore Three Four) (instantBefore Four Five) (instantBefore Five Six)]]
  (v/assert kb s 'CxCat))

;; started by an event that happened, initiated by one that did not, and initially
(mapv #(v/provable? kb (list 'holdsAt (list 'AsleepFn %) 'Four) 'CxCat) '[Whiskers Tom Max])
;=> [true false true]
(v/provable? kb '(holdsAt (AsleepFn Whiskers) Six) 'CxCat)  ;=> false

;; clipped reads the closure of the three stated links
(v/ask? kb '(clipped Three (AsleepFn Whiskers) Six) 'CxCat) ;=> true

;; an equality the point network reads
(v/ask? kb '(clipped Three (AsleepFn Whiskers) Supper) 'CxCat)   ;=> false
(v/assert kb '(instantEqual Six Supper) 'CxCat)
(v/ask? kb '(clipped Three (AsleepFn Whiskers) Supper) 'CxCat)   ;=> true
```

**Why.**

- *Logical.* `initiates` says what an event starts and says nothing about whether the
  event occurred; `happens` says that. Both are needed, so Tom's purring starts nothing.
  The same event can start one fluent and end another. `initially` states a fluent that
  was the case before the narrative starts, with no event named as starting it. A fluent
  that is neither initially the case nor initiated holds nowhere.
- *Engine.* `instantBefore` is transitive, and a forward join over an antecedent on a
  transitive predicate reads the closure. A narrative writes the consecutive links, and
  `clipped` sees three-before-six from the three links between them. Inertia's `unknown`
  reads the same closure when `holdsAt` is asked, and with `:calendar` registered the
  clock orders `InstantFn` moments with no link stated
  ([Time](time.md#calendar-terms)).
- *Engine.* With `:point` registered, the join also reads an ordering the point network
  entails, and the answer carries the facts it rests on. Six is `instantEqual` to Supper,
  so the point network orders the waking at five before Supper, and `clipped` fires on
  that ordering
  (`temporal_capability_test/clipped-reads-an-order-the-point-prover-entails-once-it-is-registered`).
  The join runs at the write, so the session registers `:point` before it states the
  narrative.
- *Engine.* `happens` types its second argument `time_point`, so a calendar day is refused
  by the argument check. `(InstantFn 2000 1 15 0 0 0)` is the moment that day begins.
- *Engine.* `clipped` stores no fact for an order only the calendar clock computes. Its
  join reaches each `instantBefore` with one moment open, and the clock answers nothing
  for an open moment. Inertia reads the clock's order all the same, so a fluent stops at
  an event the clock orders between its start and the moment asked. Stating the links
  stores `clipped` and moves no `holdsAt` answer
  (`calendar_test/inertia-over-computed-moments-reads-the-clocks-order`).

**Why not the other ways.** A stated `(holdsAt F T)` is a fact that no terminating event
takes back, so a narrative that later learns of the waking still holds the cat asleep at
six:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCat CxWell) 'CxUniverse)
(doseq [s '[(reifiable_function AsleepFn) (unary_function AsleepFn) (result AsleepFn fluent)
            (happens FallsAsleep Three) (initiates FallsAsleep (AsleepFn Whiskers) Three)
            (instantBefore Three Four) (instantBefore Four Five) (instantBefore Five Six)
            (holdsAt (AsleepFn Whiskers) Six)]]
  (v/assert kb s 'CxCat))
(v/assert kb '(happens Wakes Five) 'CxCat)
(v/assert kb '(terminates Wakes (AsleepFn Whiskers) Five) 'CxCat)
(v/provable? kb '(holdsAt (AsleepFn Whiskers) Six) 'CxCat)  ;=> true
```

A stated `clipped` repeats what the forward rule derives from the events, stays when the
event is retracted, and is not what inertia reads.

**Audit.** `git grep -n 'holdsAt\|clipped' <file>` over the change's test-world returns
only queries. Each ordering of moments the source gives is stated, and no ordering the
source does not give.

## Inertia and its two directions

**Practice.** Leave the inertia rules as `CxChange` states them, and ask `holdsAt` with
`prove`, `provable?` or `query` at a depth, not `ask`.

**Example.** `CxChange.txt` proves `holdsAt` backward, with one literal of negation as
failure over a terminating event the KB does not place outside the span
([Negation](negation.md#a-stated-not-or-an-unknown)):

```clojure
(set/backwardRule
  (implies (and (happens ?event ?instant1)
                (initiates ?event ?fluent ?instant1)
                (instantBefore ?instant1 ?instant2)
                (unknown (thereExists (?ender ?instant)
                                      (and (happens ?ender ?instant)
                                           (terminates ?ender ?fluent ?instant)
                                           (unknown (instantAtOrBefore ?instant ?instant1))
                                           (unknown (equals ?instant ?instant2))
                                           (unknown (instantBefore ?instant2 ?instant))
                                           (unknown (instantNotBefore ?instant ?instant2))))))
           (holdsAt ?fluent ?instant2)))
```

A second backward rule reads `initially` and the same test with no lower moment, with
`(time_point ?instant2)` binding the moment before the `unknown` runs. `CxChange.txt`
derives `clipped` forward:

```clojure
(set/forwardRule
 (implies (and (happens ?event ?instant)
               (terminates ?event ?fluent ?instant)
               (instantBefore ?instant1 ?instant)
               (instantBefore ?instant ?instant2))
          (clipped ?instant1 ?fluent ?instant2)))
```

**What the engine concludes.** The session states the example's narrative and asks
`holdsAt` three ways. The change hears of a noise between three and four that ends the
sleep, then retracts it. A last part states a terminating bark at a moment nothing orders.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCat CxWell) 'CxUniverse)
(doseq [s '[(reifiable_function AsleepFn) (unary_function AsleepFn) (result AsleepFn fluent)
            (happens FallsAsleep Three) (initiates FallsAsleep (AsleepFn Whiskers) Three)
            (happens Wakes Five) (terminates Wakes (AsleepFn Whiskers) Five)
            (instantBefore Three Four) (instantBefore Four Five) (instantBefore Five Six)]]
  (v/assert kb s 'CxCat))

;; ask expands no rule; a depth and prove expand the backward rule
[(v/ask? kb '(holdsAt (AsleepFn Whiskers) Four) 'CxCat)
 (v/query? kb '(holdsAt (AsleepFn Whiskers) Four) 'CxCat {:max-depth 2})
 (v/provable? kb '(holdsAt (AsleepFn Whiskers) Four) 'CxCat)]
;=> [false true true]
(set (v/query kb '(holdsAt (AsleepFn Whiskers) ?t) 'CxCat {:max-depth 2}))
;=> #{{?t Four} {?t Five}}

;; clipped is stored, and its support names the waking
(let [g (v/why kb (v/handle-of kb '(clipped Three (AsleepFn Whiskers) Six) 'CxCat) {:content? true})]
  (some #{'(ist CxCat (happens Wakes Five))} (:because (first (get-in g [:nodes (:root g) :support])))))
;=> (ist CxCat (happens Wakes Five))

;; a terminating event heard of later takes the answer back, and its retraction gives it again
(def noise (v/assert kb '(happens Noise Half) 'CxCat))
(doseq [s '[(terminates Noise (AsleepFn Whiskers) Half) (instantBefore Three Half) (instantBefore Half Four)]]
  (v/assert kb s 'CxCat))
(v/provable? kb '(holdsAt (AsleepFn Whiskers) Four) 'CxCat) ;=> false
(v/retract! kb noise)
(v/provable? kb '(holdsAt (AsleepFn Whiskers) Four) 'CxCat) ;=> true

;; a terminator at a moment no order places blocks the fluent
(v/assert kb '(happens Bark Sometime) 'CxCat)
(v/assert kb '(terminates Bark (AsleepFn Whiskers) Sometime) 'CxCat)
(v/provable? kb '(holdsAt (AsleepFn Whiskers) Four) 'CxCat) ;=> false
```

**Why.**

- *Engine.* When `holdsAt` is asked, inertia's `unknown` joins the terminating event and
  the orders that place it, over the registry. The moment asked about may be one that no
  stored fact names, and a forward rule derives nothing about such a moment. Inertia
  therefore does not read `clipped` or `clippedBefore`.
- *Engine.* A terminator blocks inertia unless the KB places it at or before the start or
  at or after the moment asked. `instantAtOrBefore` places it at or before the start. The
  default registry answers `instantAtOrBefore` of the start's own moment, of a stated or
  transitive `instantBefore`, of an `instantNotAfter` and of an `instantEqual`, through
  its `reflexive` and `transitive` declarations and its three `genl` edges. `equals`
  proves it at the asked moment, a stated or transitive `instantBefore` orders it before,
  and `instantNotBefore` places it at or after; `:point` answers them from the whole
  order. The waking is at five, so the fluent holds at five, and the noise lies inside the
  span to four. A terminator at a moment no order places, an `indeterminate_term` moment
  included, blocks the fluent, as the bark does.
- *Engine.* `clipped` and `clippedBefore` chain forward. Each is a stored fact with its own
  justification, so `why` on it names the event that ended the fluent. Their extent is
  bounded by the terminating events times the instant pairs the narrative states.
- *Engine.* A fluent holds at every moment between its start and its end, so a forward
  `holdsAt` would store one fact per moment per fluent. Backward, `holdsAt` is proved when
  asked, at level 7 ([Asking the KB](asking.md#the-level-that-answers)). `ask` runs the
  registry, which expands no rule, so `ask` answers a `holdsAt` goal false.
- *Logical.* Inertia is undercutting. A clipped fluent has no conclusion, so nothing is
  arbitrated. An event heard of later that terminates a fluent takes the answer back, and
  retracting that event gives it again.
- *Stratification.* `holdsAt` depends negatively on `happens`, `terminates`, `equals`,
  `instantBefore`, `instantAtOrBefore` and `instantNotBefore`, and through the `genl` edges
  of `instantAtOrBefore` on `instantNotAfter` and `instantEqual`. None of those depends on
  `holdsAt`, so the assert-time check admits the theory as written
  ([Exceptions](exceptions.md#stratification)).

**Why not the other ways.** An inertia rule whose `unknown` reads a stored `clipped`
holds a fluent past its end at a moment no stored fact names. The calendar clock orders
such a moment after the event that ends the fluent, and no `clipped` fact covers it. A
rule that blocks only on a terminator known to lie inside the span answers `holdsAt`
across a terminator the KB has not ordered, though the fluent may have ended before the
moment asked. A rule that concludes `holdsAt` from an `unknown` over a predicate that a
rule in the same context concludes from `holdsAt` is a cycle through negation and is
refused `:not-stratified`.

**Audit.** A change that adds a rule reading `holdsAt` concludes none of `happens`,
`terminates`, `equals`, `instantBefore`, `instantAtOrBefore` and `instantNotBefore`.

## How long a fluent has held

**Practice.** To ask how long a fluent has held, state the moment its record is observed
through with `(observedThrough F M)` and a clock reading `(instantNotBefore M T)` for each
time the record is complete to. Ask `holdsSince` for the moment a stretch began, and
`holdsFor` for a duration it has reached. Ask with `prove`, `provable?` or `query` at a
depth, not `ask`.

**Example.** A composed record of a lamp being lit, observed through a moment:

```clojure composed
(observedThrough LampLit LampObservedUntil)
(happens SwitchOn (InstantFn 2026 1 1 0 0 0))
(initiates SwitchOn LampLit (InstantFn 2026 1 1 0 0 0))
(instantNotBefore LampObservedUntil (InstantFn 2026 1 11 0 0 0))   ; a reading
```

**What the engine concludes.** The session introduces `holdsSince` and `holdsFor`, both
derived by `CxChange` and never stated. It states the record and reads the stretch, then
states a switch-off inside the span and a later switch-on. The session registers
`:calendar`, `:point`, `:metric-time` and `:tightest-start-bound`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLamp CxWell) 'CxUniverse)
(v/add-reasoner kb :calendar :point :metric-time :tightest-start-bound)
(doseq [s '[(fluent LampLit) (time_point LampObservedUntil)
            (observedThrough LampLit LampObservedUntil)
            (happens SwitchOn (InstantFn 2026 1 1 0 0 0))
            (initiates SwitchOn LampLit (InstantFn 2026 1 1 0 0 0))
            (instantNotBefore LampObservedUntil (InstantFn 2026 1 11 0 0 0))]]
  (v/assert kb s 'CxLamp))

;; the stretch from the initiation reaches the watermark
[(v/provable? kb '(holdsSince LampLit (InstantFn 2026 1 1 0 0 0)) 'CxLamp)
 (v/provable? kb '(holdsFor LampLit (QuantityFn 10 Day)) 'CxLamp)
 (v/provable? kb '(holdsFor LampLit (QuantityFn 11 Day)) 'CxLamp)]
;=> [true true false]

;; a switch-off inside the span restarts the stretch at the next initiation
(v/assert kb '(happens SwitchOff (InstantFn 2026 1 5 0 0 0)) 'CxLamp)
(v/assert kb '(terminates SwitchOff LampLit (InstantFn 2026 1 5 0 0 0)) 'CxLamp)
(v/assert kb '(happens SwitchOnAgain (InstantFn 2026 1 7 0 0 0)) 'CxLamp)
(v/assert kb '(initiates SwitchOnAgain LampLit (InstantFn 2026 1 7 0 0 0)) 'CxLamp)
[(v/provable? kb '(holdsSince LampLit (InstantFn 2026 1 1 0 0 0)) 'CxLamp)
 (v/provable? kb '(holdsSince LampLit (InstantFn 2026 1 7 0 0 0)) 'CxLamp)
 (v/provable? kb '(holdsFor LampLit (QuantityFn 4 Day)) 'CxLamp)]
;=> [false true true]
```

**Why.**

- *Logical.* A record states events only up to the time it was observed. A missing
  terminator past the observation watermark means "not observed yet", not "observed none",
  so a stretch is measured to the watermark and never past it.
- *Engine.* `CxChange.txt` derives `holdsSinceThrough`, `holdsSince` and `holdsFor` with
  three backward rules. `holdsSinceThrough` names a stretch from an initiation to an
  observation watermark: the latest `instantNotBefore` reading on a moment an
  `observedThrough` fact names, which `tightestStartBoundOf` answers with the
  `:tightest-start-bound` reasoner registered. The terminator test is inertia's, closed at
  the watermark: a terminator at the watermark ends the stretch, and a later initiation
  starts a new one.
- *Engine.* `holdsFor` reads the watermark that `holdsSinceThrough` bound, so a stretch is
  measured to a watermark it reaches. A lamp on from 1 January and off on 7 January, with
  watermarks on 5 and 11 January, holds for 4 days and not 10.
- *Engine.* The three rules depend negatively on `happens`, `terminates`, `instantBefore`
  and `instantAtOrBefore`. Through the `genl` edges of `instantAtOrBefore` they depend
  negatively on `instantNotAfter` and `instantEqual`, and through its `reflexive`
  declaration on `equals`. A rule concluding `terminates`, or a forward rule concluding
  `equals`, from `holdsSince`, `holdsFor` or `holdsSinceThrough` closes a cycle through
  negation, and `assert` refuses it as `:not-stratified`.
- *Engine.* `tightestStartBoundOf` answers a goal whose first argument is ground, and
  `temporalDistance` one whose two instants are metric terms. Each waits until its inputs
  are bound, so the planner places it after the literals that bind them, and
  `holdsSinceThrough`'s rule joins `observedThrough` first and answers in any order.
- *Maintenance.* A fluent that no `observedThrough` fact names has no stretch.

**Why not the other ways.** `holdsAt` answers at one moment and says nothing about how
long the state has held. Reading the start from the narrative in a rule copies the inertia
test into a second place, and the copy and the inertia rules drift apart.

**Audit.** For each fluent a change asks a length of, confirm an `observedThrough` fact
names it and an observer states each clock reading on its moment. Ask `holdsSince` and
`holdsFor` with `prove`, `provable?` or `query` at a depth, not `ask`.

## One value at an instant

**Practice.** When a fluent-valued function has at most one value for one subject at any
single instant, declare `(functional_at_instant F)`, and run
`functional-at-instant-violations` over a narrative that uses it.

**Example.** A composed owner function over temporaries:

```clojure composed
(reifiable_function TmpOwnerFn)
(binary_function TmpOwnerFn)
(result TmpOwnerFn fluent)
(functional_at_instant TmpOwnerFn)
```

The `comment` on `functional_at_instant` in `time.txt` reads "Values holding at different
instants do not clash, which is what the fluent representation buys over a bare
functional mark."

**What the engine concludes.** The session introduces `functional-at-instant-violations`
and `all-functional-at-instant-violations`. It declares an owner fluent function and
states two sales of one cat. The change states that the second sale ends the first
owner's fluent.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCat CxWell) 'CxUniverse)
(doseq [s '[(reifiable_function OwnerFn) (binary_function OwnerFn) (result OwnerFn fluent)
            (functional_at_instant OwnerFn)
            (happens Sale1 Three) (initiates Sale1 (OwnerFn Whiskers Ann) Three)
            (happens Sale2 Four) (initiates Sale2 (OwnerFn Whiskers Bob) Four)
            (instantBefore Three Four) (instantBefore Four Five)]]
  (v/assert kb s 'CxCat))

;; at five both owners' fluents hold
(v/functional-at-instant-violations kb 'OwnerFn 'CxCat)
;=> #{{:function OwnerFn, :subject Whiskers, :instant Five, :values #{Ann Bob}, :kind :merge}}
(keys (v/all-functional-at-instant-violations kb 'CxCat))   ;=> (OwnerFn)

;; the second sale ends the first owner's fluent
(v/assert kb '(terminates Sale2 (OwnerFn Whiskers Ann) Four) 'CxCat)
(v/functional-at-instant-violations kb 'OwnerFn 'CxCat)     ;=> #{}
```

**Why.**

- *Engine.* `functional` compares the bare literals one context sees. A fluent's value
  never becomes a bare literal, so two values that hold at three and at four are two
  truthful snapshots, and the mark reads neither. A value stated in a time slice is a bare
  literal, and the values of two sibling slices are never compared
  ([Relation properties](relation-properties.md#functional)).
- *Engine.* `functional-at-instant-violations` reads the declaration on demand and reports
  a moment at which two values of one subject hold: a merge for two symbols, a
  contradiction for two numbers. Ann and Bob are symbols, so the report is `:merge`. It
  reports and does not merge, because whether two fluents overlap at an instant follows
  from the clipping closure and is not known when a fluent is asserted.
- *Engine.* The check tries a fixed set of candidate moments: the `time_point` members
  `ask` answers in the context, the later moment of each `instantBefore` pair it answers
  there, and the moment of each `happens` fact. Bob's fluent holds only at moments the
  narrative orders after four, the moment of his sale, so five is the one moment the
  report names. Two values that overlap only at a moment outside that set are
  not reported, such as an `InstantFn` moment no fact names at which inertia over the
  calendar clock's order holds both. The narrative states the moments its source names
  and no others.

**Why not the other ways.** `(functional F)` over a function whose values are fluents
closes over bare literals the fluents never become, so it reports nothing.

**Audit.** `all-functional-at-instant-violations` returns an empty map over the change's
test-world, or each entry has its fix.

## A membership carried as a fluent

**Practice.** When a type membership holds over some stretches of time and not others,
and the source gives the events that start and end it, state the membership as a fluent
`(f subject type)` of a binary fluent function `f`. State an event with `initiates` or
`terminates`, and ask whether the membership holds at a moment with `holdsAt`. Audit the
function with `membership-fluent-violations` and `all-membership-fluent-violations`.

**Example.** `abstract.txt` separates `solid`, `liquid`, `gas` and `plasma` through
`(disjoint_metatype stuff_type_by_state_of_matter)`. A composed fluent function over a
portion of water:

```clojure composed
(reifiable_function PhaseFn)
(binary_function PhaseFn)
(result PhaseFn fluent)
```

**What the engine concludes.** The session introduces `membership-fluent-violations` and
`all-membership-fluent-violations`. It states a freeze that starts the solid state before
it ends the liquid state, and reads the moment both hold.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxPhase CxWell) 'CxUniverse)
(doseq [s '[(reifiable_function PhaseFn) (binary_function PhaseFn) (result PhaseFn fluent)
            (happens Freeze1 Three) (initiates Freeze1 (PhaseFn Water1 liquid) Three)
            (happens Freeze2 Four) (initiates Freeze2 (PhaseFn Water1 solid) Four)
            (instantBefore Three Four) (instantBefore Four Five)]]
  (v/assert kb s 'CxPhase))

;; at five both memberships hold, and the phases are separated
(v/membership-fluent-violations kb 'PhaseFn 'CxPhase)
;=> #{{:function PhaseFn, :subject Water1, :instant Five, :types #{solid liquid}, :kind :disjoint}}
(keys (v/all-membership-fluent-violations kb 'CxPhase))   ;=> (PhaseFn)

;; the freeze ends the liquid state
(v/assert kb '(terminates Freeze2 (PhaseFn Water1 liquid) Four) 'CxPhase)
(v/membership-fluent-violations kb 'PhaseFn 'CxPhase)     ;=> #{}
```

**Why.**

- *Logical.* A type membership says the subject is a member of the type. A fluent
  `(f subject type)` says the subject is a member for as long as the fluent holds, so a
  subject can leave one type and enter another and stay the same thing.
- *Engine.* `membership-fluent-violations` reads the `initiates` and `initially` fillers of
  one binary fluent function in the context, takes the candidate moments the
  functional-at-instant audit takes, and tests each pair of types one subject holds at one
  moment. `:kind` is `:disjoint` when a `disjoint`, `disjoint_metatype`, `sibling_disjoint`,
  `partition` or `separating` declaration separates the two types. `:kind` is `:diachronic`
  when only a `diachronicallyDisjoint` declaration does.
- *Engine.* The audit reports and files a `:membership-fluent` entry in `violations`. It
  refuses no write, because whether two fluents overlap at a moment follows from the
  clipping closure. `all-membership-fluent-violations` sweeps every binary fluent function
  with a filler, and `kb-integrity`'s `:membership-fluent` pass reports the same violations
  without filing them.

**Why not the other ways.** A plain membership `(solid Water1)` holds in the context that
states it, and a `diachronicallyDisjoint` pair clashes there only where the memberships'
contexts cover times that meet. A membership that changes at a moment inside one context
needs a fluent, and the fluent audit is the read that reports a moment where two separated
types both hold.

**Audit.** `membership-fluent-violations` over the change's test-world answers empty, or
each entry names its fix.
