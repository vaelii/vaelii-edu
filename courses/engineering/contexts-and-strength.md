# Contexts and strength

- **Covers:** the theory's one edge; the branch below the real world; the strength of
  each sentence; the separation a fiction breaks; a default for an unmarked copy, and
  the contexts it reaches.
- **Not here:** writing a rule and choosing its direction → [Rules](../../textbook/rules.md);
  excepting a sentence in one context → [Contexts](../../textbook/contexts.md#except); two
  defaults that clash → [Dilemmas and choices](../../textbook/dilemmas.md).
- **Assumes:** [Relations, events and functions](relations-events-functions.md).

Units 1 to 5 placed CxLibrary below CxWell and CxTra, and CxDover below CxLibrary, so
every session could read the shipped middle theories from either context. This unit
decides the edges the theory keeps, the strength of each sentence it has stated, and where
its first default goes.

## Readings

- [Contexts](../../textbook/contexts.md)
- [Strength](../../textbook/strength.md)
- [Default or enumerate](../../textbook/default-or-enumerate.md)

## The project step

### The theory's context

**Adding a context of your own** wires a theory with one edge, `(genlCx CxWell CxMy)`,
and adds an edge to a shipped theory only when the vocabulary builds on that theory's
terms. The theory's terms build on CxTra's `conceptual_work`, `carries` and
`digital_artifact`, so the edge to CxTra stays. Every other shipped term it names is in an
upper file, which every context sees: `made` and `mechanism` in abstract.txt, `person` in
organism.txt, `owns` in society.txt, `may` in life.txt. The theory builds on no middle
theory CxWell sees, so the edge from CxLibrary to CxWell goes.

The practice's one edge, `(genlCx CxWell CxLibrary)`, would put CxTra in the ancestor set
of every context below CxWell. CxTra.txt's header says "CxWell does not see it, so the
everyday contexts below CxWell read none of this vocabulary. A context opts in by placing
itself under CxTra." A theory built on CxTra follows CxTra's pattern: CxWell does not see
CxLibrary, and each branch opts in with an edge of its own. The chapter's maintenance
reason covers the choice: "A narrow extension placed under its base theory reaches only
the contexts that opt in".

```clojure composed
;; CxLibrary builds on CxTra's conceptual_work, carries and digital_artifact, and on
;; upper terms every context sees. CxWell does not see CxLibrary, which would carry CxTra
;; into every everyday context: a branch opts in with its own edge.
(genlCx CxLibrary CxTra)
```

### The branch's context

CxDover holds the facts of a real branch, so it goes below CxRealWorld, which sits below
CxWell (**The real world and fiction**). Through CxRealWorld the branch reads the middle
theories and every claim restated of the real world. It opts into the theory with a
second edge. Both edges are in the branch's own file, as the chapter's audit asks, together
with the context's comment, which unit 2 states in CxUniverse:

```clojure composed
;; CxDover.txt: the Dover branch's individuals and facts
(genlCx CxDover CxRealWorld)
(genlCx CxDover CxLibrary)
(ist CxUniverse (comment CxDover "The individuals and facts of the lending library's branch in the town of Dover: its copies, members, staff and loans."))
```

The session states the theory with its one edge and reads it from three contexts: an
everyday context of another author, the branch, and the theory itself. It then states the
practice's edge from CxWell for one read and retracts it.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(v/assert kb '(unary_predicate book-work) 'CxLibrary)
(v/assert kb '(genl book-work conceptual_work) 'CxLibrary {:strength :monotonic})
(v/assert kb '(genlCx CxKennel CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxRealWorld) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(def theory-edges '[(genl book-work conceptual_work) (genl conceptual_work information)])

;; the everyday context reads neither the theory nor CxTra; the branch reads both
(map #(v/ask? kb % 'CxKennel) theory-edges)                       ;=> (false false)
(v/assert kb '(book-work MobyDick) 'CxDover)
(v/assert kb '(human Ann) 'CxDover)
(map #(v/ask? kb % 'CxDover) '[(information MobyDick) (mortal Ann)])  ;=> (true true)

;; the theory sees CxTra and the upper files, and no middle theory of CxWell's
(map #(v/sees? kb 'CxLibrary %) '[CxTra CxWell CxRealWorld])      ;=> (true false false)
(map #(v/sees? kb 'CxDover %) '[CxRealWorld CxWell CxLibrary CxTra]) ;=> (true true true true)

;; the practice's edge carries the theory and CxTra into every everyday context
(def above (v/assert kb '(genlCx CxWell CxLibrary) 'CxLibrary))
(map #(v/ask? kb % 'CxKennel) theory-edges)                       ;=> (true true)
(v/retract! kb above)
(map #(v/ask? kb % 'CxKennel) theory-edges)                       ;=> (false false)
```

`(mortal Ann)` reaches the branch from CxBiology through CxRealWorld and CxWell, a middle
theory the library theory does not see.

### The strength of each sentence

**Known-true or typical** states a sentence `:monotonic` when it is true of every case the
KB will ever hold. The theory's `set/monotonic` sentences are of that kind:

| Sentences | Why no case breaks them |
|---|---|
| the rigidity marks and `genl` edges | each type's comment fixes them: a copy is made by the meaning of `book-copy` |
| the relation kinds and `functional` marks | each relation's comment fixes them, and a value that changes goes in a time slice |
| the separations, the cover and the overlap | unit 4 named the close cases for each pair |

The declarations of a term's signature have no wrapper, as none of the 839 `arg`
sentences in the shipped files has one. `arg` is in **the forced-monotonic set**, so no
nogood defeats a declaration at either strength. The written strength still caps what is
derived from the declaration. `(arg inCollectionOf 2 organization)` concludes that the
library of each listing is an organization. A `:default` declaration makes that
conclusion `:default` however strong the listing is, so a known-true denial defeats it.
Every library in a listing is an organization by the meaning of `inCollectionOf`, so the
denial is the error. The theory therefore wraps each signature declaration
`set/monotonic`: the arity marks, the argument and result declarations, the function
classes and the correspondence.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(v/assert kb '(instance_relation_predicate inCollectionOf) 'CxLibrary {:strength :monotonic})
(v/assert kb '(arg inCollectionOf 2 organization) 'CxLibrary)
(v/assert kb '(inCollectionOf Copy1 DoverLibrary) 'CxDover {:strength :monotonic})
(defn class-of [s] (v/defeat-class kb (v/handle-of kb s 'CxDover)))
(class-of '(organization DoverLibrary))                           ;=> :default

;; a known-true denial defeats the conclusion, and neither report lists the clash
(v/assert kb '(not (organization DoverLibrary)) 'CxDover {:strength :monotonic})
(:reason (v/why-not kb '(organization DoverLibrary) 'CxDover))    ;=> :defeated
[(v/contradictions kb) (v/conflicts kb)]                          ;=> [[] []]

;; one change: the declaration restated known-true
(v/assert kb '(arg inCollectionOf 2 organization) 'CxLibrary {:strength :monotonic})
(class-of '(organization DoverLibrary))                           ;=> :monotonic
(map :sentence (v/conflicts kb))
;=> ((contradicts (organization DoverLibrary) (not (organization DoverLibrary))))
```

The re-assert keeps the stronger strength, so the declaration reads `:monotonic`. The
denial then meets a known-true conclusion, and `conflicts` lists the hard clash for an
author to fix.

The sentences left with no wrapper are records about terms: the comments and examples,
the `termsRelated` and `seeAlso` links, the acknowledgment, the `predAllSpecified`
requirement and the denial of `functional` on `loanedCopyOf`. The theory states no
contrary of any of them. A `genlCx` edge confers `:monotonic` at any strength.

The pair unit 4 left open, `book-copy` and `person`, meets the **catbus principle**. In
the film *The Pagemaster*, a boy is helped through a library by three talking library
books, Adventure, Fantasy and Horror. They are copies with social agency, and one existing
work is enough. The theory states the separation at the default strength, restates it
known-true in CxRealWorld, and leaves the denial to the fiction's context:

```clojure composed
;; The talking library books of the film The Pagemaster are copies with social agency,
;; so the separation is a default a fiction may deny. The real world restates it.
(disjoint book-copy person)
(ist CxRealWorld (set/monotonic (disjoint book-copy person)))
```

A context for the film sits beside CxRealWorld below CxWell, and opts into the library
theory, since the film is set in a library.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(v/assert kb '(unary_predicate book-copy) 'CxLibrary)
(v/assert kb '(genl book-copy made) 'CxLibrary {:strength :monotonic})
(v/assert kb '(disjoint book-copy person) 'CxLibrary)
(v/assert kb '(disjoint book-copy person) 'CxRealWorld {:strength :monotonic})
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(doseq [cx '[CxWell CxLibrary]] (v/assert kb (list 'genlCx 'CxPagemaster cx) 'CxUniverse))

;; the film denies the separation and holds a copy that is a person
(v/assert kb '(not (disjoint book-copy person)) 'CxPagemaster {:strength :monotonic})
(v/assert kb '(book-copy Adventure) 'CxPagemaster {:strength :monotonic})
(v/assert kb '(person Adventure) 'CxPagemaster {:strength :monotonic})
(map #(v/ask? kb % 'CxPagemaster) '[(book-copy Adventure) (person Adventure) (disjoint book-copy person)])
;=> (true true false)
[(v/contradictions kb) (v/conflicts kb)]                          ;=> [[] []]
(let [r (first (v/conflicts kb {:defeats? true}))] [(:sentence (:loser r)) (:placed-in r)])
;=> [(disjoint book-copy person) [CxPagemaster]]

;; the branch reads the real-world copy: a known-true copy defeats a person entry
(v/assert kb '(book-copy Copy9) 'CxDover {:strength :monotonic})
(v/assert kb '(person Copy9) 'CxDover)
(:reason (v/why-not kb '(person Copy9) 'CxDover))                 ;=> :defeated
```

### A default for an unmarked copy

The catalogue marks most copies, and a copy newly catalogued may have no mark yet.
**default or enumerate** asks three questions of a copy no mark names. A copy the branch
acquires tomorrow should circulate, a hypothesized copy should, and a copy in a story's
library should. Three answers of yes fit a default with a stated exception better than a
list of marks, so the theory states that a collection copy circulates unless the
catalogue marks it reference. The rule has the form of CxNormalPhysicalConditions' metal
default, and [Exceptions](../../textbook/exceptions.md) gives the reasons for the form.

**A default and the readers it reaches** places the default in the context whose readers
the questions were about. The third answer includes a story's library, so the default goes
in CxLibrary, which every branch and every fiction that opts in reads.

```clojure composed
;; A default rather than a mark per copy: a copy newly catalogued, hypothesized or in a
;; story's library circulates unless the catalogue marks it reference.
(exceptWhen (reference_copy ?c)
  (set/defaultRule (set/forwardRule (implies (and (collection_copy ?c)) (circulating_copy ?c)))))
```

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(v/assert kb '(genlCx CxKennel CxWell) 'CxUniverse)
(doseq [t '[collection_copy reference_copy circulating_copy]]
  (v/assert kb (list 'unary_predicate t) 'CxLibrary)
  (v/assert kb (list 'time_varying_relation t) 'CxLibrary {:strength :monotonic}))
(v/assert kb '(covering collection_copy reference_copy circulating_copy) 'CxLibrary
          {:strength :monotonic})
(v/assert kb '(exceptWhen (reference_copy ?c)
                (set/defaultRule (set/forwardRule
                  (implies (and (collection_copy ?c)) (circulating_copy ?c)))))
          'CxLibrary)

;; an unmarked copy circulates, and a reference copy is the exception
(v/assert kb '(collection_copy New1) 'CxDover)
(v/assert kb '(reference_copy Atlas1) 'CxDover)
(map #(v/ask? kb (list 'circulating_copy %) 'CxDover) '[New1 Atlas1])   ;=> (true false)
(select-keys (v/why-not kb '(circulating_copy Atlas1) 'CxDover) [:reason :exception])
;=> {:reason :excepted, :exception (reference_copy Atlas1)}

;; a context that does not opt into the theory reads no default
(v/assert kb '(collection_copy New3) 'CxKennel)
(v/ask? kb '(circulating_copy New3) 'CxKennel)                    ;=> false
```

## Exercises

### On paper

**6.1.** A colleague wires the theory with the practice's edge,
`(genlCx CxWell CxLibrary)`, beside `(genlCx CxLibrary CxTra)`. Name what changes for a
kennel context below CxWell, and for the branch.

**6.2.** In *Harry Potter and the Prisoner of Azkaban*, the copies of *The Monster Book of
Monsters* bite, and a reader strokes one to calm it before opening it. Decide whether the
novel changes the strength of `(disjoint book-copy biological)` under the **catbus
principle**.

**6.3.** The branch keeps twelve copies behind the desk, and the librarian lists them.
Decide whether the twelve are a list of facts or a default, with the three questions of
**default or enumerate**.

**6.4.** A children's story is set in the Dover branch, with its staff and its copies.
Place the story's context: name the contexts it sees, and the one it must not see.

### At the REPL

**6.5.** Write a session that places the film's context below CxRealWorld as well, and
reads the reports.

**6.6.** Write a session that states the circulation default in CxDover instead of
CxLibrary, and reads an unmarked copy in CxDover and in the film's context.
