# Placing types

- **Covers:** the walk down to each sense's tightest parent; `book-copy`'s siblings; the
  copy statuses as anti-rigid types below a rigid kind, and their separation; a rigid kind
  kept out from under a status.
- **Not here:** the separations of `book-copy` from its siblings →
  [Disjointness](../../textbook/disjointness.md); a copy that is also a container →
  [Overlap](../../textbook/overlap.md); the status a copy has at a given time →
  [Time](../../textbook/time.md#time-from-the-slice).
- **Assumes:** [Minting terms](minting-terms.md).

Unit 2 placed `book-work` below `conceptual_work` and `book-copy` below `made`, the near
matches the search found. This unit walks down from each to check that no tighter parent
exists, reads the siblings `book-copy` joins, and mints the statuses the librarian's
catalogue marks a copy with.

## Readings

- [The parent](../../textbook/parent.md)
- [Siblings and intersections](../../textbook/siblings.md)
- [Identity](../../textbook/identity.md)

## The project step

### The walk down

**walk down** starts at the stated parent and reads its direct specs from the KB.
`conceptual_work` has one, `computer_program`: a program's content is instructions a
computer can execute, and a book-work is written text published as one whole, so
`book-work` stays below `conceptual_work`. `made` has six, and abstract.txt comments each:

```clojure
(comment clothing "An artifact worn on the body.")
(comment container "A made thing whose function is to hold other objects in its interior. Every container is made, and made to be hollow.")
(comment electronic_device "A mechanism built around an electronic circuit: the circuit and the parts that carry it make up the whole object. An organism with an implanted circuit contains an electronic device but is not one. Defined by how it is built, not by what it does, so it is rigid: a dead phone or an unplugged board is still one.")
(comment furniture "An artifact for use in a room.")
(comment machine "A mechanism with parts that move relative to each other, driven by an energy source. Defined by its parts, not its use, so a stopped clock is still one.")
(comment vehicle "An artifact for transporting people or goods.")
```

Each spec fails on a counterexample a reader can check: a paperback is not worn, holds no
objects in an interior, has no circuit, has no parts an energy source moves, and
transports nothing. A paperback on a bedside table is no furniture. `made` is therefore
the tightest parent (**tightest parent**), and the theory records the walk in a `;;` note
beside the edge, as the chapter's audit asks:

```clojure composed
;; The walk down from made: clothing is worn on the body, a container holds objects in
;; its interior, an electronic device is built around a circuit, furniture is for use in
;; a room, a machine has parts an energy source moves, and a vehicle transports people
;; or goods. A book-copy is none of these, so made is its tightest parent.
(set/monotonic (genl book-copy made))
```

The session reads the walk from the KB. It then states a broad parent a reader could
pick, `tangible`, and shows the separations it leaves undecided. The tightest parent
decides them through abstract.txt's `(partition tangible made natural)`, and `min-genls`
shows the broad edge restating the closure.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(v/assert kb '(unary_predicate book-copy) 'CxLibrary)
(v/assert kb '(time_invariant_relation book-copy) 'CxLibrary {:strength :monotonic})

;; the walk down from each near match
(v/direct-specs kb 'made 'CxLibrary)
;=> #{clothing container electronic_device furniture machine vehicle}
(v/direct-specs kb 'conceptual_work 'CxLibrary)             ;=> #{computer_program}

;; a broad parent leaves the separations undecided
(def broad (v/assert kb '(genl book-copy tangible) 'CxLibrary {:strength :monotonic}))
(defn statuses []
  (map #(v/subsumption-status kb 'book-copy % 'CxLibrary) '[natural formation made]))
(statuses)                                                  ;=> (:unknown :unknown :unknown)

;; the tightest parent beside it, and the broad edge dropped
(v/assert kb '(genl book-copy made) 'CxLibrary {:strength :monotonic})
[(v/direct-genls kb 'book-copy 'CxLibrary) (v/min-genls kb 'book-copy 'CxLibrary)]
;=> [#{made tangible} #{made}]
(v/retract! kb broad)
(statuses)                                                  ;=> (:disjoint :disjoint :genl)
```

### The siblings

**match the siblings** asks that a type be described in the terms its siblings use. Two
of `made`'s six specs, `machine` and `electronic_device`, are defined by construction.
The other four are defined by use: "worn", "whose function is to hold", "for use in a
room", "for transporting". `book-copy` is defined by structure, as **no teleology**
requires, so the asymmetry sits in the siblings. The chapter reads an asymmetry as a
finding or a comment. The theory cannot restate CxUniverse's premises, so the finding goes
to the shipped KB's maintainers, and the theory's note on the walk names the defining
verb of each spec.

`describe` reads each sibling's separation from `book-copy` as `:missing` until unit 4
decides them.

### The copy statuses

The librarian's catalogue marks each copy reference or circulating, and statement 9 of
unit 1 reads the mark. This unit mints the statuses as types, `reference_copy` and
`circulating_copy`. **what ends a member** decides their rigidity: a copy the catalogue
moves from the reference shelf to the open shelves stops being a reference copy and stays
the same copy. Each status is therefore anti-rigid, a `time_varying_relation`, below the
rigid kind `book-copy` ([Rigid and anti-rigid
types](../../textbook/identity.md#rigid-and-anti-rigid-types)).

A copy passes between the two statuses, so the separation between them is
`diachronicallyDisjoint`, not `disjoint`. A `disjoint` pair reads no time, so it would
make every copy the catalogue moves a clash; `diachronicallyDisjoint` places a clash only
where the two memberships' contexts' times meet. A first edition stays
one for as long as it exists, so `first_edition_copy` is rigid. The librarian's "first
editions are reference copies" cannot be a `genl` edge: a rigid kind below an anti-rigid
type is the clash Identity's [A kind may sit below a property](../../textbook/identity.md#a-kind-may-sit-below-a-property)
shows. The statement is a default about where first editions are shelved, and unit 7
writes it as a rule.

```clojure composed
(unary_predicate reference_copy)
(comment reference_copy "A book-copy that its library's catalogue marks reference. A copy the catalogue moves to the open shelves stops being a reference copy and stays the same copy.")
(set/monotonic (time_varying_relation reference_copy))
(positiveExampleComment reference_copy "the branch's one copy of a county atlas, kept at the desk")
(negativeExampleComment reference_copy "a second copy of the same atlas on the open shelves")
(set/monotonic (genl reference_copy book-copy))

(unary_predicate circulating_copy)
(comment circulating_copy "A book-copy that its library's catalogue marks for circulation. A copy out on loan, or back on the shelf, is a circulating copy until the catalogue changes its mark.")
(set/monotonic (time_varying_relation circulating_copy))
(positiveExampleComment circulating_copy "a paperback of Moby-Dick out on loan")
(set/monotonic (genl circulating_copy book-copy))
;; A copy passes between the two marks and stays the same copy. A disjoint would make
;; every copy the catalogue moves a clash, since a disjoint pair reads no time.
(set/monotonic (diachronicallyDisjoint reference_copy circulating_copy))
(termsRelated reference_copy circulating_copy)

(unary_predicate first_edition_copy)
(comment first_edition_copy "A book-copy from the first printing of the first edition of a book-work it carries. Rigid: a first edition stays one for as long as it exists, on whichever shelf the library keeps it.")
(set/monotonic (time_invariant_relation first_edition_copy))
(positiveExampleComment first_edition_copy "an 1851 copy of Moby-Dick from the first printing")
(negativeExampleComment first_edition_copy "a copy from a later printing of the first edition")
(set/monotonic (genl first_edition_copy book-copy))
```

The session places the statuses, moves one copy between them, and places the first
edition kind below a status before placing it below `book-copy`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(unary_predicate book-copy) 'CxLibrary)
(v/assert kb '(time_invariant_relation book-copy) 'CxLibrary {:strength :monotonic})
(v/assert kb '(genl book-copy made) 'CxLibrary {:strength :monotonic})
(defn rigidity [t]
  (filter #(v/ask? kb (list % t) 'CxLibrary)
          '[time_invariant_relation time_varying_relation time_agnostic_relation]))

;; a rigid parent gives its specs no rigidity kind
(doseq [t '[reference_copy circulating_copy]]
  (v/assert kb (list 'unary_predicate t) 'CxLibrary)
  (v/assert kb (list 'genl t 'book-copy) 'CxLibrary {:strength :monotonic}))
(map rigidity '[book-copy reference_copy])                  ;=> ((time_invariant_relation) ())
(doseq [t '[reference_copy circulating_copy]]
  (v/assert kb (list 'time_varying_relation t) 'CxLibrary {:strength :monotonic}))
(v/assert kb '(diachronicallyDisjoint reference_copy circulating_copy) 'CxLibrary
          {:strength :monotonic})

;; one copy, marked reference and circulating in the same context
(v/assert kb '(reference_copy Copy7) 'CxDover)
(v/assert kb '(circulating_copy Copy7) 'CxDover)
(map :sentence (v/contradictions kb 'CxDover))
;=> ((contradicts (circulating_copy Copy7) (reference_copy Copy7)))
(v/subsumption-status kb 'reference_copy 'circulating_copy 'CxDover)  ;=> :orthogonal
(try (v/try-assert kb '(circulating_copy Copy7) 'CxDover)
     (catch clojure.lang.ExceptionInfo e (select-keys (ex-data e) [:type :violation])))
;=> {:type :definitional-clash, :violation :diachronic}

;; a rigid kind below an anti-rigid status
(v/assert kb '(unary_predicate first_edition_copy) 'CxLibrary)
(v/assert kb '(time_invariant_relation first_edition_copy) 'CxLibrary {:strength :monotonic})
(def under-status
  (v/assert kb '(genl first_edition_copy reference_copy) 'CxLibrary {:strength :monotonic}))
(map :sentence (v/conflicts kb))
;=> ((contradicts (possibly_time_invariant_relation reference_copy) (time_varying_relation reference_copy))
;    (contradicts (time_invariant_relation first_edition_copy) (time_varying_relation first_edition_copy)))
(v/retract! kb under-status)
(v/assert kb '(genl first_edition_copy book-copy) 'CxLibrary {:strength :monotonic})
(v/conflicts kb)                                            ;=> []
```

`subsumption-status` reads Copy7 as a shared member of the two statuses and answers
`:orthogonal`. The two marks in one context place the pair's diachronic clash: CxDover
states no time, so the two memberships' times meet. The status a copy holds at one time
belongs in a context for that time, which unit 9 states; a mark in one slice and the other
status in a slice that shares no time places no clash.

## Exercises

### On paper

**3.1.** A colleague places `book-copy` below `container`, because "a book holds its
pages". Answer with the comment of `container` and with the relation between a copy and
its pages.

**3.2.** The library withdraws damaged copies from its collection and sells them. Mint
`withdrawn_copy`: decide its rigidity kind, its parent and its relation to the two
statuses, and write its block.

**3.3.** An author signs some copies at a reading. Decide the rigidity kind of
`signed_copy`, and say whether `first_edition_copy` could sit below it.

**3.4.** The branch's facts keep stating `(first_edition_copy X)` and `(reference_copy X)`
for the same copies. Decide whether the theory mints their intersection, citing
**factor out commonalities** and the question True and useful asks of every term.

### At the REPL

**3.5.** Write a session that states `(disjoint reference_copy circulating_copy)` in place
of the `diachronicallyDisjoint` sentence, moves Copy7 between the statuses in CxDover, and
reads `contradictions`.

**3.6.** Write a session that places your `withdrawn_copy` of Exercise 3.2, and reads its
rigidity kinds and the siblings rows `describe` answers for it.
