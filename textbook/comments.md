# Comments

- **Covers:** what a term's `comment` says; where a reference to another term goes; and the
  example annotations, quoted and string, that sit beside a comment.
- **Not here:** stating the comment's sentences as rules → [Representation over code over prose](representation.md);
  leaving structure to the assertions → [The economy of statements](economy.md); the differentia a comment
  states → [The differentia](differentia.md).
- **Assumes:** [The definitional block](definitional-block.md).

A `comment` is an ordinary sentex: `(comment ?term ?text)` is stored in a context, queried,
justified and retracted like any fact, so the KB documents itself in its own
representation. Its text is a string, so no inference reads it. A comment is therefore for
the reader, and it has one job: to say what the term means where the assertions cannot.

## meaning, not name

*State a term's meaning in its comment, not its name again*

**specPrinciple:** references in seeAlso

**Practice.** Say what membership in a type, or the relation a predicate names, means.
Give examples, including the hard ones — the case that sits on the boundary, and the case
a reader would get wrong — in the term's example lines: `positiveExample`,
`negativeExample`, `borderlineExample`, or their `…ExampleComment` string siblings
([Example annotations](#example-annotations)). Write a relation's comment as a signature
followed by a definition in the signature's variables, `(eats ?animal ?food) means that …`.
Keep what the engine does with the term in an `implementationNote`, not in the comment.

**Example.** abstract.txt's `hollow` says what a member is, names the cases that test the
boundary, and says what the type is not about:

```clojure
(comment hollow "Has, at that time, an interior space that other things can occupy. A thing can stop being hollow and still exist: a box crushed flat stops being hollow, and a hand is hollow only while it is cupped. What a thing is shaped like, not what it is for, and a container is made to be hollow. Spatiotemporal rather than tangible, since a cave is a space in rock and is made of nothing.")
(positiveExampleComment hollow "a cupped hand")
(negativeExampleComment hollow "an empty clenched fist")
```

A relation's comment opens with its signature (abstract.txt):

```clojure
(comment input "(input ?happening ?thing) means that ?thing went into ?happening. An instrument the happening used and left unchanged is not an input.")
```

**What the engine concludes.** No read the API offers returns what a comment means: the
gloss composer that reads comments is not part of `vaelii.core`. The session therefore
runs the section's audit reads. It reads a shipped comment back, places `burrow` with no
comment, and then adds one. The comment requirement is the `kb-integrity` category
`:all-specified-violations`, keyed by core.txt's declaration.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCom CxWell) 'CxUniverse)
(defn uncommented []
  (get-in (v/kb-integrity kb #{} 'CxCom {:categories #{:all-specified-violations}})
          [:all-specified-violations '[predAllQuotedSpecified comment symbol] :violations]))

(v/ask kb '(comment input ?text) 'CxCom)
;=> ({?text "(input ?happening ?thing) means that ?thing went into ?happening. An instrument the happening used and left unchanged is not an input."})

;; burrow, placed with no comment
(v/assert kb '(unary_predicate burrow) 'CxCom)
(v/assert kb '(genl burrow hollow) 'CxCom {:strength :monotonic})
(uncommented)                                           ;=> #{CxCom burrow}

;; the comment
(v/assert kb '(comment burrow "A hole an animal digs and shelters in. A burrow its animal has left is still one.") 'CxCom)
(uncommented)                                           ;=> #{CxCom}
(:comment (v/describe kb 'burrow 'CxCom))
;=> ["A hole an animal digs and shelters in. A burrow its animal has left is still one."]
(:comment (v/describe kb 'burrow 'CxWell))              ;=> []
```

**Why.**

- *Logical.* The comment is the reference a reader uses to decide whether a new case is a
  member. A comment that restates the name decides no case, and a comment that names the
  hard cases decides the ones where readers would disagree.
- *Engine.* core.txt's `(predAllQuotedSpecified comment symbol)` requires a comment of
  every symbol the KB writes, and `kb-integrity` lists each symbol without one. The list
  names `burrow` until its comment is stored. `CxCom` stays on the list, because the
  session's context is a written symbol too. The requirement reads whether a comment
  exists and never what it says.
- *Engine.* A comment is a sentex of the context that states it. `describe` from
  `CxCom` returns the comment, and `describe` from CxWell, which does not see `CxCom`,
  returns none.
- *Engine.* The gloss composer reads comments. For a relation, it takes the comment's
  first clause and substitutes the actual arguments for the signature's variables, so
  `(input Smelting1 Ore1)` glosses from the `input` comment with no hand-written pattern,
  and a comment edited to say something else changes the gloss with it. A type's gloss
  states the membership and uses the comment as the apposition after it. A comment that only
  restates the name adds nothing to either gloss, and a term with no comment glosses as its
  bare name.
- *Maintenance.* The hard examples are where the next reviewer would reopen a decision.
  Writing them into the term's example lines records the decision with the term, in the
  context the term is defined in.

**Why not the other ways.**

- **A comment that restates the name.** A comment that repeats the term's name in other
  words tells a reader nothing the symbol did not.
- **A comment that restates the structure.** A clause such as "the complement of X" or
  "with Y it partitions Z" repeats a `partition` or a `genl` the KB already states, and
  goes stale when that assertion changes (**state it once**, [The economy of statements](economy.md)).
- **A comment that describes the implementation.** core.txt's comment on
  `implementationNote` draws the line: a comment says what a term means, a note says how
  the meaning is carried out, and a note can go stale when the engine changes where a
  comment cannot.
- **An example left in the comment.** An example in a comment string ("such as a process")
  is unmarked: no query lists it, and no test checks it. State it as a fact or a rule where
  the KB can; otherwise give it an example line, quoted where the KB can state it as a
  sentence and a string where it cannot ([Example annotations](#example-annotations)).

**Audit.** For each new comment, check that each sentence says what membership or the
relation means, and put each example and hard case in the term's example lines
(`positiveExample`, `negativeExample`, `borderlineExample` or their `…ExampleComment`
siblings). Delete each clause an assertion already states, and move each sentence about the
engine into an `implementationNote`.
`(v/ask kb '(comment hollow ?text) 'CxUniverse)` reads a comment back, and `kb-integrity`
with `:categories #{:all-specified-violations}` lists each written symbol with no comment.

## references in seeAlso

*Put references in `seeAlso` or `termsRelated`, not in comment prose*

**genlPrinciple:** meaning, not name

**Practice.** State a pointer from one term to another as `seeAlso`, which is directional,
or `termsRelated`, which groups a symmetric cluster of two or more terms. The comment says
what the term means. A term named in a comment because it is part of the meaning ("a
container is one kind of made hollow thing") stays in the comment.

**Example.** Shipped cross-references (abstract.txt, core.txt):

```clojure
(termsRelated input output)
(termsRelated genl disjoint orthogonal)
(seeAlso sibling_disjoint genl)
(termsRelated positiveExample negativeExample borderlineExample)
```

**What the engine concludes.** The session states a pointer from `burrow` to `hollow`
and names `burrow` inside the comment of `den`. The change renames `burrow` to `lair`.
This chapter introduces `rename-terms!`, which restates every premise that uses a term
under a new name in one `edit!` ([Revising a theory](revising.md)).

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCom CxWell) 'CxUniverse)
(v/ask kb '(seeAlso ?term genl) 'CxCom)                 ;=> ({?term sibling_disjoint})
(v/ask? kb '(termsRelated input output) 'CxCom)         ;=> true
(v/ask? kb '(termsRelated output input) 'CxCom)         ;=> false

(v/assert kb '(unary_predicate burrow) 'CxCom)
(v/assert kb '(genl burrow hollow) 'CxCom {:strength :monotonic})
(v/assert kb '(seeAlso burrow hollow) 'CxCom)
(v/assert kb '(comment den "The chamber at the end of a burrow.") 'CxCom)
(v/ask kb '(seeAlso ?term hollow) 'CxCom)               ;=> ({?term burrow})
(v/ask? kb '(seeAlso hollow burrow) 'CxCom)             ;=> false

;; the rename
(select-keys (v/rename-terms! kb '{burrow lair}) [:restated :retracted])
;=> {:restated 3, :retracted 3}
(v/ask kb '(seeAlso ?term hollow) 'CxCom)               ;=> ({?term lair})
(v/ask kb '(comment den ?text) 'CxCom)
;=> ({?text "The chamber at the end of a burrow."})
```

**Why.**

- *Logical.* A reference is a relation between two terms. Stated as a sentence, it has
  arguments a reader and a query can both use. Written as prose, it is a word inside a
  string.
- *Engine.* `seeAlso` and `termsRelated` are stored and never read for inference: core.txt
  classifies both as documentation, so nothing derives from them. They are still sentexes,
  so `ask` finds every term that points at `genl` or at `hollow`. `seeAlso` takes its
  arguments as written, through `quotedArg … denotational_term`. Its direction is its
  meaning: core.txt's comment says `(seeAlso a b)` points a reader from `a` to `b`, and the
  reverse is a separate assertion. `(seeAlso hollow burrow)` therefore answers `false`. A
  `termsRelated` cluster is answered in the order it was written.
- *Maintenance.* `rename-terms!` restates the pointer with the term's other two
  premises, so the query finds `lair`. The name inside `den`'s comment is part of a
  string, and the rename leaves the string as it was. A text search finds that name, and
  it also matches every other use of the word. **match the siblings**
  ([Siblings and intersections](siblings.md)) reads a type's `seeAlso` and `termsRelated`
  partners as the siblings to compare it with, which it can do only when the partners
  are stated.

**Why not the other ways.** A "see also X" sentence inside a comment is invisible to every
query, and the term it names has no way to know it is referenced. A rename leaves such a
sentence naming a term the KB no longer has, as `den`'s comment shows.

**Audit.** For each term name inside a new comment string, decide whether it is part of
the meaning or a pointer. Move each pointer into `seeAlso` or `termsRelated`.

## Example annotations

**Practice.** Annotate a term with examples beside its comment. Use the quoted form,
`(positiveExample term (Quote S))` or `negativeExample`, when the example is a sentence the
KB can state and the KB is meant to prove or not prove it. Use the string form,
`positiveExampleComment`, `negativeExampleComment` or `borderlineExampleComment`, for an
example the KB cannot state or does not prove. Draw the negative examples from the
near-misses ([The differentia](differentia.md)).

**Example.** organism.txt quotes its species examples, and abstract.txt describes its
mechanism examples in strings because no individual for them is in the KB:

```clojure
(positiveExample folk_species (Quote (folk_species cat)))
(positiveExampleComment mechanism "the hind-leg gears of a juvenile Issus planthopper")
(negativeExampleComment mechanism "a cloned sheep")
```

**What the engine concludes.** The session states a quoted positive and a quoted
negative example of `hollow`, and reads each example's sentence back with `ask?`, as
`curation_test` does. The change retracts the fact that made the positive example
provable.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxCom CxWell) 'CxUniverse)
(v/assert kb '(unary_predicate burrow) 'CxCom)
(v/assert kb '(genl burrow hollow) 'CxCom {:strength :monotonic})
(v/assert kb '(burrow Den1) 'CxCom)
(v/assert kb '(positiveExample hollow (Quote (hollow Den1))) 'CxCom)
(v/assert kb '(negativeExample hollow (Quote (hollow Fist1))) 'CxCom)
(defn examples []
  (for [kind '[positiveExample negativeExample]
        {q '?q} (v/ask kb (list kind 'hollow '?q) 'CxCom)]
    [kind (second q) (v/ask? kb (second q) 'CxCom)]))
(examples)
;=> ([positiveExample (hollow Den1) true] [negativeExample (hollow Fist1) false])

;; the fact the positive example rests on is retracted
(v/retract! kb (v/handle-of kb '(burrow Den1) 'CxCom))
(examples)
;=> ([positiveExample (hollow Den1) false] [negativeExample (hollow Fist1) false])
```

**Why.**

- *Logical.* Examples test a definition and do not establish it: a finite list cannot show
  that a property is necessary or sufficient. A negative example drawn from a near-miss is
  the case that tests whether the definition excludes what it should.
- *Engine.* A quoted example carries an obligation that a test holds.
  `curation_test` asks each shipped `positiveExample`'s sentence in the context the example
  is stated in and requires it to be provable there, and requires a `negativeExample`'s
  sentence not to be provable (unknown is enough). The example names no sentex, so
  retracting `(burrow Den1)` leaves the example stored while its sentence stops being
  provable, and the test turns red. The string forms are documentation only: nothing in
  the engine reads them and no test checks their text against the KB.
- *Maintenance.* A quoted example fails when the KB drifts away from it, so it is a
  regression test written in the vocabulary itself. A string example records a decided
  case for the next reviewer.

**Why not the other ways.** Examples kept only inside the comment prose cannot be listed
by a query, and a quoted sentence is better than a string wherever the KB can state it,
because the test reads it.

**Audit.** Each new type has positive examples, including a hard case, and negative
examples from its near-misses. Each quoted example passes `curation_test`'s
`the-shipped-examples-hold-as-stated` once the change lands.
