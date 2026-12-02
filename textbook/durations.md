# Durations

- **Covers:** stating how long a thing lasts with `length`; which durations are stated
  and which are computed; asking `totalDuration` and `overlapDuration`; what an overlap
  needs before it is a figure.
- **Not here:** the measure terms, the units and the unit table →
  [Quantities and units](quantities.md); the Allen relations and the metric gap between two
  instants → [Time](time.md); the prover's bounds arithmetic and support →
  [duration.md](https://github.com/vaelii/vaelii/blob/main/docs/duration.md).
- **Assumes:** [The economy of statements](economy.md), [Quantities and units](quantities.md),
  [Time](time.md).

`time.txt` gives an interval one stated duration, `length`, and two computed ones,
`totalDuration` and `overlapDuration`. The `:duration` reasoner computes both from the
stored lengths, the Allen relations still possible between two intervals, and the metric
gaps between their instants.

## One length per interval

**Practice.** State how long a thing lasts as `(length X M)`, with `M` a `QuantityFn`
term when the figure is known and a `QuantityIntervalFn` term when only bounds are known.
Name `X` by a symbol. State one length per thing in the contexts that read it. State no
length for a calendar term, whose length the calendar fixes.

**Example.** `time.txt` declares the predicate, and its `comment` says "An interval's one
primitive duration and the only quantitative fact stated about it":

```clojure
(set/monotonic (instance_relation_predicate length))
(arg length 1 temporal)
(arg length 2 measure)
```

`measure.txt` places the units a duration is written in:

```clojure
(set/monotonic (dimensionOf Hour Duration))
(set/monotonic (conversionFactor Hour Second 3600))
```

A composed length, for a nap known to last one to two hours:

```clojure composed
(length TmpNap (QuantityIntervalFn 1 2 Hour))
```

**What the engine concludes.** This chapter introduces the `:duration` reasoner, which
`add-reasoner` registers. The session states a nap's range and a talk's length in two
units, and reads each total with `totalDuration`. Three things then get no total: one
with no length, one whose measure is a symbol, and one whose range starts below zero. The
one change states a figure for the nap beside its range, then retracts the range.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :duration))
(v/assert kb '(genlCx CxDur CxWell) 'CxUniverse)
(v/assert kb '(length Nap1 (QuantityIntervalFn 1 2 Hour)) 'CxDur)
(v/assert kb '(length Talk1 (QuantityFn 90 Minute)) 'CxDur)
(v/assert kb '(length Talk1 (QuantityFn 1.5 Hour)) 'CxDur)
(v/ask kb '(totalDuration (list Nap1) ?d) 'CxDur)
;=> ({?d (QuantityIntervalFn 3600 7200 Second)})
(v/ask kb '(totalDuration (list Talk1) ?d) 'CxDur)          ;=> ({?d (QuantityFn 5400 Second)})
(v/ask kb '(totalDuration (list (YearFn 2000)) ?d) 'CxDur)
;=> ({?d (QuantityFn 31622400 Second)})

;; no length, a measure named by a symbol, and a negative lower bound
(v/assert kb '(length Walk1 Dur1) 'CxDur)
(v/assert kb '(length Run1 (QuantityIntervalFn -1 2 Hour)) 'CxDur)
[(v/ask kb '(totalDuration (list Nap1 Swim1) ?d) 'CxDur)
 (v/ask kb '(totalDuration (list Walk1) ?d) 'CxDur)
 (v/ask kb '(totalDuration (list Run1) ?d) 'CxDur)]          ;=> [() () ()]

;; a figure for the nap beside its range, then the range retracted
(v/assert kb '(length Nap1 (QuantityFn 90 Minute)) 'CxDur)
(v/ask kb '(totalDuration (list Nap1) ?d) 'CxDur)           ;=> ()
(v/retract! kb (v/handle-of kb '(length Nap1 (QuantityIntervalFn 1 2 Hour)) 'CxDur))
(v/ask kb '(totalDuration (list Nap1) ?d) 'CxDur)           ;=> ({?d (QuantityFn 5400 Second)})
```

**Why.**

- *Engine.* The reasoner reads each `length` match whose measure is a structural measure
  term, normalizes it through the unit table, and carries it as `[lo hi]` bounds, so the
  nap's range answers in seconds. A measure named by a symbol is skipped (**a figure
  carries its unit**, [Quantities and units](quantities.md)).
- *Engine.* One length stated in two units, or in two contexts one context sees, is one
  length once normalized, in any order of arrival. Two lengths that differ once
  normalized give the thing no length, and every total over it has no answer. A `length`
  whose lower bound is negative is stored and read as no length
  (`duration_test/a-negative-length-is-stored-and-read-as-no-length`).
- *Engine.* A calendar term's length is the seconds between its bounds, read with no
  `length` fact, and 2000 has 366 days
  (`temporal_capability_test/metric-gap-and-length-for-calendar-terms`). Both arguments
  of `overlapDuration` must be symbols, so a calendar term has no computed overlap.
- *Logical.* An unknown length is no length. A component with no stated length and no
  calendar extent gives a total no answer, because zero is a claim the source did not
  make.

**Why not the other ways.** A point figure for a length known only within bounds states
a precision the source lacks, and every total over it inherits that precision. A second,
narrower length beside a wider one is a disagreement, not a refinement, as the session's
change shows: retract the wider one.

**Audit.** With `:duration` registered, ask `(totalDuration (list X) ?d)` for each thing
the change gives a length. Each answers one measure; no answer names a missing length, a
second length that disagrees, or a measure named by a symbol.

## Computed, never stated

**Practice.** Do not assert `totalDuration` or `overlapDuration`. Register `:duration`,
state the lengths, and ask, in a goal or a rule antecedent. Ask with an open measure to
bind the answer, or with a measure in any unit of `Duration` to check it.

**Example.** The registration and a composed check, over two temporaries whose lengths
are stated in hours and minutes:

```clojure
(v/add-reasoner kb :duration)
```

```clojure composed
(totalDuration (list TmpTalk TmpPanel) (QuantityFn 150 Minute))
```

The `comment` on `totalDuration` writes its first argument as one `list` term:
"(totalDuration (list ?interval1 ?interval2 …) ?duration) means that ?duration is the sum
of the listed intervals' lengths, which must all be of one dimension."

**What the engine concludes.** The session states a talk and a panel, binds and checks
their total, and meets the refusal of a stated total. A range and a length in metres
follow. A forward rule joins on the total, and the one change retracts the panel's length
and states another.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :duration))
(v/assert kb '(genlCx CxDur CxWell) 'CxUniverse)
(v/assert kb '(length Talk1 (QuantityFn 1 Hour)) 'CxDur)
(v/assert kb '(length Panel1 (QuantityFn 90 Minute)) 'CxDur)
(v/ask kb '(totalDuration (list Talk1 Panel1) ?d) 'CxDur)  ;=> ({?d (QuantityFn 9000 Second)})
(mapv #(v/ask? kb (list 'totalDuration '(list Talk1 Panel1) %) 'CxDur)
      '[(QuantityFn 150 Minute) (QuantityFn 2.5 Hour) (QuantityFn 2 Hour)])
;=> [true true false]
(try (v/assert kb '(totalDuration (list Talk1 Panel1) (QuantityFn 150 Minute)) 'CxDur)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))  ;=> :not-well-formed

;; bounds add separately, and lengths in two dimensions have no total
(v/assert kb '(length Nap1 (QuantityIntervalFn 1 2 Hour)) 'CxDur)
(v/assert kb '(length Break1 (QuantityFn 30 Minute)) 'CxDur)
(v/ask kb '(totalDuration (list Nap1 Break1) ?d) 'CxDur)
;=> ({?d (QuantityIntervalFn 5400 9000 Second)})
(v/assert kb '(length Song1 (QuantityFn 3 Meter)) 'CxDur)
(v/ask kb '(totalDuration (list Talk1 Song1) ?d) 'CxDur)    ;=> ()

(v/assert kb '(set/forwardRule
               (implies (and (totalDuration (list Talk1 Panel1) ?d)
                             (quantityGreaterThan ?d (QuantityFn 2 Hour)))
                        (long_program Program1)))
          'CxDur)
(v/ask? kb '(long_program Program1) 'CxDur)                 ;=> true

;; the panel's length is retracted, then stated as two hours
(v/retract! kb (v/handle-of kb '(length Panel1 (QuantityFn 90 Minute)) 'CxDur))
(v/ask? kb '(long_program Program1) 'CxDur)                 ;=> false
(v/assert kb '(length Panel1 (QuantityFn 2 Hour)) 'CxDur)
(v/ask? kb '(long_program Program1) 'CxDur)                 ;=> true
```

**Why.**

- *Engine.* `assert` refuses either predicate with `:not-well-formed`, because the
  reasoner never reads a stored one (`duration_test`'s `neither-duration-is-assertible`).
- *Engine.* An open measure binds the answer in the dimension's base unit, `Second` for
  `Duration`. A measure in any unit of `Duration` is compared with the total after
  normalization.
- *Engine.* Bounds add separately, lower bound to lower bound and upper bound to upper
  bound. Lengths in two dimensions have no total.
- *Engine.* The reasoner names the `length` facts and the unit rows each answer read, so
  a forward rule that joins on a total is withdrawn when one of them is retracted, and a
  length arriving after the rule re-joins it.

**Why not the other ways.** A stored total is a second record of the lengths that falls
out of date when one of them changes (**state it once**, [The economy of statements](economy.md)).

**Audit.** `git grep -nE '\((totalDuration|overlapDuration) '` over the change's data
files returns only goals and rule antecedents.

## What makes an overlap a figure

**Practice.** For an overlap to be answered, state both intervals' lengths. For the
answer to be a figure and not a range, also state the Allen relation the source fixes
between them, or place their instants with `startOf`, `endOf` and `temporalDistance`
([Time](time.md)). The metric network does not read `length`, and the engine's time page
lists "No durations" among what the point network does not do
([time.md](https://github.com/vaelii/vaelii/blob/main/docs/time.md#the-points-of-a-temporal-thing)).
While that absence holds, give an interval whose span the metric network needs a
`temporalDistance` between its own two instants as well.

**Example.** A composed set after `duration_test`'s
`a-metric-network-turns-an-indefinite-overlap-into-a-figure`: a two hour lecture, and a
thirty minute alarm drill that begins 105 minutes into it:

```clojure composed
(length TmpLecture (QuantityFn 2 Hour))
(length TmpDrill (QuantityFn 30 Minute))
(startOf TmpLecture TmpLectureStart)
(endOf TmpLecture TmpLectureEnd)
(startOf TmpDrill TmpDrillStart)
(endOf TmpDrill TmpDrillEnd)
(temporalDistance TmpLectureStart TmpLectureEnd (QuantityFn 2 Hour))
(temporalDistance TmpDrillStart TmpDrillEnd (QuantityFn 30 Minute))
(temporalDistance TmpLectureStart TmpDrillStart (QuantityFn 105 Minute))
```

**What the engine concludes.** The session reads the overlap of the lecture and the drill
from the two lengths alone, then from the composed set. Two more pairs relate a lecture
and a drill by one Allen relation each. The one change retracts the first lecture's
length.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :allen :metric-time :duration))
(v/assert kb '(genlCx CxDur CxWell) 'CxUniverse)
(v/assert kb '(length Lecture1 (QuantityFn 2 Hour)) 'CxDur)
(v/assert kb '(length Drill1 (QuantityFn 30 Minute)) 'CxDur)
(v/ask kb '(overlapDuration Lecture1 Drill1 ?d) 'CxDur)
;=> ({?d (QuantityIntervalFn 0 1800 Second)})
(doseq [s '[(startOf Lecture1 LectureStart) (endOf Lecture1 LectureEnd)
            (startOf Drill1 DrillStart) (endOf Drill1 DrillEnd)
            (temporalDistance LectureStart LectureEnd (QuantityFn 2 Hour))
            (temporalDistance DrillStart DrillEnd (QuantityFn 30 Minute))
            (temporalDistance LectureStart DrillStart (QuantityFn 105 Minute))]]
  (v/assert kb s 'CxDur))
(v/ask kb '(overlapDuration Lecture1 Drill1 ?d) 'CxDur)    ;=> ({?d (QuantityFn 900 Second)})

;; one Allen relation each: the drill inside a lecture, and a drill after a lecture
(doseq [s '[(length Lecture2 (QuantityFn 2 Hour)) (length Drill2 (QuantityFn 30 Minute))
            (during Drill2 Lecture2)
            (length Lecture3 (QuantityFn 2 Hour)) (length Drill3 (QuantityFn 30 Minute))
            (before Lecture3 Drill3)]]
  (v/assert kb s 'CxDur))
(v/ask kb '(overlapDuration Lecture2 Drill2 ?d) 'CxDur)    ;=> ({?d (QuantityFn 1800 Second)})
(v/ask kb '(overlapDuration Lecture3 Drill3 ?d) 'CxDur)    ;=> ({?d (QuantityFn 0 Second)})

;; the first lecture's length is retracted
(v/retract! kb (v/handle-of kb '(length Lecture1 (QuantityFn 2 Hour)) 'CxDur))
(v/ask kb '(overlapDuration Lecture1 Drill1 ?d) 'CxDur)    ;=> ()
```

<!-- figure {:page :network :calc allen :ctx CxDur :draw timeline} -->
![On the timeline, `Drill1` starts 6300 seconds after `Lecture1` starts and 900 seconds before `Lecture1` ends.](figures/durations-1.svg)

**Why.**

- *Engine.* The qualitative bound reads the Allen relations still possible. Every one
  `temporallyDisjoint` gives zero; every one under `subintervalOf` gives the first
  length; every one under `hasSubinterval` gives the second; any other set gives zero up
  to the shorter length, as the two lengths alone do.
- *Engine.* The metric network bounds the shared stretch from the four gaps between the
  two intervals' instants, and the reasoner intersects that bound with the qualitative
  one when the dimensions match. The metric bound only narrows, so endpoint facts with no
  `temporalDistance` change nothing.
- *Engine.* The metric bound narrows the answer and does not replace a length: with every
  gap fixed and a `length` missing, `overlapDuration` has no answer.
- *Engine.* An inconsistent Allen network leaves no relation possible between the two,
  and gives no overlap at all. An unsatisfiable metric component holding either
  interval's instants empties the pair's Allen relations in the same way
  (`duration_test/an-unsatisfiable-metric-network-sharpens-no-overlap`).

**Why not the other ways.** An overlap figure the source gives directly has no predicate
to be stated in, since `overlapDuration` is computed; state the relation or the gaps that
produce it. A `temporalDistance` across an interval's own instants that disagrees with its
`length` gives two spans for one interval, and nothing reports the disagreement:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :metric-time :duration))
(v/assert kb '(genlCx CxDur CxWell) 'CxUniverse)
(v/assert kb '(length Lecture1 (QuantityFn 2 Hour)) 'CxDur)
(v/assert kb '(startOf Lecture1 LectureStart) 'CxDur)
(v/assert kb '(endOf Lecture1 LectureEnd) 'CxDur)
(v/assert kb '(temporalDistance LectureStart LectureEnd (QuantityFn 3 Hour)) 'CxDur)
(v/ask kb '(totalDuration (list Lecture1) ?d) 'CxDur)
;=> ({?d (QuantityFn 7200 Second)})
(v/ask kb '(temporalDistance LectureStart LectureEnd ?d) 'CxDur)
;=> ({?d (QuantityFn 10800 Second)})
[(v/violations kb) (v/contradictions kb)]                  ;=> [[] []]
```

**Audit.** For each interval the change places metrically, ask `(temporalDistance S E ?d)`
between its own instants with `:metric-time` registered and compare the answer with
`(totalDuration (list X) ?d)`. For each pair whose overlap the source fixes,
`overlapDuration` binds a `QuantityFn`.
