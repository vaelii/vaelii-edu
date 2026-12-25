# Time

- **Covers:** choosing between an interval relation and an instant relation; placing an
  event or a situation in time; Allen's thirteen relations and the derived predicates
  that name a set of them; ordering a thing's start and end with `StartFn`, `EndFn` and
  the four bound points; the calendar constructors, `InstantFn`, `IntervalBeforeFn` and
  `IntervalAfterFn`; relating a time to a time it lies within with `subtimeOf`; placing a
  fact in a time slice with `CxTimeFn`, `time_slice_context`,
  `genlMonad`, `CxTimeOfFn`/`cxTimeOf`, `CxMonadOfFn`/`cxMonadOf` and
  `TimeIntersectionFn`; what the interval, point, calendar and metric reasoners do with a
  stated relation.
- **Not here:** fluents, `happens`, `holdsAt` and inertia →
  [Change over time](change-over-time.md); how long an interval lasts →
  [Durations](durations.md); the measure terms and the unit table →
  [Quantities and units](quantities.md); the mint of a slice's `cx/` constant and the producer that
  orders slices → [context-nat.md](https://github.com/vaelii/vaelii/blob/main/docs/context-nat.md); the path-consistency engine →
  [qcn.md](https://github.com/vaelii/vaelii/blob/main/docs/qcn.md).
- **Assumes:** [The economy of statements](economy.md), [Argument types](argument-types.md),
  [Events](events.md), [Functions](functions.md), [Contexts](contexts.md),
  [Negation](negation.md).

`time.txt` declares two qualitative algebras and the terms that join them. Allen's
interval algebra relates two things that have extent, the point algebra relates two
moments, and six point functions name the moments a thing begins and ends at. A metric
layer puts measured gaps between moments. The vocabulary is loaded into CxUniverse, and
every reasoner over it is opt-in. A time slice places a fact in time by its context
rather than by a relation. The engine's account is [time.md](https://github.com/vaelii/vaelii/blob/main/docs/time.md) and
[stp.md](https://github.com/vaelii/vaelii/blob/main/docs/stp.md).

## Interval or instant

**Practice.** Relate two things that last with an Allen predicate (`before`, `meets`,
`overlaps`, `during`, `starts`, `finishes`, `intervalEqual` and their converses), and
two moments with an instant predicate (`instantBefore`, `instantEqual`, `instantAfter`).
An event, a situation and a physical object last, and are related as themselves. Between
two events or situations, state containment with `during` or `hasSubinterval`; keep
`subtimeOf`, `subintervalOf` and `properSubintervalOf` for times. Relate a time to a time
it lies within with `subtimeOf`, whatever the two kinds of time: an instant inside an
interval, or a piece of an intermittent time inside the whole. `subintervalOf` is the case
of two intervals. Use `(TimeOfFn X)` only when the time X occupies is itself the subject
of a sentence.

**Example.** `time.txt` types the families apart, and `abstract.txt` separates a time
from what happens in it:

```clojure
(arg before 1 temporal)
(arg instantBefore 1 time_point)
(arg subintervalOf 1 time_interval)
(arg subtimeOf 1 time)
(genl subintervalOf subtimeOf)
(set/monotonic (disjoint time situation))
```

The `comment` on `instantBefore` reads "A claim about moments rather than about
intervals, which is why it is spelled apart from Allen's before."

**What the engine concludes.** This chapter introduces five reasoners that `add-reasoner`
([Dilemmas and choices](dilemmas.md#brave-and-cautious-readings)) registers: `:allen`,
`:point`, `:calendar`, `:includes-instant` and `:metric-time`. It also introduces
`qualitative-network`, which returns one context's network for a calculus with its
`:nodes` and `:consistent?`. The session registers the two networks, relates two
situations and two times with `during` and two meetings with `intervalEqual`, and reads
containment and distinctness. The one change states that a day includes a moment.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :allen :point))
(v/assert kb '(genlCx CxTime CxWell) 'CxUniverse)
(v/assert kb '(situation Rainstorm1) 'CxTime)
(v/assert kb '(situation Flood1) 'CxTime)
(v/assert kb '(during Rainstorm1 Flood1) 'CxTime)
(v/assert kb '(time_interval Morning1) 'CxTime)
(v/assert kb '(time_interval Day1) 'CxTime)
(v/assert kb '(during Morning1 Day1) 'CxTime)

;; during between two situations answers hasSubinterval and no containment
[(v/ask? kb '(hasSubinterval Flood1 Rainstorm1) 'CxTime)
 (v/ask? kb '(subintervalOf Rainstorm1 Flood1) 'CxTime)] ;=> [true false]
;; during between two times answers both
[(v/ask? kb '(hasSubinterval Day1 Morning1) 'CxTime)
 (v/ask? kb '(subintervalOf Morning1 Day1) 'CxTime)]     ;=> [true true]

;; two meetings that start and end together stay two meetings
(v/assert kb '(intervalEqual Meeting2 Meeting3) 'CxTime)
(v/ask? kb '(different Meeting2 Meeting3) 'CxTime)       ;=> true
(set (:nodes (v/qualitative-network kb :allen 'CxTime)))
;=> #{Rainstorm1 Flood1 Morning1 Day1 Meeting2 Meeting3}

;; a moment is a subtime of a day once the day includes it
(v/assert kb '(time_point Noon1) 'CxTime)
(v/provable? kb '(subtimeOf Noon1 Day1) 'CxTime)         ;=> false
(v/assert kb '(includesInstant Day1 Noon1) 'CxTime)
(v/provable? kb '(subtimeOf Noon1 Day1) 'CxTime)         ;=> true
```

**Why.**

- *Logical.* Two things that last compare in thirteen ways, one per ordering of their
  four endpoints. Two moments compare in three ways. An event is a happening and no
  `time`, so it is no `time_interval`.
- *Engine.* Each family is read into its own constraint network, `:allen` or `:point`.
  The interval network answers `subintervalOf` and `properSubintervalOf` only over
  arguments holding no type disjoint from `time_interval`. `situation` is disjoint from
  `time`, so one `during` answers containment between the two times and not between the
  two situations (`interval_test`'s `containment-is-answered-only-over-time-intervals`).
- *Logical.* `subtimeOf` is reflexive and `(genl subtimeOf partOf)` places it. A forward
  rule in `time.txt` makes a time that is part of a time a subtime of it. A backward rule
  makes an instant a time includes a subtime of it, so `provable?` answers
  `(subtimeOf Noon1 Day1)` and `ask?` does not
  ([Asking the KB](asking.md#which-read-reaches-the-answer)). One relation says
  that a moment or a stretch lies within a time
  (`temporal_capability_test/an-instant-inside-a-time-and-a-subinterval-are-subtimes-of-it`).
- *Engine.* The point reader equates the six points of a symbol with the symbol when a
  believed `(time_point ?thing)` membership covers it, so `(StartFn Noon)` of a symbol
  moment `Noon` is `Noon`. A symbol thing no membership covers has extent, and
  `(StartFn ?thing)` falls before `(EndFn ?thing)`.
- *Engine.* `intervalEqual` and `instantEqual` are not `equals`, so the two meetings stay
  two terms and `different` holds of them. `equals` would merge them
  ([Coreference](coreference.md#what-a-merge-does-to-matching-and-belief)).
- *Engine.* No network reads `timeOf`. `TimeOfFn` names a time as a term
  ([Functions](functions.md)), and an ordering is still stated over the thing.

**Why not the other ways.** `before` between two moments gives each four endpoints it
does not have. `instantBefore` between two stretches loses the cases where they touch or
nest. An interval individual minted beside each event to carry its time is a second term
for one extent (**DRY**, [The economy of statements](economy.md)). A `subintervalOf`
between an event and a time types the event as a `time_interval`, which `event` is
disjoint from. `try-assert` refuses the fact with an `:arg-type` clash. `assert` stores
it, derives the type, and `contradictions` names the clash:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxTime CxWell) 'CxUniverse)
(v/assert kb '(event Meeting1) 'CxTime)
(v/assert kb '(time_interval Day1) 'CxTime)
(try (v/try-assert kb '(subintervalOf Meeting1 Day1) 'CxTime)
     (catch clojure.lang.ExceptionInfo e (select-keys (ex-data e) [:type :violation])))
;=> {:type :definitional-clash, :violation :arg-type}
(v/assert kb '(subintervalOf Meeting1 Day1) 'CxTime)
(v/ask? kb '(time_interval Meeting1) 'CxTime)            ;=> true
(contains? (set (map :sentence (v/contradictions kb)))
           '(contradicts (event Meeting1) (time_interval Meeting1))) ;=> true
```

**Audit.** Run `qualitative-network` with `:point` and with `:allen` from the change's
context and read `:nodes`: each point node names a moment, and each interval node a thing
that lasts. `git grep -n subintervalOf` over the change names no event.

## the known disjunction
*State the known disjunction: the set of relations the source fixes, and no single relation it does not*

**Practice.** When the source fixes one of the thirteen relations, state that predicate.
When it fixes only a set, state the derived predicate that names the set: `precedes`
(before or meets), `precededBy`, `subintervalOf`, `properSubintervalOf`, `hasSubinterval`,
`sharesTimeWith` or `temporallyDisjoint`, and for moments `instantAtOrBefore`,
`instantNotAfter`, `instantNotBefore` or `instantNotEqual`. State a set none of them names as a negative
fact, or as an instant relation over the endpoints. The section specializes **strongest
form** ([The economy of statements](economy.md)) to the strongest relation the source makes true.

**Example.** `CxChange.txt` lets an input start at the moment its event ends:

```clojure
(set/forwardRule
 (implies (and (input ?e ?x))
          (instantNotAfter (StartFn ?x) (EndFn ?e))))
```

A composed set over temporaries: breakfast is over by the time lunch starts, the meeting
and the call do not overlap, and the meeting ends first:

```clojure composed
(precedes TmpBreakfast TmpLunch)
(not (overlaps TmpMeeting TmpCall))
(instantBefore (EndFn TmpMeeting) (EndFn TmpCall))
```

**What the engine concludes.** The session reads each pair with `possible-relations`, a
read this chapter introduces, which returns the base relations a calculus leaves possible
between two nodes in a context. It states the composed set, reads which goals hold, and
asks `argue` ([Asking the KB](asking.md#the-support-of-an-answer)) for two verdicts. The
one change states that breakfast does not meet lunch.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :allen :point))
(v/assert kb '(genlCx CxTime CxWell) 'CxUniverse)
(v/assert kb '(precedes Breakfast1 Lunch1) 'CxTime)
(v/possible-relations kb :allen 'CxTime 'Breakfast1 'Lunch1) ;=> #{:before :meets}
(mapv #(v/ask? kb (list % 'Breakfast1 'Lunch1) 'CxTime)
      '[precedes temporallyDisjoint before meets])           ;=> [true true false false]
(:verdict (v/argue kb '(before Breakfast1 Lunch1) 'CxTime))   ;=> :unknown
(:verdict (v/argue kb '(overlaps Breakfast1 Lunch1) 'CxTime)) ;=> :false

;; a negative fact leaves twelve relations, and an endpoint fact leaves four of them
(v/assert kb '(not (overlaps Meeting1 Call1)) 'CxTime)
(count (v/possible-relations kb :allen 'CxTime 'Meeting1 'Call1)) ;=> 12
(v/assert kb '(instantBefore (EndFn Meeting1) (EndFn Call1)) 'CxTime)
(v/possible-relations kb :allen 'CxTime 'Meeting1 'Call1)
;=> #{:before :meets :starts :during}

;; breakfast does not meet lunch
(v/assert kb '(not (meets Breakfast1 Lunch1)) 'CxTime)
(v/possible-relations kb :allen 'CxTime 'Breakfast1 'Lunch1) ;=> #{:before}
(v/ask? kb '(before Breakfast1 Lunch1) 'CxTime)               ;=> true
```

**Why.**

- *Logical.* The thirteen relations are jointly exhaustive and pairwise disjoint, so a
  base relation the source did not fix is false whenever another one holds. "Breakfast
  came before lunch" allows the two to touch, and Allen's `before` does not.
- *Engine.* A stated fact intersects the pair's constraint with the predicate's set, and
  a second fact intersects again, in either order
  (`interval_test`'s `a-derived-assertion-constrains-without-determining` and
  `two-facts-about-one-pair-intersect`).
- *Engine.* A goal holds when every relation still possible is in its predicate's set.
  `argue` answers `:false` when no relation still possible is in the set, and `:unknown`
  when some are and some are not.
- *Engine.* A believed negative fact narrows the pair to the complement of the
  predicate's set ([Negation](negation.md), [qcn.md](https://github.com/vaelii/vaelii/blob/main/docs/qcn.md)). Exactly one base
  relation holds of any pair, so "not P" is a constraint.

**Why not the other ways.** A base relation stronger than the source composes into wrong
answers about pairs nobody stated, and nothing reports them until a true fact clashes
with one. In the session below, a snack starts lunch, and breakfast ends as the snack
starts. The stated `before` answers that breakfast is before the snack, and the true
`meets` makes the network unsatisfiable. The change states `precedes` in its place:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :allen :point))
(v/assert kb '(genlCx CxTime CxWell) 'CxUniverse)
(v/assert kb '(before Breakfast1 Lunch1) 'CxTime)
(v/assert kb '(starts Snack1 Lunch1) 'CxTime)
(v/ask? kb '(before Breakfast1 Snack1) 'CxTime)               ;=> true
(v/assert kb '(meets Breakfast1 Snack1) 'CxTime)
(:consistent? (v/qualitative-network kb :allen 'CxTime))      ;=> false

(v/retract! kb (v/handle-of kb '(before Breakfast1 Lunch1) 'CxTime))
(v/assert kb '(precedes Breakfast1 Lunch1) 'CxTime)
(:consistent? (v/qualitative-network kb :allen 'CxTime))      ;=> true
(v/possible-relations kb :allen 'CxTime 'Breakfast1 'Lunch1) ;=> #{:meets}
```

<!-- figure {:page :network :calc allen :ctx CxTime} -->
![The network narrows the stated `precedes` between `Breakfast1` and `Lunch1` to `meets` through the two facts about `Snack1`.](figures/time-1.svg)

A predicate minted for an unnamed set duplicates what a negative fact or an endpoint fact
states with the shipped vocabulary.

**Audit.** For each pair the change relates, compare `possible-relations` over `:allen`
(or `:point`) with what the source allows. A smaller set names a fact stated too strongly.

## date the points
*Date the points: order a thing's start and end when a moment or a date is involved*

**Practice.** When a thing is dated, compared with a moment, or has only its start or end
compared with another thing, state an instant relation over `(StartFn X)` and
`(EndFn X)`. Date against a calendar term's points, such as `(StartFn (YearFn 2009))`.
When a start or end is known only to lie in a range, or the thing has no sharp boundary,
state the range with `EarliestStartFn`, `LatestStartFn`, `EarliestEndFn` and
`LatestEndFn`.

**Example.** `abstract.txt` orders a cause against its effect on their start points:

```clojure
(set/forwardRule
 (implies (and (causes ?cause ?effect))
          (instantNotAfter (StartFn ?cause) (StartFn ?effect))))
```

A composed dating: a prize received in 2009, while an office was held:

```clojure composed
(instantNotAfter (StartFn (YearFn 2009)) (StartFn TmpPrize))
(instantNotAfter (EndFn TmpPrize) (EndFn (YearFn 2009)))
(instantNotAfter (StartFn TmpOffice) (StartFn TmpPrize))
(instantNotAfter (EndFn TmpPrize) (EndFn TmpOffice))
```

**What the engine concludes.** The session registers `:includes-instant` beside the two
networks, states the composed dating, and asks `argue` four questions over
`includesInstant`. The one change ends the office before June 2009.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :allen :point :includes-instant))
(v/assert kb '(genlCx CxTime CxWell) 'CxUniverse)
(v/assert kb '(instantNotAfter (StartFn (YearFn 2009)) (StartFn Prize1)) 'CxTime)
(v/assert kb '(instantNotAfter (EndFn Prize1) (EndFn (YearFn 2009))) 'CxTime)
(v/assert kb '(instantNotAfter (StartFn Office1) (StartFn Prize1)) 'CxTime)
(v/assert kb '(instantNotAfter (EndFn Prize1) (EndFn Office1)) 'CxTime)
(:consistent? (v/qualitative-network kb :point 'CxTime))    ;=> true
(v/possible-relations kb :allen 'CxTime 'Prize1 'Office1)
;=> #{:starts :during :finishes :equal}

(def questions '[(includesInstant (YearFn 2009) (StartFn Prize1))
                 (includesInstant (YearFn 2010) (StartFn Prize1))
                 (includesInstant Office1 (InstantFn 2009 6 1 0 0 0))
                 (includesInstant Prize1 (InstantFn 2010 6 1 0 0 0))])
(mapv #(:verdict (v/argue kb % 'CxTime)) questions)        ;=> [:true :false :unknown :false]

;; the office ended before June 2009
(v/assert kb '(instantBefore (EndFn Office1) (InstantFn 2009 6 1 0 0 0)) 'CxTime)
(mapv #(:verdict (v/argue kb % 'CxTime)) questions)        ;=> [:true :false :false :false]
```

<!-- figure {:page :network :calc allen :ctx CxTime} -->
![The endpoint facts leave each pair of `(YearFn 2009)`, `Office1` and `Prize1` two to four possible Allen relations.](figures/time-2.svg)

**Why.**

- *Engine.* The point network takes the point terms as nodes and adds the order the terms
  fix: `(StartFn X)` before `(EndFn X)`, each bound on its side of the point it bounds,
  and calendar points sorted by their fields. Nothing is minted. `timepoint_test`'s
  `dated-clues-stitched-together` bounds when an office began and ended from dated clues.
- *Engine.* The Allen relations between two things follow from their points, so four
  endpoint facts leave the prize and the office four relations. A stated Allen fact
  between two named things orders their points in turn: `(before A B)` places
  `(EndFn A)` before `(StartFn B)`. The point network reads no Allen fact that names a
  calendar term.
- *Engine.* With `:includes-instant` registered, `argue` answers `(includesInstant X t)`
  from the point network. The office's start is bounded on one side only, so June 2009 is
  `:unknown` inside the office until a fact places the office's end before it.
- *Logical.* "In 2009" puts the prize at or after the year's start and at or before its
  end. A prize given on the first of January `starts` the year and is not `during` it.

**Why not the other ways.** A calendar term is a node of the interval network, related to
every other calendar term by its fields. An Allen fact between a thing and a calendar term
composes there and orders none of the thing's points, so a question about a moment
answers `:unknown`. The endpoint fact answers it:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :allen :point :includes-instant))
(v/assert kb '(genlCx CxTime CxWell) 'CxUniverse)
(v/assert kb '(before Breakfast1 (MonthFn 2000 1)) 'CxTime)
(v/ask? kb '(before Breakfast1 (MonthFn 2000 3)) 'CxTime)  ;=> true
(:verdict (v/argue kb '(includesInstant Breakfast1 (InstantFn 2001 6 1 0 0 0)) 'CxTime))
;=> :unknown
(v/assert kb '(instantBefore (EndFn Breakfast1) (StartFn (MonthFn 2000 1))) 'CxTime)
(:verdict (v/argue kb '(includesInstant Breakfast1 (InstantFn 2001 6 1 0 0 0)) 'CxTime))
;=> :false
```

The instant network reads the four bound function terms and not their corresponding
predicates. A stated `earliestStartOf` fact therefore orders nothing, as the
`implementationNote` on `earliestStartOf` records. While that absence holds, state a bound
with its function term. One invented date for a boundary without a sharp edge states a
precision the source lacks.

**Audit.** `qualitative-network` over `:point` reports `:consistent? true` from the
change's context. For each thing the source dates to a calendar term, `argue` over
`(includesInstant T (StartFn X))` with that term `T` answers `:true`.

## Calendar terms

**Practice.** Name a year, month or day with `YearFn`, `MonthFn`, `DayFn` or the ISO
spelling `DatetimeFn`, a time shorter than a second with a `DatetimeFn` whose second
carries a fraction, and a moment with the six-field `InstantFn`. Do not mint an
individual for a calendar period. Do not state a calendar term's endpoints or a relation
between two calendar terms: register `:calendar` and ask. Name the time before a moment
`W` with `(IntervalBeforeFn W)` and the time from `W` on with `(IntervalAfterFn W)`.

**Example.** `time.txt` keeps the constructors structural and types their values:

```clojure
(unreifiable_function YearFn)
(result YearFn time_interval)
(arity InstantFn 6)
(result InstantFn time_point)
```

**What the engine concludes.** The session registers `:calendar` and reads the computed
endpoints of two years, the relations between them, a fraction of a second, and the time
before a moment. `prove` reads a backward rule's answer
([Asking the KB](asking.md#which-read-reaches-the-answer)). The one change states that a
deadline symbol is a `time_point`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :allen :point :calendar))
(v/assert kb '(genlCx CxTime CxWell) 'CxUniverse)
(v/ask kb '(endOf (YearFn 1999) ?i) 'CxTime)    ;=> ({?i (InstantFn 2000 1 1 0 0 0)})
(v/ask kb '(startOf (YearFn 2000) ?i) 'CxTime)  ;=> ({?i (InstantFn 2000 1 1 0 0 0)})
(v/handle-of kb '(startOf (YearFn 2000) (InstantFn 2000 1 1 0 0 0)) 'CxTime) ;=> nil
(mapv #(v/ask? kb (list % '(YearFn 1999) '(YearFn 2000)) 'CxTime)
      '[meets precedes before])                  ;=> [true true false]
(v/ask? kb '(during (MonthFn 2000 3) (YearFn 2000)) 'CxTime) ;=> true

;; a fraction of a second nests in its shorter spelling, and the clock gives it no start
(v/ask? kb '(subintervalOf (DatetimeFn "2000-01-15T13:00:00.123")
                           (DatetimeFn "2000-01-15T13:00:00.12")) 'CxTime) ;=> true
(v/ask kb '(startOf (DatetimeFn "2000-01-15T13:00:00.123") ?i) 'CxTime)    ;=> ()
(v/ask kb '(startOf (DatetimeFn "2000-01-15T13:00:00") ?i) 'CxTime)
;=> ({?i (InstantFn 2000 1 15 13 0 0)})

;; the time before a moment meets the time from it on, and a backward rule names the bound
(v/ask? kb '(meets (IntervalBeforeFn (InstantFn 2000 1 1 0 0 0))
                   (IntervalAfterFn (InstantFn 2000 1 1 0 0 0))) 'CxTime) ;=> true
(v/prove kb '(endOf (IntervalBeforeFn (InstantFn 2000 1 1 0 0 0)) ?w) 'CxTime)
;=> [{?w (InstantFn 2000 1 1 0 0 0)}]
(v/prove kb '(endOf (IntervalBeforeFn Deadline1) ?w) 'CxTime) ;=> []

;; the deadline is stated to be a moment
(v/assert kb '(time_point Deadline1) 'CxTime)
(v/prove kb '(endOf (IntervalBeforeFn Deadline1) ?w) 'CxTime) ;=> [{?w Deadline1}]
```

**Why.**

- *Engine.* An unreifiable application is never minted, so its fields stay readable
  ([Functions](functions.md)). The clock computes `startOf` and `endOf` from them and
  orders two terms by comparing their fields. The answer is never stored, so `handle-of`
  finds none.
- *Engine.* A term ends at the first moment of the next term at its precision, so
  consecutive years `meet` and `before` is false of them. `precedes` is the relation
  "1999 came before 2000" means. `InstantFn` takes six fields always, so every moment
  has one spelling.
- *Engine.* A clock answer rests on the `(transitive instantBefore)` declaration the
  clock's scoping reads, so a forward rule fires on it and the firing names that handle
  (`temporal_capability_test/a-forward-rule-fires-on-a-clock-answer-about-moments`). An
  ordering goal reaches the clock only with both terms bound, so the rule binds each
  variable with an earlier antecedent. The one variable the clock binds is the instant of
  a `startOf` or `endOf` goal.
- *Engine.* Every interval includes its start and excludes its end, so
  `(IntervalBeforeFn W)` and `(IntervalAfterFn W)` meet at `W`, and `W` belongs to the
  after side alone. The point network and the slice ordering read the bound from the
  term: the end of `(IntervalBeforeFn W)` is `W`, and its start lies before every moment.
  With no bound stated, the slice of a day before `W` is ordered below the slice at
  `(IntervalBeforeFn W)`
  (`context_nat_test/an-unwritten-slice-reads-its-supers-by-the-terms-containing-its-time`).
- *Engine.* A backward rule in `time.txt` answers `(endOf (IntervalBeforeFn W) W)` and
  `(startOf (IntervalAfterFn W) W)` when `W` is a believed `time_point`. An `InstantFn`
  term is one by the `result` declaration of `InstantFn`, and a symbol is one once a fact
  states it.
- *Engine.* A `DatetimeFn` string whose second carries a fraction of k digits, from 1 to
  9, names an interval of 10^-k s. Each digit is one more field
  (`datetime_test/a-fractional-second-is-one-more-field-per-digit`). `InstantFn` names a
  whole second, so the clock answers no `startOf` or `endOf` for a sub-second term.

**Why not the other ways.** An individual standing for the year 2000 has no fields, so
nothing computes its endpoints or places it inside its century. A stated
`(startOf (YearFn 2000) K)` is a second answer beside the computed one
([time.md](https://github.com/vaelii/vaelii/blob/main/docs/time.md), "The calendar clock"). `happens` takes a moment, so a
`DayFn` in its second place leaves the fact inert, and `why-not` names the conviction
([Change over time](change-over-time.md)):

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :allen :calendar))
(v/assert kb '(genlCx CxTime CxWell) 'CxUniverse)
(v/assert kb '(time_interval Year2000) 'CxTime)
(v/ask kb '(startOf Year2000 ?i) 'CxTime)                ;=> ()
(v/ask? kb '(during (MonthFn 2000 3) Year2000) 'CxTime) ;=> false

(v/assert kb '(startOf (YearFn 2000) Jan1st) 'CxTime)
(set (v/ask kb '(startOf (YearFn 2000) ?i) 'CxTime))
;=> #{{?i (InstantFn 2000 1 1 0 0 0)} {?i Jan1st}}

(v/assert kb '(happens Party1 (DayFn 2000 1 1)) 'CxTime)
(let [w (v/why-not kb '(happens Party1 (DayFn 2000 1 1)) 'CxTime)]
  [(:reason w) (select-keys (:conviction w) [:arg :expected])])
;=> [:inert {:arg (DayFn 2000 1 1), :expected time_point}]
```

**Audit.** `git grep -nE '\((startOf|endOf) \((YearFn|MonthFn|DayFn|DatetimeFn)'` over
the change returns only goals. Review each new individual whose name spells a date.

## time from the slice
*Take a fact's time from its time slice*

**Practice.** When the source says that a fact holds over a stated time, such as a status
during one month or a membership during one year, state the fact in the time slice
`(CxTimeFn M T)`: the context `M` at the time `T`. `M` is the monad, the world, story or
theory the fact belongs to. Place each monad with a `genlCx` edge, as any other context
([Contexts](contexts.md)). Key the slice by a calendar term, an `InstantFn` moment, an
`IntervalBeforeFn` or `IntervalAfterFn` time, or a named time whose `subintervalOf` or
`subtimeOf` edges, Allen relations or bounds against the other named times are stated.
The predicate keeps no time argument: a time-dependent predicate
takes its time from the context. A relation whose own argument is a time, as `happens`
takes the moment of an event, states the time in that argument and is not sliced. The KB
has no declaration that marks an argument as the time, so the relation's `comment` says
which argument it is.

**Example.** `time.txt` declares the slice function, places each slice under the context
it slices, and orders its applications:

```clojure
(result CxTimeFn time_slice_context)
(contextArgGenlCx CxTimeFn 1)
(contextArgSubrelation CxTimeFn 1 genlMonad)
(contextArgSubrelation CxTimeFn 2 subintervalOf)
(contextArgSubrelation CxTimeFn 2 subtimeOf)
```

A composed tracker over temporaries, a status in September and another in October:

```clojure composed
(genlCx CxTmpTracker CxWell)
(ist (CxTimeFn CxTmpTracker (MonthFn 2026 9)) (tmpStatusOf TmpPr TmpDraft))
(ist (CxTimeFn CxTmpTracker (MonthFn 2026 10)) (tmpStatusOf TmpPr TmpOpen))
```

The `genlCx` edge is stated in CxUniverse. `(ist C S)` stores `S` in the context `C` from
whichever context states it, and `assert` with the slice as its context argument stores
the same sentex.

**What the engine concludes.** The session states the tracker with a `functional` mark on
the status, reads the status from five contexts, takes a slice apart, and states a fact
in the year's slice. The one change places a second monad under the tracker.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxTracker CxWell) 'CxUniverse)
(v/assert kb '(functional statusOf) 'CxTracker)
(v/assert kb '(ist (CxTimeFn CxTracker (MonthFn 2026 9)) (statusOf Pr1 Draft)) 'CxUniverse)
(v/assert kb '(ist (CxTimeFn CxTracker (MonthFn 2026 10)) (statusOf Pr1 Open)) 'CxUniverse)
(mapv #(v/ask kb '(statusOf Pr1 ?s) %)
      '[(CxTimeFn CxTracker (MonthFn 2026 9))
        (CxTimeFn CxTracker (MonthFn 2026 10))
        (CxTimeFn CxTracker (DayFn 2026 10 14))
        (CxTimeFn CxTracker (MonthFn 2026 11))
        CxTracker])
;=> [({?s Draft}) ({?s Open}) ({?s Open}) () ()]
(:verdict (v/argue kb '(statusOf Pr1 Open) '(CxTimeFn CxTracker (MonthFn 2026 9))))
;=> :unknown
(v/contradictions kb)                                    ;=> []

;; the slice comes apart into its monad and its time
(v/ask kb '(cxMonadOf (CxTimeFn CxTracker (MonthFn 2026 9)) ?m) 'CxUniverse)
;=> ({?m CxTracker})
(v/ask kb '(cxTimeOf (CxTimeFn CxTracker (MonthFn 2026 9)) ?t) 'CxUniverse)
;=> ({?t (MonthFn 2026 9)})

;; a fact in the year's slice holds in each month of the year, and not in the next year
(v/assert kb '(ist (CxTimeFn CxTracker (YearFn 2026)) (reviewerOf Pr1 Ann)) 'CxUniverse)
(v/ask kb '(reviewerOf Pr1 ?r) '(CxTimeFn CxTracker (MonthFn 2026 9)))  ;=> ({?r Ann})
(v/ask kb '(reviewerOf Pr1 ?r) '(CxTimeFn CxTracker (MonthFn 2027 1)))  ;=> ()

;; a second monad under the tracker sees the tracker's slice at the same time
(v/ask kb '(statusOf Pr1 ?s) '(CxTimeFn CxSubTracker (MonthFn 2026 10))) ;=> ()
(v/assert kb '(genlCx CxSubTracker CxTracker) 'CxUniverse)
(v/ask kb '(statusOf Pr1 ?s) '(CxTimeFn CxSubTracker (MonthFn 2026 10))) ;=> ({?s Open})
```

<!-- figure {:page :vantage :q Pr1 :ctx CxTracker} -->
![Each month slice reads its own `statusOf` and the year slice's `reviewerOf`, and not the other month's status.](figures/time-3.svg)

**Why.**

- *Logical.* A slice states what holds in the monad during its time, so "Draft in
  September" and "Open in October" are two true sentences over one predicate. Neither is
  the denial of the other, and the `functional` mark finds no slice holding both, so
  `contradictions` is empty.
- *Engine.* An application written in a sentex's context slot reifies to a `cx/`
  constant. `time.txt` states `(result CxTimeFn context)` in CxUniverse, so a read naming
  the application resolves to the same constant
  (`temporal_capability_test/a-read-naming-a-time-slice-answers-once-cxtimefn-is-declared`).
- *Engine.* A slice sees the context it slices, and every context sees CxUniverse, so the
  declarations, marks, rules and definitional checks stated in the monad or above it are
  read inside the slice. The monad does not see the slice
  (`temporal_capability_test/a-slice-sees-its-monad-and-the-monad-does-not-see-the-slice`,
  `temporal_capability_test/a-fact-stated-unsliced-holds-in-every-year-slice`).
- *Engine.* The structural `genlCx` producer orders two slices of one monad by
  `subintervalOf` or `subtimeOf` on the time. The slice at the narrower time sees what the
  wider one states, so each month of 2026 sees the reviewer. Two slices at sibling times
  see nothing of each other, so `argue` gives October's status `:unknown` in September
  (`temporal_capability_test/a-fact-in-a-year-slice-holds-in-its-months-and-is-unknown-the-next-year`,
  `temporal_capability_test/sibling-month-slices-do-not-see-each-other`). A calendar term
  is ordered by its fields, and the slice at an `InstantFn` moment lies below the slice of
  each calendar term holding it
  (`temporal_capability_test/a-fact-in-a-year-slice-holds-at-an-instant-inside-it-and-is-unknown-at-an-instant-of-the-next-year`).
  A named time is ordered by a stated `subintervalOf` or `subtimeOf`, or by the order
  over time points, which reads stated bounds, instant relations and Allen relations
  (`temporal_capability_test/a-fact-in-a-named-year-slice-is-visible-from-a-named-month-inside-it`,
  `temporal_capability_test/partially-overlapping-slices-and-their-intersection`).
- *Engine.* A read of a slice nobody wrote into sees what the slices it would be ordered
  below see (`temporal_capability_test/a-slice-nobody-wrote-into-still-inherits`).
- *Engine.* A `genlCx` edge between two monads orders their slices at one time the same
  way: with `(genlCx M1 M2)`, `(genlMonad M1 M2)` holds and the slice along `M1` sees the
  slice along `M2`, as the change shows
  (`temporal_capability_test/a-fact-in-a-super-monads-slice-holds-along-its-sub-monad-and-is-unknown-along-an-unrelated-monad`).
  `time.txt` marks `genlMonad` and `cxMonadOf` `not_assertible`, and a prover answers
  each. A rule stated in a wider slice runs in the narrower one
  (`temporal_capability_test/a-rule-stated-in-a-year-slice-runs-in-its-month-slice`).
- *Engine.* A fact in a slice is read from that slice, from the slices at times inside
  its time, and from the slice at its time along a sub-monad. No rule carries it into a
  later slice, so November's slice answers no status. A
  fact of an `eternal_predicate` stated in a slice is the exception: it is deduced into
  the context the slice slices, and every slice of that context sees it
  ([contexts.md](https://github.com/vaelii/vaelii/blob/main/docs/contexts.md#eternal_predicate-a-fact-stated-in-a-time-slice-holds-in-what-it-slices)).
- *Engine.* `CxMonadOfFn` and `CxTimeOfFn` take a slice apart, with `cxMonadOf` and
  `cxTimeOf` as their predicates. A slice of a slice is the slice of the inner monad at
  `(TimeIntersectionFn T1 T2)`, the time the two times share, whether the inner slice is
  written as its `cx/` constant or with `CxTimeFn` again
  (`temporal_capability_test/a-slice-of-a-slice-covers-the-intersection-of-the-two-times`,
  `temporal_capability_test/a-slice-of-a-slice-spelled-with-cxtimefn-twice-is-the-slice-at-the-intersection`).

**Why not the other ways.** A time argument added to the predicate gives each relation its
own time, and no context ordering reads it: a read at a day has to join the argument
against the clock, and a `functional` mark compares the values of every time
([Relation properties](relation-properties.md#functional)). A context of the author's own
for each period has no time in it, so the producer orders it under no wider time and over
no day inside it. In the session below, a read at a day inside October answers neither:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxTracker CxWell) 'CxUniverse)
(v/assert kb '(statusAt Pr1 (MonthFn 2026 10) Open) 'CxTracker)
(v/ask kb '(statusAt Pr1 (MonthFn 2026 10) ?s) 'CxTracker)  ;=> ({?s Open})
(v/ask kb '(statusAt Pr1 (DayFn 2026 10 14) ?s) 'CxTracker) ;=> ()

(v/assert kb '(genlCx CxTrackerOctober CxTracker) 'CxUniverse)
(v/assert kb '(statusOf Pr1 Open) 'CxTrackerOctober)
(v/ask kb '(statusOf Pr1 ?s) '(CxTimeFn CxTracker (DayFn 2026 10 14))) ;=> ()
```

A fluent read with `holdsAt` ([Change over time](change-over-time.md)) states a state that
events start and end, and inertia carries it forward past the last event; a slice states
the time the source gives and carries nothing forward.

**Audit.** For each predicate in the change whose truth depends on the time, `git grep`
its facts, and confirm that each one sits in a slice or that the source bounds its time
nowhere. For each slice, `ask?` from it a fact of a wider slice of its monad.

## What the reasoners do with a stated relation

**Practice.** Register the reasoners the application asks questions of. State each
relation once, at the pair the source names, and let composition relate the rest. For a
measured gap, name each interval's two instants with `startOf` and `endOf`, and state
`temporalDistance` between those instants.

**Example.** Each reasoner is registered by name:

```clojure
(v/add-reasoner kb :allen :point :calendar :includes-instant :metric-time)
```

A composed metric set after [stp.md](https://github.com/vaelii/vaelii/blob/main/docs/stp.md): a fifteen minute standup, an
hour's gap, a thirty minute review:

```clojure composed
(startOf TmpStandup TmpStandupStart)
(endOf TmpStandup TmpStandupEnd)
(startOf TmpReview TmpReviewStart)
(endOf TmpReview TmpReviewEnd)
(temporalDistance TmpStandupStart TmpStandupEnd (QuantityFn 15 Minute))
(temporalDistance TmpStandupEnd TmpReviewStart (QuantityFn 1 Hour))
(temporalDistance TmpReviewStart TmpReviewEnd (QuantityFn 30 Minute))
```

**What the engine concludes.** The first session states two chains, one of moments and
one of meals, reads them before and after `add-reasoner`, and joins a forward rule on the
composed relation. The one change retracts a fact the composition used.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxTime CxWell) 'CxUniverse)
(v/assert kb '(instantBefore Dawn1 Noon1) 'CxTime)
(v/assert kb '(instantBefore Noon1 Dusk1) 'CxTime)
(v/ask? kb '(instantBefore Dawn1 Dusk1) 'CxTime)       ;=> true
(v/assert kb '(before Breakfast1 Lunch1) 'CxTime)
(v/assert kb '(before Lunch1 Dinner1) 'CxTime)
(v/ask? kb '(before Breakfast1 Dinner1) 'CxTime)       ;=> false

;; the interval network composes the two facts and stores nothing
(def kb (v/add-reasoner kb :allen :point))
(v/ask? kb '(before Breakfast1 Dinner1) 'CxTime)       ;=> true
(v/handle-of kb '(before Breakfast1 Dinner1) 'CxTime)  ;=> nil
(v/assert kb '(set/forwardRule (implies (before ?x ?y) (sooner ?x ?y))) 'CxTime)
(v/ask? kb '(sooner Breakfast1 Dinner1) 'CxTime)       ;=> true

;; lunch is no longer before dinner
(v/retract! kb (v/handle-of kb '(before Lunch1 Dinner1) 'CxTime))
(v/ask? kb '(sooner Breakfast1 Dinner1) 'CxTime)       ;=> false
```

The second session states the composed metric set with `:metric-time` registered. The one
change states a gap that closes a cycle.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :allen :metric-time))
(v/assert kb '(genlCx CxTime CxWell) 'CxUniverse)
(doseq [s '[(startOf Standup1 StandupStart) (endOf Standup1 StandupEnd)
            (startOf Review1 ReviewStart) (endOf Review1 ReviewEnd)
            (temporalDistance StandupStart StandupEnd (QuantityFn 15 Minute))
            (temporalDistance StandupEnd ReviewStart (QuantityFn 1 Hour))
            (temporalDistance ReviewStart ReviewEnd (QuantityFn 30 Minute))]]
  (v/assert kb s 'CxTime))
(v/ask kb '(temporalDistance StandupStart ReviewEnd ?d) 'CxTime)
;=> ({?d (QuantityFn 6300 Second)})
(v/ask? kb '(temporalDistance StandupStart ReviewEnd (QuantityFn 105 Minute)) 'CxTime)
;=> true
(v/ask? kb '(before Standup1 Review1) 'CxTime)         ;=> true
(v/ask kb '(temporalDistance (InstantFn 2000 1 1 0 0 0) (InstantFn 2000 1 1 1 0 0) ?d)
      'CxTime)
;=> ({?d (QuantityFn 3600 Second)})

;; the standup starts an hour after the review ends
(v/assert kb '(temporalDistance ReviewEnd StandupStart (QuantityFn 1 Hour)) 'CxTime)
(let [e (first (v/violations kb))]
  [(:violation e) (:calculus e) (first (:sentence e)) (count (rest (:sentence e)))])
;=> [:qualitative-inconsistency :allen contradicts 4]
(map :source (:unsatisfiable-sources (v/qualitative-network kb :allen 'CxTime)))
;=> (:metric)
(v/ask kb '(temporalDistance StandupStart ReviewEnd ?d) 'CxTime) ;=> ()
(v/ask? kb '(before Standup1 Review1) 'CxTime)         ;=> false
```

**Why.**

- *Engine.* `instantBefore` and `instantAfter` are declared `transitive`, so a chain of
  moments is answered by the closure with no reasoner registered. `before` is not, and
  the meals compose only once `:allen` is registered.
- *Engine.* A stated relation narrows one pair, path consistency carries the narrowing
  to the other pairs, and a goal reads the tightened network. The composed relation is
  not stored. A forward rule joining on it rests on the facts the composition used
  ([Asking the KB](asking.md#the-support-of-an-answer)), so retracting one of them
  withdraws the conclusion.
- *Engine.* The metric reasoner closes the `temporalDistance` facts by shortest paths,
  answers in seconds, and narrows the Allen network, one way. An interval is read only
  when both its `startOf` and `endOf` are stated. A calendar moment, an `InstantFn` term
  or a point of a calendar term, is placed by its offset in seconds from an epoch moment,
  so `temporalDistance` between two calendar moments answers with no gap stated
  (`temporal_capability_test/metric-gap-and-length-for-calendar-terms`). Two
  `temporalDistance` facts that share an instant or a calendar moment and disagree on
  dimension are a placed region. The settle defeats the weaker fact, and the metric
  network is built from the facts left believed. The surviving dimension answers. An
  equal-strength pair is a dilemma, and both facts stay believed. When the facts left
  believed still span two dimensions, no metric goal is answered. The pair files the
  metric network's `:metric-temporal-inconsistency` entry, which names the two dimensions
  under `:dimensions`; the interval network reading the refused problem is unsatisfiable,
  and `qualitative-network` names the dimensions under `:unsatisfiable-sources`
  ([Quantities and units](quantities.md)).
- *Engine.* `assert` stores an unsatisfiable network as a contradiction. The settle of
  the write that closes the cycle stores one `(contradicts …)` naming the four
  `temporalDistance` facts of the cycle. The metric network and the Allen network it
  narrows rest on the same four facts, so the two store one sentence, and `violations`
  ([Argument types](argument-types.md)) receives one `:qualitative-inconsistency` entry
  for it. No goal naming a node of the unsatisfiable component is answered, and
  `:unsatisfiable-sources` names the metric facts behind the Allen entry. No single fact
  of a cycle is the wrong one, so refusing the last arrival would make the KB depend on
  order ([Belief and defeat](belief-and-defeat.md#the-same-knowledge-in-any-order)).
  `try-assert` refuses the write that closes the cycle, as a `:definitional-clash` with
  `:violation :unsatisfiable-network`
  ([stp.md](https://github.com/vaelii/vaelii/blob/main/docs/stp.md#an-unsatisfiable-network-is-a-stored-contradiction)).
- *Engine.* The `violations` ledger keeps an entry after its facts are retracted.
  `qualitative-network`'s `:consistent?` reads the network as it stands.

**Why not the other ways.** A relation stated for a pair the network already entails is
a second source for one belief (**state it once**, [The economy of statements](economy.md)), and it keeps
the pair related after the facts it followed from are retracted:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :allen :point))
(v/assert kb '(genlCx CxTime CxWell) 'CxUniverse)
(v/assert kb '(before Breakfast1 Lunch1) 'CxTime)
(v/assert kb '(before Lunch1 Dinner1) 'CxTime)
(v/assert kb '(before Breakfast1 Dinner1) 'CxTime)
(v/retract! kb (v/handle-of kb '(before Lunch1 Dinner1) 'CxTime))
(v/ask? kb '(before Breakfast1 Dinner1) 'CxTime)       ;=> true
```

**Audit.** After a load, read `violations` for a temporal entry, and read
`qualitative-network` over `:allen`: `:unsatisfiable-sources` names the point or metric
facts behind an unsatisfiable component, and a metric source that spans dimensions names
them under `:dimensions`. Review each stated relation whose pair the
change also joins through a third node, and keep it only when the source states it
directly.
