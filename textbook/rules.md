# Rules

- **Covers:** when knowledge is a rule and when it is a taxonomy edge or a declaration;
  forward and backward direction; antecedents that guard a conclusion's argument types;
  the canonical form a rule is stored in; the supported antecedent every firing needs;
  and where a firing's conclusion is placed.
- **Not here:** a rule's exception → [Exceptions](exceptions.md); a definition expanding
  into rules → [Definitions](definitions.md); negation as failure in an antecedent →
  [Negation](negation.md); a rule concluding a rule → [Generators](generators.md); why a
  predicate `genl` can widen argument types → [The predicate hierarchy](predicate-hierarchy.md).
- **Assumes:** [Asking the KB](asking.md), [The economy of statements](economy.md),
  [The predicate hierarchy](predicate-hierarchy.md),
  [Relation properties](relation-properties.md), [Contexts](contexts.md),
  [Strength](strength.md).

Part VIII adds rules and the patterns built on them. The chapters before it state a rule where a section
needs one. This chapter says when knowledge is a rule and how a rule runs, and the
chapters after it build exceptions, dilemmas, definitions, negation, existentials,
generators, change over time and agents on rules.

A rule is a sentex: `(implies (and <antecedent> …) <consequent>)` in a context. It has a
handle, TMS support and retraction like a fact. Its handle is the informant of every
justification it licenses, and a justification is valid only while its rule is
believed, so retracting the rule withdraws everything it alone supported. Every rule is
range-restricted: each consequent variable appears in an antecedent, so a fired
conclusion is ground.

## Rule, edge or declaration

**Practice.** Before writing a rule, ask whether a `genl` edge or a declaration says the
same thing. A subtype relation between types is a `genl` edge. One predicate specializing
another is a predicate `genl` edge. Transitivity, symmetry and inverses are the
declarations `transitive`, `symmetric` and `inverse`. Write a rule only for what no edge
and no declaration states.

**Example.** `life.txt` declares the transitivity of `ancestorOf`, and `CxKinship.txt`
states its base link as a predicate edge:

```clojure
(set/monotonic (transitive ancestorOf))
(genl parentOf ancestorOf)
```

The grandparent link is a join over two facts, which no declaration states, so
`CxKinship.txt` writes it as a rule:

```clojure
(set/forwardRule (implies (and (parentOf ?x ?y) (parentOf ?y ?z)) (grandparentOf ?x ?z)))
```

**What the engine concludes.** The session states two parent links and reads the
ancestry the edge and the declaration give beside the grandparent link the rule gives.
The change retracts one link.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRule CxWell) 'CxUniverse)
(v/assert kb '(parentOf Ann Bob) 'CxRule)
(v/assert kb '(parentOf Bob Cid) 'CxRule)

;; the edge and the declaration: answered at the read, stored nowhere
(v/ask? kb '(ancestorOf Ann Cid) 'CxRule)                   ;=> true
(v/handle-of kb '(ancestorOf Ann Cid) 'CxRule)              ;=> nil
(:level (v/escalate kb '(ancestorOf Ann Cid) 'CxRule))      ;=> 5

;; the rule: its conclusion stored at the write
(v/ask? kb '(grandparentOf Ann Cid) 'CxRule)                ;=> true
(some? (v/handle-of kb '(grandparentOf Ann Cid) 'CxRule))   ;=> true
(:level (v/escalate kb '(grandparentOf Ann Cid) 'CxRule))   ;=> 2

;; retracting one link withdraws both answers
(v/retract! kb (v/handle-of kb '(parentOf Bob Cid) 'CxRule))
[(v/ask? kb '(ancestorOf Ann Cid) 'CxRule) (v/ask? kb '(grandparentOf Ann Cid) 'CxRule)]
;=> [false false]
```

**Why.**

- *Logical.* `(transitive ancestorOf)` and the transitivity rule it abbreviates entail the
  same sentences. The declaration states the property of the relation, and the rule
  states one consequence of the property per pair.
- *Engine.* A declared-transitive predicate is metadata only, so an `ancestorOf` assert
  is an ordinary fact assert. `TransitivePredicateProver` walks the believed facts at the
  read, so `(ancestorOf Ann Cid)` answers at level 5 and has no handle
  ([Asking the KB](asking.md#the-level-that-answers)). A forward rule stating the same
  transitivity would store one derived sentex per pair the walk already answers.
- *Engine.* The grandparent rule is a join no declaration states. Its conclusion is
  stored at the write, so it answers at level 2, the level of a stated fact.
- *Engine.* The `genl` and `genlCx` closures are cached and kept current through every
  edge change, so a rule reading `(genl ?a ?b)` answers from the closure without a rule
  of its own.
- *Maintenance.* Retracting `(parentOf Bob Cid)` withdraws both answers. The walk no
  longer reaches Cid, and the firing's justification loses one of its handles. A
  declaration retracts in one sentence. `kb-integrity`'s `:rule-macro` category reads
  every stored rule and reports each declaration whose shape the rule matches. The shapes
  are `transitive`, `symmetric`, `inverse`, `commutativeInArgs`, a predicate `genl`,
  `arg`, `intersection`, `transitiveInArg`, `transitiveInArgInverse` and the two
  *Instance* generators.

**Why not the other ways.** A hand-written transitivity rule, run forward, materializes
the closure as stored sentexes, one per reachable pair; run backward, it re-derives the
chain by search on every query. Either way it states twice what the declaration states,
which **state it once** forbids. A type subsumption written as a rule from one type
literal to another bypasses the `genl` closure. The session writes `puppy` below `dog` as
a rule, then replaces the rule with the edge:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRule CxWell) 'CxUniverse)
(v/assert kb '(set/forwardRule (implies (puppy ?x) (dog ?x))) 'CxRule)
(v/assert kb '(puppy Rex) 'CxRule)
(v/assert kb '(building Hut) 'CxRule)

;; the rule concludes the membership, and the closure and the separation miss the edge
(v/ask? kb '(dog Rex) 'CxRule)                              ;=> true
(v/ask? kb '(genl puppy animal) 'CxRule)                    ;=> false
(v/ask? kb '(not (puppy Hut)) 'CxRule)                      ;=> false
(map :declaration (:rule-macro (v/kb-integrity kb #{} 'CxRule {:categories #{:rule-macro}})))
;=> ((genl puppy dog))

;; the edge in place of the rule
(v/retract! kb (v/handle-of kb '(set/forwardRule (implies (puppy ?x) (dog ?x))) 'CxRule))
(v/assert kb '(genl puppy dog) 'CxRule {:strength :monotonic})
(:level (v/escalate kb '(dog Rex) 'CxRule))                 ;=> 4
(v/ask? kb '(genl puppy animal) 'CxRule)                    ;=> true
(v/ask? kb '(not (puppy Hut)) 'CxRule)                      ;=> true
```

The rule stores `(dog Rex)` and states nothing about the two types. The `genl` closure,
the separation of animals from buildings, the argument-type checks and the audits read
edges, so none of them reads the rule. The edge gives the membership at level 4 with
nothing stored, and the separation then denies `puppy` of a building.

**Audit.** Run `kb-integrity` over the change. Each `:rule-macro` finding becomes the
declaration it names, or the KB banks the decline with `(acknowledgedFinding :rule-macro
(Quote D) "<reason>")` over the suggested declaration `D` (**bank the decision**).
`kb-quality`'s `:subsumption` reading lists rules another stored rule already covers.

## Forward or backward

**Practice.** Leave a rule bare, which makes it backward-only, unless something needs its
conclusions stored. Wrap it `set/forwardRule` when a negation-as-failure antecedent, an
exception or an aggregate reads its conclusion, or when its extent is bounded and a
stored conclusion is wanted at every read. Backward search has no ancestor-goal guard, so
a backward use of a rule that poses its own antecedent as a goal expands until the depth
bound stops it. While that absence holds, wrap such a rule `set/forwardOnlyRule`. Wrap it
`set/lazyForwardRule` when only positive antecedents of forward rules read its
conclusion. Wrap a forward rule in `set/oneJustificationRule`, outside its direction
wrapper, when one conclusion has many firings. Use `set/backwardRule` to state the
backward choice explicitly, and `set/inertRule` for a rule that must never fire.

**Example.** `CxChange.txt` is the theory of change that
[Change over time](change-over-time.md#inertia-and-its-two-directions) presents. It writes
the rule concluding `clipped` as a `set/forwardRule`: its extent is bounded by the
terminating events times the moment pairs the narrative orders, and each stored
conclusion records why inertia stopped. It writes the inertia rule concluding `holdsAt`
as a `set/backwardRule`, because a fluent holds at every moment between its start and its
end. Change over time quotes both rules.

`core.txt` writes the bridge from `commutative` to `symmetric` as its one forward-only
rule:

```clojure
(set/forwardOnlyRule (implies (and (commutative ?p) (predicate ?p) (arity ?p 2)) (symmetric ?p)))
```

`core.txt`'s intersection generators wrap each membership rule they generate in
`set/oneJustificationRule`:

```clojure
(implies (and (intersection ?combined ?type1 ?type2) (arity ?combined 2))
         (set/oneJustificationRule
          (implies (and (?type1 ?x ?y) (?type2 ?x ?y)) (?combined ?x ?y))))
```

[Generators](generators.md) quotes the lazy-forward converse of the arity class rule.

**What the engine concludes.** The session states a bare rule concluding `has_child`
and a forward rule with the antecedent `(unknown (has_child ?x))`, which holds while
`(has_child ?x)` is not derivable ([Negation](negation.md) introduces it). The change
re-asserts the first rule wrapped `set/forwardRule`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRule CxWell) 'CxUniverse)
(def bare (v/assert kb '(implies (parentOf ?x ?y) (has_child ?x)) 'CxRule))
(v/assert kb '(set/forwardRule (implies (and (person ?x) (unknown (has_child ?x))) (childless ?x)))
          'CxRule)
(v/assert kb '(person Ann) 'CxRule)
(v/assert kb '(parentOf Ann Bob) 'CxRule)

;; a bare rule is backward: only a read that expands rules finds its conclusion
(v/ask? kb '(has_child Ann) 'CxRule)                        ;=> false
(v/query? kb '(has_child Ann) 'CxRule {:max-depth 1})       ;=> true
(:level (v/escalate kb '(has_child Ann) 'CxRule))           ;=> 7

;; the unknown antecedent does not expand the rule, so it reads the conclusion as absent
(v/ask? kb '(childless Ann) 'CxRule)                        ;=> true

;; the same rule wrapped forward is the same rule, now run by both engines
(= bare (v/assert kb '(set/forwardRule (implies (parentOf ?x ?y) (has_child ?x))) 'CxRule))
;=> true
(:level (v/escalate kb '(has_child Ann) 'CxRule))           ;=> 2
(v/ask? kb '(childless Ann) 'CxRule)                        ;=> false
(let [r (v/why-not kb '(childless Ann) 'CxRule)]
  [(:reason r) (map :verdict (:support r))])
;=> [:unsupported (:guard)]
```

<!-- figure {:page :why :sentence (childless Ann) :ctx CxRule} -->
![The stored `(has_child Ann)` blocks the justification of `(childless Ann)` through the rule's `unknown` antecedent.](figures/rules-1.svg)

**Why.**

- *Engine.* Forward chaining stores one conclusion per match, which on a large KB is
  intractable unless the extent is bounded, so a bare rule forward-chains only when its
  author asks. A backward rule concludes only while a search looks for its consequent,
  so `(has_child Ann)` answers at level 7 alone. `set/forwardRule` adds forward chaining
  and keeps the backward use: its engines are both.
- *Engine.* An `unknown` antecedent, an `exceptWhen` query ([Exceptions](exceptions.md))
  and an aggregate body
  ([Agents and hypotheses](agents-and-hypotheses.md#a-count-or-a-sum-in-a-rule)) run over
  the prover registry, which expands no rule
  ([Asking the KB](asking.md#which-read-reaches-the-answer)). They read a conclusion only
  when it is stored, so the bare rule left Ann `childless` though she has a child. Once
  the rule is forward, `(has_child Ann)` is stored, the `unknown` fails, and the firing's
  one justification reads `:guard`. Inertia's `unknown` joins the antecedents of
  `clipped` for the same reason: a backward `clipped` would be invisible to it, and every
  fluent would persist for ever.
- *Engine.* `symmetric` is a `genl` spec of `commutative`, so backward proof offers the
  bridge as a candidate for the goal `(commutative ?p)`, the goal the bridge's own first
  antecedent poses. `set/forwardOnlyRule` keeps the engines `#{:forward}`, and no
  backward proof uses the rule.
- *Engine.* A lazy-forward rule fires on no datum and stores nothing. A forward rule's
  antecedent on the predicate it concludes is proved inside the join, and the firing's
  justification rests on the lazy rule and the handles its join read. An `unknown`, an
  `exceptWhen` and an aggregate do not read its conclusions, which are not stored.
- *Engine.* A forward firing of a `set/oneJustificationRule` rule places nothing where a
  stored justification of the rule for the same conclusion stands at every reader,
  carries no guard defeat at the conclusion's context, and outranks it. A thing stated in
  k subtypes of each part of an intersection matches the membership rule over k² pairs,
  and the wrapper stores one of those firings. Every reader believes what the unwrapped
  rule gives it, at the same class
  (`intersection_test/a-tagged-rule-reads-as-the-untagged-rule-at-every-reader`).
- *Order independence.* Re-asserting one rule under two spellings dedups to one handle,
  as the session's `=` shows. Its engines are the union of the spellings seen, read from
  content rather than arrival order. Removing a direction a rule has acquired takes a
  retraction and a re-assert.
- *Maintenance.* An inert rule is believed and indexed under all its predicates, so a
  reader finds it by its terms. It states a definition without running it
  (**represent the definition**).

**Why not the other ways.** Making every rule forward stores conclusions nobody reads
and multiplies with the extent. Making every rule backward leaves the NAF, exception and
aggregate readers with nothing to read, as `(childless Ann)` shows.

**Audit.** For each forward rule, name its bounded extent or the reader that needs it
stored. For each `unknown`, `exceptWhen` or aggregate body, the rules concluding what it
reads are forward, and none is lazy-forward.

## Guarded antecedents

**Practice.** When a rule concludes a predicate whose argument types are narrower than
what its other antecedents guarantee, add an antecedent per argument naming the type that
argument needs. Each argument gets its own guard, because two positions can need two
types.

**Example.** `CxSocial.txt` reads acquaintance from kinship only between persons:

```clojure
(set/defaultRule (set/forwardRule (implies (and (kinOf ?x ?y) (person ?x) (person ?y)) (knows ?x ?y))))
```

**What the engine concludes.** The session states two siblings who are persons and two
who are dogs. The change retracts one person's membership.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRule CxWell) 'CxUniverse)
(v/assert kb '(person Ann) 'CxRule)
(v/assert kb '(person Bob) 'CxRule)
(v/assert kb '(siblingOf Ann Bob) 'CxRule)
(v/assert kb '(dog Rex) 'CxRule)
(v/assert kb '(dog Max) 'CxRule)
(v/assert kb '(siblingOf Rex Max) 'CxRule)

;; both pairs are kin, through siblingOf's genl edge
[(v/ask? kb '(kinOf Ann Bob) 'CxRule) (v/ask? kb '(kinOf Rex Max) 'CxRule)]
;=> [true true]

;; the guards admit the persons only
[(v/ask? kb '(knows Ann Bob) 'CxRule) (v/ask? kb '(knows Rex Max) 'CxRule)]
;=> [true false]
(v/ask? kb '(person Rex) 'CxRule)                           ;=> false

;; without Bob's membership, a guard fails for the pair
(v/retract! kb (v/handle-of kb '(person Bob) 'CxRule))
[(v/ask? kb '(kinOf Ann Bob) 'CxRule) (v/ask? kb '(knows Ann Bob) 'CxRule)]
;=> [true false]
```

**Why.**

- *Logical.* `kinOf` relates causal individuals, and `knows` relates two persons. The
  guarded rule concludes `knows` exactly where both ends are known persons, which is the
  claim the author means.
- *Engine.* `kinOf` holds for the dogs, so the rule's first antecedent matches both
  pairs. The guards `(person ?x)` and `(person ?y)` fail for Rex and Max, and the rule
  fires once. A guard is an antecedent like any other, so the conclusion rests on the
  membership it read and goes when the membership goes.
- *Engine.* Under the entailing reading, an `arg` declaration derives the type it names
  for the argument a fact puts there
  ([Argument types](argument-types.md#arg-and-genlarg)). `knows` declares `person` at
  both positions, so a `knows` conclusion about a dog would derive that the dog is a
  person. Where a separation rules `person` out, the conclusion is held inert instead.
- *Maintenance.* This is **different-type genl** in rule form. A predicate edge
  `(genl kinOf knows)` would make every kinship a `knows` tuple, and `kb-integrity`'s
  `:genl-arg-widening` reports such an edge.

**Why not the other ways.** A predicate `genl` between the two widens types silently. An
unguarded rule does the same through the conclusion's `arg` declarations:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRule CxWell) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxRule)
(v/assert kb '(dog Max) 'CxRule)
(v/assert kb '(siblingOf Rex Max) 'CxRule)
(v/assert kb '(set/defaultRule (set/forwardRule (implies (kinOf ?x ?y) (knows ?x ?y))))
          'CxRule)

(v/ask? kb '(knows Rex Max) 'CxRule)                        ;=> true
(v/ask? kb '(person Rex) 'CxRule)                           ;=> true
(let [g (v/why kb (v/handle-of kb '(person Rex) 'CxRule) {:content? true})]
  (set (map :because (get-in g [:nodes (:root g) :support]))))
;=> #{[(ist CxUniverse (arg knows 1 person)) (ist CxRule (knows Rex Max))]
;     [(ist CxUniverse (arg knows 2 person)) (ist CxRule (knows Max Rex))]}
```

The dog is a person in `CxRule`, by two justifications, one per position of `knows`.
`kinOf` is symmetric, so the rule concludes the pair in both orders.

**Audit.** For each rule, compare each consequent argument's declared type with what the
antecedents establish for that variable. A gap is a missing guard.

## Canonical form

**Practice.** Write a rule in its natural form, in any antecedent order and with any
variable names. Write a disjunctive condition as an `or` in the antecedent and a
conjunctive conclusion as an `and` in the consequent. Keep the order of evaluable
literals and of a recursive literal as written, since the engine keeps it.

**Example.** One rule with a disjunctive antecedent, over `CxKinship`'s vocabulary: a
sibling or a first cousin is close kin.

```clojure composed
(set/forwardRule
  (implies (or (and (parentOf ?p ?x) (parentOf ?p ?y) (different ?x ?y))
               (and (parentOf ?p ?x) (siblingOf ?p ?q) (parentOf ?q ?y)))
           (closeKinOf ?x ?y)))
```

Each alternative joins several literals, so neither rule the engine stores restates an
edge or a declaration. An `or` antecedent whose alternatives split into rules that each
restate an edge states the edges in a longer form. `(or (fatherOf ?child ?parent)
(motherOf ?child ?parent))` ⇒ `(parentOf ?parent ?child)` splits into one rule per
alternative, and each states what `(genlInverse fatherOf parentOf)` or
`(genlInverse motherOf parentOf)` states ([The predicate hierarchy](predicate-hierarchy.md)).
`CxKinship.txt` states the two edges, the form
[Rule, edge or declaration](#rule-edge-or-declaration) asks for.

**What the engine concludes.** The session asserts the rule, restates its sibling
alternative under other variable names and another antecedent order, and states one
family. The change retracts the restated alternative.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRule CxWell) 'CxUniverse)
(def close-kin
  (v/assert kb '(set/forwardRule
                 (implies (or (and (parentOf ?p ?x) (parentOf ?p ?y) (different ?x ?y))
                              (and (parentOf ?p ?x) (siblingOf ?p ?q) (parentOf ?q ?y)))
                          (closeKinOf ?x ?y)))
            'CxRule))
(count close-kin)                                           ;=> 2

;; the sibling alternative, respelled, is one of the two stored rules
(def sibling-rule
  (v/assert kb '(set/forwardRule
                 (implies (and (parentOf ?parent ?b) (parentOf ?parent ?a) (different ?a ?b))
                          (closeKinOf ?a ?b)))
            'CxRule))
(contains? (set close-kin) sibling-rule)                    ;=> true

(v/assert kb '(parentOf Ann Bob) 'CxRule)
(v/assert kb '(parentOf Ann Cy) 'CxRule)
(v/assert kb '(siblingOf Ann Dee) 'CxRule)
(v/assert kb '(parentOf Dee Eve) 'CxRule)
[(v/ask? kb '(closeKinOf Bob Cy) 'CxRule) (v/ask? kb '(closeKinOf Bob Eve) 'CxRule)]
;=> [true true]

;; retracting one handle retracts one alternative
(v/retract! kb sibling-rule)
[(v/ask? kb '(closeKinOf Bob Cy) 'CxRule) (v/ask? kb '(closeKinOf Bob Eve) 'CxRule)]
;=> [false true]
```

<!-- figure {:page :why :sentence (closeKinOf Bob Eve) :ctx CxRule} -->
![The stored rule that concludes `(closeKinOf Bob Eve)` is the cousin alternative of the `or`.](figures/rules-2.svg)

**Why.**

- *Engine.* The rule index keys a rule by its antecedent and consequent predicates, and
  an `or` or an `and` names no predicate. A disjunctive antecedent therefore distributes
  to one rule per alternative, to disjunctive normal form, and `assert` returns the
  handles as a vector. A conjunctive consequent splits into one rule per conjunct, and
  the two together store the product.
- *Engine.* Variables are renamed by first occurrence and antecedents sorted
  structurally, so the respelled sibling rule dedups to a handle the first `assert`
  returned. Evaluable literals (`lessThan`, `unknown`, the aggregates and the rest of the
  deferred set) and the recursive literal of a recursive rule keep the author's order,
  because their position decides what is bound when they run.
- *Order independence.* Two authors who write one rule with different variable names or
  antecedent orders store one rule, so the KB's beliefs do not depend on which spelling
  arrived first.
- *Maintenance.* Retracting one handle of an expansion retracts that alternative, so the
  siblings Bob and Cy lose their link and the cousins Bob and Eve keep theirs.
  Retracting the written rule means retracting every handle `assert` returned.

**Why not the other ways.** Splitting a rule by hand into its alternatives states the
same knowledge in more sentences, with nothing recording that they are one rule.

**Audit.** For each rule written with `or` or `and`, the change keeps the vector of
handles `assert` returned, or states the alternatives as the rule was written.

## A firing needs one supported antecedent

**Practice.** Give every rule at least one antecedent matched against stored content.
A computed literal (a value kind such as `integer`, a comparison such as `lessThan`, an
arithmetic `evaluate`) tests or computes from what that antecedent binds.

**Example.** `CxKinship.txt` reads two birth years, then compares them:

```clojure
(set/backwardRule
  (implies (and (birthYearOf ?x ?bx) (birthYearOf ?y ?by) (lessThan ?bx ?by))
           (olderThan ?x ?y)))
```

`birthYearOf` is a `birthDate` at the precision of a year. life.txt's rules conclude it
from a `birthDate` stated as a `YearFn`, `MonthFn`, `DayFn` or `InstantFn` term, so a
birth date stated to the day reaches this rule too.

**What the engine concludes.** The session writes a forward rule of the same shape over
siblings, and a rule whose one antecedent is computed. The change retracts a birth year.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxRule CxWell) 'CxUniverse)
(v/assert kb '(set/forwardRule
               (implies (and (siblingOf ?x ?y) (birthYearOf ?x ?bx) (birthYearOf ?y ?by)
                             (lessThan ?bx ?by))
                        (elderSiblingOf ?x ?y)))
          'CxRule)
(v/assert kb '(siblingOf Ann Bob) 'CxRule)
(v/assert kb '(birthYearOf Ann 1950) 'CxRule)
(v/assert kb '(birthYearOf Bob 1955) 'CxRule)

;; the conclusion rests on the three stored facts, and on nothing for lessThan
(v/ask? kb '(elderSiblingOf Ann Bob) 'CxRule)               ;=> true
(let [g (v/why kb (v/handle-of kb '(elderSiblingOf Ann Bob) 'CxRule) {:content? true})]
  (map :because (get-in g [:nodes (:root g) :support])))
;=> ([(ist CxRule (birthYearOf Ann 1950)) (ist CxRule (birthYearOf Bob 1955))
;     (ist CxRule (siblingOf Ann Bob))])

;; a rule whose antecedents are all computed is refused
(try (v/assert kb '(set/forwardRule (implies (lessThan ?bx ?by) (earlierYear ?bx ?by))) 'CxRule)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :naf-not-closed

(v/retract! kb (v/handle-of kb '(birthYearOf Bob 1955) 'CxRule))
(v/ask? kb '(elderSiblingOf Ann Bob) 'CxRule)               ;=> false
```

**Why.**

- *Engine.* A firing's justification names the handles its antecedents were read from,
  and retraction withdraws the conclusion when any of them goes. A computed antecedent
  may answer with empty support: `(lessThan 1950 1955)` holds by arithmetic and names no
  handle. The join accepts that answer, and `planned-join` drops the firing when the
  combined handles of all its antecedents are empty.
- *Engine.* A rule in which nothing binds a computed literal's input is refused at assert
  (`:naf-not-closed`). Backward, the literal would find nothing to enumerate, and forward
  it would throw mid-fixpoint.
- *Maintenance.* Each conclusion rests on a stored fact, so retracting that fact
  withdraws the conclusion, and `why` shows the fact.

**Why not the other ways.** A rule built from computed literals alone has nothing to fire
on, as the refusal shows. A sufficient definition whose condition is wholly computed
expands to no forward rule for the same reason, and a prover answers it at query time
instead ([Definitions](definitions.md#a-computed-condition)).

**Audit.** In each rule, name the antecedent that binds each variable a computed literal
reads, before that literal in the written order.

## Placement: a rule names no target context

**Practice.** Write a consequent plainly. A forward firing places its conclusion in the
maximal contexts that see the rule and every fact it matched. To make conclusions
visible in a context the placement does not reach, add a `genlCx` edge, or declare the
predicate `decontextualized_predicate`.

**Example.** `CxMereology.txt`'s ownership rule names no context:

```clojure
(set/forwardRule (implies (and (owns ?p ?whole) (tangiblePartOf ?part ?whole))
                          (owns ?p ?part)))
```

**What the engine concludes.** The session states an ownership and a part in one story
context, then the same two kinds of fact split across two sibling contexts. The change
adds a context below both siblings.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStory CxWell) 'CxUniverse)
(v/assert kb '(owns Ann Bike) 'CxStory)
(v/assert kb '(tangiblePartOf Wheel Bike) 'CxStory)

;; the firing is placed in the story, the context that sees the rule and both facts
(let [g (v/why kb (v/handle-of kb '(owns Ann Wheel) 'CxStory) {:content? true})]
  [(:root g) (:because (first (get-in g [:nodes (:root g) :support])))])
;=> [(ist CxStory (owns Ann Wheel))
;    [(ist CxUniverse (genlCx CxStory CxWell)) (ist CxUniverse (genlCx CxWell CxMereology))
;     (ist CxStory (owns Ann Bike)) (ist CxStory (tangiblePartOf Wheel Bike))]]
(v/ask? kb '(owns Ann Wheel) 'CxWell)                       ;=> false

;; the facts in two sibling contexts: no context sees both, and the firing is dropped
(v/assert kb '(genlCx CxDeeds CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxWorkshop CxWell) 'CxUniverse)
(v/assert kb '(owns Bo Cart) 'CxDeeds)
(v/assert kb '(tangiblePartOf Axle Cart) 'CxWorkshop)
(v/ask? kb '(owns Bo Axle) 'CxDeeds)                        ;=> false
(map (juxt :violation :sentence) (v/violations kb))         ;=> ([:no-placement (owns Bo Axle)])

;; a consequent that names its context is refused
(try (v/assert kb '(set/forwardRule
                    (implies (and (owns ?p ?w) (tangiblePartOf ?x ?w)) (ist CxDeeds (owns ?p ?x))))
               'CxWorkshop)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-well-formed

;; a context below both siblings sees the rule and the two facts
(v/assert kb '(genlCx CxEstate CxDeeds) 'CxUniverse)
(v/assert kb '(genlCx CxEstate CxWorkshop) 'CxUniverse)
(:root (v/why kb (v/handle-of kb '(owns Bo Axle) 'CxEstate) {:content? true}))
;=> (ist CxEstate (owns Bo Axle))
```

<!-- figure {:page :why :sentence (owns Ann Wheel) :ctx CxStory} -->
![The justification of `(owns Ann Wheel)` rests on the two facts the rule matched and on the two `genlCx` edges through which `CxStory` sees the rule.](figures/rules-3.svg)

**Why.**

- *Logical.* A conclusion is believed where its reasons are visible. A context that sees
  the conclusion also sees every handle the justification rests on.
- *Engine.* The `genlCx` edges the placement read join the firing's justification, so
  retracting one withdraws what it licensed. An `exceptWhen` query is evaluated in the
  conclusion's placement context.
- *Engine.* When no context sees the rule and every matched fact, the firing is dropped
  and a `:no-placement` entry goes into `violations`. The entry's `:detail` names the
  rule's context and the facts' contexts, which a new `genlCx` edge has to put above one
  context. `CxEstate` is such a context, and the firing lands there.
- *Engine.* An `(ist Ctx S)` is refused in every rule position with `:not-well-formed`.
  As a consequent it would place the conclusion in `Ctx` whether or not `Ctx` sees the
  rule or the facts. `Ctx` would believe a sentex resting on handles it cannot read, and
  the rule's exception would run in `Ctx` and miss facts stated beside the rule. A
  backward rule with the same consequent would answer nothing where the forward rule
  stored an answer.

**Why not the other ways.** A rule that targets a context breaks context scoping on the
write side and makes a rule's direction change what the KB believes. A copy of the rule
in each context that wants the conclusion repeats the rule (**DRY**).

**Audit.** For each forward rule, name the contexts its antecedents' facts are stated in,
and check that some context sees the rule's context and each of those contexts. A
`:no-placement` entry in `violations` after a load names a firing with nowhere to land.
