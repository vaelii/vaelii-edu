# Minting terms

- **Covers:** the search for `book`; the two concepts the word names and a sense for
  each; the block, comment and examples of each sense; each sense's differentia against
  its near-misses; the spelling of each new term.
- **Not here:** the tightest parent of each sense, and the copy statuses →
  [The parent](../../textbook/parent.md), [Identity](../../textbook/identity.md); the
  separations from the siblings → [Disjointness](../../textbook/disjointness.md); the
  relation block of a relation the theory mints → [Argument types](../../textbook/argument-types.md).
- **Assumes:** [A KB and its answers](a-kb-and-its-answers.md).

Statement 9 of unit 1, "reference books are not lent", needs a term for a book. This unit
searches for one, finds that the word names two concepts, and mints a sense for each with
its definitional block. The relation between the two senses is a shipped one, reused.

## Readings

- [Search first](../../textbook/search-first.md)
- [The definitional block](../../textbook/definitional-block.md)
- [Comments](../../textbook/comments.md)
- [The kind of term](../../textbook/kind-of-term.md)
- [The differentia](../../textbook/differentia.md)

## The project step

### The search

**look before you mint** asks for a search of every place a definition can live, by name
and by meaning. The shipped files are the first place. From the engine checkout:

```sh
git grep -nwiE 'books?|novels?|volumes?' -- resources/kb
git grep -nwE 'copy|carriers?|carries' -- resources/kb/middle
```

The first command finds no `book` term, and finds the word in seven places. CxTra gives
`conceptual_work` the positive example "the novel Moby-Dick", `copyOfWork`'s comment names
a set of volumes produced from one work, and `subInformationOf`'s comment names "a chapter
in a book". The `filesystem` positive example names "an ext4 volume on a disk", abstract.txt's
note on the `agent` disjoints names "the Discworld books", and the comments of core.txt's
`intermittent` and time.txt's `happening` name "the writing of a novel". The second command
finds CxTra's section on content and its carriers, which holds the blocks of
`conceptual_work` and `carries`:

```clojure
(comment conceptual_work "Information composed as one work, which stays the same work in each copy and each encoding of it. A copy of a work is a carrier of the work and is not the work.")
(set/monotonic (genl conceptual_work information))
(arg carries 1 temporal)
(arg carries 2 information)
```

The live KB is the second place. The session reads `describe` on the candidate name, and
matches the comments and the example annotations against the words that define a book.
CxTra is opt-in, and CxWell does not see it, so the match from CxLibrary misses
`conceptual_work` until a `genlCx` edge places CxLibrary below CxTra.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(defn mentioning [pred]
  (->> (v/ask kb (list pred '?term '?text) 'CxLibrary)
       (filter #(re-find #"(?i)\b(books?|novels?)\b" (get % '?text)))
       (map #(get % '?term))
       set))

;; the name: a lowercase symbol the KB holds nothing about
(:role (v/describe kb 'book 'CxLibrary))                     ;=> :predicate
(distinct (map :value (:definitional-block (v/describe kb 'book 'CxLibrary))))
;=> (:missing)

;; the meaning, from below CxWell and then from below CxTra too
[(mentioning 'comment) (mentioning 'positiveExampleComment)]
;=> [#{happening intermittent} #{}]
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
[(mentioning 'comment) (mentioning 'positiveExampleComment)]
;=> [#{happening intermittent subInformationOf} #{conceptual_work}]
(map #(v/subsumption-status kb 'conceptual_work % 'CxLibrary) '[information made tangible])
;=> (:genl :disjoint :disjoint)
```

### One word, two concepts

The librarian's "book" names two things. "The library holds three copies of Moby-Dick"
counts copies, and "Moby-Dick is out of print" speaks of the work. CxTra's comment on
`conceptual_work` draws the same line: the work is information, and each copy is a
carrier of it. `subsumption-status` reads `conceptual_work` and `made` as `:disjoint`,
since one is intangible and the other tangible. The search therefore ends in the third
outcome of [When the search finds a near match](../../textbook/search-first.md#when-the-search-finds-a-near-match),
**Disambiguate**, and each sense specializes the near match it was found beside:

| Sense | What it denotes | Near match | Outcome for the near match |
|---|---|---|---|
| `book-work` | the work: Moby-Dick | `conceptual_work` | specialize |
| `book-copy` | one volume on the shelf | `made` | specialize |
| (relation) | a copy holds a work | `carries` | reuse |

The theory states the edge to CxTra, which every later session restates. The theory's
context is a new term too, so it takes a comment (**no naked terms**). The comment is
stated in CxUniverse, where the `genlCx` edges name the context.

```clojure composed
(genlCx CxLibrary CxTra)
(ist CxUniverse (comment CxLibrary "The theory of a lending library: the works it holds, the copies that carry them, the people who borrow and work there, and the loans of copies to borrowers. A branch's individuals and facts are stated in a context below CxLibrary."))
```

The session shows the first draft a search that stopped at the name would write: one
`book` type under both near matches. A member of it is tangible and intangible at once.
The fix renames the term to the copy sense, which keeps every sentence that used it, and
mints the work sense beside it.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)

;; one type for both concepts
(v/assert kb '(unary_predicate book) 'CxLibrary)
(def to-work (v/assert kb '(genl book conceptual_work) 'CxLibrary {:strength :monotonic}))
(v/assert kb '(genl book made) 'CxLibrary {:strength :monotonic})
(v/assert kb '(book Copy1) 'CxDover)
(map #(v/subsumption-status kb 'book % 'CxDover) '[made conceptual_work])
;=> (:inconsistent :inconsistent)
(:verdict (v/argue kb '(tangible Copy1) 'CxDover))           ;=> :contradiction
[(v/contradictions kb) (v/conflicts kb)]                     ;=> [[] []]

;; the copy sense keeps the made parent, and the work sense is minted beside it
(v/retract! kb to-work)
(select-keys (v/rename-terms! kb '{book book-copy}) [:restated :retracted])
;=> {:restated 3, :retracted 3}
(v/assert kb '(unary_predicate book-work) 'CxLibrary)
(v/assert kb '(genl book-work conceptual_work) 'CxLibrary {:strength :monotonic})
(v/assert kb '(book-work MobyDick) 'CxDover)
(v/assert kb '(carries Copy1 MobyDick) 'CxDover)
(v/subsumption-status kb 'book-copy 'book-work 'CxDover)    ;=> :disjoint
(map #(v/ask? kb (list % 'Copy1) 'CxDover) '[book-copy made tangible intangible])
;=> (true true true false)
(map #(v/ask? kb (list % 'MobyDick) 'CxDover) '[book-work information intangible tangible])
;=> (true true true false)
```

Neither `contradictions` nor `conflicts` reports the conflated type, although `argue`
finds Copy1 both tangible and intangible. The two memberships come from the `genl` closure
over one stored fact, and no stored pair clashes. `subsumption-status` answers
`:inconsistent` for a type below two separated parents. A reviewer of a type with two
parents therefore reads `subsumption-status` between the parents, where `:disjoint` means
the type can have no member
([Search first](../../textbook/search-first.md#when-the-search-finds-a-near-match)).

### The two blocks

**no naked terms** gives each sense the parts of the type block that apply
([The type block](../../textbook/definitional-block.md#the-type-block)):

```clojure composed
(unary_predicate book-work)
(comment book-work "A conceptual work of written text published as one whole. The work is the same work in every copy that carries its text.")
(set/monotonic (time_invariant_relation book-work))
(positiveExampleComment book-work "the novel Moby-Dick")
(positiveExampleComment book-work "a cookbook with no named author")
(negativeExampleComment book-work "a newspaper article, which is published inside an issue")
(negativeExampleComment book-work "a copy of Moby-Dick on a shelf, which carries the work")
(set/monotonic (genl book-work conceptual_work))

(unary_predicate book-copy)
(comment book-copy "A made thing of printed or written pages bound together, which carries one or more book-works. A copy stays a book-copy while it exists: one with a torn cover and lost pages is still one.")
(set/monotonic (time_invariant_relation book-copy))
(positiveExampleComment book-copy "a paperback of Moby-Dick")
(positiveExampleComment book-copy "a water-damaged copy withdrawn from the shelves")
(negativeExampleComment book-copy "a file of Moby-Dick on an e-reader, which is information and not a made thing")
(negativeExampleComment book-copy "a magazine issue, whose pages carry articles and no book-work")
(set/monotonic (genl book-copy made))
(seeAlso book-copy book-work)
```

Each part has a reason in Part II's chapters:

- **Rigidity.** Each block states `time_invariant_relation`. A rigid parent does not make
  its specs rigid: `made` is time-invariant, and the session reads `book-copy` with no
  rigidity kind until its block states one. A copy stays a
  copy until it is pulped, and a work stays the work it is
  ([The type block](../../textbook/definitional-block.md#the-type-block)).
- **The comments.** Each comment says what membership means (**meaning, not name**), and
  the example lines give the examples and the hard cases. The defining verbs are stative,
  "bound" and "carries", so neither sense is defined by use (**no teleology**). "A book
  for reading" would admit a menu, and "a library book" names a role a copy holds while
  the library owns it, which unit 5 states as a relation.
- **The examples.** The negative examples are the near-misses
  (**differentia from near-misses**). Under `made`, a magazine issue has bound pages and
  carries text, and its text is no book-work. Under `conceptual_work`, a newspaper
  article is CxTra's own positive example, and it is published inside an issue. The
  e-book file is the hard case for `book-copy`: the reader calls it a book, and the KB
  places it under `information`, disjoint from every made thing.
- **The link.** `seeAlso` points from the copy to the work. A comment that names the
  other sense as part of the meaning keeps the name, as `book-copy`'s does
  (**references in seeAlso**).
- **The separations.** `book-work` has one sibling under `conceptual_work`,
  `computer_program`, and unit 10 decides their relation. `book-copy` has six siblings
  under `made`, and units 3 and 4 decide its relation to each.
- **The spelling.** Each sense is spelled as the word, a dash and a lowercase
  disambiguator. `check` accepts the sense spelling and `book_copy` at arity 1, and
  refuses `bookCopy`, a predicate spelling
  ([Spelling is role](../../textbook/kind-of-term.md#spelling-is-role)). The dash marks
  the term as one sense of the word "book", beside the other.

The session states the two senses with their arity classes and parents, and reads the
parts of `book-copy`'s block that `describe` answers `:missing`. It then states the rest
of the block.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(defn missing [term]
  (set (keep (fn [{:keys [part value]}] (when (= :missing value) part))
             (:definitional-block (v/describe kb term 'CxLibrary)))))

(v/assert kb '(unary_predicate book-work) 'CxLibrary)
(v/assert kb '(genl book-work conceptual_work) 'CxLibrary {:strength :monotonic})
(v/assert kb '(unary_predicate book-copy) 'CxLibrary)
(v/assert kb '(genl book-copy made) 'CxLibrary {:strength :monotonic})
(map #(v/ask? kb (list 'time_invariant_relation %) 'CxLibrary) '[made book-copy])
;=> (true false)
(missing 'book-copy)
;=> #{:comment :positive-examples :negative-examples :kind :links}

(v/assert kb '(time_invariant_relation book-copy) 'CxLibrary {:strength :monotonic})
(doseq [s '[(comment book-copy "A made thing of printed or written pages bound together, which carries one or more book-works. A copy stays a book-copy while it exists: one with a torn cover and lost pages is still one.")
            (positiveExampleComment book-copy "a paperback of Moby-Dick")
            (positiveExampleComment book-copy "a water-damaged copy withdrawn from the shelves")
            (negativeExampleComment book-copy "a file of Moby-Dick on an e-reader, which is information and not a made thing")
            (negativeExampleComment book-copy "a magazine issue, whose pages carry articles and no book-work")
            (seeAlso book-copy book-work)]]
  (v/assert kb s 'CxLibrary))
(missing 'book-copy)                                         ;=> #{}
(v/ask? kb '(time_invariant_relation book-copy) 'CxLibrary)  ;=> true
(map #(map :type (v/check kb % 'CxLibrary)) '[(book-copy Copy1) (bookCopy Copy1) (book_copy Copy1)])
;=> (() (:naming) ())
```

## Exercises

### On paper

**2.1.** The library also lends films on disc. Run the search for a film and a disc as
this unit ran it for a book, and decide the outcome for each concept the word "film"
names. Write the block of each term you mint, or name the shipped term you reuse.

**2.2.** The librarian lists three copy statuses as individuals: `Reference`,
`Circulating` and `RareRoom`, and adds that a copy in the rare-book room is never lent,
like a reference copy. Decide the kind of term for the statuses, citing the principle
the librarian's addition triggers.

**2.3.** A colleague drafts this comment: `(comment book-copy "A book the library owns,
used by members for reading at home.")` Name each fault against Comments and The
differentia, and say where each piece of the draft's content goes instead.

**2.4.** An atlas published as forty loose map sheets in a box carries one book-work.
Decide whether the box is a `book-copy` under this unit's comment, and record the
decision as the annotation The differentia's refinement audit asks for.

### At the REPL

**2.5.** Write a session that states the e-book file of the negative example as
`(digital_artifact Ebook1)` carrying Moby-Dick, then states it a `book-copy`, and reads
the verdict on `(tangible Ebook1)` and `contradictions` from CxDover.

**2.6.** Write a session that mints the two senses with their blocks and reads which
symbols CxLibrary writes with no comment, with `kb-integrity`'s
`:all-specified-violations` category. Name each symbol in the answer and the comment it
needs.
