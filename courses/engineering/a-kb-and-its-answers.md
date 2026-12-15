# A KB and its answers

- **Covers:** the library domain; deciding which of a librarian's statements belong in
  the KB, and in which form; the theory's context and the branch's context; asking the
  first facts through each read Asking the KB introduces.
- **Not here:** minting a term the shipped KB lacks →
  [Search first](../../textbook/search-first.md); why the theory and the branch's facts
  sit in two contexts → [Contexts](../../textbook/contexts.md).
- **Assumes:** a REPL with `vaelii.core` aliased `v` and `vaelii.starter` aliased
  `starter`.

The librarian of the Dover branch describes the library in ten statements. This unit
decides, for each statement, whether it goes into the KB, and in which form. Every
statement that goes in reuses a term the shipped KB already holds. The sessions then ask
the stored facts each kind of question the KB answers, and read the answers as Part I
teaches.

## Readings

- [True and useful](../../textbook/true-and-useful.md)
- [Representation over code over prose](../../textbook/representation.md)
- [Truth, not provability](../../textbook/truth-not-provability.md)
- [Asking the KB](../../textbook/asking.md)
- [The economy of statements](../../textbook/economy.md)

## The project step

### Two contexts

The theory goes into `CxLibrary`, and the branch's individuals go into `CxDover`. One
`genlCx` edge places CxLibrary below CxWell, so the theory's readers see the shipped
middle theories. A second edge places CxDover below CxLibrary, so every read from CxDover
sees the theory too ([Asking the KB](../../textbook/asking.md#a-context-of-the-sessions-own)).

```clojure composed
(genlCx CxLibrary CxWell)
(genlCx CxDover CxLibrary)
```

The first edge is the theory's first sentence. The second places the session's own
context, and every session states it.

### The librarian's ten statements

| Statement | Decision | Sentence |
|---|---|---|
| 1. Dover Library is an organization. | state it | `(organization DoverLibrary)` |
| 2. Ann is a member of the library. | state it with the shipped `memberOf` | `(memberOf Ann DoverLibrary)` |
| 3. Bob works at the library. | state it with the shipped `worksFor` | `(worksFor Bob DoverLibrary)` |
| 4. Bob is a member too. | leave it out | CxSocial's `(genl worksFor memberOf)` derives it |
| 5. Ann and Bob are people. | state the most specific true type | `(human Ann)`, `(human Bob)` |
| 6. Ann was born in 1990 and Bob in 1975. | state it | `(birthYearOf Ann 1990)`, `(birthYearOf Bob 1975)` |
| 7. Bob is older than Ann. | leave it out | CxKinship's backward rule derives it from the years |
| 8. The library is in Dover. | not of the organization | `locatedIn` types both arguments `tangible` |
| 9. Reference books are not lent. | a rule, from unit 7 | the vocabulary it needs is minted in unit 2 |
| 10. Most members live in Dover. | leave it out | the sentence licenses no conclusion |

Each decision rests on a principle of Part I:

- Statements 1, 2, 3 and 6 reuse the shipped `organization`, `memberOf`, `worksFor` and
  `birthYearOf`. Each fact joins every rule and declaration the shipped KB states over its
  predicate (**no OE calligraphy**).
- Statement 5 is stated `human`, not `person`. `human` entails `person`, and CxBiology's
  rules over organisms reach a human and never a bare person (**strongest form**).
- Statements 4 and 7 follow from other sentences, so the KB derives them and each stays
  unstated (**state it once**). The session shows the read that answers each.
- Statement 8 is false of the organization. `locatedIn` declares both arguments
  `tangible`, and core.txt places an organization, a body of people, under `aspatial`.
  The sentence is true of the building the library occupies, and the second session
  shows the clash the organization form leaves.
- Statement 9 is a constraint the KB can state as a rule, so it does not go into a comment
  string or into the circulation desk's code (**OE over code over text**). The rule needs
  terms for a copy and its status, which unit 2 mints.
- Statement 10 entails nothing the KB uses: no rule reads where members live
  (**no OE calligraphy**).

### What the engine concludes

The session states the branch's facts and asks each question through the read that
answers it. `level` reports the first answering level ([Asking the KB](../../textbook/asking.md#the-level-that-answers)).

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(organization DoverLibrary) 'CxDover)
(v/assert kb '(human Ann) 'CxDover)
(v/assert kb '(human Bob) 'CxDover)
(v/assert kb '(memberOf Ann DoverLibrary) 'CxDover)
(v/assert kb '(worksFor Bob DoverLibrary) 'CxDover)
(v/assert kb '(birthYearOf Ann 1990) 'CxDover)
(v/assert kb '(birthYearOf Bob 1975) 'CxDover)
(defn level [goal] (:level (v/escalate kb goal 'CxDover)))

;; statement 4: the genl edge from worksFor answers Bob's membership, and nothing stores it.
;; The memberOf declaration's mint of (person Ann) is withheld while (human Ann) is
;; believed, so the goal answers through the genl walk at level 4.
(set (v/ask kb '(memberOf ?who DoverLibrary) 'CxDover))  ;=> #{{?who Ann} {?who Bob}}
(v/handle-of kb '(memberOf Bob DoverLibrary) 'CxDover)    ;=> nil
(map level '[(memberOf Ann DoverLibrary) (memberOf Bob DoverLibrary) (person Ann)])
;=> (2 4 4)

;; statement 7: only a read that expands the backward rule answers
(v/ask? kb '(olderThan Bob Ann) 'CxDover)                 ;=> false
(v/provable? kb '(olderThan Bob Ann) 'CxDover)            ;=> true
(level '(olderThan Bob Ann))                              ;=> 7

;; statement 5: CxBiology's default rule fires on the human and stores its conclusion
(v/ask? kb '(mortal Ann) 'CxDover)                        ;=> true
(let [g (v/why kb (v/handle-of kb '(mortal Ann) 'CxDover) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxDover (alive Ann)) (ist CxUniverse (genl alive organism))
;    (ist CxUniverse (genlCx CxDover CxLibrary)) (ist CxUniverse (genlCx CxLibrary CxWell))
;    (ist CxUniverse (genlCx CxWell CxBiology))]
```

The `why` answer names the two edges this unit wrote. CxDover sees CxBiology's rule only
through CxLibrary and CxWell, so retracting either edge withdraws `(mortal Ann)`.

The second session writes statement 8 in the organization form and asks about a person
the librarian said nothing of.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(organization DoverLibrary) 'CxDover)
(v/assert kb '(memberOf Ann DoverLibrary) 'CxDover)

;; statement 8 of the organization: stored, believed and reported
(v/assert kb '(locatedIn DoverLibrary Dover) 'CxDover)
(v/ask? kb '(locatedIn DoverLibrary Dover) 'CxDover)      ;=> true
(map :sentence (v/contradictions kb 'CxDover))
;=> ((contradicts (organization DoverLibrary) (tangible DoverLibrary)))
(:verdict (v/argue kb '(tangible DoverLibrary) 'CxDover)) ;=> :contradiction

;; a person nobody mentioned: neither a member nor a non-member
(:verdict (v/argue kb '(memberOf Cid DoverLibrary) 'CxDover))  ;=> :unknown
```

The argument declarations of `locatedIn` derived `(tangible DoverLibrary)`. core.txt
places `organization` under `aspatial` and every tangible under `spatial`, and its
`(partition thing spatial aspatial)` separates the two memberships. Both sides are
`:default`, so the pair is a dilemma that `contradictions` reports
([Asking the KB](../../textbook/asking.md#stored-not-believed)). The answer for
Cid is `:unknown`, and the librarian's silence about Cid is no denial
(**truth, not provability**).

## Exercises

### On paper

**1.1.** The librarian adds an eleventh statement: "Dover Library has a reading room on
the first floor." List the conclusions the sentence would license in the shipped KB, and
decide whether it belongs in the theory, in the branch's facts, or nowhere.

**1.2.** A developer proposes to keep statement 9, "reference books are not lent", as a
check in the circulation desk's software, since the desk is where loans are made. Give
the case against, citing the principle and the two engine mechanisms a KB rule takes part
in that a code check does not.

**1.3.** The librarian says "Cid's card was cancelled last year." A query for
`(memberOf Cid DoverLibrary)` in CxDover answers `false`. Which sentence, if any, does the
statement license, and how does that answer differ from writing `(not (memberOf Cid
DoverLibrary))` because the query answered `false`?

**1.4.** Statement 1 also follows from statement 2: `memberOf` declares its second
argument `organization`. Decide whether statement 1 stays stated, and name what the KB
would lose about DoverLibrary if Ann's membership were later retracted.

### At the REPL

**1.5.** Write a session that states Cid's cancelled membership as the librarian gave it
in Exercise 1.3, and reads `argue`'s verdict on Cid's membership. Then state the
membership `(memberOf Cid DoverLibrary)` at `:default`, and read `contradictions` from
CxDover.

**1.6.** Write a session that asks `explain-levels` for `(memberOf ?who DoverLibrary)`
over the branch's facts, and say which level adds Bob and which mechanism that level
adds.
