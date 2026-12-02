# Belief, separations and overlaps

This deck summarises the unit [Belief, separations and overlaps](../belief-separations-and-overlaps.md).

## What the unit does

- Exercise 2.5 found that an e-book catalogued as a `book-copy` clashes with nothing.
- The unit states the knowledge that makes such a mistake a clash.
- It reads the three verdicts strength gives the clash.
- It decides which of `made`'s other kinds a copy shares members with.
- It states the copy statuses as a cover, and a copy that is also a container.

## Readings

| Chapter | What it covers |
|---|---|
| [Belief and defeat](../../../textbook/belief-and-defeat.md) | the three verdicts strength gives a clash, and a dilemma left standing |
| [Disjointness](../../../textbook/disjointness.md) | what a separation says, and the highest level at which it is stated |
| [Covers and partitions](../../../textbook/covers.md) | `covering`, `separating` and `partition`, and what the engine concludes from a cover |
| [Overlap](../../../textbook/overlap.md) | two types that overlap, stated with `orthogonal`, and why an overlap is not inherited |
| [Unknown pairs](../../../textbook/unknowns.md) | the type pairs nobody has decided, and what a change settles |

## The edge to tangible

```clojure composed
;; abstract.txt's (partition tangible made natural) is a default, so a
;; separation from an intangible type undercuts made's edge to tangible. A copy
;; is tangible in every context.
(set/monotonic (genl book-copy tangible))
```

- The edge is derivable at the default strength, and the engine needs it at a stronger one.
- An `acknowledgedFinding` sentence records the `:derivable-stated-edge` finding with that reason.

## The e-book, before and after the edge

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(defn mono [s] (v/assert kb s 'CxLibrary {:strength :monotonic}))
(mono '(genl book-copy made))
(v/assert kb '(book-copy Ebook1) 'CxDover)
(v/assert kb '(digital_artifact Ebook1) 'CxDover)
(v/ask? kb '(tangible Ebook1) 'CxDover)                  ;=> false
(v/contradictions kb 'CxDover)                           ;=> []
(mono '(genl book-copy tangible))
(map :sentence (v/contradictions kb 'CxDover))
;=> ((contradicts (book-copy Ebook1) (digital_artifact Ebook1)))
```

- Without the edge, the separation undercuts `made`'s default edge with no report.
- With the edge, Ebook1 is a dilemma between two defaults that no knowledge ranks.

## Defeat and a hard clash

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(defn known [s cx] (v/assert kb s cx {:strength :monotonic}))
(known '(genl book-copy tangible) 'CxLibrary)
(v/assert kb '(book-copy Ebook2) 'CxDover)
(known '(digital_artifact Ebook2) 'CxDover)
(:reason (v/why-not kb '(book-copy Ebook2) 'CxDover))        ;=> :defeated
(known '(book-copy Ebook3) 'CxDover)
(known '(digital_artifact Ebook3) 'CxDover)
(map :defeat-class (:sides (first (v/conflicts kb))))
;=> (:monotonic :monotonic)
```

- A monotonic licence record defeats Ebook2's default catalogue entry.
- Ebook3 is a hard clash between two monotonic records, and one of them is false.

## The separations of a copy

| Pair | One level up | Decision |
|---|---|---|
| `book-copy`, `machine` | `mechanism`, under `tangible` only | `(disjoint book-copy mechanism)` |
| `book-copy`, `electronic_device` | `mechanism` | the same sentence |
| `book-copy`, `clothing`, `furniture`, `vehicle` | `made`, which `book-copy` is below | one `disjoint` each |
| `book-copy`, `organism` | `biological` | `(disjoint book-copy biological)` |
| `made`, `mechanism` and `made`, `biological` | the climb on the copy's side | `:orthogonal`, so the climb stops at `book-copy` |

## The separations in the theory

```clojure composed
(set/monotonic (disjoint book-copy mechanism))
(set/monotonic (disjoint book-copy biological))
(set/monotonic (disjoint book-copy clothing))
(set/monotonic (disjoint book-copy furniture))
(set/monotonic (disjoint book-copy vehicle))
(set/monotonic (disjoint conceptual_work digital_artifact))
```

- A children's sound book contains an electronic device and is not one.
- CxTra states no separation for a work and an encoding, so that finding goes to the shipped KB's maintainers.

## The pairs the separations settle

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(defn mono [s] (v/assert kb s 'CxLibrary {:strength :monotonic}))
(defn status [t] (v/subsumption-status kb 'book-copy t 'CxLibrary))
(mono '(genl book-copy made))
(mono '(genl book-copy tangible))
(def kinds '[clothing container electronic_device furniture
             machine vehicle organism person])
(distinct (map status kinds))                            ;=> (:unknown)
(doseq [t '[mechanism biological clothing furniture vehicle]]
  (mono (list 'disjoint 'book-copy t)))
(remove #(= :disjoint (status %)) kinds)                 ;=> (container person)
```

- Five sentences settle six of the eight pairs to `:disjoint`.
- A fiction may give a copy social agency, so `person` stays the open question **top unknowns** reports until unit 6.

## The statuses cover the collection

```clojure composed
(unary_predicate collection_copy)
(set/monotonic (time_varying_relation collection_copy))
(set/monotonic (genl collection_copy book-copy))
;; Every collection copy holds one of the two marks, and a copy the catalogue
;; moves holds each in turn, so the marks cover the collection and do not
;; separate it.
(set/monotonic (covering collection_copy reference_copy circulating_copy))
```

- A privately owned copy holds no mark, so the theory mints the collection copy as the whole.
- The cover installs the edges from the statuses, so it replaces unit 3's two stated edges.

## The cover, and the book safe

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(defn mono [s] (v/assert kb s 'CxLibrary {:strength :monotonic}))
(mono '(genl collection_copy book-copy))
(mono '(covering collection_copy reference_copy circulating_copy))
(v/assert kb '(collection_copy Atlas1) 'CxDover)
(v/assert kb '(not (reference_copy Atlas1)) 'CxDover)
(v/ask? kb '(circulating_copy Atlas1) 'CxDover)  ;=> true
(mono '(orthogonal book-copy container))
(map #(v/subsumption-status kb % 'container 'CxLibrary)
     '[book-copy collection_copy])                ;=> (:orthogonal :unknown)
```

- A book safe, a copy cut hollow to hold valuables, is both a copy and a container.
- An overlap is not inherited, so `collection_copy` and `container` stay `:unknown`.

## Exercises

| Exercises | Kind | What they ask |
|---|---|---|
| 4.1, 4.2 | [on paper](../belief-separations-and-overlaps.md#on-paper) | hardback and paperback bindings; a `partition` in place of the cover |
| 4.3, 4.4 | [on paper](../belief-separations-and-overlaps.md#on-paper) | two separations in place of the `mechanism` one; a copy also listed as `furniture` |
| 4.5, 4.6 | [at the REPL](../belief-separations-and-overlaps.md#at-the-repl) | the e-books in two sibling contexts; a collection copy denied both marks |
