# A KB and its answers

This deck summarises the unit [A KB and its answers](../a-kb-and-its-answers.md).

## What the unit does

- The librarian of the Dover branch describes the library in ten statements.
- The unit decides for each statement whether it goes into the KB, and in which form.
- Every statement that goes in reuses a term the shipped KB already holds.
- The sessions ask the stored facts each kind of question the KB answers.

## Readings

| Chapter | What it covers |
|---|---|
| [True and useful](../../../textbook/true-and-useful.md) | truth and inference work, the two tests every modelling choice answers to |
| [Representation over code over prose](../../../textbook/representation.md) | a sentence stated in the KB, in engine code or in prose |
| [Truth, not provability](../../../textbook/truth-not-provability.md) | a sentence in its natural form, whatever the engine proves from it |
| [Asking the KB](../../../textbook/asking.md) | which read answers which question, and the level that answers a goal |
| [The economy of statements](../../../textbook/economy.md) | the strongest true sentence, each distinction once, and nothing the KB derives |

## Two contexts

```clojure composed
(genlCx CxLibrary CxWell)
(genlCx CxDover CxLibrary)
```

- CxLibrary holds the theory, and its edge to CxWell shows its readers the shipped middle theories.
- CxDover holds the branch's individuals, and its edge shows every read from CxDover the theory.

## The statements that go in

| Statement | Sentence |
|---|---|
| 1. Dover Library is an organization. | `(organization DoverLibrary)` |
| 2. Ann is a member of the library. | `(memberOf Ann DoverLibrary)` |
| 3. Bob works at the library. | `(worksFor Bob DoverLibrary)` |
| 5. Ann and Bob are people. | `(human Ann)`, `(human Bob)` |
| 6. Ann was born in 1990 and Bob in 1975. | `(birthYearOf Ann 1990)`, `(birthYearOf Bob 1975)` |

## The statements that stay out

| Statement | Decision |
|---|---|
| 4. Bob is a member too. | CxSocial's `(genl worksFor memberOf)` derives it |
| 7. Bob is older than Ann. | CxKinship's backward rule derives it from the years |
| 8. The library is in Dover. | `locatedIn` types both arguments `tangible`, so it is false of the organization |
| 9. Reference books are not lent. | a rule in unit 7, over vocabulary unit 2 mints |
| 10. Most members live in Dover. | the sentence licenses no conclusion |

## The principles behind the decisions

- Statements 1, 2, 3 and 6 reuse shipped predicates, so each joins their rules (**no OE calligraphy**).
- Statement 5 says `human`, since CxBiology's rules reach a human and never a bare person (**strongest form**).
- The KB derives statements 4 and 7 from other sentences, so neither is stated (**state it once**).
- Statement 9 is a constraint the KB states as a rule, not as desk code (**OE over code over text**).
- No rule reads where members live, so statement 10 stays out (**no OE calligraphy**).

## Derived, and not stored

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(memberOf Ann DoverLibrary) 'CxDover)
(v/assert kb '(worksFor Bob DoverLibrary) 'CxDover)
(v/assert kb '(birthYearOf Ann 1990) 'CxDover)
(v/assert kb '(birthYearOf Bob 1975) 'CxDover)
(set (v/ask kb '(memberOf ?who DoverLibrary) 'CxDover))
;=> #{{?who Ann} {?who Bob}}
(v/handle-of kb '(memberOf Bob DoverLibrary) 'CxDover)   ;=> nil
(v/ask? kb '(olderThan Bob Ann) 'CxDover)                ;=> false
(v/provable? kb '(olderThan Bob Ann) 'CxDover)           ;=> true
```

- The `genl` edge from `worksFor` answers Bob's membership, and no sentence stores it.
- Only a read that expands CxKinship's backward rule answers `olderThan`.

## The human, through two edges

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def edge (v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(human Ann) 'CxDover)
(v/ask? kb '(mortal Ann) 'CxDover)   ;=> true
(v/retract! kb edge)
(v/ask? kb '(mortal Ann) 'CxDover)   ;=> false
```

- CxBiology's default rule fires on the human, and CxDover sees the rule through CxLibrary and CxWell.
- Retracting the edge to CxWell withdraws `(mortal Ann)`.

## The organization in Dover, and a stranger

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(organization DoverLibrary) 'CxDover)
(v/assert kb '(locatedIn DoverLibrary Dover) 'CxDover)
(map :sentence (v/contradictions kb 'CxDover))
;=> ((contradicts (organization DoverLibrary) (tangible DoverLibrary)))
(:verdict (v/argue kb '(memberOf Cid DoverLibrary) 'CxDover)) ;=> :unknown
```

- The argument declarations of `locatedIn` derive `(tangible DoverLibrary)`, which core.txt's partition separates from `organization`.
- The verdict on Cid is `:unknown`, since the librarian's silence about Cid is no denial (**truth, not provability**).

## Exercises

| Exercises | Kind | What they ask |
|---|---|---|
| 1.1, 1.2 | [on paper](../a-kb-and-its-answers.md#on-paper) | where a reading room belongs; the case against statement 9 as desk code |
| 1.3, 1.4 | [on paper](../a-kb-and-its-answers.md#on-paper) | Cid's cancelled card against a `false` answer; whether statement 1 stays stated |
| 1.5, 1.6 | [at the REPL](../a-kb-and-its-answers.md#at-the-repl) | Cid's membership through `argue`; `explain-levels` over the branch's facts |
