# Generators

- **Covers:** a rule whose consequent is a rule; the holes a firing fills and the
  variables the generated rule keeps; the direction wrapper of the generated rule; nesting
  a level to fill a functor; and the exceptions and cycles a generator is refused for.
- **Not here:** the `predAll` family two of whose cells are generators →
  [Claims about kinds](claims-about-kinds.md), [Existentials](existentials.md); a head existential
  inside a generated rule → [Existentials](existentials.md); direction and placement of an
  ordinary rule → [Rules](rules.md).
- **Assumes:** [Asking the KB](asking.md), [Rules](rules.md), [Exceptions](exceptions.md).

A generator is a rule whose consequent is a rule. Each firing stores one ordinary rule,
with the variables the generator's antecedents bound filled in. The stored rule is keyed,
triggered and proved through the paths a hand-written rule takes.

## One generator, not a rule per pair

**Practice.** When a family of rules differs only in predicates, types or fillers that
facts in the KB name, write one generator over those facts instead of one rule per
member of the family.

**Example.** `core.txt` defines `predAllInstance` by a generator:

```clojure
(implies (predAllInstance ?pred ?indep ?fixed)
         (set/defaultRule (set/forwardRule (implies (?indep ?x) (?pred ?x ?fixed)))))
```

Each `predAllInstance` fact fills `?pred`, `?indep` and `?fixed`, and the firing stores a
default forward rule with concrete functors, concluding `(?pred x ?fixed)` for every
member `x` of `?indep`.

**What the engine concludes.** The session states a generator over `habitatOf` facts, one
penguin before the generator and one after the fill. The change retracts the fill.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(penguin Pingu) 'CxGen)
(v/assert kb '(implies (habitatOf ?type ?place) (set/forwardRule (implies (?type ?x) (livesIn ?x ?place))))
          'CxGen)
(def fill (v/assert kb '(habitatOf penguin Antarctica) 'CxGen))
(v/assert kb '(penguin Opus) 'CxGen)

;; the firing stored one rule with concrete functors, resting on the fill
(def minted '(set/forwardRule (implies (penguin ?x) (livesIn ?x Antarctica))))
(let [g (v/why kb (v/handle-of kb minted 'CxGen) {:content? true})]
  [(:root g) (map :because (get-in g [:nodes (:root g) :support]))])
;=> [(ist CxGen (implies (penguin ?var0) (livesIn ?var0 Antarctica))) ([(ist CxGen (habitatOf penguin Antarctica))])]
(set (v/query kb '(livesIn ?x Antarctica) 'CxGen))         ;=> #{{?x Pingu} {?x Opus}}

;; without the fill, the rule and its conclusions go
(v/retract! kb fill)
[(v/handle-of kb minted 'CxGen) (v/query kb '(livesIn ?x Antarctica) 'CxGen)]   ;=> [nil ()]
```

**Why.**

- *Logical.* The generator states the family once, as a claim about the facts that select
  its members, and each generated rule is an instance of that claim.
- *Engine.* The minted rule is justified by the firing, the antecedent handles plus the
  generator's own handle, and is not a premise, as a definition's companion rule is not
  ([Definitions](definitions.md#the-expansion-is-a-derived-rule)). `why` of the minted
  rule names the fill. Both chainers ask belief of a rule before using it, so retracting
  the fill un-believes the mint and every conclusion resting on it. A `:default` fill caps
  the mint's class, and a defeat of the fill hides the mint and its conclusions. Two
  generators that generate the same rule share one handle and add a justification each.
- *Order independence.* A newly stored generator joins over the facts already stored, and
  a newly minted rule is returned to the agenda the same way. Pingu, stated before the
  generator, and Opus, stated after the fill, are concluded alike.
- *Maintenance.* Only fills that occur become rules, and the family grows and shrinks with
  the facts. A hand-written family over `predicates × types` has a rule for every pair,
  occurring or not.

**Why not the other ways.** A rule with a variable in functor position of an antecedent
is refused `:not-indexable`: the antecedent index keys on a concrete symbol, and a
variable names none for an arriving fact to trigger.

```clojure run
(def kb (v/open-kb {}))
(try (v/assert kb '(set/forwardRule (implies (and (habitatOf ?type ?place) (?type ?x)) (livesIn ?x ?place)))
               'CxGen)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-indexable
```

A family written out by hand keeps its rules after the fact that justified one is
retracted.

**Audit.** For each family of three or more rules in a change that differ only in
constants, check whether a fact the KB states selects the members, and write the
generator over that fact.

## Holes and the generated rule's own variables

**Practice.** Name a variable in the generated rule with a variable the generator's
antecedents mention when the firing should fill it in. Give every other variable a name
no enclosing level mentions.

**Example.** `core.txt`'s `properCounterpart` generator fills `?pred` and `?proper` from
the fact it fires on, and leaves `?x` and `?y`, which no enclosing level mentions, to the
generated rule:

```clojure
(implies (properCounterpart ?pred ?proper)
         (set/forwardRule (implies (and (?pred ?x ?y) (not (?pred ?y ?x))) (?proper ?x ?y))))
```

**What the engine concludes.** The session states the habitat generator, its fill and two
penguins, then two generators that are not range-restricted. The change states a fill
whose generated rule cannot stand.

```clojure run
(def kb (v/open-kb {}))
(def gen (v/assert kb '(implies (habitatOf ?type ?place)
                         (set/forwardRule (implies (?type ?x) (livesIn ?x ?place))))
                   'CxGen))
(v/assert kb '(habitatOf penguin Antarctica) 'CxGen)
(v/assert kb '(penguin Pingu) 'CxGen)
(v/assert kb '(penguin Opus) 'CxGen)

;; ?type and ?place are holes, and ?x stays a variable of the generated rule
(set (v/query kb '(livesIn ?x Antarctica) 'CxGen))         ;=> #{{?x Pingu} {?x Opus}}

;; range restriction is checked on the generated rule, before any firing
(defn refusal [s]
  (try (v/assert kb s 'CxGen) (catch clojure.lang.ExceptionInfo e (:type (ex-data e)))))
(refusal '(implies (habitatOf ?type ?place) (set/forwardRule (implies (?type ?x) (livesIn ?x ?region)))))
;=> :not-range-restricted
(refusal '(implies (habitatOf ?type ?place) (set/forwardRule (implies (penguin ?x) (cold ?x)))))
;=> :not-range-restricted

;; an individual in the functor hole: the mint is dropped and recorded against the generator
(v/assert kb '(habitatOf Pingu Antarctica) 'CxGen)
(let [v (first (v/violations kb))] [(:violation v) (= gen (:rule v))])   ;=> [:naming true]
```

**Why.**

- *Engine.* Nothing in the spelling marks the two kinds apart; the split is computed. A
  variable an enclosing level's antecedents also mention is a hole, ground in what the
  firing generates. Every other variable belongs to the generated rule and survives as a
  variable, so `?x` ranges over both penguins. A hole may stand in functor position,
  because by mint time it holds a concrete predicate.
- *Engine.* Range restriction is checked one level in, on the generated rule, with the
  holes counted as bound. `?region` is bound by neither a hole nor the generated rule's
  antecedents, so that generator is refused at its assert. A level that fills no hole the
  levels above it had not filled is refused `:not-range-restricted`, because it would
  generate the same rule at every firing.
- *Engine.* Every mint runs the check list the assert entry point runs, with the holes
  substituted in. `(Pingu ?x)` fails the naming check, so the mint is dropped and recorded
  in `violations` under the generator's handle, never thrown. An exception escaping a
  firing would make the belief set depend on which rule fired first.

**Why not the other ways.** A variable reused by accident between levels becomes a hole
and is filled where the author meant a variable of the generated rule, so the generated
rule matches one value instead of all:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(implies (and (habitatOf ?type ?place) (surveyedBy ?place ?x))
                       (set/forwardRule (implies (?type ?x) (livesIn ?x ?place))))
          'CxGen)
(v/assert kb '(habitatOf penguin Antarctica) 'CxGen)
(v/assert kb '(surveyedBy Antarctica Byrd) 'CxGen)
(v/assert kb '(penguin Pingu) 'CxGen)
(v/query kb '(livesIn ?x Antarctica) 'CxGen)                ;=> ()
```

**Audit.** After a load, read `violations` for a dropped mint, and fix the generator or
the fill it names.

## The generated rule's direction

**Practice.** Write the direction wrapper of the generated rule inside the consequent when
the generated rule should run other than forward. Leave the generator itself bare;
`set/inertRule` on the generator states a generator that never fires.

**Example.** `core.txt` maps an arity to a relation-wide class with two generators over
one fact. The first generates a forward-only rule:

```clojure
(implies (relationTypeByArity ?type ?arity)
         (set/forwardOnlyRule (implies (arity ?relation ?arity) (?type ?relation))))
```

The second generates the converse as a lazy-forward rule, so a query for `(arity R n)`
of a class member, and a forward rule's `(arity ?r ?n)` antecedent, is proved from the
membership and nothing is stored:

```clojure
(implies (relationTypeByArity ?type ?arity)
         (set/lazyForwardRule (implies (?type ?relation) (arity ?relation ?arity))))
```

**What the engine concludes.** The first session reads the two shipped generated rules.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxGen CxWell) 'CxUniverse)
(v/assert kb '(arity bordersOn 2) 'CxGen)
(v/assert kb '(binary adjoins) 'CxGen)

;; the forward-only rule classifies; the lazy-forward converse is proved when asked
(v/ask? kb '(binary bordersOn) 'CxGen)                      ;=> true
[(v/handle-of kb '(arity adjoins 2) 'CxGen) (v/query? kb '(arity adjoins 2) 'CxGen {:max-depth 1})]
;=> [nil true]
```

The second session generates a rule with no wrapper. The change generates the same rule
with `set/backwardRule` inside the consequent, in a second KB.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(implies (habitatOf ?type ?place) (implies (?type ?x) (livesIn ?x ?place))) 'CxGen)
(v/assert kb '(habitatOf penguin Antarctica) 'CxGen)
(v/assert kb '(penguin Pingu) 'CxGen)

;; a generated rule with no wrapper forward-chains: its conclusion is stored
(:level (v/escalate kb '(livesIn Pingu Antarctica) 'CxGen)) ;=> 2

;; the wrapper inside the consequent makes the generated rule backward
(def kb2 (v/open-kb {:space 2}))
(v/assert kb2 '(implies (habitatOf ?type ?place) (set/backwardRule (implies (?type ?x) (livesIn ?x ?place))))
          'CxGen)
(v/assert kb2 '(habitatOf penguin Antarctica) 'CxGen)
(v/assert kb2 '(penguin Pingu) 'CxGen)
[(v/query kb2 '(livesIn Pingu ?p) 'CxGen) (v/query kb2 '(livesIn Pingu ?p) 'CxGen {:max-depth 1})]
;=> [() [{?p Antarctica}]]

;; the same wrapper on the generator is refused
(try (v/assert kb2 '(set/backwardRule (implies (habitatOf ?type ?place)
                                               (set/forwardRule (implies (?type ?x) (livesIn ?x ?place)))))
               'CxGen)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-indexable
```

**Why.**

- *Engine.* A generated rule with no wrapper is stored as `set/forwardRule` would store
  it, forward and backward. A generator exists to materialize, so its product
  forward-chains, where a bare rule an author asserts is backward-only
  ([Rules](rules.md#forward-or-backward)). `(livesIn Pingu Antarctica)` is therefore
  stored and answers at level 2 ([Asking the KB](asking.md#the-level-that-answers)).
- *Engine.* A wrapper inside the consequent rides through substitution and sets the
  direction of the stored rule: `set/backwardRule` leaves the conclusion unstored until a
  query expands the rule. `set/forwardOnlyRule`, `set/lazyForwardRule` and `set/inertRule`
  ride there the same way, and `set/defaultRule` makes the generated rule defeasible.
- *Engine.* The generator defaults to forward even when bare. Its consequent predicate is
  `implies`, which no goal asks for, so a backward generator would fire in neither
  engine, and `set/backwardRule` on a generating level is refused `:not-indexable`.
- *Engine.* In the example, `set/forwardRule` on the first generated rule would give it a
  backward half, and that half and the converse would form a backward cycle between
  `arity` and the class. `set/forwardOnlyRule` keeps the first rule out of backward
  proofs. The lazy-forward converse stores nothing, so `(arity adjoins 2)` has no handle
  and is proved at depth 1.

**Why not the other ways.** A wrapper outside the generator sets the generator's own
direction, not the generated rule's. `set/backwardRule` there is refused, and
`set/forwardRule` there restates the generator's default and leaves the generated rule at
its own default.

**Audit.** For each generated rule, name the engine that should run it and check that
the wrapper inside the consequent says so, or that forward is the engine meant.

## Nesting to fill a functor

**Practice.** When a generated rule needs a functor that a literal beside it binds, move
that literal one level out, so the functor becomes a hole of the level that encloses the
rule using it.

**Example.** A composed generator over temporary predicates. The middle level binds
`?type`, and the innermost rule uses it as a functor:

```clojure composed
(implies (tmpBridge ?ipred ?tpred)
         (implies (?tpred ?type ?val)
                  (implies (?type ?instance) (?ipred ?instance ?val))))
```

**What the engine concludes.** The session states the nested generator over a typical
colour, one swan and its type's colour, then the flattened form. The change retracts the
typical colour.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(implies (bridgesTo ?ipred ?tpred)
                       (implies (?tpred ?type ?val)
                                (implies (?type ?instance) (?ipred ?instance ?val))))
          'CxGen)
(v/assert kb '(bridgesTo colourOf typicalColour) 'CxGen)
(def tc (v/assert kb '(typicalColour swan White) 'CxGen))
(v/assert kb '(swan Sam) 'CxGen)

;; each level fills a hole and stores the level below it
(some? (v/handle-of kb '(implies (typicalColour ?t ?v) (implies (?t ?i) (colourOf ?i ?v))) 'CxGen))
;=> true
(some? (v/handle-of kb '(implies (swan ?i) (colourOf ?i White)) 'CxGen))   ;=> true
(v/ask? kb '(colourOf Sam White) 'CxGen)                    ;=> true

;; the two inner antecedents in one rule leave a variable functor
(try (v/assert kb '(implies (bridgesTo ?ipred ?tpred)
                            (implies (and (?tpred ?type ?val) (?type ?instance)) (?ipred ?instance ?val)))
               'CxGen)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-indexable

(v/retract! kb tc)
(v/ask? kb '(colourOf Sam White) 'CxGen)                    ;=> false
```

**Why.** A hole is ground before the rule holding it is stored. A variable bound by a
literal beside it is not, because both literals are stored in one rule. With the two
literals in one antecedent, the stored rule has a variable functor and is refused
`:not-indexable`. With the literal one level out, every level that reaches the index has
concrete functors at its antecedents, and the generators above it are filed under
`implies`. Retracting the typical colour takes out the swan rule its firing minted, and
the colour with it. Nesting is not capped: a variable belongs to the outermost level
whose antecedents mention it, and every level owes the checks a generator owes.

**Why not the other ways.** One rule per value of `?type` restates the family the middle
level generates.

**Audit.** Each level of a nested generator fills at least one hole that no level above
it fills.

## Exceptions and cycles

**Practice.** Put an exception to a generated rule inside the generated rule as an
`unknown` antecedent, or on the outermost generator as an `exceptWhen` that states when
the generator does not fire. Keep the generators of a KB acyclic.

**Example.** A composed habitat generator over temporaries, whose generated rule leaves out
a captive animal:

```clojure composed
(implies (tmpHabitatOf ?type ?place)
         (set/forwardRule (implies (and (?type ?x) (unknown (tmp_captive ?x))) (livesIn ?x ?place))))
```

**What the engine concludes.** The session tries an `exceptWhen` on a generated level,
states the exception as an `unknown` instead, states a second generator with its
`exceptWhen` outermost, and tries a generator that closes a cycle. The change states the
outer exception's condition.

```clojure run
(def kb (v/open-kb {}))
(defn refusal [s]
  (try (v/assert kb s 'CxGen) (catch clojure.lang.ExceptionInfo e (:type (ex-data e)))))

;; an exceptWhen on the generated level is refused
(refusal '(implies (habitatOf ?type ?place)
                   (exceptWhen (captive ?x) (set/forwardRule (implies (?type ?x) (livesIn ?x ?place))))))
;=> :not-well-formed

;; the same exception as an unknown antecedent of the generated rule
(v/assert kb '(implies (habitatOf ?type ?place)
                       (set/forwardRule (implies (and (?type ?x) (unknown (captive ?x))) (livesIn ?x ?place))))
          'CxGen)
(v/assert kb '(habitatOf penguin Antarctica) 'CxGen)
(v/assert kb '(penguin Pingu) 'CxGen)
(v/assert kb '(penguin Opus) 'CxGen)
(v/assert kb '(captive Opus) 'CxGen)
[(v/ask? kb '(livesIn Pingu Antarctica) 'CxGen) (v/ask? kb '(livesIn Opus Antarctica) 'CxGen)]
;=> [true false]

;; an exceptWhen on the outermost generator
(v/assert kb '(exceptWhen (extinct ?type)
                (implies (habitatOf ?type ?place) (set/forwardRule (implies (?type ?x) (nativeTo ?x ?place)))))
          'CxGen)
(v/ask? kb '(nativeTo Pingu Antarctica) 'CxGen)             ;=> true

;; a generator reading livesIn and generating a habitatOf rule closes a cycle
(refusal '(implies (livesIn ?a ?place) (set/forwardRule (implies (visits ?b ?place) (habitatOf ?b ?place)))))
;=> :not-stratified

(v/assert kb '(extinct penguin) 'CxGen)
(v/ask? kb '(nativeTo Pingu Antarctica) 'CxGen)             ;=> false
```

**Why.**

- *Engine.* An `exceptWhen` is a separate meta-sentex keyed by the rule's handle, stored
  by the assert path, which a firing does not run. An `exceptWhen` on a generated level
  would mint a rule whose exception had been lost, so the generator is refused
  `:not-well-formed`. An `unknown` antecedent lives in the rule sentence and survives
  substitution, so the captive penguin is excepted.
- *Engine.* An `exceptWhen` on the outermost generator undercuts its firing, so the
  extinct type's rule is not believed and its conclusions go
  ([Exceptions](exceptions.md#the-exception-goes-on-the-rule)).
- *Engine.* One generator feeds another when its innermost conclusion is a predicate the
  other reads in an antecedent it generates from. The feed reads the conclusion at each
  argument arrangement its predicate licences, so a symmetric predicate's mirror counts,
  and a stored forward rule whose antecedent the conclusion unifies with carries the feed
  to its consequent. A path of feeds that returns to the generator it starts from is a
  cycle, and the generator that closes it is refused `:not-stratified`. A feed with no
  path back is a finite chain and passes. Each generator's assert walks the feeds over
  every stored generator, so the cycle is refused in either arrival order. A nested
  generator generates one level further and stops; a cycle would generate without end, so
  the refusal is on the cycle and not on depth.

**Why not the other ways.** A depth cap on a generator cycle would make the rules stored
depend on the cap, and on which generator fired first.

**Audit.** `assert` refuses both cases, so a generator that loads clean meets them. For
each exception the author meant for a generated rule, find it inside the rule or on the
outermost level.
