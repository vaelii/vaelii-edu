# Minting terms

This deck summarises the unit [Minting terms](../minting-terms.md).

## What the unit does

- Statement 9 of unit 1, "reference books are not lent", needs a term for a book.
- The unit searches the shipped files and the live KB for one (**look before you mint**).
- The search finds that the word "book" names two concepts.
- The unit mints a sense for each concept, with its definitional block.
- The relation between the two senses is the shipped `carries`, reused.

## Readings

| Chapter | What it covers |
|---|---|
| [Search first](../../../textbook/search-first.md) | every place a definition can live, searched before minting, and a near match |
| [The definitional block](../../../textbook/definitional-block.md) | the sentences every new term ships with, for a type and for a relation |
| [Comments](../../../textbook/comments.md) | what a term's `comment` says, and the example annotations beside it |
| [The kind of term](../../../textbook/kind-of-term.md) | individual, type, predicate, function or context, and the spelling of each |
| [The differentia](../../../textbook/differentia.md) | the property that separates a type's members from the rest under its parent |

## The search

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(:role (v/describe kb 'book 'CxLibrary))           ;=> :predicate
(distinct (map :value (:definitional-block (v/describe kb 'book 'CxLibrary))))
;=> (:missing)
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(map #(v/subsumption-status kb 'conceptual_work % 'CxLibrary)
     '[information made])                         ;=> (:genl :disjoint)
```

- The shipped KB holds nothing about `book`, and CxTra's comments name a work and its carriers.
- CxTra is opt-in, so the theory states the edge `(genlCx CxLibrary CxTra)`.

## One word, two concepts

| Sense | What it denotes | Near match | Outcome for the near match |
|---|---|---|---|
| `book-work` | the work: Moby-Dick | `conceptual_work` | specialize |
| `book-copy` | one volume on the shelf | `made` | specialize |
| (relation) | a copy holds a work | `carries` | reuse |

## One type for both concepts

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(unary_predicate book) 'CxLibrary)
(v/assert kb '(genl book conceptual_work) 'CxLibrary {:strength :monotonic})
(v/assert kb '(genl book made) 'CxLibrary {:strength :monotonic})
(v/assert kb '(book Copy1) 'CxDover)
(v/subsumption-status kb 'book 'made 'CxDover)      ;=> :inconsistent
(:verdict (v/argue kb '(tangible Copy1) 'CxDover))  ;=> :contradiction
[(v/contradictions kb) (v/conflicts kb)]            ;=> [[] []]
```

- A search that stopped at the name writes this draft, and no stored pair clashes in it.
- A reviewer reads `subsumption-status` between a type's two parents, where `:disjoint` means the type can have no member.

## The block of each sense

```clojure composed
(unary_predicate book-copy)
(set/monotonic (time_invariant_relation book-copy))
(positiveExampleComment book-copy "a paperback of Moby-Dick")
(negativeExampleComment book-copy
  "a magazine issue, whose pages carry articles and no book-work")
(set/monotonic (genl book-copy made))
(seeAlso book-copy book-work)
```

- Each sense takes the parts of the type block that apply (**no naked terms**).
- `book-work` takes the same parts under `conceptual_work`, and this slide omits each comment string.

## Each part, and its reason

| Part | Reason |
|---|---|
| `time_invariant_relation` | a rigid parent does not make its specs rigid, and a copy stays a copy until it is pulped |
| `comment` | membership in stative verbs, "bound" and "carries" (**meaning, not name**, **no teleology**) |
| the negative examples | a magazine issue and a newspaper article are the near-misses (**differentia from near-misses**) |
| `seeAlso` | a reference from the copy to the work (**references in seeAlso**) |
| the spelling | `book-copy` is the word, a dash and a lowercase disambiguator |

## The block, read back

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(v/assert kb '(unary_predicate book-copy) 'CxLibrary)
(v/assert kb '(genl book-copy made) 'CxLibrary {:strength :monotonic})
(map #(v/ask? kb (list 'time_invariant_relation %) 'CxLibrary)
     '[made book-copy])                           ;=> (true false)
(set (keep #(when (= :missing (:value %)) (:part %))
           (:definitional-block (v/describe kb 'book-copy 'CxLibrary))))
;=> #{:comment :positive-examples :negative-examples :kind :links}
(map #(map :type (v/check kb (list % 'Copy1) 'CxLibrary))
     '[book-copy bookCopy])                       ;=> (() (:naming))
```

- `describe` names each part of the block the type still lacks.
- `check` refuses `bookCopy` at arity 1 with a `:naming` refusal, since that spelling names a predicate.

## Exercises

| Exercises | Kind | What they ask |
|---|---|---|
| 2.1, 2.2 | [on paper](../minting-terms.md#on-paper) | the search for a film on disc; the kind of term for three copy statuses |
| 2.3, 2.4 | [on paper](../minting-terms.md#on-paper) | the faults of a draft comment; whether a box of loose map sheets is a `book-copy` |
| 2.5, 2.6 | [at the REPL](../minting-terms.md#at-the-repl) | an e-book file stated a `book-copy`; the symbols CxLibrary writes with no comment |
