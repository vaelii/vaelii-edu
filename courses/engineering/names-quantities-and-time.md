# Names, quantities and time

- **Covers:** a second title for one work; a balance owed in a currency, and a
  suspension from it; a call number in each year's slice; a loan's length and a total.
- **Not here:** loading, auditing and revising the theory as one file →
  [File layout](../../textbook/file-layout.md) and [Revising a
  theory](../../textbook/revising.md).
- **Assumes:** [Existence, change and counts](existence-change-and-counts.md).

## Readings

- [Coreference](../../textbook/coreference.md)
- [Quantities and units](../../textbook/quantities.md)
- [Time](../../textbook/time.md)
- [Durations](../../textbook/durations.md)
- [Space](../../textbook/space.md), [Signs and trends](../../textbook/signs-and-trends.md)
  and [Reflection](../../textbook/reflection.md)

The theory takes nothing from the last three chapters. No reader of the library asks
where a copy is relative to another thing, how fast a count changes, or what a sentence
of the KB says about another sentence.

## The project step

### A second title for one work

*Moby-Dick* was first published in London as *The Whale*. A copy of the London edition
is catalogued under that title, and both titles stay in use in the catalogue. **Choosing
the relation** states `sameAs` when two names for one individual both stay in use, and
`rewriteOf` only when one spelling is to stop being used. **What a merge does to matching
and belief** states the merge in the context where the identity holds. The identity is a
fact of the branch's catalogue, so it goes in CxDover.

```clojure composed
;; CxDover: the London edition's title names the same work.
(sameAs MobyDick TheWhale)
```

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(doseq [s '[(unary_predicate book-work) (genl book-work conceptual_work)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))
(doseq [s '[(book-work MobyDick) (carries Copy1 MobyDick) (carries Copy9 TheWhale)]]
  (v/assert kb s 'CxDover))
(set (v/ask kb '(carries ?c MobyDick) 'CxDover))                  ;=> #{{?c Copy1}}

;; one change: the merge
(v/assert kb '(sameAs MobyDick TheWhale) 'CxDover)
(set (v/ask kb '(carries ?c TheWhale) 'CxDover))                  ;=> #{{?c Copy1} {?c Copy9}}
(v/ask? kb '(book-work TheWhale) 'CxDover)                        ;=> true
(set (v/ask kb '(carries Copy9 ?w) 'CxDover))                     ;=> #{{?w MobyDick}}
```

`sameAs` keeps both names. A question asked under either name reads the copies of both,
and an answer names the representative, the smaller symbol `MobyDick`.

### A balance owed

A member who returns a copy late owes a fine, and the desk records the member's balance.
The practice **a figure carries its unit** writes an amount as a `QuantityFn`
application, with the position declared `measure`. The shipped KB has no currency:

```sh
git grep -niE 'dollar|currency|money' -- resources/kb/upper/measure.txt
```

**Adding a dimension** states a dimension as an individual with one base unit, and
**Adding a unit** gives each unit its two rows against the base. A cent is a hundredth of
a dollar by definition, so the factor is a definition and the unit ships with the theory.

```clojure composed
(comment Money "The dimension of an amount of money in United States currency. Its base unit is USDollar.")
(set/monotonic (dimensionOf USDollar Money))
(set/monotonic (conversionFactor USDollar USDollar 1))
(set/monotonic (dimensionOf USCent Money))
(set/monotonic (conversionFactor USCent USDollar 0.01))

(comment balanceOwedBy "(balanceOwedBy ?person ?amount) means that ?person owes the library ?amount in fines.")
(set/monotonic (instance_relation_predicate balanceOwedBy))
(set/monotonic (time_varying_relation balanceOwedBy))
(set/monotonic (arg balanceOwedBy 1 person))
(set/monotonic (arg balanceOwedBy 2 measure))
(set/monotonic (functional balanceOwedBy))

;; A member who owes more than five dollars is suspended until the balance is paid down.
(set/forwardRule
  (implies (and (memberOf ?p ?lib) (balanceOwedBy ?p ?amt)
                (quantityGreaterThan ?amt (QuantityFn 5 USDollar)))
           (suspendedFrom ?p ?lib)))
```

`dimensionOf` declares its second argument `physical_dimension`, so the first row
concludes `(physical_dimension Money)`. An amount of money has no physical extent, and the
shipped KB has no wider type for a dimension. The theory keeps the conclusion, since the
fix is a change to measure.txt.

**Comparing measures in a rule** compares two measures with `quantityGreaterThan`, which
reads each figure in its unit. The session states one balance in cents and one in dollars.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(doseq [s '[(dimensionOf USDollar Money) (conversionFactor USDollar USDollar 1)
            (dimensionOf USCent Money) (conversionFactor USCent USDollar 0.01)
            (instance_relation_predicate balanceOwedBy) (time_varying_relation balanceOwedBy)
            (arg balanceOwedBy 1 person) (arg balanceOwedBy 2 measure) (functional balanceOwedBy)
            (instance_relation_predicate suspendedFrom) (arg suspendedFrom 1 person)
            (arg suspendedFrom 2 organization)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))
(v/assert kb '(set/forwardRule
                (implies (and (memberOf ?p ?lib) (balanceOwedBy ?p ?amt)
                              (quantityGreaterThan ?amt (QuantityFn 5 USDollar)))
                         (suspendedFrom ?p ?lib)))
          'CxLibrary)
(v/ask? kb '(sameQuantity (QuantityFn 750 USCent) (QuantityFn 7.5 USDollar)) 'CxLibrary)  ;=> true
(v/isa? kb 'Money 'physical_dimension 'CxLibrary)                 ;=> true

(v/assert kb '(memberOf Ann DoverLibrary) 'CxDover)
(v/assert kb '(memberOf Bo DoverLibrary) 'CxDover)
(v/assert kb '(balanceOwedBy Ann (QuantityFn 750 USCent)) 'CxDover)
(v/assert kb '(balanceOwedBy Bo (QuantityFn 2.5 USDollar)) 'CxDover)
(map #(v/ask? kb (list 'suspendedFrom % 'DoverLibrary) 'CxDover) '[Ann Bo])   ;=> (true false)
[(v/contradictions kb) (v/conflicts kb) (v/violations kb)]        ;=> [[] [] []]
```

### A call number in each year

The branch reclassified Copy1 in 2026, and its catalogue gives each call number with the
year it held. `callNumberOf` is `functional` and `time_varying_relation` from unit 7, and
**A functional collision** declares a value that changes over time functional in each
time slice. The practice **time from the slice** states each value in the slice
`(CxTimeFn CxDover T)`, with `T` the year, and leaves the predicate with no time
argument. The theory states no sentence for this step. A branch states its call numbers
in its slices:

```clojure composed
(ist (CxTimeFn CxDover (YearFn 2025)) (callNumberOf Copy1 "813.3 MEL"))
(ist (CxTimeFn CxDover (YearFn 2026)) (callNumberOf Copy1 "813.54 MEL"))
```

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(def pattern "\\d{3}(\\.\\d+)? [A-Z]{3}")
(doseq [s [(list 'unary_predicate 'collection_copy) '(unary_predicate call_number)
           '(genl call_number string) (list 'defnSufficient 'call_number (list 'matchesPattern '?x pattern))
           (list 'defnNecessary 'call_number (list 'matchesPattern '?x pattern))
           '(instance_relation_predicate callNumberOf) '(time_varying_relation callNumberOf)
           '(arg callNumberOf 1 collection_copy) '(arg callNumberOf 2 call_number)
           '(functional callNumberOf)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))
(v/assert kb '(collection_copy Copy1) 'CxDover)
(v/assert kb '(ist (CxTimeFn CxDover (YearFn 2025)) (callNumberOf Copy1 "813.3 MEL")) 'CxUniverse)
(v/assert kb '(ist (CxTimeFn CxDover (YearFn 2026)) (callNumberOf Copy1 "813.54 MEL")) 'CxUniverse)

;; each year's slice and the slices of times inside it answer that year's value
(mapv #(v/ask kb '(callNumberOf Copy1 ?n) %)
      '[(CxTimeFn CxDover (YearFn 2025)) (CxTimeFn CxDover (MonthFn 2026 3))
        (CxTimeFn CxDover (YearFn 2027)) CxDover])
;=> [({?n "813.3 MEL"}) ({?n "813.54 MEL"}) () ()]
(:verdict (v/argue kb '(callNumberOf Copy1 "813.54 MEL") '(CxTimeFn CxDover (YearFn 2025))))
;=> :unknown
[(v/contradictions kb) (v/violations kb)]                         ;=> [[] []]

;; the slice sees the branch, so a fact stated unsliced holds in every year
(v/ask? kb '(collection_copy Copy1) '(CxTimeFn CxDover (MonthFn 2025 6)))  ;=> true
```

Two slices at sibling times see nothing of each other, so the functional mark compares
the values of one year only. CxDover does not see its slices, so a read from CxDover
answers no call number.

### A loan's length

The branch lends a copy for 21 days and totals a member's loans of one copy over a year.
A copy returned and checked out again starts a second loan, as `copy_loan`'s comment says.
**One length per interval** states how long a loan lasts as `(length X M)`, and
**Computed, never stated** leaves the total of several loans to the `:duration` reasoner.
A loan's length is a fact of the branch, so the theory states no sentence for it. A
branch states each loan's length in its own context:

```clojure composed
;; CxDover: Ann's two loans of Copy2 this year.
(length Loan1 (QuantityFn 21 Day))
(length Loan2 (QuantityFn 14 Day))
```

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :duration))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(v/assert kb '(length Loan1 (QuantityFn 21 Day)) 'CxDover)
(v/assert kb '(length Loan2 (QuantityFn 14 Day)) 'CxDover)

;; an open measure binds the total in seconds, and a measure in weeks checks it
(v/ask kb '(totalDuration (list Loan1 Loan2) ?d) 'CxDover)
;=> ({?d (QuantityFn 3024000 Second)})
(v/ask? kb '(totalDuration (list Loan1 Loan2) (QuantityFn 5 Week)) 'CxDover)   ;=> true
```

## Exercises

### On paper

**9.1.** A cataloguer mints `MobyDickNovel` by mistake, a second term for the work, and
the catalogue is to use `MobyDick` alone. Choose the relation.

**9.2.** A colleague declares `(arg balanceOwedBy 2 number)` and states the balance as
`7.5`. Name the question the theory can then no longer answer.

**9.3.** The branch's records give a loan's length only as "two to three weeks". State it.

**9.4.** A colleague gives `callNumberOf` a third argument for the year and states
`(callNumberOf Copy1 "813.3 MEL" (YearFn 2025))` in CxDover. Name what the functional
mark then compares, and what a read for March 2026 has to do.

### At the REPL

**9.5.** Write a session that states two balances for one member in one context, one in
cents and one in dollars that name the same amount, and read the reports.

**9.6.** Write a session that totals a 21-day loan and a loan known to last two to three
weeks.
