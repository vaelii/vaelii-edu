# Belief, separations and overlaps

- **Covers:** the edge that makes a miscatalogued e-book a clash, and its three
  verdicts; the separations of `book-copy` from `made`'s other kinds; the statuses as a
  cover; a copy that is also a container; the pair left undecided.
- **Not here:** the strength a fiction would need a separation written at →
  [Strength](../../textbook/strength.md#catbus-principle); deciding a dilemma by a choice →
  [Dilemmas and choices](../../textbook/dilemmas.md); the status a copy has at one time →
  [Time](../../textbook/time.md#time-from-the-slice).
- **Assumes:** [Placing types](placing-types.md).

Unit 3 placed each sense below its tightest parent and minted two copy statuses. Exercise
2.5 found that an e-book catalogued as a `book-copy` clashes with nothing. This unit states
the knowledge that makes such a mistake a clash, reads the three verdicts strength gives
it, and decides which of `made`'s other kinds a copy shares members with.

## Readings

- [Belief and defeat](../../textbook/belief-and-defeat.md)
- [Disjointness](../../textbook/disjointness.md)
- [Covers and partitions](../../textbook/covers.md)
- [Overlap](../../textbook/overlap.md)
- [Unknown pairs](../../textbook/unknowns.md)

## The project step

### The edge to tangible

**classify before you constrain** walks both types up before a separation is written.
`book-copy` reaches `tangible` through `made`, and `digital_artifact` reaches `intangible`
through `information`, so the e-book needs no new `disjoint`. abstract.txt states the edge
from `made` to `tangible` only through a partition, at the default strength:

```clojure
;; Every tangible is made or natural, and no tangible is both.  The partition installs
;; the genl edges from made and from natural to tangible, so neither edge is stated.  A
;; tangible denied made is concluded natural.  The partition is a default: a beaver's dam
;; is listed under made, and a context that classes it natural excepts the partition.
(partition tangible made natural)
```

A separation undercuts a default edge, and the KB reports nothing
([What a separation commits the KB to](../../textbook/disjointness.md#what-a-separation-commits-the-kb-to)
shows the same reading with a mascot). abstract.txt states `mechanism`'s edge directly,
because nothing derives it at the strength it holds:

```clojure
(set/monotonic (genl mechanism tangible))
```

A copy is tangible in every context, so the theory states its edge `:monotonic`. The edge
is derivable at the default strength, so **state it once** applies, and its implementation
exception covers the stated edge: the engine needs the edge at a strength the derivation
does not give. The record names the exception.

```clojure composed
;; abstract.txt's (partition tangible made natural) is a default, so a separation from an
;; intangible type undercuts made's edge to tangible. A copy is tangible in every context.
(set/monotonic (genl book-copy tangible))
(acknowledgedFinding :derivable-stated-edge (Quote (genl book-copy tangible)) "made reaches tangible through a default partition, and a book-copy is tangible in every context")
```

The session catalogues the e-book before and after the edge. It then reads the three
verdicts on the clash, one copy for each pair of strengths: a monotonic licence record
against a default catalogue entry, and two monotonic records.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(unary_predicate book-copy) 'CxLibrary)
(v/assert kb '(time_invariant_relation book-copy) 'CxLibrary {:strength :monotonic})
(v/assert kb '(genl book-copy made) 'CxLibrary {:strength :monotonic})

;; an e-book file stated a copy: the separation undercuts the default edge
(v/assert kb '(book-copy Ebook1) 'CxDover)
(v/assert kb '(digital_artifact Ebook1) 'CxDover)
[(v/ask? kb '(tangible Ebook1) 'CxDover) (v/contradictions kb 'CxDover)]   ;=> [false []]

;; the edge stated at the strength the theory knows: a dilemma
(v/assert kb '(genl book-copy tangible) 'CxLibrary {:strength :monotonic})
(map :sentence (v/contradictions kb 'CxDover))
;=> ((contradicts (book-copy Ebook1) (digital_artifact Ebook1)))

;; the finding the edge raises, before and after its record
(defn stated-edges []
  (->> (v/kb-integrity kb #{} 'CxLibrary {:categories #{:derivable-stated-edge}})
       :derivable-stated-edge
       (filter #(= 'CxLibrary (:context (:stated %))))
       (map (juxt (comp :sentence :stated) :path :acknowledged))))
(stated-edges)          ;=> ([(genl book-copy tangible) [book-copy made tangible] nil])
(v/assert kb '(acknowledgedFinding :derivable-stated-edge (Quote (genl book-copy tangible))
                                   "made reaches tangible through a default partition")
          'CxLibrary)
(map last (stated-edges))       ;=> ("made reaches tangible through a default partition")

;; defeat: a monotonic licence record against a default catalogue entry
(v/assert kb '(book-copy Ebook2) 'CxDover)
(v/assert kb '(digital_artifact Ebook2) 'CxDover {:strength :monotonic})
(:reason (v/why-not kb '(book-copy Ebook2) 'CxDover))   ;=> :defeated
(->> (v/conflicts kb {:defeats? true})
     (filter #(= :defeat (:verdict %)))
     (map (fn [r] [(:placed-in r) (:sentence (:loser r)) (map :sentence (:winners r))])))
;=> ([[CxDover] (book-copy Ebook2) ((digital_artifact Ebook2))])

;; hard clash: two monotonic records
(v/assert kb '(book-copy Ebook3) 'CxDover {:strength :monotonic})
(v/assert kb '(digital_artifact Ebook3) 'CxDover {:strength :monotonic})
(map (juxt :sentence :defeat-class) (:sides (first (v/conflicts kb))))
;=> ([(book-copy Ebook3) :monotonic] [(digital_artifact Ebook3) :monotonic])
```

Ebook1 stays a dilemma, and **A dilemma left standing** asks what decides it: the
catalogue entry and the file record are both defaults, and the theory holds no knowledge
that ranks one. The branch decides it with a record, as Ebook2's licence record does.
Ebook3 is a hard clash, and one of its two records is false.

### The separations of a copy

`describe` read `book-copy`'s siblings as `:missing` in unit 3. Each separation names the
kind on the other side, not the examples at hand, and **strongest form** states it at the
highest level at which it is true. Two of `made`'s specs sit below `mechanism`:

| Pair | One level up | Decision |
|---|---|---|
| `book-copy`, `machine` | `mechanism`, which abstract.txt places under `tangible` only | `(disjoint book-copy mechanism)` |
| `book-copy`, `electronic_device` | `mechanism` | the same sentence |
| `book-copy`, `clothing`, `furniture`, `vehicle` | `made`, which `book-copy` is below | one `disjoint` each |
| `book-copy`, `organism` | `biological`, "a tangible that is an organism or part of one" | `(disjoint book-copy biological)` |
| `made`, `mechanism` and `made`, `biological` | the climb on the copy's side | `:orthogonal`, so the climb stops at `book-copy` |

The Disjointness audit asks for one member of each side and why none is both. A
children's sound book has a circuit and a speaker in its cover. The book contains an
electronic device and is not one, as `electronic_device`'s comment says of an organism
with an implant. A copy bound in vellum is made of a skin that was part of an animal and
is not part of one now. A table built from glued copies is furniture whose parts are
copies, and none of the parts is a table.

`book-work` gets one separation. `conceptual_work`'s comment says a work "stays the same
work in each copy and each encoding of it", and CxTra comments `digital_artifact` as an
encoding:

```clojure
(comment digital_artifact "Information encoded as bits, apart from the storage medium that carries it.")
```

The pair is disjoint at the level of `conceptual_work`, one level above `book-work`, and
CxTra states no separation for it. The theory states the pair at that level in CxLibrary,
which every branch below it reads. The sentence belongs in CxTra, and the finding goes to
the shipped KB's maintainers.

```clojure composed
;; Each separation is stated at the highest level at which it is true. mechanism holds
;; machine and electronic_device, and biological holds organism. made overlaps both, so
;; the copy's side climbs no higher. A sound book contains an electronic device and is
;; not one, and a vellum binding was part of an animal and is not part of one now.
(set/monotonic (disjoint book-copy mechanism))
(set/monotonic (disjoint book-copy biological))
(set/monotonic (disjoint book-copy clothing))
(set/monotonic (disjoint book-copy furniture))
(set/monotonic (disjoint book-copy vehicle))
;; conceptual_work's comment says a work stays the same in each encoding of it, and a
;; digital_artifact is an encoding. CxTra states no separation for the pair.
(set/monotonic (disjoint conceptual_work digital_artifact))
```

**Unknown pairs** reads the effect of a change as the pairs it settles. The session reads
`book-copy` against `made`'s six specs and two other kinds before and after the
separations.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(doseq [[t parent] '[[book-copy made] [book-copy tangible] [book-work conceptual_work]]]
  (v/assert kb (list 'unary_predicate t) 'CxLibrary)
  (v/assert kb (list 'genl t parent) 'CxLibrary {:strength :monotonic}))
(def kinds '[clothing container electronic_device furniture machine vehicle organism person])
(defn statuses [] (map #(v/subsumption-status kb 'book-copy % 'CxLibrary) kinds))

(statuses)
;=> (:unknown :unknown :unknown :unknown :unknown :unknown :unknown :unknown)
(map #(v/subsumption-status kb 'made % 'CxLibrary) '[mechanism biological])
;=> (:orthogonal :orthogonal)

(doseq [t '[mechanism biological clothing furniture vehicle]]
  (v/assert kb (list 'disjoint 'book-copy t) 'CxLibrary {:strength :monotonic}))
(v/assert kb '(disjoint conceptual_work digital_artifact) 'CxLibrary {:strength :monotonic})
(statuses)
;=> (:disjoint :unknown :disjoint :disjoint :disjoint :disjoint :disjoint :unknown)
(v/subsumption-status kb 'book-work 'digital_artifact 'CxLibrary)   ;=> :disjoint

;; a copy catalogued as furniture is now a dilemma, and a copy is denied each kind
(v/assert kb '(book-copy Copy1) 'CxDover)
(map #(v/ask? kb (list 'not (list % 'Copy1)) 'CxDover) '[machine organism vehicle])
;=> (true true true)
```

Five sentences settle six of the eight pairs' reads to `:disjoint`. Two pairs stay
`:unknown`: `container`, which the next section decides, and `person`.

`person` is "a human, or a sentient construct, that stands in social relations", and
organism.txt's comment admits a sentient construct that is no animal. The talking library
books of the film *The Pagemaster* are copies with
social agency in the film's context, so a fiction may deny the separation. The strength of
such a separation is the subject of [Strength](../../textbook/strength.md#catbus-principle),
and unit 6 decides the pair. The theory records no decision for it here, and the pair
stays the open question **top unknowns** reports.

### The statuses cover the collection

The catalogue marks every copy in the collection reference or circulating, and **Covering,
separating or partition** asks two questions of the marks. Every collection copy holds a
mark, so the marks cover the collection. A copy the catalogue moves holds each mark in
turn, and a `disjoint` pair reads no time, so the marks do not separate it. The
spelling is `covering`. A privately owned copy holds no mark, so the whole is not
`book-copy`: the theory mints the collection copy.

**A cover states the edges it rests on**, so the cover replaces unit 3's two stated edges
from the statuses to `book-copy`. The `diachronicallyDisjoint` sentence stays beside it.

```clojure composed
(unary_predicate collection_copy)
(comment collection_copy "A book-copy that a library's catalogue lists in its collection, marked reference or marked for circulation. A copy the library withdraws and sells stops being a collection copy and stays the same copy.")
(set/monotonic (time_varying_relation collection_copy))
(positiveExampleComment collection_copy "a paperback of Moby-Dick on the branch's open shelves")
(negativeExampleComment collection_copy "a member's own copy brought to a reading group")
(set/monotonic (genl collection_copy book-copy))
;; Every collection copy holds one of the two marks, and a copy the catalogue moves holds
;; each in turn, so the marks cover the collection and do not separate it.
(set/monotonic (covering collection_copy reference_copy circulating_copy))
```

### A copy that is also a container

A book safe is a copy whose pages are cut hollow to hold valuables. The safe is a member
of `book-copy` and of `container`, and neither type subsumes the other, so **orthogonal**
applies. The note names the witness and what ends it under each kind (**what ends a
member**).

```clojure composed
;; A book safe is a copy whose pages are cut hollow to hold valuables. Gluing the hollow
;; shut ends it as a container and leaves the copy, and pulping ends it as both.
(set/monotonic (orthogonal book-copy container))
```

**An overlap is not inherited**: the declaration says nothing about `collection_copy` or
the statuses. No rule of the theory reads whether a reference copy can be a container, so
those pairs stay `:unknown`.

The session states the cover and the overlap. A collection copy denied one mark is
concluded to hold the other, and the book safe clashes with nothing.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(unary_predicate book-copy) 'CxLibrary)
(v/assert kb '(genl book-copy made) 'CxLibrary {:strength :monotonic})
(doseq [t '[collection_copy reference_copy circulating_copy]]
  (v/assert kb (list 'unary_predicate t) 'CxLibrary)
  (v/assert kb (list 'time_varying_relation t) 'CxLibrary {:strength :monotonic}))
(v/assert kb '(genl collection_copy book-copy) 'CxLibrary {:strength :monotonic})
(v/assert kb '(covering collection_copy reference_copy circulating_copy) 'CxLibrary
          {:strength :monotonic})
(v/assert kb '(diachronicallyDisjoint reference_copy circulating_copy) 'CxLibrary
          {:strength :monotonic})

;; the cover installs the edges, and concludes the other mark
(map #(v/ask? kb (list 'genl % 'book-copy) 'CxLibrary) '[reference_copy circulating_copy])
;=> (true true)
(v/assert kb '(collection_copy Atlas1) 'CxDover)
(v/assert kb '(not (reference_copy Atlas1)) 'CxDover)
(v/ask? kb '(circulating_copy Atlas1) 'CxDover)                     ;=> true

;; the overlap, stated for the pair it names
(v/assert kb '(orthogonal book-copy container) 'CxLibrary {:strength :monotonic})
(v/assert kb '(book-copy Safe1) 'CxDover)
(v/assert kb '(container Safe1) 'CxDover)
(v/contradictions kb 'CxDover)                                      ;=> []
(map #(v/subsumption-status kb % 'container 'CxLibrary) '[book-copy collection_copy reference_copy])
;=> (:orthogonal :unknown :unknown)
```

## Exercises

### On paper

**4.1.** The catalogue records each copy's binding as hardback or paperback. Decide the
rigidity of the two types, the form of their separation, and whether either cover
spelling applies. The library's bindery rebinds worn paperbacks in hard covers.

**4.2.** A colleague replaces the `covering` and the `diachronicallyDisjoint` sentence
with `(partition collection_copy reference_copy circulating_copy)`, as one sentence in
place of two. Answer with Covers and partitions and with Copy7, which Exercise 3.5 moves
between the statuses.

**4.3.** A colleague writes `(disjoint book-copy machine)` and `(disjoint book-copy
electronic_device)` in place of the `mechanism` separation. Answer with **strongest
form**, and say what each version concludes about a `padlock` type placed directly under
`mechanism`.

**4.4.** The branch's records show Copy9 as a `book-copy` at the default strength, and a
volunteer's inventory lists it as `furniture`, also at the default strength. Read the
verdict, and say what knowledge decides it.

### At the REPL

**4.5.** Write the sentences of Ebook1 and Ebook2 into two sibling contexts below
CxLibrary, in opposite orders, and compare the reads and the reports. Then write Ebook1's
two memberships with `try-assert` in each order.

**4.6.** Write a session in which a collection copy is denied both marks, and read the
report that names the clash. Then state the catalogue's mark for the copy `:monotonic`,
and read the reports again.
