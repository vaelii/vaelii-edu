# Names, quantities and time

This deck summarises the unit [Names, quantities and time](../names-quantities-and-time.md).

## What the unit does

- The unit states a second title for one work.
- It states a balance owed in a currency, and a suspension from it.
- It states a call number in each year's time slice.
- It states a loan's length, and totals two loans.
- No reader of the library asks what Space, Signs and trends or Reflection answer.

## Readings

| Chapter | What it covers |
|---|---|
| [Coreference](../../../textbook/coreference.md) | two names for one thing, and what a merge does to matching and belief |
| [Quantities and units](../../../textbook/quantities.md) | a measure with its unit, and a new dimension or unit |
| [Time](../../../textbook/time.md) | intervals and instants, and a fact stated in a time slice |
| [Durations](../../../textbook/durations.md) | how long something lasts, and a total the reasoner computes |
| [Space](../../../textbook/space.md), [Signs and trends](../../../textbook/signs-and-trends.md), [Reflection](../../../textbook/reflection.md) | the theory takes nothing from these three |

## A second title for one work

```clojure composed
;; CxDover: the London edition's title names the same work.
(sameAs MobyDick TheWhale)
```

- *Moby-Dick* was first published in London as *The Whale*, and both titles stay in use (**Choosing the relation**).
- The identity is a fact of the branch's catalogue, so the merge goes in CxDover.

## Either title reads the copies of both

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(doseq [s '[(book-work MobyDick) (carries Copy1 MobyDick)
            (carries Copy9 TheWhale)]]
  (v/assert kb s 'CxDover))
(set (v/ask kb '(carries ?c MobyDick) 'CxDover))  ;=> #{{?c Copy1}}
(v/assert kb '(sameAs MobyDick TheWhale) 'CxDover)
(set (v/ask kb '(carries ?c TheWhale) 'CxDover))  ;=> #{{?c Copy1} {?c Copy9}}
(v/ask? kb '(book-work TheWhale) 'CxDover)        ;=> true
(set (v/ask kb '(carries Copy9 ?w) 'CxDover))     ;=> #{{?w MobyDick}}
```

- `sameAs` keeps both names, and a question under either name reads the copies of both.
- An answer names the representative, the smaller symbol `MobyDick`.

## A balance owed

```clojure composed
(set/monotonic (dimensionOf USDollar Money))
(set/monotonic (conversionFactor USDollar USDollar 1))
(set/monotonic (dimensionOf USCent Money))
(set/monotonic (conversionFactor USCent USDollar 0.01))
(set/monotonic (arg balanceOwedBy 2 measure))
(set/monotonic (functional balanceOwedBy))
(set/forwardRule
  (implies (and (memberOf ?p ?lib) (balanceOwedBy ?p ?amt)
                (quantityGreaterThan ?amt (QuantityFn 5 USDollar)))
           (suspendedFrom ?p ?lib)))
```

- The shipped KB has no currency, so the theory adds the dimension `Money` and two units.
- An amount is a `QuantityFn` application in a position declared `measure` (**a figure carries its unit**).

## A balance in cents, against a limit in dollars

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(doseq [s '[(dimensionOf USDollar Money) (dimensionOf USCent Money)
            (conversionFactor USCent USDollar 0.01)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))
(v/assert kb '(set/forwardRule
   (implies (and (memberOf ?p ?lib) (balanceOwedBy ?p ?amt)
                 (quantityGreaterThan ?amt (QuantityFn 5 USDollar)))
            (suspendedFrom ?p ?lib))) 'CxLibrary)
(v/assert kb '(memberOf Ann DoverLibrary) 'CxDover)
(v/assert kb '(balanceOwedBy Ann (QuantityFn 750 USCent)) 'CxDover)
(v/ask? kb '(suspendedFrom Ann DoverLibrary) 'CxDover)          ;=> true
```

- `quantityGreaterThan` reads 750 cents as more than five dollars.
- The KB concludes Money is a `physical_dimension`, and measure.txt holds the fix.

## A call number in each year

```clojure composed
(ist (CxTimeFn CxDover (YearFn 2025)) (callNumberOf Copy1 "813.3 MEL"))
(ist (CxTimeFn CxDover (YearFn 2026)) (callNumberOf Copy1 "813.54 MEL"))
```

- `callNumberOf` is `functional`, and a value that changes is functional in each time slice (**A functional collision**).
- Each value goes in a year's slice of CxDover, and the predicate takes no time argument (**time from the slice**).

## Each slice answers its year

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(functional callNumberOf) 'CxLibrary {:strength :monotonic})
(def y2025 '(CxTimeFn CxDover (YearFn 2025)))
(def y2026 '(CxTimeFn CxDover (YearFn 2026)))
(v/assert kb '(callNumberOf Copy1 "813.3 MEL") y2025)
(v/assert kb '(callNumberOf Copy1 "813.54 MEL") y2026)
(map #(v/ask kb '(callNumberOf Copy1 ?n) %)
     [y2025 '(CxTimeFn CxDover (MonthFn 2026 3)) 'CxDover])
;=> (({?n "813.3 MEL"}) ({?n "813.54 MEL"}) ())
(v/contradictions kb)                                           ;=> []
```

- Two slices at sibling times see nothing of each other, so the functional mark compares one year's values.
- CxDover does not see its slices, so a read from CxDover answers no call number.

## A loan's length

```clojure composed
;; CxDover: Ann's two loans of Copy2 this year.
(length Loan1 (QuantityFn 21 Day))
(length Loan2 (QuantityFn 14 Day))
```

- **One length per interval** states how long a loan lasts as `(length X M)`.
- The `:duration` reasoner computes the total of several loans, and no sentence states it (**Computed, never stated**).

## The total of two loans

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :duration))
(v/assert kb '(length Loan1 (QuantityFn 21 Day)) 'CxDover)
(v/assert kb '(length Loan2 (QuantityFn 14 Day)) 'CxDover)
(v/ask kb '(totalDuration (list Loan1 Loan2) ?d) 'CxDover)
;=> ({?d (QuantityFn 3024000 Second)})
(v/ask? kb '(totalDuration (list Loan1 Loan2) (QuantityFn 5 Week)) 'CxDover)
;=> true
```

- An open measure binds the total in seconds.
- A measure in weeks checks the same total.

## Exercises

| Exercises | Kind | What they ask |
|---|---|---|
| 9.1, 9.2 | [on paper](../names-quantities-and-time.md#on-paper) | a duplicate term `MobyDickNovel`; a balance declared `number` |
| 9.3, 9.4 | [on paper](../names-quantities-and-time.md#on-paper) | a loan of "two to three weeks"; a year as a third argument of `callNumberOf` |
| 9.5, 9.6 | [at the REPL](../names-quantities-and-time.md#at-the-repl) | two balances that name one amount; a 21-day loan and a two-to-three-week one |
