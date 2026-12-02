# Rules, exceptions and dilemmas

This deck summarises the unit [Rules, exceptions and dilemmas](../rules-exceptions-dilemmas.md).

## What the unit does

- The theory so far states kinds, relations, and one default for an unmarked copy.
- This unit states who may borrow what, and each rule comes from the branch's lending policy.
- A member may borrow, a suspended member may not, and a reference copy is not lent.
- Staff may borrow for their work, and a suspended staff member is a dilemma.
- The unit also defines a call number, and closes the branch's catalogue.

## Readings

| Chapter | What it covers |
|---|---|
| [Rules](../../../textbook/rules.md) | a rule over an edge or a declaration, its direction, and where its firing is placed |
| [Exceptions](../../../textbook/exceptions.md) | the exception on the rule, and the excepted case's own conclusion |
| [Dilemmas and choices](../../../textbook/dilemmas.md) | two defaults on one case, brave and cautious readings, and one resolution committed |
| [Definitions](../../../textbook/definitions.md) | a type defined by a membership condition, and a computed condition |
| [Negation](../../../textbook/negation.md) | a stated `not` against an unknown, and a closed extent |

## The right to borrow

- No `genl` edge joins `memberOf` and `may`, so the lending policy is a rule.
- A suspended member is the known class of exceptions, so **the exception goes on the rule**.
- The shipped KB holds no suspension term, so the theory mints `suspendedFrom`.
- A second rule states the denial a suspension carries, beside the excepted rule.
- The desk reads the permission at every checkout, so both rules are forward.

## The rules in the theory

```clojure composed
(exceptWhen (suspendedFrom ?p ?lib)
  (set/defaultRule
    (set/forwardRule (implies (and (memberOf ?p ?lib)) (may ?p copy_loan)))))
(set/defaultRule
  (set/forwardRule
    (implies (and (suspendedFrom ?p ?lib)) (not (may ?p copy_loan)))))
;; Per copy: a circulating copy may be borrowed, and a reference copy may not.
(implies (and (may ?p copy_loan) (circulating_copy ?c))
         (may ?p (CopyLoanFn ?c)))
(implies (and (may ?p copy_loan) (reference_copy ?c))
         (not (may ?p (CopyLoanFn ?c))))
```

- The per-copy rules stay bare, since no read needs every member-copy pair stored.
- A forward firing is placed in CxDover, where the rule and the memberships are both seen.

## A member, and a suspended member

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(exceptWhen (suspendedFrom ?p ?lib)
                (set/defaultRule (set/forwardRule
                  (implies (and (memberOf ?p ?lib)) (may ?p copy_loan)))))
          'CxLibrary)
(run! #(v/assert kb (list 'memberOf % 'DoverLibrary) 'CxDover) '[Ann Cy])
(def suspension (v/assert kb '(suspendedFrom Cy DoverLibrary) 'CxDover))
(map #(v/ask? kb (list 'may % 'copy_loan) 'CxDover) '[Ann Cy])
;=> (true false)
(v/retract! kb suspension)
(v/ask? kb '(may Cy copy_loan) 'CxDover)                          ;=> true
```

- The member rule fires for Ann, and the suspension excepts Cy.
- The library lifts the suspension, and the rule fires for Cy.

## A suspended member who is also staff

```clojure composed
;; Staff may borrow for their work, under their employment.
(set/defaultRule
  (set/forwardRule (implies (and (worksFor ?p ?lib)) (may ?p copy_loan))))
```

- CxSocial's `(genl worksFor memberOf)` makes a staff member a member, so the member rule reaches one not suspended.
- The staff rule and the suspension's denial are two defaults on one case, and no fact ranks them.

## The dilemma, and its two readings

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :brave-cautious))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(doseq [r '[(implies (and (worksFor ?p ?lib)) (may ?p copy_loan))
            (implies (and (suspendedFrom ?p ?lib)) (not (may ?p copy_loan)))]]
  (v/assert kb (list 'set/defaultRule (list 'set/forwardRule r)) 'CxLibrary))
(v/assert kb '(worksFor Bo DoverLibrary) 'CxDover)
(v/assert kb '(suspendedFrom Bo DoverLibrary) 'CxDover)
(:verdict (v/argue kb '(may Bo copy_loan) 'CxDover))       ;=> :contradiction
(map #(v/ask? kb (list % '(may Bo copy_loan)) 'CxDover)
     '[bravely cautiously])                                ;=> (true false)
```

- Bo may borrow in some resolutions and not in every one, so the cautious reading denies the loan.
- A labeling solve commits one resolution into CxDoverDesk, and CxDover keeps the dilemma.

## The call number

```clojure composed
(set/monotonic (unary_predicate call_number))
(set/monotonic (time_invariant_relation call_number))
(set/monotonic (genl call_number string))
(set/monotonic (defnSufficient call_number
                 (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}")))
(set/monotonic (defnNecessary call_number
                 (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}")))
(set/monotonic (arg callNumberOf 1 collection_copy))
(set/monotonic (arg callNumberOf 2 call_number))
(set/monotonic (functional callNumberOf))
```

- A call number is a class number, a space and three capital letters, such as "813.3 MEL".
- The definition is `:monotonic`, and every conjunct is evaluable (**A definition at the argument check**).

## A call number, and a value of another form

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(def form '(matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}"))
(doseq [s ['(genl call_number string) '(arg callNumberOf 2 call_number)
           (list 'defnSufficient 'call_number form)
           (list 'defnNecessary 'call_number form)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))
(v/assert kb '(callNumberOf Copy1 "813.3 MEL") 'CxDover)
(v/assert kb '(callNumberOf Copy2 "Moby-Dick") 'CxDover)
(map #(:reason (v/why-not kb % 'CxDover))
     '[(callNumberOf Copy1 "813.3 MEL") (callNumberOf Copy2 "Moby-Dick")])
;=> (nil :inert)
```

- A `nil` reason is a believed sentence, and an inert one is stored and believed nowhere.
- The two halves agree on every candidate, so the integrity audit reports no finding.

## The branch's catalogue

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(inCollectionOf Copy1 DoverLibrary) 'CxDover)
(v/ask? kb '(not (inCollectionOf Copy7 DoverLibrary)) 'CxDover)       ;=> false
(v/assert kb '(closedExtentForArg inCollectionOf 2 DoverLibrary) 'CxDover)
(map #(v/ask? kb % 'CxDover) '[(not (inCollectionOf Copy7 DoverLibrary))
                                (not (inCollectionOf Copy1 DoverLibrary))
                                (not (inCollectionOf Copy7 LeedsLibrary))])
;=> (true false false)
(:verdict (v/argue kb '(inCollectionOf Copy7 DoverLibrary) 'CxDover))
;=> :false
```

- The catalogue lists every copy in the collection, so CxDover grants a closed extent for DoverLibrary.
- The grant says nothing of another library's collection, which CxDover does not list (**Closed and bound**).

## Exercises

| Exercises | Kind | What they ask |
|---|---|---|
| 7.1, 7.2 | [on paper](../rules-exceptions-dilemmas.md#on-paper) | the per-copy rule wrapped forward; a suspended staff member with neither conclusion |
| 7.3, 7.4 | [on paper](../rules-exceptions-dilemmas.md#on-paper) | the call number with no definition; `closed_extent_predicate` in place of the grant |
| 7.5, 7.6 | [at the REPL](../rules-exceptions-dilemmas.md#at-the-repl) | the session for 7.2; a second call-number form and the finding it raises |
