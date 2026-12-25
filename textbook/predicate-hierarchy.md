# The predicate hierarchy

- **Covers:** placing a relation under a more general one with `genl`; the swapped form
  `genlInverse` and the two-way `inverse`; a `genl` between relations whose arguments are
  typed differently; separating two relations with `negates`.
- **Not here:** the argument declarations a `genl` carries down → [Argument types](argument-types.md);
  the algebraic marks (`transitive`, `functional`, …) → [Relation properties](relation-properties.md);
  a rule that is not a hierarchy edge → [Rules](rules.md).
- **Assumes:** [The kind of term](kind-of-term.md) (a predicate is camelCase with arity 2 or
  more), [The parent](parent.md) (**tightest parent**).

`genl` relates predicates as well as types. `(genl P Q)` between two predicates says that
every tuple of `P` is a tuple of `Q`. The hierarchy of relations is the same `genl`
closure the type hierarchy uses, read one dimension over. Part V turns from types to the
relations between terms: the hierarchy of relations, their argument types and properties,
events as terms of their own, claims about kinds, and functions.

## Placing a relation under a more general one

**Practice.** When every tuple of `P` is a tuple of `Q`, state `(genl P Q)`. Choose the
tightest true parent, as for a type. State only the direction that is true, and say in a
`;;` note why the converse does not hold when a reader could expect it.

**Example.** `CxSocial.txt` places employment under membership and explains the missing
converse:

```clojure
(genl worksFor memberOf)
```

The note above it reads "Employment is one way of belonging to a body of people;
belonging is not a way of being employed by it, so there is no converse edge."
`CxKinship.txt` states `(genl parentOf ancestorOf)` under the note "Parenthood is ancestry:
parentOf specializes ancestorOf."

`CxSocial.txt` also shows a parent chosen for what is true rather than for what is short.
`friendOf` and `marriedTo` each reach `knows` by their own edge, and the header explains
that a `marriedTo` under `romanticPartnerOf` under `friendOf` chain would claim every
marriage is a friendship:

```clojure
(genl friendOf knows)
(genl marriedTo knows)
(genl romanticPartnerOf friendOf)
```

**What the engine concludes.** The session places a new relation, `volunteersFor`, under
`memberOf`, and states one tuple of each relation: an employee, a volunteer and a member.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxPred CxWell) 'CxUniverse)
(v/assert kb '(genl volunteersFor memberOf) 'CxPred)
(v/assert kb '(worksFor Ann Acme) 'CxPred)
(v/assert kb '(volunteersFor Bob Acme) 'CxPred)
(v/assert kb '(memberOf Cid Acme) 'CxPred)

;; a memberOf goal is answered by the tuples of every relation below memberOf
(set (v/ask kb '(memberOf ?x Acme) 'CxPred))            ;=> #{{?x Ann} {?x Bob} {?x Cid}}
(v/handle-of kb '(memberOf Bob Acme) 'CxPred)           ;=> nil
(:level (v/escalate kb '(memberOf Bob Acme) 'CxPred))   ;=> 4

;; the edges run one way: a member is not thereby a volunteer or an employee
(v/ask? kb '(volunteersFor Cid Acme) 'CxPred)           ;=> false
(v/ask? kb '(worksFor Cid Acme) 'CxPred)                ;=> false

;; memberOf's argument declaration types the volunteer
(let [g (v/why kb (v/handle-of kb '(agent Bob) 'CxPred) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxUniverse (arg memberOf 1 agent)) (ist CxPred (genl volunteersFor memberOf))
;    (ist CxPred (volunteersFor Bob Acme))]

;; retracting the edge removes the subsumption and the membership, and keeps the fact
(v/retract! kb (v/handle-of kb '(genl volunteersFor memberOf) 'CxPred))
(set (v/ask kb '(memberOf ?x Acme) 'CxPred))            ;=> #{{?x Ann} {?x Cid}}
(v/ask? kb '(volunteersFor Bob Acme) 'CxPred)           ;=> true
(v/ask? kb '(agent Bob) 'CxPred)                        ;=> false
```

<!-- figure {:term knows :ctx CxPred} -->
![`friendOf` and `marriedTo` each sit directly below `knows`, and `romanticPartnerOf` sits below `friendOf`.](figures/predicate-hierarchy-1.svg)

**Why.**

- *Logical.* `(genl P Q)` entails `(Q a b)` from `(P a b)`. It says nothing about a `Q`
  tuple that has no `P` tuple behind it, so Cid's membership concludes no employment.
- *Engine.* Matching fans a functor over its `genl` spec closure. The `memberOf` goal
  reads the `worksFor`, `volunteersFor` and `memberOf` facts, and no `memberOf` sentence
  is stored for Ann or Bob. `escalate` names level 4, the `genl` walk
  ([Asking the KB](asking.md#the-level-that-answers)).
- *Engine.* A `genl` between two predicates is forced-monotonic
  ([Strength](strength.md#the-forced-monotonic-set)). `core.txt` declares
  `(forced_monotonic_between_predicates genl)`, which puts every `genl` whose arguments
  are both spelled as predicates of arity 2 or more in the forced-monotonic set. The edge
  is never the loser of a nogood, and a denial of it loses. A `genl` between types stays
  defeasible.
- *Engine.* Facts travel up the predicate hierarchy, and some declarations travel with
  them. `(agent Bob)` rests on `memberOf`'s declaration, the edge and the fact, so a
  `genl` edge is also a claim about `P`'s argument types ([Argument types](argument-types.md)).
  A preservation declaration such as `transitiveInArg` is read for the goal's own
  predicate and does not descend to a sub-predicate ([Claims about kinds](claims-about-kinds.md)).
- *Maintenance.* Retracting the edge withdraws Bob's membership and his `agent` type, and
  leaves the `volunteersFor` fact. A rule written against the general relation serves
  every relation placed below it, including ones added later.

**Why not the other ways.** A rule `(P ?x ?y)` ⇒ `(Q ?x ?y)` in place of the edge stores a
`Q` sentex per `P` fact and fires once per fact. The edge answers the same questions by
reading the closure, holds no copies, and leaves with one retraction. An edge from a
narrow relation to a broad one, where a closer true parent exists, misses the rules and
declarations on the closer parent.

**Audit.** For every predicate `genl`, name a tuple of the parent that is no tuple of the
child, to confirm the edge does not claim an equivalence. Read the parent's
`(direct-specs kb Q)` to check the child is placed beside its true siblings.

## genlInverse and inverse

**Practice.** When every tuple of `P` is a tuple of `Q` with the two arguments exchanged,
state `(genlInverse P Q)`. When the exchange holds both ways, so the two relations are one
relation read in the two directions, state `(inverse P Q)` and assert only one of them.

**Example.** `life.txt` relates parenthood and childhood both ways:

```clojure
(inverse parentOf childOf)
```

The `implementationNote` on `childOf` gives the engine's reading: "The inverse prover
answers (childOf Tom Ann) from (parentOf Ann Tom), and retracting the one withdraws the
other." The `comment` on `genlInverse` in `core.txt`
gives the one-way form: a stored `(?spec a b)` answers a `(?genl-inv b a)` goal, and "Does
not license the converse: a (?genl-inv b a) fact concludes nothing about ?spec."

`CxKinship.txt` states the one-way form for a father, whom `fatherOf` names second:

```clojure
(genlInverse fatherOf parentOf)
```

**What the engine concludes.**

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxPred CxWell) 'CxUniverse)

;; genlInverse: a fatherOf tuple is a parentOf tuple with the arguments exchanged
(v/assert kb '(fatherOf Cid Bob) 'CxPred)
(v/ask? kb '(parentOf Bob Cid) 'CxPred)                 ;=> true
(v/ask? kb '(parentOf Cid Bob) 'CxPred)                 ;=> false

;; one way only: a parentOf tuple concludes no fatherOf tuple
(v/assert kb '(parentOf Ann Dan) 'CxPred)
(v/ask? kb '(fatherOf Dan Ann) 'CxPred)                 ;=> false

;; inverse: both names answer, and only the parentOf tuple is stored
(v/ask? kb '(childOf Dan Ann) 'CxPred)                  ;=> true
(v/ask? kb '(childOf Cid Bob) 'CxPred)                  ;=> true
(v/handle-of kb '(childOf Dan Ann) 'CxPred)             ;=> nil
(= (v/handle-of kb '(inverse parentOf childOf) 'CxUniverse)
   (v/handle-of kb '(inverse childOf parentOf) 'CxUniverse))
;=> true

;; retracting the one withdraws the other
(v/retract! kb (v/handle-of kb '(parentOf Ann Dan) 'CxPred))
(v/ask? kb '(childOf Dan Ann) 'CxPred)                  ;=> false
```

**Why.**

- *Engine.* `genlInverse` edges are held beside the `genl` closure and walked with it under
  a parity bit: a `genl` edge keeps the parity and a `genlInverse` edge flips it, so a
  chain swaps the arguments exactly when it holds an odd number of `genlInverse` edges.
  `(childOf Cid Bob)` crosses two swaps, the `genlInverse` edge from `fatherOf` and the
  `inverse` declaration, and answers with the arguments in their stated order.
- *Engine.* A justification names the `genlInverse` edges as it names `genl` ones. A
  `genlInverse` between two predicates is forced-monotonic, as a predicate `genl` is.
- *Engine.* `inverse` is symmetric, so `(inverse P Q)` and `(inverse Q P)` store as one
  sentence, and the two lookups return one handle. `inverse` is forced-monotonic too, since
  rules read it beside `arg` to type each partner's arguments by the other's.
- *Maintenance.* With `inverse`, a KB stores each relationship once and answers it under
  both names. The `childOf` answer rests on the stored `parentOf` tuple, so retracting the
  tuple withdraws the answer.

**Why not the other ways.** A rule that swaps the arguments stores a second copy of every
tuple. Two `genlInverse` edges in opposite directions say what `inverse` says in one
sentence. Asserting both spellings stores two sentexes for one fact, and retracting one
leaves the other answering:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxPred CxWell) 'CxUniverse)
(v/assert kb '(parentOf Ann Eve) 'CxPred)
(v/assert kb '(childOf Eve Ann) 'CxPred)
(v/retract! kb (v/handle-of kb '(parentOf Ann Eve) 'CxPred))
(v/ask? kb '(parentOf Ann Eve) 'CxPred)                 ;=> true
```

**Audit.** For every `genlInverse`, ask whether the converse also holds; if it does, the
sentence is an `inverse`.

## different-type genl
*Beware a `genl` between predicates whose arguments have different types*

**Practice.** Before stating `(genl P Q)`, compare `P`'s argument types with `Q`'s at each
position. When `P` admits arguments that `Q`'s types exclude, do not state the edge. Write
a guarded rule that concludes `Q` only where each argument has the type `Q` requires, and
name the type of each argument separately, since `Q`'s two positions can have different
types.

**Example.** `CxTra.txt` types `sees`'s second argument `spatial`, and an image or a video
need not be located. The note above the perception relations reads "A genl edge from
seeImage or watchVideo to sees would carry that declaration down and mint `(spatial Img)`
from `(seeImage Ann Img)`, so a rule guarded by the argument type concludes `sees`
instead":

```clojure
(set/forwardRule
  (implies (and (seeImage ?x ?y) (spatial ?y))
           (sees ?x ?y)))
```

`CxSocial.txt` reads acquaintance from kinship only between persons:

```clojure
(set/defaultRule (set/forwardRule (implies (and (kinOf ?x ?y) (person ?x) (person ?y)) (knows ?x ?y))))
```

**What the engine concludes.** The session states one kinship between two persons and one
between two dogs, and reads the conclusions of `CxSocial.txt`'s guarded rule.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxKin CxWell) 'CxUniverse)
(v/assert kb '(person Ann) 'CxKin)
(v/assert kb '(person Bob) 'CxKin)
(v/assert kb '(kinOf Ann Bob) 'CxKin)
(v/assert kb '(dog Fido) 'CxKin)
(v/assert kb '(dog Rex) 'CxKin)
(v/assert kb '(kinOf Fido Rex) 'CxKin)

;; the rule concludes knows between the two persons, in both directions
(v/ask? kb '(knows Ann Bob) 'CxKin)                     ;=> true
(v/ask? kb '(knows Bob Ann) 'CxKin)                     ;=> true
(let [g (v/why kb (v/handle-of kb '(knows Ann Bob) 'CxKin) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxUniverse (genlCx CxKin CxWell)) (ist CxUniverse (genlCx CxWell CxSocial))
;    (ist CxKin (kinOf Ann Bob)) (ist CxKin (person Ann)) (ist CxKin (person Bob))]

;; between the two dogs it concludes nothing, and types neither dog a person
(v/ask? kb '(knows Fido Rex) 'CxKin)                    ;=> false
(v/ask? kb '(person Fido) 'CxKin)                       ;=> false

;; retracting one membership withdraws the conclusions that rest on it
(v/retract! kb (v/handle-of kb '(person Bob) 'CxKin))
(v/ask? kb '(knows Ann Bob) 'CxKin)                     ;=> false
```

**Why.**

- *Logical.* `(genl P Q)` makes every `P` tuple a `Q` tuple, so `Q`'s argument types become
  claims about every `P` argument. Where `P`'s arguments are broader, the edge asserts
  something false: that every organism with kin is a person.
- *Engine.* The guarded rule concludes `Q` only for the tuples whose arguments already
  hold `Q`'s types. `why` names the conclusion's support: the `kinOf` fact, the two
  memberships, and the `genlCx` edges through which `CxKin` sees `CxSocial`'s rule.
  Retracting any of them withdraws the conclusion.
- *Engine.* The rule reads the memberships and writes none, so the two dogs gain no type.
  `kinOf` is symmetric, so the one stored kinship matches the rule in both directions.
- *Maintenance.* A guarded rule leaves the types of the terms `P` is asserted of as their
  own facts state them, however large `P`'s extent grows.

**Why not the other ways.** Narrowing `P`'s argument types to `Q`'s makes `P` false of the
cases it was written for. Leaving `P` and `Q` unrelated loses the conclusion where it is
true. A guarded rule states exactly the subset of `P` that is `Q`.

The edge `CxTra.txt` declines, from `seeImage` to `sees`, carries `sees`'s declaration down
and types every image seen as located:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWide CxTra) 'CxUniverse)
(v/assert kb '(genl seeImage sees) 'CxWide)

;; the edge mints a membership the image's own facts do not state
(v/assert kb '(seeImage Ann Img1) 'CxWide)
(v/ask? kb '(spatial Img1) 'CxWide)                     ;=> true

;; an image the KB holds unlocated: try-assert refuses, and assert stores a dilemma
(v/assert kb '(aspatial Img2) 'CxWide)
(try (v/try-assert kb '(seeImage Ann Img2) 'CxWide)
     (catch clojure.lang.ExceptionInfo e (select-keys (ex-data e) [:type :violation])))
;=> {:type :definitional-clash, :violation :arg-type}
(v/assert kb '(seeImage Ann Img2) 'CxWide)
(map :sentence (v/contradictions kb))
;=> ((contradicts (aspatial Img2) (spatial Img2)))
```

Under the entailing reading of argument types, which is on by default, each `P` fact mints
the memberships `Q`'s declarations demand. `assert` refuses nothing on those memberships.
Where the filler holds a type separated from the minted one, the two memberships are a
clash that strength decides ([Belief and defeat](belief-and-defeat.md#three-verdicts)).
The clash names the two memberships and not the edge. `why` on the minted membership
names the edge in its support, as it names `(genl volunteersFor memberOf)` for
`(person Bob)` in the first session.

**Audit.** Run `kb-integrity` and read `:genl-arg-widening`. Each finding names the spec,
the genl, the position, the spec's type and the type the genl demands; a spec type the
demanded type subsumes is compatible and is not reported. A finding through a
`genlInverse` edge carries `:genl-inverse true`, and `:arg` names the spec's position. The
pass reads `arg` declarations, `genl` edges and `genlInverse` edges, so compare `genlArg`
declarations by hand.

## negates: separating two relations

**Practice.** To say that no argument list satisfies two relations at once, state
`(negates P Q)`. Do not state `disjoint` between relations.

**Example.** `core.txt`'s `positiveExampleComment` for `negates` is `(negates likes
dislikes)`, and its `negativeExampleComment` explains a pair that fails: "(negates loves
hates), since one person can love and hate another at once". `abstract.txt` records why
it states no `disjoint` between `destroyedInput` and `preservedInput`: "a separation over
two relations constrains no tuple."

**What the engine concludes.** The session needs no shipped vocabulary. It declares
`likes` and `dislikes` incompatible and places `sneersAt` under `dislikes`.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(negates likes dislikes) 'CxRel)
(v/assert kb '(genl sneersAt dislikes) 'CxRel)
(v/assert kb '(likes Ann Bob) 'CxRel)

;; a believed likes tuple answers the denial of each relation on the other side
(v/ask? kb '(not (dislikes Ann Bob)) 'CxRel)            ;=> true
(v/ask? kb '(not (sneersAt Ann Bob)) 'CxRel)            ;=> true
(v/ask? kb '(not (dislikes Bob Ann)) 'CxRel)            ;=> false

;; a tuple of one argument list under the other side is a nogood with it
(v/assert kb '(sneersAt Ann Bob) 'CxRel)
(map (juxt :kind :sentence) (v/contradictions kb))
;=> ([:negates (contradicts (likes Ann Bob) (sneersAt Ann Bob))])
(:verdict (v/argue kb '(sneersAt Ann Bob) 'CxRel))      ;=> :contradiction
```

**Why.**

- *Logical.* `(negates P Q)` entails `(not (Q a b))` from `(P a b)`, and the converse. The
  entailment holds for one argument list, so `(likes Ann Bob)` says nothing about
  `(dislikes Bob Ann)`.
- *Engine.* The declaration is read down `genl` on both sides, so `sneersAt` is held apart
  from `likes` with no declaration of its own. A ground denial is answered from a believed
  tuple of the other side, and no denial is stored per fact.
- *Engine.* Two stored tuples of one argument list under the two sides are a placed
  nogood of `:kind :negates`, and the strengths of its members decide it
  ([Belief and defeat](belief-and-defeat.md#three-verdicts)). `negates` is
  forced-monotonic.
- *Engine.* A claim a `genl` preservation declaration carries to an argument list under
  one side meets a stored claim under the other side the same way. The placed nogood holds
  the inherited claim, the stored claim, the `negates` declaration and the predicate
  climbs as its members, and `contradictions` or `conflicts` reports it by the members'
  strengths.

**Why not the other ways.** A `disjoint` reads its arguments as types: it separates two
sets of one-place memberships, and a relation's tuples are no one-place memberships. A
`disjoint` between two relations constrains no tuple, and nothing reports the two tuples:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRel CxWell) 'CxUniverse)
(v/assert kb '(disjoint likes dislikes) 'CxRel)
(v/assert kb '(likes Ann Bob) 'CxRel)
(v/assert kb '(dislikes Ann Bob) 'CxRel)
(v/ask? kb '(dislikes Ann Bob) 'CxRel)                  ;=> true
[(v/contradictions kb) (v/conflicts kb)]                ;=> [[] []]
```

**Audit.** For every pair of relations a change declares incompatible, confirm the
declaration is a `negates` and that a `negativeExampleComment`-style counterexample does
not defeat it.
