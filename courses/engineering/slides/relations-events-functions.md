# Relations, events and functions

This deck summarises the unit [Relations, events and functions](../relations-events-functions.md).

## What the unit does

- Unit 1's facts used two shipped relations, `memberOf` and `worksFor`.
- This unit adds the relation between a copy and the collection it is in.
- It adds the loan of a copy, as an event with its participants.
- It adds the permission to borrow one copy, which the shipped `may` reads.
- The search finds no shipped term that names a loan, a lending or a collection.

## Readings

| Chapters | What they cover |
|---|---|
| [The predicate hierarchy](../../../textbook/predicate-hierarchy.md), [Argument types](../../../textbook/argument-types.md) | a relation placed under a more general one, and the type of each argument |
| [Relation properties](../../../textbook/relation-properties.md) | the algebraic marks a relation carries, and a property weighed and declined |
| [Events](../../../textbook/events.md) | the argument position an event takes, and the participant relations |
| [Claims about kinds](../../../textbook/claims-about-kinds.md) | relations over kinds, and the `predAll` family |
| [Functions](../../../textbook/functions.md) | a function declared beside the predicate that states the same relationship |

## The collection a copy is in

```clojure composed
(set/monotonic (instance_relation_predicate inCollectionOf))
(set/monotonic (time_varying_relation inCollectionOf))
(arg inCollectionOf 1 collection_copy)
;; No type below organization names a library, and no rule of the theory reads
;; one.
(arg inCollectionOf 2 organization)
(set/monotonic (functional inCollectionOf))
(predAllSpecified inCollectionOf collection_copy)
```

- Position 2 takes `organization`, the narrowest shipped type every library is a member of.
- A copy is listed in one collection at a time, so the relation is `functional`.

## No parent, and a requirement

- `(genlInverse inCollectionOf owns)` would read each listing as ownership.
- `owns` takes a `party` first, and an organization is a party, so the argument types admit the edge.
- The edge is false of a copy another library deposits, which is in the collection that lists it and is owned by another library.
- No rule can name the library for a collection copy the facts do not place.
- `predAllSpecified` records the requirement, which an audit checks and which derives nothing.

## Two listings, and a copy no listing places

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(defn mono [s] (v/assert kb s 'CxLibrary {:strength :monotonic}))
(run! mono '[(arg inCollectionOf 1 collection_copy)
             (arg inCollectionOf 2 organization) (functional inCollectionOf)])
(v/assert kb '(predAllSpecified inCollectionOf collection_copy) 'CxLibrary)
(v/assert kb '(inCollectionOf Copy1 DoverLibrary) 'CxDover)
(v/assert kb '(inCollectionOf Copy1 LeedsLibrary) 'CxDover)
(map :kind (v/contradictions kb 'CxDover))                 ;=> (:functional)
(v/assert kb '(collection_copy Copy4) 'CxDover)
(v/specified-violations kb 'inCollectionOf 'collection_copy 'CxDover)
;=> {:status :audited, :violations #{Copy4}}
```

- Two default listings are a dilemma, since **functional** merges only known-true values.
- The audit the requirement declares names Copy4.

## The loan

- A loan runs from the checkout to the return with no gap, so `copy_loan` sits below `event`.
- A loan is a loan for as long as it exists, so `copy_loan` is rigid.
- Each participant relation takes the event first (**event arg1**), and each sits below `actor`.
- A parent may check out a copy on a child's card, so `borrowerOf` is not below `doneBy`.
- A book-club kit of ten copies is one loan, so the theory banks the declined `functional` mark.

## The loan in the theory

```clojure composed
(set/monotonic (genl copy_loan event))
(arg loanedCopyOf 2 collection_copy)
(set/monotonic (genl loanedCopyOf actor))
(not (functional loanedCopyOf))
(arg borrowerOf 2 person)
(set/monotonic (genl borrowerOf actor))
(set/monotonic (functional borrowerOf))
(arg lenderOf 2 organization)
(set/monotonic (genl lenderOf actor))
(set/monotonic (functional lenderOf))
```

- The slide omits each term's comment, its `instance_relation_predicate` mark and its position 1 type, `copy_loan`.
- A loan has one borrower and one lender, so `borrowerOf` and `lenderOf` are `functional`.

## One loan and its participants

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(genl copy_loan event) 'CxLibrary {:strength :monotonic})
(doseq [r '[loanedCopyOf borrowerOf lenderOf]]
  (v/assert kb (list 'arg r 1 'copy_loan) 'CxLibrary)
  (v/assert kb (list 'genl r 'actor) 'CxLibrary {:strength :monotonic}))
(v/assert kb '(loanedCopyOf Loan1 Copy2) 'CxDover)
(v/assert kb '(borrowerOf Loan1 Ann) 'CxDover)
(v/assert kb '(lenderOf Loan1 DoverLibrary) 'CxDover)
(set (v/ask kb '(actor Loan1 ?x) 'CxDover))
;=> #{{?x DoverLibrary} {?x Copy2} {?x Ann}}
(v/ask? kb '(doneBy Loan1 Ann) 'CxDover)                 ;=> false
```

- Every role answers an `actor` goal.
- `doneBy` does not answer for Ann, since `borrowerOf` sits below `actor` alone.

## The kind of loan of one copy

```clojure composed
(reifiable_function CopyLoanFn)
(unary_function CopyLoanFn)
(functionCorrespondingBinaryPredicate CopyLoanFn loanKindOf)
(arg CopyLoanFn 1 collection_copy)
(genlResult CopyLoanFn copy_loan)
(binary_predicate loanKindOf)
(arg loanKindOf 1 collection_copy)
(genlArg loanKindOf 2 copy_loan)
(set/monotonic (functional loanKindOf))
```

- `may` takes a kind of happening second, so a permission to borrow one copy needs a kind of its loans.
- The theory follows CxTra's function per resource, beside the predicate `loanKindOf` (**don't skip the predicate**).

## A permission for one copy

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(genl copy_loan event) 'CxLibrary {:strength :monotonic})
(doseq [s '[(reifiable_function CopyLoanFn) (unary_function CopyLoanFn)
            (genlResult CopyLoanFn copy_loan)]]
  (v/assert kb s 'CxLibrary))
(v/assert kb '(may Ann (CopyLoanFn Copy2)) 'CxDover)
(map #(v/ask? kb (list 'may 'Ann %) 'CxDover)
     '[copy_loan event (CopyLoanFn Copy3)])        ;=> (true true false)
```

- `may`'s `transitiveInArg` declaration carries the permission to `copy_loan` and every kind above.
- Nothing carries the permission to Copy3, whose loans are another kind.

## Exercises

| Exercises | Kind | What they ask |
|---|---|---|
| 5.1, 5.2 | [on paper](../relations-events-functions.md#on-paper) | `inCollectionOf` below `owns`; `borrowerOf` below `doneBy` |
| 5.3, 5.4 | [on paper](../relations-events-functions.md#on-paper) | a `DueDateFn` a renewal moves; "reference copies are not lent", of the kind or its members |
| 5.5, 5.6 | [at the REPL](../relations-events-functions.md#at-the-repl) | a book-club kit under `(functional loanedCopyOf)`; the audit `predAllSpecified` declares |
