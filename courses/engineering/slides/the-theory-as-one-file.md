# The theory as one file

This deck summarises the unit [The theory as one file](../the-theory-as-one-file.md).

## What the unit does

- The unit gathers the theory of units 1 to 9 into one file, `library/CxLibrary.txt`.
- It loads the file and runs the default and the review integrity calls over the theory's terms.
- It fixes each finding, or keeps it with its reason.
- It states the theory as a vocabulary change, against what CxLibrary sees without it.
- It revises the call-number definition in one batch, previewed and landed.

## Readings

| Chapter | What it covers |
|---|---|
| [File layout](../../../textbook/file-layout.md) | where a KB file goes, its header comment, the block order and the strength spellings |
| [The audit sequence](../../../textbook/audit-sequence.md) | every audit step as one ordered checklist, each with the tool that runs it |
| [The vocabulary change](../../../textbook/vocab-pr.md) | the separation counts, the top unknowns, the banked decisions and the findings a change keeps |
| [Revising a theory](../../../textbook/revising.md) | a theory at full strength before a counterexample, and a revision landed as one batch |

## The file

```clojure composed
;; CxLibrary — theory of a lending library: its works and copies, its members
;; and staff, and its loans. The course "Knowledge engineering with inference"
;; builds the theory one unit at a time. CxLibrary sees CxTra, which holds
;; conceptual_work, carries and digital_artifact. A branch's individuals and
;; facts belong in a context below CxLibrary, never here: a real branch's
;; context sees CxRealWorld too, and a fiction's sees CxWell.
```

- **Where a file goes** names a middle file for its one context, so `CxLibrary.txt` loads into CxLibrary.
- The header states what no sentence states: no context sees CxLibrary until a branch places itself below it.

## Blocks, spellings and notes

- **Term-centric blocks** puts every sentence about one term into one block.
- `git grep -n 'callNumberOf'` over the file returns one run of seven lines.
- The practice sorts the blocks by term, and the file runs them by topic, as `CxTra.txt` does.
- **The two strength and storage spellings** wraps each known-true sentence in `set/monotonic`.
- **A note that names the exception** puts the `acknowledgedFinding` in its edge's block.

## What the default call found

| Finding | Fix, or the reason it stays |
|---|---|
| `USDollar` and `USCent` have no `comment` | a comment each, as `measure.txt` comments every unit (**match the siblings**) |
| `Money`, `USDollar` and `USCent` are `:undeclared-term` | `(unit_of_measure U)` for each unit, and `(physical_dimension Money)` |
| `OnLoanFn` has no rigidity kind | `(time_invariant_relation OnLoanFn)`: an application names one state while the copy exists |
| `book-copy` has no comment and no rigidity kind | kept with a `;;` note: CxRealWorld names it without seeing CxLibrary, and every branch that reads the copy sees CxLibrary |
| four rule pairs clash | each kept with an `acknowledgedFinding` and its reason |

## What the review call found

| Finding | Fix, or the reason it stays |
|---|---|
| `keepsOverdue` and `suspendedFrom` decide no relation property | a `not functional` sentence for each, banked |
| `copy_loan` is open with `causal_event` and with `acausal_event` | `(genl copy_loan causal_event)`, and the edge to `event` it derives is retracted |
| eight more pairs are open, seven of them with `copy_loan`, `call_number` or `book-copy` | the new parent settles `copy_loan`'s pairs with `spatial_event` and `image_viewing`; `disjoint` for the other five and for `copy_loan` and `travelling`; `orthogonal` for `collection_copy` and `first_edition_copy` |
| `circulating_copy` and `reference_copy` are open | kept: the pass does not read their `diachronicallyDisjoint` |
| a partition of `causal_event` into loans and journeys is suggested | declined with a `;;` note: a fire is a causal event, neither a loan nor a journey |

## The separation counts

| Status | Without the theory | With it |
|---|---|---|
| `:disjoint` | 48,849 | 51,332 |
| `:unknown` | 8,376 | 8,659 |
| `:genl` | 1,908 | 1,972 |
| `:spec` | 1,940 | 1,959 |
| `:orthogonal` | 1,055 | 1,058 |

## The vocabulary change

- The theory removes no separation, so no pair moves from `:disjoint` to `:unknown`.
- The five top unknowns each place `conceptual_work`, so the proposal states them in CxTra.
- The banked decisions are three `not functional` sentences and two `orthogonal` ones.
- Both integrity calls answer `:status :gap`, and each finding left has its note or reason.
- The open cases include the suspended staff member and `(physical_dimension Money)`.

## The revision

- The branch catalogues new acquisitions by the Library of Congress scheme, such as "PS2384 .M6".
- Unit 7 stated the class-number form known-true while no other form was known (**room for theory revision**).
- Alone, the new sufficient condition disagrees with the old necessary one, and no preview lists the disagreement.
- **consistent at each commit** therefore lands the revision as one batch.
- The batch adds a second sufficient condition and widens the necessary condition to both forms.

## The new form, held inert

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(defn mono [& ss] (for [s ss] [s 'CxLibrary {:strength :monotonic}]))
(defn cn [k re] (list k 'call_number (list 'matchesPattern '?x re)))
(def dewey "\\d{3}(\\.\\d+)? [A-Z]{3}")
(def lc "[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?")
(v/edit! kb {:add (mono (cn 'defnSufficient dewey) (cn 'defnNecessary dewey)
                        '(genl call_number string)
                        '(arg callNumberOf 2 call_number))})
(v/assert kb '(callNumberOf Copy7 "PS2384 .M6") 'CxDover)
(:reason (v/why-not kb '(callNumberOf Copy7 "PS2384 .M6") 'CxDover)) ;=> :inert
(:contradictions (v/preview kb {:add (mono (cn 'defnSufficient lc))})) ;=> []
```

- The class-number definition holds "PS2384 .M6" inert.
- A preview of the new sufficient condition alone lists no clash.

## The revised block

```clojure composed
(set/monotonic (defnSufficient call_number
                 (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}")))
(set/monotonic (defnSufficient call_number
                 (matchesPattern ?x "[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?")))
(set/monotonic (defnNecessary call_number
                 (matchesPattern ?x
                 "\\d{3}(\\.\\d+)? [A-Z]{3}|[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?")))
```

- A preview of the batch withdraws only the old necessary condition and the rule it stands for.
- `edit-with-consequences!` lands the batch, and an integrity run over three strings answers `:audited`.

## Exercises

| Exercises | Kind | What they ask |
|---|---|---|
| 10.1, 10.2 | [on paper](../the-theory-as-one-file.md#on-paper) | the theory appended to `abstract.txt`; an export that holds no `genlCx` sentence |
| 10.3, 10.4 | [on paper](../the-theory-as-one-file.md#on-paper) | an integrity run read at `{:max-work 5}`; the revision landed in two commits |
| 10.5, 10.6 | [at the REPL](../the-theory-as-one-file.md#at-the-repl) | a watch on each suspension; two load orders compared with `kb-diff` |
