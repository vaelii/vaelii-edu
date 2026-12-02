# Exceptions

- **Covers:** stating a rule's exception with `exceptWhen`; the exception as a closed
  query; stating the excepted case's own conclusion beside it; the stratification check a
  rule set with exceptions passes; and the case where a more specific claim undercuts an
  inherited one with no `exceptWhen` at all.
- **Not here:** whether a default with exceptions or an enumeration fits a case →
  [Default or enumerate](default-or-enumerate.md); an `unknown` antecedent, the per-literal form of
  the same mechanism → [Negation](negation.md); argument-position preservation →
  [Claims about kinds](claims-about-kinds.md); strength classes → [Strength](strength.md).
- **Assumes:** [Belief and defeat](belief-and-defeat.md), [Strength](strength.md),
  [Default or enumerate](default-or-enumerate.md), [Rules](rules.md).

An exception states which conclusion a rule withholds for a known class of cases. Where
two default rules conclude contrary things of one case and no knowledge ranks them, the
pair is a dilemma, and the next chapter, [Dilemmas and choices](dilemmas.md), takes it
up.

## The exception goes on the rule

**Practice.** When a general rule has a known class of exceptions, wrap the rule in
`(exceptWhen <condition> <rule>)`. The condition names the excepted case over the rule's
own variables.

**Example.** `CxNormalPhysicalConditions.txt` states that metal is solid at room
temperature, except mercury:

```clojure
(exceptWhen (mercury ?x)
  (set/defaultRule (set/forwardRule (implies (and (metal_stuff ?x)) (solid ?x)))))
```

`CxBiology.txt` states the same shape for a state that changes:

```clojure
(exceptWhen (dead ?x)
  (set/defaultRule (set/forwardRule (implies (and (organism ?x)) (alive ?x)))))
```

**What the engine concludes.** The session places a context below
`CxNormalPhysicalConditions` and states an ingot and a drop of metal, the drop also
mercury. The change retracts the drop's mercury membership.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLab CxNormalPhysicalConditions) 'CxUniverse)
(v/assert kb '(metal_stuff Ingot) 'CxLab)
(v/assert kb '(metal_stuff Drop) 'CxLab)
(v/assert kb '(mercury Drop) 'CxLab)

;; the rule concludes for the ingot, and the exception blocks it for the drop
[(v/ask? kb '(solid Ingot) 'CxLab) (v/ask? kb '(solid Drop) 'CxLab)]   ;=> [true false]
(v/ask? kb '(liquid Drop) 'CxLab)                           ;=> true
(select-keys (v/why-not kb '(solid Drop) 'CxLab) [:reason :exception])
;=> {:reason :excepted, :exception (mercury Drop)}
(def solid-drop (v/handle-of kb '(solid Drop) 'CxLab))
[(v/contradictions kb) (v/conflicts kb {:defeats? true})]   ;=> [[] []]

;; without the blocker, the stored conclusion is believed again
(v/retract! kb (v/handle-of kb '(mercury Drop) 'CxLab))
[(v/ask? kb '(solid Drop) 'CxLab) (v/ask? kb '(liquid Drop) 'CxLab)]   ;=> [true false]
(= solid-drop (v/handle-of kb '(solid Drop) 'CxLab))        ;=> true
```

**Why.**

- *Logical.* `exceptWhen` undercuts: for a binding under which the condition holds, the
  rule concludes nothing ([Belief and defeat](belief-and-defeat.md#undercut-and-rebut)).
  For a portion of mercury the rule concludes no `solid` membership. The portion's
  `liquid` membership meets no `solid` one, so neither clash report names the drop.
- *Engine.* Under forward chaining, the excepted firing is stored with a guard `defeat`
  resting on the facts the condition holds through. `(solid Drop)` has a handle and is
  not believed. Retracting the blocker takes the defeat out, and the conclusion is
  believed again at the same handle with nothing re-chained.
- *Engine.* Under backward chaining the argument is built and then reported as excepted.
  Either way `why-not` answers `:excepted` with the rule, the ground exception and the
  antecedents it went through.
- *Engine.* A conclusion the exception does not block is `:default` whatever the rule's
  own strength ([Strength](strength.md#a-conclusion-is-as-strong-as-what-it-rests-on)).
- *Maintenance.* The exception is stored once, as a meta-sentex naming the rule, and
  re-evaluated per firing. It materializes no probe per non-excepted member, so the store
  grows with the exceptions that hold, not with the members they do not apply to.
  `kb-integrity`'s `:rule-clash` category lists rule pairs that would contradict each
  other if both fired. A pair where one rule's `exceptWhen` names the other's case moves
  to the review-only `:rule-clash-review`, marked `:excepted true`.

**Why not the other ways.** Two unrelated default rules concluding `P` and `(not P)`
connect nothing. Both derive, and the pair is a dilemma
([Dilemmas and choices](dilemmas.md#two-rules-one-case)):

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(set/defaultRule (set/forwardRule (implies (metal_stuff ?x) (solid ?x)))) 'CxLab)
(v/assert kb '(set/defaultRule (set/forwardRule (implies (mercury ?x) (not (solid ?x))))) 'CxLab)
(v/assert kb '(genl mercury metal_stuff) 'CxLab {:strength :monotonic})
(v/assert kb '(mercury Drop) 'CxLab)
(:verdict (v/argue kb '(solid Drop) 'CxLab))                ;=> :contradiction
(map :sentence (v/contradictions kb))
;=> ((contradicts (solid Drop) (not (solid Drop))))
```

Nothing records which rule the author meant to win, and `why` of each side is a separate
tree. A third strength class between `:monotonic` and `:default` is the alternative
[Belief and defeat](belief-and-defeat.md#three-verdicts) rejects. Ranking colliding
defaults by how specific their antecedent types are works only when the exception happens
to be keyed on a narrower type, so the engine builds no such ranking.

**Audit.** Run `kb-integrity` and read `:rule-clash`. Each pair there gains its
`exceptWhen`, or the change records the pair as a dilemma it means with
`(acknowledgedFinding :rule-clash (RulePairFn (Quote R1) (Quote R2)) "<reason>")`. A pair
the author intends one way appears in `:rule-clash-review` with `:excepted true`.

## The excepted case's own conclusion

**Practice.** When the excepted case has a positive contrary, state it as its own rule
beside the excepted one. The exception keeps the two from clashing.

**Example.** `CxBiology.txt` blocks the flight default for a penguin and, a few lines
below, concludes that a penguin cannot fly:

```clojure
(exceptWhen (penguin ?x)
  (set/defaultRule (set/forwardRule (implies (and (bird ?x)) (able ?x flying)))))
(set/forwardRule (implies (and (penguin ?x)) (not (able ?x flying))))
```

**What the engine concludes.** The session states one penguin. The change retracts the
shipped rule that concludes the negative, which leaves the exception alone.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxExc CxWell) 'CxUniverse)
(v/assert kb '(penguin Pingu) 'CxExc)

;; the negative is believed, the flight is excepted, and nothing was arbitrated
(:verdict (v/argue kb '(able Pingu flying) 'CxExc))         ;=> :false
(:reason (v/why-not kb '(able Pingu flying) 'CxExc))        ;=> :excepted
[(v/contradictions kb) (v/conflicts kb {:defeats? true})]   ;=> [[] []]

;; the exception alone answers nothing about the penguin's flight
(v/retract! kb (v/handle-of kb '(set/forwardRule (implies (and (penguin ?x)) (not (able ?x flying))))
                            'CxBiology))
(v/ask? kb '(not (able Pingu flying)) 'CxExc)               ;=> false
(:verdict (v/argue kb '(able Pingu flying) 'CxExc))         ;=> :unknown
```

**Why.**

- *Logical.* The excepted rule declines to conclude for a penguin. The second rule
  concludes that this penguin cannot fly, which an application can query and argue
  from. Neither follows from the other.
- *Engine.* With the exception in place, the default's firing for a penguin sits under a
  guard defeat and is not believed. The negative meets no believed positive, so no
  nogood forms and the defeat report is empty.
- *Engine.* Without the negative rule, the KB is silent about the flight, and `argue`
  answers `:unknown`. The same file states death as a positive claim for the same
  reason: `(not (alive ?x))` follows from `(dead ?x)` by its own rule, so a query for
  `(not (alive X))` has an answer, where "never concluded alive" supports nothing.

**Why not the other ways.** The negative rule alone, with no exception, rebuts the
default instead of undercutting it. The verdict then follows the strength of the
penguin membership the negative rests on
([Belief and defeat](belief-and-defeat.md#three-verdicts)):

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(set/defaultRule (set/forwardRule (implies (bird ?x) (able ?x flying)))) 'CxExc)
(v/assert kb '(set/forwardRule (implies (penguin ?x) (not (able ?x flying)))) 'CxExc)
(v/assert kb '(genl penguin bird) 'CxExc {:strength :monotonic})
(v/assert kb '(penguin Pingu) 'CxExc {:strength :monotonic})
(v/assert kb '(penguin Opus) 'CxExc)

;; a known-true penguin: the KB stores the flight and its defeat
(map (juxt :verdict (comp :sentence :loser)) (v/conflicts kb {:defeats? true}))
;=> ([:defeat (able Pingu flying)])

;; a default penguin: the two conclusions tie
(map :sentence (v/contradictions kb))
;=> ((contradicts (able Opus flying) (not (able Opus flying))))
```

The exception alone leaves the KB unable to answer `(not (able X flying))` for a penguin,
as the first session's change shows.

**Audit.** For each `exceptWhen`, decide whether the excepted case has a contrary worth
concluding, and state it or say in a `;;` note why not.

## The exception is a query

**Practice.** Write the condition as a closed query over the rule's bindings: one
literal, a vector of literals that must all hold, or a `thereExists` that binds its own
local variable. Make sure what the condition reads is stored: a fact, or the conclusion
of a forward rule.

**Example.** `CxBiology.txt` states that an animal is awake unless it is asleep:

```clojure
(exceptWhen (asleep ?x)
  (set/defaultRule (set/forwardRule (implies (and (animal ?x)) (awake ?x)))))
```

**What the engine concludes.** The session states a bare rule concluding sleep from
hibernation, and a tortoise in hibernation. The change re-asserts the rule forward. A
second part states a blocker in a context below the conclusion's.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxExc CxWell) 'CxUniverse)
(v/assert kb '(implies (hibernatesIn ?x ?den) (asleep ?x)) 'CxExc)
(v/assert kb '(tortoise Shelly) 'CxExc)
(v/assert kb '(hibernatesIn Shelly Burrow) 'CxExc)

;; a backward conclusion answers a query, and the exception does not read it
(v/query? kb '(asleep Shelly) 'CxExc {:max-depth 1})       ;=> true
(v/ask? kb '(awake Shelly) 'CxExc)                          ;=> true

;; the same rule forward: its conclusion is stored, and the exception holds
(v/assert kb '(set/forwardRule (implies (hibernatesIn ?x ?den) (asleep ?x))) 'CxExc)
(select-keys (v/why-not kb '(awake Shelly) 'CxExc) [:reason :exception])
;=> {:reason :excepted, :exception (asleep Shelly)}

;; a blocker below the placement withdraws the conclusion there, not at the placement
(v/assert kb '(genlCx CxNight CxExc) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxExc)
(v/assert kb '(asleep Rex) 'CxNight)
[(v/ask? kb '(awake Rex) 'CxExc) (v/ask? kb '(awake Rex) 'CxNight)]   ;=> [true false]

;; a condition variable no antecedent binds is refused
(try (v/assert kb '(exceptWhen (asleep ?y) (set/forwardRule (implies (animal ?x) (alert ?x))))
               'CxExc)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :exception-not-closed
```

**Why.**

- *Logical.* Every free variable of the condition is bound by the rule's antecedents
  before it runs, so the condition is an existence check that stops at its first answer.
  An exception that no stored or forward-derived fact answers does not hold, and the rule
  fires. The reading is open-world and matches `arg`, where an argument of unknown type
  violates nothing.
- *Engine.* The condition runs over the prover registry, which expands no rule
  ([Rules](rules.md#forward-or-backward)), so the bare hibernation rule left Shelly awake.
  The bound keeps an exception from starting an unbounded proof search inside the belief
  fixpoint.
- *Engine.* A free variable no antecedent binds is refused at assert
  (`:exception-not-closed`), and a `thereExists` binder the antecedents also name is
  refused `:quantifier-not-local`.
- *Context.* The condition is evaluated in the conclusion's placement context.
  `(awake Rex)` is placed in `CxExc`, which does not see `CxNight`, so `CxExc` believes
  it. A blocker that holds below the placement stores a guard defeat where the blocker is
  seen, so a reader in `CxNight` does not believe the conclusion
  ([Belief and defeat](belief-and-defeat.md#the-vantage)). An `exceptWhen` stated in a
  context below the conclusion's blocks nothing in the conclusion's context.

**Why not the other ways.** A condition read through a backward rule never holds, so the
rule fires on exactly the case its author excepted, as Shelly shows. Blocking on "cannot
tell" would let a missing fact suppress knowledge silently.

**Audit.** For each predicate an exception reads, name the stored facts or the forward
rule that supply it.

## Stratification

**Practice.** Keep every rule set stratified: no rule's exception may depend, through
other rules, on what that rule concludes.

**Example.** `CxChange`'s inertia rule depends negatively on `happens`, `terminates` and
the instant order, and none of those depends on `holdsAt`, so the theory is stratified and
loads as written ([Change over time](change-over-time.md)).

**What the engine concludes.** The session states an excepted flight rule and then a
rule whose conclusion is the exception's condition and whose antecedent is the flight.
The change is the other arrival order, in a second KB.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(exceptWhen (abnormal ?x)
                (set/defaultRule (set/forwardRule (implies (bird ?x) (flies ?x)))))
          'CxExc)
(try (v/assert kb '(set/forwardRule (implies (and (flies ?x) (penguin ?x)) (abnormal ?x))) 'CxExc)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-stratified

;; the same two rules in the other order
(def kb2 (v/open-kb {:space 2}))
(v/assert kb2 '(set/forwardRule (implies (and (flies ?x) (penguin ?x)) (abnormal ?x))) 'CxExc)
(try (v/assert kb2 '(exceptWhen (abnormal ?x)
                      (set/defaultRule (set/forwardRule (implies (bird ?x) (flies ?x)))))
               'CxExc)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-stratified

;; a positive cycle is recursion, and is accepted
(v/assert kb '(set/forwardRule (implies (parentOf ?x ?y) (ancestorOf ?x ?y))) 'CxExc)
(v/assert kb '(set/forwardRule (implies (and (parentOf ?x ?y) (ancestorOf ?y ?z)) (ancestorOf ?x ?z)))
          'CxExc)
(v/assert kb '(parentOf Ann Bob) 'CxExc)
(v/assert kb '(parentOf Bob Cid) 'CxExc)
(v/ask? kb '(ancestorOf Ann Cid) 'CxExc)                    ;=> true
```

**Why.**

- *Logical.* A cycle through negation is a program with zero or several stable models.
  The flight rule concludes `flies` unless `abnormal`, and the second rule concludes
  `abnormal` from `flies`, so a flying penguin would be abnormal and would not fly.
- *Engine.* `wff/negation-cycle` walks the rule dependency graph on every rule assert,
  and `wff/genl-negation-cycle` on every `genl` assert. Each refuses a cycle crossing one
  or more negative edges with `:type :not-stratified`, whichever rule of the cycle
  arrives last. The predicate edges fan out over the `genl` spec closure, so a cycle that
  exists only through a subtype is caught. A positive cycle is ordinary recursion and is
  accepted. A derived `genl` edge that would close a cycle is dropped and reported in
  `violations`.
- *Order independence.* Which stable model a reader got would depend on which rule
  settled first. Refusing the cycle keeps every stored rule set stratified, so the
  exception evaluator stays within one settle pass and hosts no model selection.

**Why not the other ways.** Accepting the cycle and picking one model makes belief depend
on arrival order, which breaks the property every other mechanism keeps.

**Audit.** `assert` refuses the cycle, so a change that loads clean is stratified. After
a load, read `violations` for a dropped derived edge.

## When specificity already does the work

**Practice.** When the general claim is inherited down `genl` by argument-position
preservation, state the exception as a more specific claim about the nearer kind, not as
an `exceptWhen`.

**Example.** `CxBiology.txt` states flight of the kind once and its exception of the
nearer kind:

```clojure
(abilityType bird flying)
(not (abilityType penguin flying))
```

`(transitiveInArgInverse abilityType 1 genl)` carries the first claim to every kind of
bird. The second claim stops it at `penguin` and leaves the siblings of `penguin`
flying.

**What the engine concludes.** The session places a new kind of bird, tries an
`exceptWhen` on the kind claim, and then states the nearer claim. A member of the new kind
follows.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxExc CxWell) 'CxUniverse)
(v/assert kb '(genl kiwi bird) 'CxExc {:strength :monotonic})
(v/ask? kb '(abilityType kiwi flying) 'CxExc)              ;=> true

;; an exceptWhen has no rule to qualify
(try (v/assert kb '(exceptWhen (kiwi ?x) (abilityType bird flying)) 'CxExc)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-well-formed

;; the nearer claim stops the inherited one at kiwi and below it
(v/assert kb '(not (abilityType kiwi flying)) 'CxExc)
(v/assert kb '(genl brown_kiwi kiwi) 'CxExc {:strength :monotonic})
(:verdict (v/argue kb '(abilityType brown_kiwi flying) 'CxExc))   ;=> :false
(v/ask? kb '(abilityType eagle flying) 'CxExc)              ;=> true
(v/contradictions kb)                                       ;=> []

;; the member-level flight rule is a separate claim, excepted for penguins only
(v/assert kb '(kiwi Kiri) 'CxExc)
(v/ask? kb '(able Kiri flying) 'CxExc)                      ;=> true
```

**Why.**

- *Engine.* A stated claim about a nearer kind undercuts the claim inherited from a
  further one, so nothing is derived for kiwi and `contradictions` stays empty. The
  comparison, the `:ambiguous` reading of two incomparable kinds and the `:monotonic`
  general claim that no nearer claim undercuts are the subject of
  [Claims about kinds](claims-about-kinds.md#a-nearer-claim-stops-an-inherited-one).
- *Engine.* There is no rule to except: the reach is the taxonomy's, not a chainer's.
  An `exceptWhen` qualifies a rule, and a fact concludes nothing, so `assert` refuses the
  wrapper with `:not-well-formed`.
- *Engine.* `CxBiology.txt` carries flight from the kind to its members with a separate
  default rule, excepted for `penguin` only. The kind claim about kiwi does not reach that
  rule, so `(able Kiri flying)` is believed
  ([Claims about kinds](claims-about-kinds.md#kinds-and-members-are-different-claims)).

**Why not the other ways.** A rule that descends the kind claim to each species, with an
`exceptWhen` for penguins, states as a rule what the declaration already carries. Leaving
the penguin claim unstated lets the inherited default reach a kind it is false of.

**Audit.** For each kind-level claim a `transitiveInArg` or `transitiveInArgInverse`
declaration carries, list the subkinds it is false of and check each has its stated
contrary claim. For each such subkind, check the member-level rule that descends the
claim, and give it the subkind's exception.
