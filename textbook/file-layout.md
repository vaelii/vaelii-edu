# File layout

- **Covers:** where a KB file goes; its header comment; the term-centric block order; the
  strength and storage spellings; the `;;` note naming the **state it once** exception a redundant
  sentence takes.
- **Not here:** what a term's block contains → [The definitional block](definitional-block.md); the
  exceptions themselves → [The economy of statements](economy.md); which context a theory belongs in →
  [Contexts](contexts.md); the review a file change goes through →
  [The vocabulary change](vocab-pr.md).
- **Assumes:** [The economy of statements](economy.md), [The definitional block](definitional-block.md),
  [Contexts](contexts.md), [Strength](strength.md).

Parts I to VI state each sentence with `assert` in a session. Part VII adds the file a
theory is kept in and the review a change to it goes through. This chapter lays the file
out, and [The audit sequence](audit-sequence.md) checks it. [The vocabulary
change](vocab-pr.md) describes a change for review, and [Revising a theory](revising.md)
changes a theory the KB already holds.

A KB file is plain text: one s-expression per sentence, with `;;` line comments and blank
lines between them. The loader reads it with `clojure.edn`, so a file is data and runs no
code. Two directories hold the shipped files. `resources/kb/upper/` holds the upper
ontology, and every file there loads into CxUniverse. `resources/kb/middle/` holds the
theories, and each file there is one context, named by its file name.

This chapter introduces two calls. `load-text!` reads a directory of `Cx<Name>.txt` files,
or one such file, into a KB and returns a summary of what it read. `export-text!` writes a
KB's premises back out in the same format. A session that loads a file writes it to a
temporary directory it creates.

## Where a file goes

**Practice.** Put a domain's definitional vocabulary in an upper file named for the
domain, and put a theory (rules, defaults, claims about kinds) in a middle file named
`Cx<Name>.txt`, one context per file. Put your own vocabulary in a context of your own,
not in CxUniverse. Put individuals and contingent facts in a context below CxWell, never in
a shipped file.

**Example.** `CxKinship.txt` opens with the two edges that place its context:

```clojure
(genlCx CxKinship CxUniverse)
(genlCx CxWell CxKinship)
```

The first edge adds nothing to what the theory sees, since every context sees CxUniverse
([Contexts](contexts.md)). The second edge lets every context below CxWell read the
theory.

**What the engine concludes.** The session writes two author theories, one placed under
`CxWell` and one placed nowhere, and loads the directory. A data context below `CxWell`
holds a puppy. The one change loads a file named for the data context.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def dir (doto (java.io.File/createTempFile "theory" "") (.delete) (.mkdir)))
(spit (java.io.File. dir "CxPets.txt")
      "(genlCx CxPets CxUniverse)
(genlCx CxWell CxPets)
(set/monotonic (genl puppy dog))
(set/forwardRule (implies (and (puppy ?x)) (pet ?x)))")
(spit (java.io.File. dir "CxStrays.txt")
      "(genlCx CxStrays CxUniverse)
(set/forwardRule (implies (and (puppy ?x)) (stray ?x)))")
(select-keys (v/load-text! kb dir) [:contexts :sentences :files])
;=> {:contexts 2, :sentences 6, :files ["CxPets.txt" "CxStrays.txt"]}
[(v/sees? kb 'CxWell 'CxPets) (v/sees? kb 'CxWell 'CxStrays)]   ;=> [true false]

;; individuals go in a data context below CxWell
(v/assert kb '(genlCx CxHome CxWell) 'CxUniverse)
(v/assert kb '(puppy Rex) 'CxHome)
[(v/ask? kb '(dog Rex) 'CxHome) (v/ask? kb '(pet Rex) 'CxHome) (v/ask? kb '(stray Rex) 'CxHome)]
;=> [true true false]

;; one change: a file named for the data context
(def more (doto (java.io.File/createTempFile "theory" "") (.delete) (.mkdir)))
(spit (java.io.File. more "CxHome.txt") "(puppy Max)")
(select-keys (v/load-text! kb more) [:contexts :sentences :files])
;=> {:contexts 1, :sentences 1, :files ["CxHome.txt"]}
(v/ask? kb '(pet Max) 'CxHome)                          ;=> true
```

**Why.**

- *Logical.* A sentence holds in exactly one context, and a reader sees its own context
  plus that context's `genlCx` ancestor set. A file named for its context makes the
  context of every sentence in it a fact a reader can see from the file name.
- *Engine.* `load-text!` reads each file into the context its name gives, so
  `CxHome.txt` adds Max to `CxHome`. `CxHome` reads the `CxPets` rule through `CxWell`
  and does not see `CxStrays` ([Contexts](contexts.md#the-shipped-topology)).
- *Engine.* The loader discovers every `.txt` file in each layer on the classpath, so a new
  file needs no code change. Sync (`vaelii.host.sync/sync!`) reads no context of the
  author's own ([Contexts](contexts.md#adding-a-context-of-your-own)), so the content of
  the author's files stays.
- *Maintenance.* A theory in its own file can be opted into by one context and left out of
  another ([Contexts](contexts.md#the-shipped-topology)).

**Why not the other ways.** Appending a theory to an upper file puts its rules in
CxUniverse, where every context reads them and none can opt out. The session states the
stray rule in CxUniverse and reads it from a context below `CxWell` and from a context
placed under nothing:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(set/forwardRule (implies (and (puppy ?x)) (stray ?x))) 'CxUniverse)
(v/assert kb '(genlCx CxHome CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxMars CxUniverse) 'CxUniverse)
(v/assert kb '(puppy Rex) 'CxHome)
(v/assert kb '(puppy Rover) 'CxMars)
[(v/ask? kb '(stray Rex) 'CxHome) (v/ask? kb '(stray Rover) 'CxMars)]   ;=> [true true]
```

Writing contingent facts into a shipped file makes the shipped schema assert things about
particular individuals, which every KB built from the schema then holds.

**Audit.** For each new file, confirm the layer from its content: definitional
vocabulary in `upper/`, a theory in `middle/` with its `genlCx` edges in the file. Run
`git grep -n '^(genlCx' resources/kb/middle/<file>` and check each edge names the file's
own context.

## The header comment

**Practice.** Open every file with a `;;` block that names the file and says what it
holds. The block also says where the file loads: into CxUniverse for an upper file, or, for
a middle file, which contexts the theory sees and which see it. Where the file makes a
choice a reader would not expect, the header states the choice and its reason.

**Example.** `CxNormalPhysicalConditions.txt` opens:

```clojure
;; CxNormalPhysicalConditions — the states of matter of stuff at ordinary room temperature
;; and pressure, in the real world. Sees CxRealWorld, so it inherits the whole shared
;; ontology and excludes every fiction. CxWell does not see it, so the everyday contexts
;; below CxWell assume no temperature and serve a story set on Mars as well as one set in
;; a kitchen. A context opts in by placing itself under this one, and a context under
;; both CxWell and this one reads the everyday theories at room temperature.
```

**What the engine concludes.** The session loads a theory file that opens with a header,
and then exports the theory's context to a second temporary directory.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def dir (doto (java.io.File/createTempFile "theory" "") (.delete) (.mkdir)))
(spit (java.io.File. dir "CxPets.txt")
      ";; CxPets — the household animals. Sees CxUniverse only; CxWell sees it,
;; so every everyday context reads which animals are pets.
(genlCx CxPets CxUniverse)
(genlCx CxWell CxPets)
(set/monotonic (genl puppy dog))
(set/forwardRule (implies (and (puppy ?x)) (pet ?x)))")
(:sentences (v/load-text! kb dir))                      ;=> 4

(def out (doto (java.io.File/createTempFile "export" "") (.delete)))
(:sentences (v/export-text! kb out {:context 'CxPets}))  ;=> 2
(first (line-seq (clojure.java.io/reader (java.io.File. out "CxPets.txt"))))
;=> ";; CxPets — a vaelii text KB: one sentence per form, and the file name"
(clojure.edn/read-string (str "[" (slurp (java.io.File. out "CxPets.txt")) "]"))
;=> [(set/forwardRule (implies (puppy ?x) (pet ?x))) (set/monotonic (genl puppy dog))]
```

**Why.**

- *Engine.* The loader reads `;;` lines as comments, so the four sentences are the whole of
  what the file adds to the KB. An export writes a generic header of its own, and the
  author's header survives only in the source file.
- *Engine.* The export of `CxPets` holds two sentences. The two `genlCx` edges are stored
  in CxUniverse ([Contexts](contexts.md#adding-a-context-of-your-own)), so the topology is
  not in the exported file. The header is the one place in the theory's own file that
  states the topology.
- *Review.* The context topology of a middle file decides what every rule in it can
  reach. A reviewer who reads the topology first reads each rule with the right ancestor
  set in mind. A header that states the file's scope also tells the next author whether a
  new term belongs in the file.

**Why not the other ways.** A file with no header leaves the reviewer to reconstruct the
context's position from its `genlCx` sentences, and leaves the reason for an opt-in
position (such as CxNormalPhysicalConditions sitting outside CxWell) unstated anywhere.

**Audit.** Each file's first lines name the file, its content and its context position.
Read `head -8` of every changed file.

## Term-centric blocks

**Practice.** Group every sentence about one term into one block: its `comment`, its
example comments, its metatype or arity class, its `genl` edges, each `arg`, its
separations and overlaps, its relation properties, and its cross-references. Order the
blocks by term in natural sort order, or by topic under `;; ----` headings as `CxTra.txt`
does. In a middle file, put the `genlCx` edges first.

**Example.** `life.txt` holds `motherOf`'s block together:

```clojure
(comment motherOf
         "(motherOf ?child ?mother) means ?mother is a mother of ?child, genetically or by choice. The child is the first argument. One child may have more than one mother.")
(set/monotonic (instance_relation_predicate motherOf))
(arg motherOf 1 causal)
(arg motherOf 2 causal)
(unqualified_kinship_predicate motherOf)
;; Not functional: a child can have more than one mother, and more than one genetic
;; mother.
(not (functional motherOf))
```

**What the engine concludes.** The session writes a story and a dream inside it. The
dream's file lists its `except` above the edge that places the dream, and the loader reads
the dream's file before the story's. The one change loads a file whose `except` names a
sentence no file states.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def dir (doto (java.io.File/createTempFile "theory" "") (.delete) (.mkdir)))
(spit (java.io.File. dir "CxStory.txt")
      "(genlCx CxStory CxWell)
(dog Rex)
(cat Tom)")
(spit (java.io.File. dir "CxDream.txt")
      "(except (ist CxStory (dog Rex)))
(genlCx CxDream CxStory)")
(select-keys (v/load-text! kb dir) [:contexts :sentences :files])
;=> {:contexts 2, :sentences 5, :files ["CxDream.txt" "CxStory.txt"]}
[(v/ask? kb '(dog Rex) 'CxStory) (v/ask? kb '(dog Rex) 'CxDream) (v/ask? kb '(cat Tom) 'CxDream)]
;=> [true false true]

;; one change: an except whose sentence no file states
(def bad (doto (java.io.File/createTempFile "theory" "") (.delete) (.mkdir)))
(spit (java.io.File. bad "CxNightmare.txt")
      "(genlCx CxNightmare CxStory)
(except (ist CxStory (dog Max)))")
(try (v/load-text! kb bad) (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :unresolved-reference
(v/sees? kb 'CxNightmare 'CxStory)                      ;=> true
```

**Why.**

- *Engine.* The loader is order-insensitive. It moves every `genlCx` sentence to the
  front, and every declaration of a reference position after them. A sentence refused
  because content further down the list has not arrived yet is retried, and retry rounds
  run while each round makes progress. The `except` is refused until `(dog Rex)` is
  stored, and the second round stores it.
- *Engine.* A sentence still refused when a round stores nothing more is asserted once
  more without the catch, and `load-text!` throws its refusal. The sentences stored before
  the refusal stay, so the nightmare's edge is in the KB after the throw.
- *Engine.* A firing with no placement context is dropped rather than refused, so a
  retry does not recover it. A sentence asserted before the declaration that makes its
  position a reference is stored as written, and the declaration does not respell it.
  Apart from those two cases, file order changes nothing the KB believes, and a file can
  be ordered for its reader.
- *Review.* **No naked terms** asks whether a term has its whole definitional block, and
  **match the siblings** compares a term with its neighbours. With one block per term,
  each check reads one place in the file. A missing `arg` shows as a gap in a block of
  six lines.
- *Maintenance.* Removing or renaming a term edits one block, and the diff of a vocabulary
  change shows each term's block whole.

**Why not the other ways.** Grouping by sentence kind (every `genl` together, then every
`arg`) spreads one term's block over the whole file, so a term with no `arg` at one
position is visible only to a reader who collects the block by hand. Ordering by
dependency (each sentence after the sentences it rests on) is unnecessary because the
loader retries, and it scatters a term's block across the file as well.

**Audit.** For each new or changed term, `git grep -n '<term>' <file>` returns one
contiguous run of lines, apart from mentions inside other terms' blocks.

## The two strength and storage spellings

**Practice.** Write a known-true sentence as `(set/monotonic S)`. Write a sentence that
is stored and never believed as `(set/inert S)`. Leave a default sentence bare.

**Example.** `CxRealWorld.txt` restates a separation at the monotonic strength:

```clojure
(set/monotonic (disjoint animal vehicle))
```

**What the engine concludes.** The session loads a file holding each spelling, an inert
sentence and an inert rule, and exports the context back. The one change states a
known-true denial of the bare sentence.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def dir (doto (java.io.File/createTempFile "theory" "") (.delete) (.mkdir)))
(spit (java.io.File. dir "CxKennel.txt")
      "(genlCx CxKennel CxWell)
(set/monotonic (genl puppy dog))
(puppy Rex)
(set/inert (cat Rex))
(set/inertRule (implies (and (puppy ?x)) (pet ?x)))")
(:sentences (v/load-text! kb dir))                      ;=> 5
(defn class-of [s] (v/defeat-class kb (v/handle-of kb s 'CxKennel)))
[(class-of '(genl puppy dog)) (class-of '(puppy Rex))]  ;=> [:monotonic :default]

;; the inert sentence is stored and not believed; the inert rule concludes nothing
(v/ask? kb '(cat Rex) 'CxKennel)                        ;=> false
(select-keys (v/why-not kb '(cat Rex) 'CxKennel) [:believed? :reason :premise?])
;=> {:believed? false, :reason :unsupported, :premise? false}
(v/ask? kb '(pet Rex) 'CxKennel)                        ;=> false

;; an export writes each spelling back
(def out (doto (java.io.File/createTempFile "export" "") (.delete)))
(:sentences (v/export-text! kb out {:context 'CxKennel}))  ;=> 4
(clojure.edn/read-string (str "[" (slurp (java.io.File. out "CxKennel.txt")) "]"))
;=> [(puppy Rex) (set/inert (cat Rex)) (set/inertRule (implies (puppy ?x) (pet ?x)))
;    (set/monotonic (genl puppy dog))]

;; one change: a known-true denial of the bare sentence
(v/assert kb '(not (puppy Rex)) 'CxKennel {:strength :monotonic})
(v/ask? kb '(puppy Rex) 'CxKennel)                      ;=> false
```

**Why.**

- *Engine.* The two wrappers are the text format's spelling of the assert options.
  `(set/monotonic S)` asserts `S` with `{:strength :monotonic}`, and `(set/inert S)` stores
  `S` through `assert-inert`. The format has no other place to write an option, so the
  wrapper is how a file states the strength the [Strength](strength.md) chapter asks for.
- *Engine.* `export-text!` writes each premise's strength and each inert sentex in the
  same spelling, so a file round-trips through a KB with its strengths.
- *Engine.* A bare sentence is `:default`, and the known-true denial defeats it
  ([Belief and defeat](belief-and-defeat.md#three-verdicts)).

**Why not the other ways.** Leaving a known-true sentence bare stores it at `:default`,
and the session shows a known-true contrary defeating it. `set/inert` and `set/inertRule`
are different things. `set/inertRule` stores a believed rule that never fires, so
`(pet Rex)` has no support. `(set/inert S)` stores a sentex nothing believes.

**Audit.** For every bare sentence in a changed block, decide its strength by
[Strength](strength.md); a definitional sentence that no fiction contradicts carries
`set/monotonic`.

## A note that names the exception

*The file-level form of **state it once***

**Practice.** When a block states a sentence that follows from others the KB holds, put a
`;;` note on the line above it. The note names which **state it once** exception applies,
implementation or documentation, and gives the reason in one sentence. When the note
records a limit of how the engine carries out a term's meaning, state it as an
`implementationNote` fact in the term's block instead of a `;;` line.

**Example.** `kinship.txt` states the edges between the genetic and chosen readings of the
parent relations, and its note says why the sentences exist. Each edge restates an edge
between the unqualified predicates for two readings of one qualification, since
qualification keeps argument order. A rule that read one edge and concluded another would
be refused as unstratified, so nothing derives them:

```clojure
;; Qualification preserves argument order as well as the common hierarchy.  The inverse
;; and genlInverse edges between readings are stated: genlInverse is forced only between
;; predicates, so a rule that reads one and concludes another is unstratified.
(inverse (GeneticKinFn parentOf) (GeneticKinFn childOf))
(inverse (ChosenKinFn parentOf) (ChosenKinFn childOf))
(genlInverse (GeneticKinFn motherOf) (GeneticKinFn parentOf))
(genlInverse (GeneticKinFn fatherOf) (GeneticKinFn parentOf))
(genlInverse (ChosenKinFn motherOf) (ChosenKinFn parentOf))
(genlInverse (ChosenKinFn fatherOf) (ChosenKinFn parentOf))
```

An implementation limit stated as a fact, from `abstract.txt`:

```clojure
(implementationNote subSituationOf "No rule concludes the temporal containment of a part in its whole. The upper ontology has no relation for one time falling within another that covers an intermittent time.")
```

**What the engine concludes.** The session loads a theory that states a puppy's edge to
`animal` beside its edge to `dog`, with a documentation note above it and an
`implementationNote` in the block. It runs the `:derivable-stated-edge` category and keeps
the findings in the theory's own context. The one change retracts the
`implementationNote`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def dir (doto (java.io.File/createTempFile "theory" "") (.delete) (.mkdir)))
(spit (java.io.File. dir "CxPets.txt")
      "(genlCx CxPets CxUniverse)
(genlCx CxWell CxPets)
(set/monotonic (genl puppy dog))
;; documentation: the edge to animal is stated for the reader of this block.
(set/monotonic (genl puppy animal))
(implementationNote puppy \"No rule concludes a puppy's age.\")")
(:sentences (v/load-text! kb dir))                      ;=> 5

(defn own-findings []
  (->> (v/kb-integrity kb #{'puppy} 'CxPets {:categories #{:derivable-stated-edge}})
       :derivable-stated-edge
       (filter #(= 'CxPets (:context (:stated %))))
       (map (juxt (comp :sentence :stated) :path :acknowledged))))
(own-findings)
;=> ([(genl puppy animal) [puppy dog mammal vertebrate animal] nil])
(v/ask kb '(implementationNote puppy ?n) 'CxPets)
;=> ({?n "No rule concludes a puppy's age."})

;; one change: the implementationNote retracted, and the finding unchanged
(v/retract! kb (v/handle-of kb '(implementationNote puppy "No rule concludes a puppy's age.") 'CxPets))
(v/ask kb '(implementationNote puppy ?n) 'CxPets)       ;=> ()
(own-findings)
;=> ([(genl puppy animal) [puppy dog mammal vertebrate animal] nil])
```

**Why.**

- *Logical.* A stated sentence that the KB also derives is a second source for one claim.
  When the facts it follows from change, the stated copy stays and asserts something no
  author chose. The note tells the next author that the copy is intended and which
  condition keeps it.
- *Engine.* No inference reads the `;;` note or an `implementationNote`. An
  `implementationNote` is still a sentex, so `ask` answers it and `retract!` removes it,
  and a `;;` line is neither.
- *Review.* The `:derivable-stated-edge` category reports a stated `genl` or `disjoint`
  that still holds with that statement removed, with the `:path` that derives it. The
  finding does not read the `;;` note, so a reviewer reads each finding against the note
  above the sentence. A finding with a note naming its exception is settled, and a finding
  with no note is a redundancy to drop.
- *Review.* An `acknowledgedFinding` records the reason on the finding itself
  ([The vocabulary change](vocab-pr.md#acknowledged-findings)).
- *Review.* The category reports every derivable stated edge the audit context sees,
  whatever terms the call names. The session keeps the findings whose sentence is stated
  in the theory's own context.

**Why not the other ways.** A redundant sentence with no note reads to the next reviewer
as an oversight, and dropping it may remove the one sentence an engine path reads. A note
that says the sentence is redundant without naming the exception leaves the reviewer
unable to tell whether the reason still holds after an engine change.

**Audit.** Run `kb-integrity` with `:categories #{:derivable-stated-edge}` from the
change's context, and keep the findings stated in the contexts the change writes. Every
such finding either goes, or has a `;;` note above it naming the implementation or the
documentation exception, or carries `:acknowledged`.
