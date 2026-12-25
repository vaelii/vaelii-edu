# Placing types

This deck summarises the unit [Placing types](../placing-types.md).

## What the unit does

- Unit 2 placed `book-work` below `conceptual_work` and `book-copy` below `made`.
- This unit walks down from each parent to check that no tighter parent exists.
- It reads the siblings `book-copy` joins below `made`.
- It mints the statuses the librarian's catalogue marks a copy with.

## Readings

| Chapter | What it covers |
|---|---|
| [The parent](../../../textbook/parent.md) | a type's parent as the tightest true one, found by walking down from a known parent |
| [Siblings and intersections](../../../textbook/siblings.md) | a type kept consistent with its siblings, and a recurring combination named once |
| [Identity](../../../textbook/identity.md) | what ends a member of each kind, rigid and anti-rigid types, and a kind below a property |

## The walk down

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(defn mono [s] (v/assert kb s 'CxLibrary {:strength :monotonic}))
(defn status [t] (v/subsumption-status kb 'book-copy t 'CxLibrary))
(v/direct-specs kb 'made 'CxLibrary)
;=> #{clothing container electronic_device furniture machine vehicle}
(def broad (mono '(genl book-copy tangible)))
(map status '[natural formation made])         ;=> (:unknown :unknown :unknown)
(mono '(genl book-copy made))
(v/retract! kb broad)
(map status '[natural formation made])         ;=> (:disjoint :disjoint :genl)
```

- A paperback is not worn, holds nothing in an interior, has no circuit, and transports nothing.
- `made` is the tightest parent, and it decides the separations the broad parent leaves open (**tightest parent**).

## The walk, recorded

```clojure composed
;; The walk down from made: clothing is worn on the body, a container holds
;; objects in its interior, an electronic device is built around a circuit,
;; furniture is for use in a room, a machine has parts an energy source moves,
;; and a vehicle transports people or goods. A book-copy is none of these, so
;; made is its tightest parent.
(set/monotonic (genl book-copy made))
```

- The theory records the walk in a `;;` note beside the edge, as the chapter's audit asks.
- `conceptual_work` has one direct spec, `computer_program`, and a book-work is no computer program, so `book-work` stays below it.

## The siblings

- **match the siblings** asks that a type be described in the terms its siblings use.
- `machine` and `electronic_device` are defined by construction, and the other four specs of `made` by use.
- `book-copy` is defined by structure, as **no teleology** requires, so the asymmetry sits in the siblings.
- The theory cannot restate CxUniverse's premises, so the finding goes to the shipped KB's maintainers.
- `describe` reads each sibling's separation from `book-copy` as `:missing` until unit 4 decides it.

## The copy statuses

- The catalogue marks each copy reference or circulating, and statement 9 of unit 1 reads the mark.
- A copy moved to the open shelves stops being a reference copy and stays the same copy.
- Each status is therefore anti-rigid, a `time_varying_relation`, below the rigid kind `book-copy` (**what ends a member**).
- A copy passes between the statuses, so their separation is `diachronicallyDisjoint`, not `disjoint`.
- A first edition stays one while it exists, so `first_edition_copy` is rigid.

## The statuses in the theory

```clojure composed
(unary_predicate reference_copy)
(set/monotonic (time_varying_relation reference_copy))
(set/monotonic (genl reference_copy book-copy))
(unary_predicate circulating_copy)
(set/monotonic (time_varying_relation circulating_copy))
(set/monotonic (genl circulating_copy book-copy))
(set/monotonic (diachronicallyDisjoint reference_copy circulating_copy))
(set/monotonic (time_invariant_relation first_edition_copy))
(set/monotonic (genl first_edition_copy book-copy))
```

- Each status also takes a comment and examples, which this slide omits.
- A `disjoint` pair reads no time, so it would make every moved copy a clash; `diachronicallyDisjoint` reads the two memberships' contexts' times.

## One copy, moved between the statuses

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(defn mono [s] (v/assert kb s 'CxLibrary {:strength :monotonic}))
(doseq [t '[reference_copy circulating_copy]]
  (mono (list 'genl t 'book-copy))
  (mono (list 'time_varying_relation t))
  (v/assert kb (list t 'Copy7) 'CxDover))
(mono '(diachronicallyDisjoint reference_copy circulating_copy))
(map :sentence (v/contradictions kb 'CxDover))
;=> ((contradicts (circulating_copy Copy7) (reference_copy Copy7)))
(v/subsumption-status kb 'reference_copy 'circulating_copy 'CxDover)
;=> :orthogonal
```

- `:orthogonal` is the engine's answer; the two memberships in one context place the pair's diachronic clash, because CxDover states no time.
- The status a copy holds at one time belongs in a context for that time, which unit 9 states.

## A rigid kind below a status

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxUniverse)
(defn mono [s] (v/assert kb s 'CxLibrary {:strength :monotonic}))
(mono '(genl book-copy made))
(mono '(genl reference_copy book-copy))
(mono '(time_varying_relation reference_copy))
(mono '(time_invariant_relation first_edition_copy))
(def under (mono '(genl first_edition_copy reference_copy)))
(count (v/conflicts kb))                  ;=> 2
(v/retract! kb under)
(mono '(genl first_edition_copy book-copy))
(v/conflicts kb)                          ;=> []
```

- The librarian's "first editions are reference copies" cannot be a `genl` edge.
- The statement is a default about where first editions are shelved, and unit 7 writes it as a rule.

## Exercises

| Exercises | Kind | What they ask |
|---|---|---|
| 3.1, 3.2 | [on paper](../placing-types.md#on-paper) | `book-copy` below `container`; the block of `withdrawn_copy` |
| 3.3, 3.4 | [on paper](../placing-types.md#on-paper) | the rigidity of `signed_copy`; whether to mint an intersection of two types |
| 3.5, 3.6 | [at the REPL](../placing-types.md#at-the-repl) | `disjoint` in place of `diachronicallyDisjoint`; your `withdrawn_copy`, placed and read |
