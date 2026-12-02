# Contexts and strength

This deck summarises the unit [Contexts and strength](../contexts-and-strength.md).

## What the unit does

- Units 1 to 5 placed CxLibrary below CxWell and CxTra, and CxDover below CxLibrary.
- This unit decides the edges the theory keeps, and places the branch below the real world.
- It decides the strength of each sentence the theory has stated.
- It decides the strength of the separation a fiction breaks.
- It places the theory's first default, for a copy with no mark.

## Readings

| Chapter | What it covers |
|---|---|
| [Contexts](../../../textbook/contexts.md) | where a sentence goes, and wiring a context with `genlCx` |
| [Strength](../../../textbook/strength.md) | `:monotonic` and `:default`, and the strength of a separation a fiction may break |
| [Default or enumerate](../../../textbook/default-or-enumerate.md) | a default rule with stated exceptions or a list of the known cases |

## The theory's edge and the branch's edges

```clojure composed
;; CxLibrary builds on CxTra's conceptual_work, carries and digital_artifact,
;; and on upper terms every context sees.
(genlCx CxLibrary CxTra)
;; CxDover.txt: the Dover branch's individuals and facts
(genlCx CxDover CxRealWorld)
(genlCx CxDover CxLibrary)
```

- CxWell does not see CxLibrary, so each branch opts in with an edge of its own.
- CxDover holds the facts of a real branch, so it sits below CxRealWorld, which sits below CxWell.

## Three contexts read the theory

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(v/assert kb '(genlCx CxKennel CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxRealWorld) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(def edge '(genl book-work conceptual_work))
(v/assert kb edge 'CxLibrary {:strength :monotonic})
(v/ask? kb edge 'CxKennel)                                  ;=> false
(map #(v/sees? kb 'CxLibrary %) '[CxTra CxWell])            ;=> (true false)
(map #(v/sees? kb 'CxDover %) '[CxRealWorld CxTra])         ;=> (true true)
(v/assert kb '(genlCx CxWell CxLibrary) 'CxLibrary)
(v/ask? kb edge 'CxKennel)                                  ;=> true
```

- An everyday context of another author, CxKennel, reads nothing of the theory.
- The edge `(genlCx CxWell CxLibrary)` carries the theory and CxTra into every everyday context.

## The strength of each sentence

| Sentences | Why no case breaks them |
|---|---|
| the rigidity marks and `genl` edges | each type's comment fixes them: a copy is made by the meaning of `book-copy` |
| the relation kinds and `functional` marks | each relation's comment fixes them, and a value that changes goes in a time slice |
| the separations, the cover and the overlap | unit 4 named the close cases for each pair |

## The signature declarations

- None of the 839 `arg` sentences in the shipped files has a wrapper.
- `arg` is in **the forced-monotonic set**, so no nogood defeats a declaration at either strength.
- The written strength still caps what is derived from the declaration.
- Every library in a listing is an organization by the meaning of `inCollectionOf`, so a denial is the error.
- The theory therefore wraps each signature declaration `set/monotonic`.

## A declaration's strength caps its conclusion

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(defn known [s cx] (v/assert kb s cx {:strength :monotonic}))
(v/assert kb '(arg inCollectionOf 2 organization) 'CxLibrary)
(known '(inCollectionOf Copy1 DoverLibrary) 'CxDover)
(known '(not (organization DoverLibrary)) 'CxDover)
(:reason (v/why-not kb '(organization DoverLibrary) 'CxDover))  ;=> :defeated
[(v/contradictions kb) (v/conflicts kb)]                        ;=> [[] []]
(known '(arg inCollectionOf 2 organization) 'CxLibrary)
(map :sentence (v/conflicts kb))
;=> ((contradicts (organization DoverLibrary)
;                 (not (organization DoverLibrary))))
```

- A known-true denial defeats a `:default` declaration's conclusion with no report.
- The declaration restated known-true makes the denial a hard clash.

## The separation a fiction breaks

```clojure composed
;; The talking library books of the film The Pagemaster are copies with social
;; agency, so the separation is a default a fiction may deny. The real world
;; restates it.
(disjoint book-copy person)
(ist CxRealWorld (set/monotonic (disjoint book-copy person)))
```

- One existing work with copies that have social agency is enough (**catbus principle**).
- The film's context sits beside CxRealWorld below CxWell, and opts into the library theory.

## The film, and the separation denied

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(defn known [s cx] (v/assert kb s cx {:strength :monotonic}))
(known '(genl book-copy made) 'CxLibrary)
(v/assert kb '(disjoint book-copy person) 'CxLibrary)
(known '(disjoint book-copy person) 'CxRealWorld)
(v/assert kb '(genlCx CxPagemaster CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxPagemaster CxLibrary) 'CxUniverse)
(known '(not (disjoint book-copy person)) 'CxPagemaster)
(run! #(known % 'CxPagemaster) '[(book-copy Adventure) (person Adventure)])
(v/ask? kb '(person Adventure) 'CxPagemaster)                 ;=> true
[(v/contradictions kb) (v/conflicts kb)]                      ;=> [[] []]
```

- The film's denial defeats the default separation, and neither report lists a clash.
- In the branch, a known-true copy defeats a `person` entry, since CxRealWorld restates the separation.

## A default for a copy with no mark

```clojure composed
;; A default rather than a mark per copy: a copy newly catalogued, hypothesized
;; or in a story's library circulates unless the catalogue marks it reference.
(exceptWhen (reference_copy ?c)
  (set/defaultRule
    (set/forwardRule
      (implies (and (collection_copy ?c)) (circulating_copy ?c)))))
```

- A copy acquired tomorrow, a hypothesized copy and a copy in a story's library all circulate (**default or enumerate**).
- The third answer includes a story's library, so the default goes in CxLibrary.

## An unmarked copy, and a reference copy

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(exceptWhen (reference_copy ?c)
                (set/defaultRule (set/forwardRule
                  (implies (and (collection_copy ?c)) (circulating_copy ?c)))))
          'CxLibrary)
(v/assert kb '(collection_copy New1) 'CxDover)
(v/assert kb '(collection_copy Atlas1) 'CxDover)
(v/assert kb '(reference_copy Atlas1) 'CxDover)
(map #(v/ask? kb (list 'circulating_copy %) 'CxDover) '[New1 Atlas1])
;=> (true false)
(:reason (v/why-not kb '(circulating_copy Atlas1) 'CxDover)) ;=> :excepted
```

- An unmarked copy circulates, and a reference copy is the exception.
- A context that does not opt into the theory reads no default.

## Exercises

| Exercises | Kind | What they ask |
|---|---|---|
| 6.1, 6.2 | [on paper](../contexts-and-strength.md#on-paper) | the edge from CxWell; *The Monster Book of Monsters* and `(disjoint book-copy biological)` |
| 6.3, 6.4 | [on paper](../contexts-and-strength.md#on-paper) | twelve copies behind the desk; the context of a story set in the branch |
| 6.5, 6.6 | [at the REPL](../contexts-and-strength.md#at-the-repl) | the film's context below CxRealWorld too; the default stated in CxDover |
