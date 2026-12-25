# Argument types

- **Covers:** `arg` and `genlArg`; the forms that type several positions or relate two
  (`args`, `argAndRest`, `argArg`, `interArg`, `interArgEqual`, `interArgs`, `quotedArg`);
  how tight an argument type should be when the KB reads every declaration as an
  entailment; declaring each position on the relation itself; unbounded arity for a list
  of same-type arguments; and the unary predicates that declare none.
- **Not here:** the relation's own place in the hierarchy and the widening a `genl` causes →
  [The predicate hierarchy](predicate-hierarchy.md); the type of an application's value (`result`) →
  [Functions](functions.md).
- **Assumes:** [The kind of term](kind-of-term.md), [Disjointness](disjointness.md) (**classify
  before you constrain**), [The predicate hierarchy](predicate-hierarchy.md).

An argument declaration states what kind of term fills one position of a relation. By
default Vaelii reads the declaration two ways at once. As a constraint, the declaration
convicts an argument the taxonomy separates from the declared type. As an entailment, the
declaration derives the declared type of every symbol asserted in the position. The
entailing reading makes the choice of type matter beyond error checking.

## arg and genlArg

**Practice.** Use `(arg P n T)` when position `n` holds a member of `T`, and `(genlArg P n
T)` when it holds a subtype of `T`. An instance-level relation takes `arg`; a relation
between kinds takes `genlArg`.

**Example.** `abstract.txt` types the instance relation between two physical objects and
the type relation between two kinds of physical object:

```clojure
(arg tangiblePartOf 1 tangible)
(genlArg partType 1 tangible)
(genlArg partType 2 tangible)
```

The `comment` on `genlArg` in `core.txt` gives the contrast: "(genlArg partType 1
tangible) says the argument names a kind of physical object, where (arg tangiblePartOf 1
tangible) says it names one."

**What the engine concludes.**

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxArg CxWell) 'CxUniverse)

;; arg: the filler is a physical object
(v/assert kb '(tangiblePartOf Wheel1 Cart1) 'CxArg)
(v/ask? kb '(tangible Wheel1) 'CxArg)                   ;=> true

;; genlArg: the filler is a kind of physical object
(v/assert kb '(partType wagon axle) 'CxArg)
(v/ask? kb '(genl wagon tangible) 'CxArg)               ;=> true
(v/ask? kb '(tangible wagon) 'CxArg)                    ;=> false

;; an individual in a genlArg position is convicted, and the fact is held inert
(v/assert kb '(partType Cart1 axle) 'CxArg)
(let [r (v/why-not kb '(partType Cart1 axle) 'CxArg)]
  [(:reason r) (:type (:conviction r))])
;=> [:inert :arg-genl]
```

**Why.**

- *Logical.* `arg` says each filler is an instance of `T`; `genlArg` says each filler is a
  subtype of `T`. `penguin` satisfies `(genlArg partType 1 tangible)` and fails `(arg
  tangiblePartOf 1 tangible)`, which is the distinction between a claim about a kind and a
  claim about a thing.
- *Engine.* Under the entailing reading, `arg` derives `(T x)` and `genlArg` derives
  `(genl x T)`, so `wagon` becomes a kind of physical object and not a physical object.
- *Engine.* An individual can never acquire `genl` edges, so an individual in a `genlArg`
  position is convicted. `assert` stores the fact and holds it inert: never believed, in no
  nogood, firing no rule. `why-not` names the conviction's `:type`.
- *Engine.* A declaration on a predicate binds the tuples of every predicate below it.
  `(genl fatherOf parentOf)` makes each `fatherOf` tuple a `parentOf` tuple, so `parentOf`'s
  declarations judge it.

**Why not the other ways.** A `genlArg` on a position that holds things convicts every
individual written there, as `Cart1` shows. An `arg` on a position that holds kinds derives
a membership for each kind, a type stated to be a physical object. The KB states that
`bird` is a unary predicate, so the derived membership is a clash the settle decides
against it:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxArg CxWell) 'CxUniverse)
(v/assert kb '(tangiblePartOf wing bird) 'CxArg)
(:reason (v/why-not kb '(tangible bird) 'CxArg))        ;=> :defeated
```

**Audit.** For each declaration, name one filler and say whether it is a thing or a kind;
the answer picks `arg` or `genlArg`.

## As tight as the truth allows

**Practice.** Type each position with the narrowest type that every possible filler is a
member of. When no type below `thing` covers every filler, declare `thing`, and put the
reason on the line.

**Example.** `abstract.txt` declares `causal` on the doer of an event, and says why:

```clojure
(arg doneBy 1 happening)
(arg doneBy 2 causal)   ;; whatever brings a happening about is a cause of it: a person, a machine, a storm
```

`CxSocial.txt` types `dwellsIn` narrowly because only a human dwells in a dwelling:

```clojure
(arg dwellsIn 1 human)
(arg dwellsIn 2 dwelling)
```

**What the engine concludes.** The session introduces `violations`, the read that lists
each fact an argument declaration holds inert.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxArg CxWell) 'CxUniverse)

;; the declarations type both arguments, and the membership names its support
(v/assert kb '(dwellsIn Ann Flat3) 'CxArg)
(v/ask? kb '(human Ann) 'CxArg)                         ;=> true
(v/ask? kb '(dwelling Flat3) 'CxArg)                    ;=> true
(let [g (v/why kb (v/handle-of kb '(human Ann) 'CxArg) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxSocial (arg dwellsIn 1 human)) (ist CxArg (dwellsIn Ann Flat3))
;    (ist CxUniverse (genlCx CxArg CxWell)) (ist CxUniverse (genlCx CxWell CxSocial))]

;; a declaration of thing mints nothing
(v/assert kb '(actor Pressing1 Press1) 'CxArg)
(v/ask? kb '(situation Pressing1) 'CxArg)               ;=> true
(v/handle-of kb '(thing Press1) 'CxArg)                 ;=> nil

;; a filler the taxonomy separates from the declared type: try-assert refuses
(v/assert kb '(organization Acme) 'CxArg)
(try (v/try-assert kb '(dwellsIn Acme Flat3) 'CxArg)
     (catch clojure.lang.ExceptionInfo e (select-keys (ex-data e) [:type :violation])))
;=> {:type :definitional-clash, :violation :arg-type}

;; a value carries its type in its syntax, and assert holds the fact inert
(v/assert kb '(dwellsIn Bob 5) 'CxArg)
(:reason (v/why-not kb '(dwellsIn Bob 5) 'CxArg))      ;=> :inert
(map :sentence (filter #(= :inert-argument (:violation %)) (v/violations kb)))
;=> ((dwellsIn Bob 5))

;; retracting the fact withdraws the memberships it derived
(v/retract! kb (v/handle-of kb '(dwellsIn Ann Flat3) 'CxArg))
(v/ask? kb '(human Ann) 'CxArg)                         ;=> false
```

**Why.**

- *Logical.* `(arg P n T)` entails `(T x)` for every `x` in position `n` (**strongest form**:
  if only one kind of thing can fill a position, the declaration names that kind).
- *Engine.* The entailing reading is the default. Each derived membership is a sentex
  justified by the fact and the declaration. The justification also holds the `genlCx`
  edges through which the fact's context sees the declaration, and any `genl` edges the
  declaration descends through. With
  `VAELII_PRUNE_SUBSUMED_MINTS` on (the default), a mint is withheld while a believed
  membership already says the same thing more specifically; `=0` stores every mint.
  Pruning changes the stored record count and no answer a goal is asked: a membership
  nogood that holds the withheld mint's type re-creates the record, and the settle
  places the nogood. Reads of the stored records show the withheld mints: `describe`'s
  `:types`, `direct-specs`, a preview's `:believed-removed` list, and the level a goal
  first answers at. The derived membership is ordinary content: rules fire on it and
  the separation check reads it.
- *Engine.* When the filler holds a type the taxonomy separates from the declared one, the
  derivation is a clash. `assert` stores the fact and the settle places the nogood;
  `try-assert` refuses the fact with `:definitional-clash`. A value is convicted outright,
  since its type is in its syntax: `5` is not a `dwelling`. `assert` stores a convicted
  fact held inert, and `violations` lists it as `:inert-argument`
  ([argtypes.md](https://github.com/vaelii/vaelii/blob/main/docs/argtypes.md#an-argument-that-fails-its-declared-type-is-held-inert)).
- *Engine.* A declaration of `thing` mints nothing: a membership in `thing` says nothing
  about a term. `kb-quality` ([The audit sequence](audit-sequence.md)) lists each such
  declaration under `:declarations :typed-thing` with the predicate's stored extent, the
  facts a narrower type would type.
- *Maintenance.* A type narrower than the truth mints a false membership on every filler
  outside it, as `agent` at `doneBy`'s doer position does
  ([True and useful](true-and-useful.md#no-oe-calligraphy)): a machine or a storm brings
  a happening about and is no agent. `causal` covers every doer, and `performedBy`, the
  intentional case, declares `agent`.
- *Maintenance.* The happening-participant relations declare their bounds on each
  predicate even where a parent states the same one, as every relation does
  ([below](#each-position-declared-on-the-relation)).

**Why not the other ways.** A type broader than the truth gives up the derived membership
and the clash check for every filler. A type narrower than the truth is worse under the
entailing reading than under a constraint-only reading, because it does not refuse the
outlier; it files the outlier under the wrong kind. A doer typed `person` makes a crane one:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(arg carriedOutBy 2 person) 'CxArg)
(v/assert kb '(carriedOutBy Lift1 Crane1) 'CxArg)
(v/ask? kb '(person Crane1) 'CxArg)                     ;=> true
```

**Audit.** For each position, name the most unusual filler the relation admits and check
it is a member of the declared type. Read `kb-quality`'s `:typed-thing` list and, for
each entry, either name a filler that no narrower type covers or narrow the type.

## Each position declared on the relation

**Practice.** Declare `arg`, `genlArg` or `quotedArg` for each position of a relation of
arity 2 or more on the relation itself, even when a `genl` parent's declaration already
gives the type. A unary predicate declares no position, because its `genl` edges conclude
its argument's types.

**Example.** `abstract.txt` declares both positions of `performedBy`, though `doneBy`
above it declares both:

```clojure
(arg performedBy 1 happening)
(arg performedBy 2 agent)   ;; intentional initiation is acting for an end, so the doer is an agent
(genl performedBy doneBy)
```

`(partition relation bounded_arity unbounded_arity)` installs the edge that concludes
`(relation 5)` from `(bounded_arity 5)`, and `(genl fixed_arity bounded_arity)` places
`fixed_arity` below `bounded_arity`. `core.txt` reads every value kind as disjoint from
`relation`. The definitional checks judge no type membership of a value, so `try-assert`
accepts `(fixed_arity 5)` and reports no clash.

**What the engine concludes.** The session places a new relation, `browses`, under
`eats`, and declares both of its positions on `browses`. The one change removes the edge.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxArg CxWell) 'CxUniverse)
(v/assert kb '(genl browses eats) 'CxArg)
(v/assert kb '(arg browses 1 animal) 'CxArg)
(v/assert kb '(arg browses 2 plant) 'CxArg)
(v/assert kb '(browses Daisy Twig1) 'CxArg)
(v/ask? kb '(animal Daisy) 'CxArg)                      ;=> true
(v/ask? kb '(plant Twig1) 'CxArg)                       ;=> true
(v/ask? kb '(food Twig1) 'CxArg)                        ;=> true

;; a revision of the parent: the edge goes, and the declarations on browses stay
(v/retract! kb (v/handle-of kb '(genl browses eats) 'CxArg))
(v/ask? kb '(animal Daisy) 'CxArg)                      ;=> true
(v/ask? kb '(plant Twig1) 'CxArg)                       ;=> true
(v/ask? kb '(food Twig1) 'CxArg)                        ;=> false
```

**Why.**

- *Logical.* A declaration on a parent binds the tuples of every predicate below it, so the
  child's own declaration adds no tuple the parent's does not judge. The two state one
  constraint from two places.
- *Engine.* Daisy's `animal` membership has two justifications, one from each relation's
  declaration, and the edge's removal withdraws only the one through `eats`. `(food
  Twig1)` rests on `eats`'s declaration alone, so the removal withdraws it.
- *Maintenance.* A position declared on the relation states its type where a reader of the
  relation looks. A revision of the parent, such as a narrowed type or a removed `genl`
  edge, then cannot change the child's declared constraint.
  [Revising a theory](revising.md#no-silent-side-effects) previews the same kind of
  removal before it lands.
- *Engine.* `kb-integrity`'s `:missing-arg` reads a position's declarations on the
  predicate and on every predicate above it, so it does not report a position only the
  parent declares. The check for this practice is the grep in the audit.
- *Engine.* A unary predicate is the exception because its `genl` edges conclude the types a
  declaration would name. `(arg instance_relation_predicate 1 binary_predicate)` beside
  `(genl instance_relation_predicate binary_predicate)` would add a second justification for
  each `(binary_predicate P)` the edge concludes
  ([argtypes.md](https://github.com/vaelii/vaelii/blob/main/docs/argtypes.md#a-unary-predicate-carries-no-arg-declaration)).

**Why not the other ways.** A position left to the parent's declaration carries no type on
the relation, so a reader follows the hierarchy to find it, and a revision of the parent
moves it. A declaration on a unary predicate duplicates its `genl` hierarchy. **State it
once** ([The economy of statements](economy.md#state-it-once)) does not drop an
`arg` for being derivable from a parent.

**Audit.** Run `kb-integrity` with `:categories #{:missing-arg}` over the change, which
reports a position no declaration types. For each relation with a `genl` parent,
`git grep -nE '^\((arg|genlArg|quotedArg) <relation> '` over `resources/kb` and confirm one
line per position. `ontology_test` fails on an `arg` declaration of a unary predicate.

## unbounded arity for same-type lists

*Unbounded arity suits a list of same-type arguments, not optional arguments*

**Practice.** Give a predicate unbounded arity when it relates any number of arguments of
one type, as `different` relates any number of distinct things. Do not use unbounded arity
for optional arguments: a relation with an optional argument gets a fixed-arity predicate
for each form. The other arity policy is `bounded_arity`, which holds `fixed_arity` and
every exact-arity class; a bounded range of lengths has no spelling.

**Example.** `core.txt` declares `different` and `commutativeInArgs` over any number of
same-type arguments:

```clojure
(unbounded_arity_predicate different)
(arityMin different 2)
(unbounded_arity_predicate commutativeInArgs)
(arityMin commutativeInArgs 3)
```

**What the engine concludes.** The session mints an unbounded predicate over persons and
states one fact at three arguments. The change states a fact at two arguments.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxArg CxWell) 'CxUniverse)
(v/assert kb '(unbounded_arity_predicate coWorker) 'CxArg)
(v/assert kb '(arityMin coWorker 2) 'CxArg)
(v/assert kb '(arg coWorker 1 person) 'CxArg)
(v/assert kb '(argAndRest coWorker 2 person) 'CxArg)
(v/assert kb '(coWorker Ann Bob Cy) 'CxArg)
(v/ask? kb '(coWorker Ann Bob Cy) 'CxArg)               ;=> true
(v/ask? kb '(coWorker Ann Bob) 'CxArg)                  ;=> false

;; the change: a second fact at two arguments
(v/assert kb '(coWorker Ann Bob) 'CxArg)
(v/ask? kb '(coWorker Ann Bob) 'CxArg)                  ;=> true
```

**Why.**

- *Logical.* A list of same-type arguments has no distinguished position, so one predicate
  states every length. An optional argument has a fixed position, and a fixed-arity
  predicate states its presence.
- *Engine.* The arity class sets the lengths the engine accepts, and `arityMin` sets the
  shortest. A fixed-arity predicate declares each position once, and a rule that reads the
  optional argument reads the predicate that carries it.
- *Engine.* The rules that would conclude `unbounded_arity_predicate` or
  `unbounded_arity_function` from `unbounded_arity` and the relation's kind are inert, so
  each relation states its kind class: `core.txt` states
  `(unbounded_arity_predicate different)` and `(unbounded_arity_predicate commutativeInArgs)`.
  `kb-integrity`'s `:unstated-unbounded-kind` pass reports a relation that is
  `unbounded_arity` and a predicate or function whose kind class is not stated.
- *Maintenance.* A rule over an unbounded predicate binds the rest of the arguments with
  `argAndRest`, where two fixed-arity predicates state each form in its own rule.

**Why not the other ways.** Unbounded arity used for optional arguments makes every rule
that reads the optional argument write a case for each length, and the argument's position
moves with the length. A fixed-arity predicate per form states the position once.

**Audit.** For every new `unbounded_arity_predicate` or `unbounded_arity_function`, state
the kind class beside the policy. Check that every argument position takes the same type
and that no position is optional. Run `kb-integrity` with
`:categories #{:unstated-unbounded-kind}` to list a relation whose kind class is missing.

## Positions related to each other

**Practice.** When the type of one position depends on another position, use the form
that states the dependency instead of a broad type on each position.

**Example.** The shipped files use each form:

```clojure
(interArg typeGenl 1 meta_metatype 2 metatype)
(interArgEqual closedExtentForArg 2 3 1 at_least_ternary)
(argArg PredAllExistsFn 4 2)
(argAndRest orthogonalMetatypes 1 at_least_metatype)
(quotedArg relationshipLabel 3 string)
```

`interArg` says that when argument 1 of `typeGenl` is a `meta_metatype`, argument 2 is a
`metatype`. `interArgEqual` conditions on a value: when argument 2 of `closedExtentForArg`
is `3`, argument 1 is `at_least_ternary`. `argArg` reads the type off another argument of
each sentence. `argAndRest` types position 1 and every later one. `quotedArg` types the
term as written rather than what it denotes, so `relationshipLabel`'s label is a string.

**What the engine concludes.** The session states `core.txt`'s own illustration of
`interArg`, `(interArg eats 1 carnivore 2 meat)`, and an `argArg` on a new relation,
`kindOfPet`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxArg CxWell) 'CxUniverse)

;; interArg: the trigger is unknown, so the declaration types nothing
(v/assert kb '(interArg eats 1 carnivore 2 meat) 'CxArg)
(v/assert kb '(eats Rex Chunk) 'CxArg)
(v/ask? kb '(meat Chunk) 'CxArg)                        ;=> false

;; the trigger arrives, and the membership names it among its support
(v/assert kb '(carnivore Rex) 'CxArg)
(v/ask? kb '(meat Chunk) 'CxArg)                        ;=> true
(let [g (v/why kb (v/handle-of kb '(meat Chunk) 'CxArg) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxArg (carnivore Rex)) (ist CxArg (eats Rex Chunk))
;    (ist CxArg (interArg eats 1 carnivore 2 meat))]

;; argArg: each sentence names the type of its first argument
(v/assert kb '(argArg kindOfPet 1 2) 'CxArg)
(v/assert kb '(kindOfPet Tom cat) 'CxArg)
(v/ask? kb '(cat Tom) 'CxArg)                           ;=> true
(v/assert kb '(kindOfPet 5 cat) 'CxArg)
(let [r (v/why-not kb '(kindOfPet 5 cat) 'CxArg)]
  [(:reason r) (:type (:conviction r))])
;=> [:inert :arg-type]
```

**Why.**

- *Logical.* `(interArg eats 1 carnivore 2 meat)` demands meat only of a carnivore's food,
  where `(arg eats 2 meat)` would demand it of every eater's.
- *Engine.* The trigger side must be positively established, so silence about Rex's type
  leaves the declaration dormant. The derivation names the trigger membership as an
  ingredient, and retracting `(carnivore Rex)` withdraws `(meat Chunk)`.
- *Engine.* `argArg`, `interArgEqual` and `resultArg` are read as an `arg` row for the
  sentence in hand, so their conviction, their entailment and the derived membership's
  justification are `arg`'s own. The number `5` is convicted under `kindOfPet` as under an
  `arg` of `cat`. `interArgEqual` compares a value of one of five kinds (number, string,
  keyword, boolean, character) by `=`. `wff` refuses a symbol there, because a merge could
  change a symbol and the derivation would then depend on arrival order.
- *Engine.* `args` and `argAndRest` type an unbounded-arity tail, which has no largest
  position for an `arg` to name. A position-specific `arg` and a covering form both bind
  the position, and an argument there is held to both.
- *Maintenance.* A dependent type states the real constraint once. A broad type on each
  position states a weaker one and loses the derived membership.

**Why not the other ways.** A rule that concludes the dependent type from the sentence
derives what `argArg` derives and convicts nothing: a value or an application in the
position passes, where the declaration convicts it. The rule below concludes that a number
is a cat:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRule CxWell) 'CxUniverse)
(v/assert kb '(set/forwardRule (implies (kindOfPet ?x ?k) (?k ?x))) 'CxRule)
(v/assert kb '(kindOfPet 5 cat) 'CxRule)
(v/ask? kb '(kindOfPet 5 cat) 'CxRule)                  ;=> true
(v/ask? kb '(cat 5) 'CxRule)                            ;=> true
```

**Audit.** Run `kb-integrity` with `:categories #{:missing-arg}` over the change. Each
finding is `{:predicate P :arity n :missing [k …]}`, with `:arity` `:unbounded` for an
unbounded relation, naming the positions no declaration types; an untyped tail past
`arityMin` is `:rest`. `interArg` and `argArg` do not count as typing a position there. Read
`kb-quality`'s `:declarations :stranded` list, which names each declaration for a position
its predicate's arity does not have.
