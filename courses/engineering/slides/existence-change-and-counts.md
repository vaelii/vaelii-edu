# Existence, change and counts

This deck summarises the unit [Existence, change and counts](../existence-change-and-counts.md).

## What the unit does

- The unit requires that every copy carry some book-work, with no witness minted.
- It decides that the theory needs no generator.
- It states a copy on loan as a fluent, read at a moment between a checkout and a return.
- It suspends a member who keeps three or more copies past their due dates.

## Readings

| Chapter | What it covers |
|---|---|
| [Existentials](../../../textbook/existentials.md) | a requirement that a filler exists, with or without a witness |
| [Generators](../../../textbook/generators.md) | one generator in place of a family of rules that differ in what facts name |
| [Change over time](../../../textbook/change-over-time.md) | a fluent, the events that start and end it, and inertia |
| [Agents and hypotheses](../../../textbook/agents-and-hypotheses.md) | a count or a sum in a rule, and the firing withdrawn when the count drops |

## The work a copy carries

```clojure composed
;; Every copy carries some book-work, which the catalogue may not have
;; identified yet.
(predAllExists carries book-copy book-work)
```

- A donated pamphlet can wait months for a cataloguer to identify its work.
- The theory needs some work to exist and no reader needs it named (**Existence or a determinate filler**).

## The requirement, audited

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(def decl '(predAllExists carries book-copy book-work))
(v/assert kb decl 'CxLibrary)
(doseq [s '[(book-copy Copy1) (book-work MobyDick) (carries Copy1 MobyDick)
            (book-copy Pamphlet1)]]
  (v/assert kb s 'CxDover))
(:violations (v/exists-violations kb decl 'CxDover))  ;=> #{Pamphlet1}
(def work '(PredAllExistsFn carries book-copy book-work Pamphlet1))
(v/assert kb (list 'carries 'Pamphlet1 work) 'CxDover)
(:violations (v/exists-violations kb decl 'CxDover))  ;=> #{}
```

- The audit names the pamphlet, whose work no fact names.
- The declaration's placeholder meets the requirement without a determinate term.

## The generator the theory does not need

- **One generator, not a rule per pair** replaces rules that differ only in what facts name.
- The member rule and the staff rule differ in the exception the member rule carries.
- The two per-copy rules differ in their sign.
- The theory therefore states each rule as it is, and states no generator.

## The copy on loan

```clojure composed
(set/monotonic (reifiable_function OnLoanFn))
(set/monotonic (unary_function OnLoanFn))
(set/monotonic (arg OnLoanFn 1 collection_copy))
(set/monotonic (result OnLoanFn fluent))
```

- The source gives the checkout and the return, and the desk asks about a moment between them.
- No shipped fluent function names a loan, so the theory mints `OnLoanFn` (**A state that changes is a fluent**).

## On loan between the checkout and the return

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(v/assert kb '(genlCx CxDover CxRealWorld) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(result OnLoanFn fluent) 'CxLibrary {:strength :monotonic})
(doseq [s '[(happens Checkout1 T1) (initiates Checkout1 (OnLoanFn Copy2) T1)
            (happens Return1 T3) (terminates Return1 (OnLoanFn Copy2) T3)
            (instantBefore T1 T2) (instantBefore T2 T3) (instantBefore T3 T4)]]
  (v/assert kb s 'CxDover))
(map #(v/provable? kb (list 'holdsAt '(OnLoanFn Copy2) %) 'CxDover) '[T2 T4])
;=> (true false)
```

- CxChange states the inertia rules, and CxDover sees CxChange through CxWell.
- The theory states no `holdsAt`, so a loan's state at each moment follows from the events alone.

## A suspension from a count

- core.txt concludes every type below `happening` time-invariant, so the overdue state is no type of loan.
- The state is the relation `keepsOverdue`, which the desk states when a due date passes.
- The count rule takes a generator that binds the member, then `agg/count`, then the comparison.
- The rule concludes the suspension, the member rule's exception (**The exception is a query**).
- No rule concludes `memberOf` or `keepsOverdue` from `may`, so the rule set stays stratified.

## Three copies kept overdue

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(set/forwardRule
   (implies (and (memberOf ?p ?lib) (agg/count ?n ?c (keepsOverdue ?p ?c))
                 (lessThan 2 ?n))
            (suspendedFrom ?p ?lib))) 'CxLibrary)
(v/assert kb '(memberOf Ann DoverLibrary) 'CxDover)
(doseq [c '[Copy1 Copy2 Copy3]]
  (v/assert kb (list 'keepsOverdue 'Ann c) 'CxDover))
(v/ask? kb '(suspendedFrom Ann DoverLibrary) 'CxDover)              ;=> true
(v/retract! kb (v/handle-of kb '(keepsOverdue Ann Copy3) 'CxDover))
(v/ask? kb '(suspendedFrom Ann DoverLibrary) 'CxDover)              ;=> false
```

- Three copies kept overdue conclude Ann's suspension.
- Ann returns Copy3, the count drops to two, and the engine withdraws the firing.

## Exercises

| Exercises | Kind | What they ask |
|---|---|---|
| 8.1, 8.2 | [on paper](../existence-change-and-counts.md#on-paper) | the work requirement as a forward existential rule; a desk that asks only about now |
| 8.3, 8.4 | [on paper](../existence-change-and-counts.md#on-paper) | Ann's account of her return; a count over `borrowerOf` with the comparison first |
| 8.5, 8.6 | [at the REPL](../existence-change-and-counts.md#at-the-repl) | a copy checked out again at T5; the requirement that every loan names its borrower |
