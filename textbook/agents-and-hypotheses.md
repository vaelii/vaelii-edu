# Agents and hypotheses

- **Covers:** what an agent believes, stated in the agent's own context and read with
  `believes`; a further modal predicate granted with `modal_predicate`; the predicates a
  theory lets `abduce` hypothesize; and a rule that compares a count or a sum.
- **Not here:** context topology in general → [Contexts](contexts.md); `unknown` and
  `thereExists`, the family aggregation belongs to → [Negation](negation.md); a
  skolem witness for an open hypothesis → [Existentials](existentials.md).
- **Assumes:** [Asking the KB](asking.md), [Contexts](contexts.md),
  [Strength](strength.md), [Negation](negation.md).

## An agent's beliefs live in the agent's context

**Practice.** State what an agent believes as ordinary sentences in the agent's context,
named `CxAgent` followed by the agent's name. Ask about it with `(believes Agent P)` from
any context. Add a `genlCx` edge from the agent context to a shared context only when the
agent holds that context's content too.

**Example.** `core.txt` grants the projection for `believes`:

```clojure
(modal_predicate believes)
```

A composed pair of agents over temporaries, with each sentence asserted in the agent
context named in the comment:

```clojure composed
(able TmpTweety flying)          ; in CxAgentTmpAlice
(not (able TmpTweety flying))    ; in CxAgentTmpBob
```

**What the engine concludes.** The session states the example's two beliefs and a third
belief of Alice's, that Rex is a dog. The change gives Alice's context a `genlCx` edge to
CxWell.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(able Tweety flying) 'CxAgentAlice)
(v/assert kb '(not (able Tweety flying)) 'CxAgentBob)

;; each agent's belief, asked from CxWell, and no clash
[(v/ask? kb '(believes Alice (able Tweety flying)) 'CxWell)
 (v/ask? kb '(believes Bob (not (able Tweety flying))) 'CxWell)
 (v/ask? kb '(believes Bob (able Tweety flying)) 'CxWell)]
;=> [true true false]
(v/contradictions kb)                                              ;=> []
(v/query kb '(believes ?a (able Tweety flying)) 'CxWell)           ;=> ()

;; the types reach Alice's context, and CxBiology's rules do not
(v/assert kb '(dog Rex) 'CxAgentAlice)
[(v/ask? kb '(believes Alice (animal Rex)) 'CxWell)
 (v/ask? kb '(believes Alice (awake Rex)) 'CxWell)]
;=> [true false]
(set (map (juxt :violation :sentence) (v/violations kb)))
;=> #{[:no-placement (alive Rex)] [:no-placement (awake Rex)] [:no-placement (breathes_air Rex)] [:no-placement (mortal Rex)]}

;; an edge to CxWell lets Alice hold its content and reason with its theories
(v/assert kb '(genlCx CxAgentAlice CxWell) 'CxUniverse)
[(v/ask? kb '(believes Alice (animal Rex)) 'CxWell)
 (v/ask? kb '(believes Alice (awake Rex)) 'CxWell)]
;=> [true true]
```

**Why.**

- *Logical.* Two agents can believe contradictory things without the KB contradicting
  itself. The agent contexts share no `genlCx` ancestor but CxUniverse, so no context
  sees both a claim and its negation, and no nogood forms.
- *Engine.* `BeliefProjectionProver` answers a `believes` goal whose agent argument is
  ground by proving `P` in the agent's context, never in the asker's. An unbound agent is
  not claimed, because it would mean searching every agent's context, so the query with
  `?a` returns no answer. The prover runs at completeness 50, so a stored `(believes A P)`
  fact and a projected answer fold into one.
- *Engine.* The proposition is a mention, so the asker's equality merges do not rewrite a
  term inside it. The agent's own merges do, because the projection runs in the agent's
  context: the substitution goes through exactly when the agent holds the identity, the
  de dicto reading. The engine does not answer the de re reading.
- *Context.* An agent context has no stored `genlCx` edge by default. It sees CxUniverse,
  as every context does, so the agent reads the types, the relation declarations and the
  upper rules: Alice believes Rex is an animal. The agent does not see CxWell's contingent
  facts or the middle theories, so an agent who believes a falsehood does not contradict
  them, and CxBiology's default that an animal is awake has no context to place its
  conclusion in. The edge to CxWell lets Alice hold that content and reason with its
  rules. A fact stated in CxUniverse reaches every agent context, and can contradict what
  an agent believes.

**Why not the other ways.** Storing `(believes A P)` facts in a shared context makes `P` an
argument, so no rule reasons inside the agent's beliefs and none of `P`'s consequences is
derived for the agent. Asserting `(believes A P)` does not store `P` in the agent context;
the engine has no write that routes a belief, so the author asserts `P` there directly:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
;; a stored attitude fact answers itself and nothing it entails
(v/assert kb '(believes Carol (penguin Tweety)) 'CxWell)
[(v/ask? kb '(believes Carol (penguin Tweety)) 'CxWell)
 (v/ask? kb '(believes Carol (bird Tweety)) 'CxWell)
 (v/ask? kb '(penguin Tweety) 'CxAgentCarol)]
;=> [true false false]

;; the same belief stated in the agent's context
(v/assert kb '(penguin Tweety) 'CxAgentDan)
(v/ask? kb '(believes Dan (bird Tweety)) 'CxWell)                  ;=> true
```

Giving each predicate an agent argument makes every relation a new one and puts both
agents' contrary claims in one context, where they clash.

**Audit.** For each agent context the change creates, list its `genlCx` edges and say
which shared content the agent holds. A forward rule firing over an agent's belief with
nowhere to place its conclusion leaves a no-placement entry in `violations`, as Rex's four
did; read it for each new agent context.

## A further modal predicate

**Practice.** To read another attitude (`knows`) as a projection, grant
`(modal_predicate P)` in the context whose readers should project it, or call
`register-modal-predicate`. `desires` is not a candidate: the projection proves `P` in
the agent's own context, which holds what the agent believes, so a marked `desires` would
answer every belief as a desire. `desires` is a relation between an agent and a
proposition, read in the context the query is asked in, and `core.txt` states
`(not (modal_predicate desires))`.

**Example.** The grant for `knows`, stated in the context whose readers project it:

```clojure composed
(modal_predicate knows)
```

`core.txt` declares `desires` and states it not modal:

```clojure
(arg desires 1 agent)
(arg desires 2 proposition)
(not (modal_predicate desires))
```

**What the engine concludes.** The session grants `knows` in a diary context under CxWell
and states one belief each for Alice and Bob. The change gives Alice's context an edge to
the diary context.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDiary CxWell) 'CxUniverse)
(v/assert kb '(modal_predicate knows) 'CxDiary)
(v/assert kb '(dog Rex) 'CxAgentAlice)
(v/assert kb '(not (able Tweety flying)) 'CxAgentBob)
(v/assert kb '(friendOf Ann Bob) 'CxDiary)

;; the shipped denial: desires is an ordinary relation, read where it is asked
(v/ask? kb '(not (modal_predicate desires)) 'CxWell)    ;=> true

;; the grant is read from the asking context, and an ordinary fact still answers
[(v/ask? kb '(knows Alice (dog Rex)) 'CxDiary)
 (v/ask? kb '(knows Alice (dog Rex)) 'CxWell)
 (v/ask? kb '(knows Ann Bob) 'CxDiary)]
;=> [true false true]

;; a nested literal projects only where its grant is visible
[(v/ask? kb '(believes Alice (believes Bob (not (able Tweety flying)))) 'CxWell)
 (v/ask? kb '(believes Alice (knows Bob (not (able Tweety flying)))) 'CxDiary)]
;=> [true false]
(v/assert kb '(genlCx CxAgentAlice CxDiary) 'CxUniverse)
(v/ask? kb '(believes Alice (knows Bob (not (able Tweety flying)))) 'CxDiary)  ;=> true
```

**Why.**

- *Context.* The grant is read from the asking context's `genlCx` ancestor set, so it is
  a policy of the context that states it. CxDiary reads `knows` modally, and CxWell,
  seeing the same predicate, reads it as an ordinary relation.
- *Engine.* Every granted predicate projects into the same agent context, so
  `(knows Alice (dog Rex))` reads the sentence Alice's context states, as `believes`
  would. The prover runs at completeness 50 for a granted predicate too, so the
  `friendOf` fact still answers `(knows Ann Bob)` under the grant.
- *Context.* Nesting follows from the same scoping. `(believes A (believes B P))` proves
  the inner `believes` in A's context, and the inner one projects only when the grant is
  visible there. An agent context sees the shipped `believes` grant in CxUniverse, so a
  nested `believes` projects. A grant stated in a theory is invisible from an agent
  context with no edge to that theory, so a nested literal of that attitude is read as an
  ordinary relation and the query is false.

**Why not the other ways.** An ungranted attitude predicate is an ordinary relation, and
`CxSocial.txt` uses `knows` that way, as the predicate `friendOf` and `marriedTo` generalize
to. A grant in CxUniverse would make every context that sees CxUniverse read it modally,
including the ones that state `knows` facts between people. A marked `desires` would
answer every belief as a desire, since the projection proves the sentence in the agent's
context, which holds what the agent believes; `core.txt` states
`(not (modal_predicate desires))` for that reason.

**Audit.** For each `modal_predicate` grant, name the context that states it, and check
that no context below it states the predicate as an ordinary relation.

## What a theory lets `abduce` assume

**Practice.** Grant `(abducible_predicate P)` in the theory's own context, for the
predicates a failed proof in that theory may assume. Grant few, and state in the
theory's `;;` notes why each is a hypothesis worth making. A dead end on an ungranted
predicate also offers its granted `genl` specs over the same arguments, so a grant of a
spec answers a dead end on its more general predicate.

**Example.** `CxBiology.txt` grants one:

```clojure
;; Sleep is what this theory is willing to assume. A proof that dead-ends on an animal
;; not acting may hypothesize that it is asleep — the one explanation here inexpensive enough
;; to be worth guessing, since an animal is asleep for part of every day and nothing
;; else follows from it. Nothing else is granted: an abducer that will assume anything
;; explains everything and is worth nothing, so each grant is a policy this context
;; states rather than a capability the engine has.
(abducible_predicate asleep)
```

**What the engine concludes.** The session introduces `abduce`. It takes a goal and a
context, and returns a map whose `:hypotheses` holds what it assumed and whose `:refused`
holds the dead ends that yielded no candidate. The session states two backward rules about
a dog in a vet's context under CxWell, which sees CxBiology, and the first rule in a
shelter context with no `genlCx` edge. The change states that Rex is not asleep.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxVet CxWell) 'CxUniverse)
(v/assert kb '(set/backwardRule (implies (and (dog ?x) (asleep ?x)) (silent ?x))) 'CxVet)
(v/assert kb '(set/backwardRule (implies (and (dog ?x) (tired ?x)) (sleepy ?x))) 'CxVet)
(v/assert kb '(dog Rex) 'CxVet)
(defn explain [goal context]
  (let [r (v/abduce kb goal context)]
    [(map :sentence (:hypotheses r)) (:refused r)]))

;; asleep is granted where CxVet asks; tired is not
(explain '(silent Rex) 'CxVet)                ;=> [((asleep Rex)) []]
(explain '(sleepy Rex) 'CxVet)                ;=> [() [(tired Rex)]]
(v/ask? kb '(asleep Rex) 'CxVet)              ;=> false

;; a dead end on an ungranted predicate offers its granted genl spec
(v/assert kb '(genl asleep resting) 'CxVet)
(v/assert kb '(set/backwardRule (implies (and (dog ?x) (resting ?x)) (calm ?x))) 'CxVet)
(explain '(calm Rex) 'CxVet)                  ;=> [((asleep Rex)) []]

;; a context that does not see CxBiology assumes nothing
(v/assert kb '(set/backwardRule (implies (and (dog ?x) (asleep ?x)) (silent ?x))) 'CxShelter)
(v/assert kb '(dog Fido) 'CxShelter)
(explain '(silent Fido) 'CxShelter)           ;=> [() [(asleep Fido)]]

;; a believed denial refuses the hypothesis
(v/assert kb '(not (asleep Rex)) 'CxVet {:strength :monotonic})
(explain '(silent Rex) 'CxVet)                ;=> [() [(asleep Rex)]]
```

**Why.**

- *Logical.* Abduction answers what would have to be true for a goal to be provable. An
  abducer allowed every predicate makes every goal answerable, so the grants decide which
  explanations the theory considers.
- *Engine.* `abduce` runs `prove`, collects the subgoals it could neither match nor expand,
  and mints a hypothesis for each one that passes four checks: a ground positive literal,
  a predicate granted abducible where the question is asked, a sentence `assert` would
  accept, and no visible believed negation. A subgoal that fails a check comes back in
  `:refused`: `(tired Rex)` fails the grant, and `(asleep Rex)` fails the negation once
  the denial is stated.
- *Engine.* A dead end on an ungranted predicate also offers, as candidates, the sentences
  of its granted `genl` specs over the same arguments, at either edge strength. A spec
  sentence is a candidate only where the abducibility check admits it, and `prove` follows
  the same `genl` edges, so a hypothesis on the spec predicate makes the dead-end goal
  follow. A dead end that yields a spec candidate is not also listed in `:refused`. The
  hypothesis `(asleep Rex)` makes the dead end `(resting Rex)` follow through
  `(genl asleep resting)`.
- *Engine.* Each hypothesis is a `:default` premise in a fresh scratch context below the
  asking context, so a `:monotonic` contrary defeats it and nothing that existed before
  sees it. CxVet does not believe Rex asleep after the call. Candidates are taken in
  content order, the minted set is capped, and the result is irredundant: dropping any
  one hypothesis stops the goal from following.
- *Context.* The grant is a policy of the context that states it, read from the asking
  context's ancestor set, so CxShelter, which does not see CxBiology, assumes nothing.

**Why not the other ways.** A grant in CxUniverse lets every context that sees CxUniverse
assume the predicate. Stating a guessed fact in the theory instead of granting it makes the
guess hold for every member, where a hypothesis holds only in the scratch context of the
question that needed it:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
;; a grant in CxUniverse reaches CxShelter
(v/assert kb '(abducible_predicate tired) 'CxUniverse)
(v/assert kb '(set/backwardRule (implies (and (dog ?x) (tired ?x)) (sleepy ?x))) 'CxShelter)
(v/assert kb '(dog Fido) 'CxShelter)
(map :sentence (:hypotheses (v/abduce kb '(sleepy Fido) 'CxShelter)))  ;=> ((tired Fido))

;; a guess stated as a rule holds for every dog the vet sees
(v/assert kb '(genlCx CxVet CxWell) 'CxUniverse)
(v/assert kb '(set/forwardRule (implies (and (dog ?x)) (asleep ?x))) 'CxVet)
(v/assert kb '(dog Max) 'CxVet)
[(v/ask? kb '(asleep Max) 'CxVet) (v/ask? kb '(awake Max) 'CxVet)]       ;=> [true false]
```

**Audit.** For each grant, run `abduce` on a goal the theory expects to explain, read the
`:hypotheses` and the `:refused` lists, and confirm that each hypothesis is one the
theory's note says it may assume.

## A count or a sum in a rule

**Practice.** Write an aggregate as an antecedent of the form
`(agg/count ?n ?v Body)`, with a generator antecedent that binds the group variable, and
write any comparison on `?n` after the aggregate. When the extent to count is a
disjunction, name it with a rule first and aggregate over that rule's conclusion.

**Example.** A composed rule over `life.txt`'s `parentOf` and a temporary consequent:

```clojure composed
(set/forwardRule
  (implies (and (person ?x)
                (agg/count ?n ?c (parentOf ?x ?c))
                (lessThan 2 ?n))
           (tmp_large_family ?x)))
```

**What the engine concludes.** The session states the example's rule in a family context
under CxWell, with three children for Ann and one for Bob. It asks the aggregate as a
`query` goal. The change retracts one of Ann's children, and a backward rule then names a
fourth.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxFam CxWell) 'CxUniverse)
(v/assert kb '(set/forwardRule
                (implies (and (person ?x) (agg/count ?n ?c (parentOf ?x ?c)) (lessThan 2 ?n))
                         (large_family ?x)))
          'CxFam)
(doseq [s '[(person Ann) (person Bob) (parentOf Ann Cid) (parentOf Ann Dee) (parentOf Bob Eve)]]
  (v/assert kb s 'CxFam))
(def fay (v/assert kb '(parentOf Ann Fay) 'CxFam))
[(v/ask? kb '(large_family Ann) 'CxFam) (v/ask? kb '(large_family Bob) 'CxFam)]  ;=> [true false]
(v/query kb '(agg/count ?n ?c (parentOf Ann ?c)) 'CxFam)                         ;=> ({?n 3})

;; a count of 2 withdraws the firing
(v/retract! kb fay)
(v/ask? kb '(large_family Ann) 'CxFam)                                           ;=> false

;; a backward rule's conclusion is provable and not counted
(v/assert kb '(set/backwardRule (implies (and (adopted ?c ?x)) (parentOf ?x ?c))) 'CxFam)
(v/assert kb '(adopted Gus Ann) 'CxFam)
[(v/provable? kb '(parentOf Ann Gus) 'CxFam) (v/ask? kb '(large_family Ann) 'CxFam)]  ;=> [true false]

;; the shapes the assert check refuses
(defn refusal [rule]
  (try (v/assert kb rule 'CxFam) :stored
       (catch clojure.lang.ExceptionInfo e (:type (ex-data e)))))
(refusal '(set/forwardRule (implies (and (person ?x) (lessThan 2 ?n) (agg/count ?n ?c (parentOf ?x ?c))) (big_family ?x))))
;=> :naf-not-closed
(refusal '(set/forwardRule (implies (and (agg/count ?n ?c (parentOf ?x ?c)) (lessThan 2 ?n)) (big_family ?x))))
;=> :naf-not-closed
(refusal '(set/forwardRule (implies (and (person ?x) (agg/count ?n ?c (or (parentOf ?x ?c) (guardianOf ?x ?c))) (lessThan 2 ?n)) (big_family ?x))))
;=> :not-well-formed
(refusal '(set/forwardRule (implies (and (person ?x) (agg/count ?n ?c (parentOf ?x ?c)) (lessThan 2 ?n)) (parentOf ?x Ghost))))
;=> :not-stratified
```

**Why.**

- *Logical.* A count is a fact about the extent of a relation, not about any one tuple, so
  it is computed from what is believed and never stored as a premise.
- *Engine.* The aggregate projects out `?v` and binds only `?n`. A variable the rule names
  outside the aggregate is the group and must be bound by a generator first
  (`:naf-not-closed` otherwise, as the rule with no `person` antecedent shows); a variable
  only inside the body is local to the count, bound by the body's join. A disjunctive body
  is refused `:not-well-formed`, because a witness that satisfied both alternatives would
  be counted twice.
- *Engine.* The aggregate and every literal that reads `?n` run after the join, in the
  placement context and in written order. A comparison written before the aggregate it
  reads is refused `:naf-not-closed`, not reordered. The count is taken where the
  conclusion lands, so the facts that bind the group decide which context's count the
  rule reads.
- *Maintenance.* A counted fact arriving, leaving or being defeated re-checks every firing
  resting on the count, so Ann's firing at a count of 3 is withdrawn at a count of 2. A
  rule joining on a count is re-joined whenever a counted fact arrives.
- *Engine.* The body runs over the registry, which expands no rule
  ([Rules](rules.md#forward-or-backward)). A forward-derived fact
  and a cached closure are counted; a conclusion of a backward rule is not, so Gus is
  provably Ann's child and the count stays at 2.
- *Stratification.* The body's predicates are negative edges in the rule dependency graph,
  so a rule whose conclusion feeds its own count is refused `:not-stratified`.

**Why not the other ways.** A count stated as a fact goes stale when a counted fact
changes:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxFam CxWell) 'CxUniverse)
(v/assert kb '(parentOf Ann Cid) 'CxFam)
(def dee (v/assert kb '(parentOf Ann Dee) 'CxFam))
(v/assert kb '(childCount Ann 2) 'CxFam)
(v/retract! kb dee)
[(v/query kb '(childCount Ann ?n) 'CxFam)
 (v/query kb '(agg/count ?n ?c (parentOf Ann ?c)) 'CxFam)]
;=> [({?n 2}) ({?n 1})]
```

The engine derives no aggregate as a rule consequent, because truth maintenance has no
invalidation for a computed value. A rule per expected count restates the comparison per
value.

**Audit.** For each aggregate rule, name the generator that binds the group, confirm that
every counted predicate is stored or forward-derived, and check that the comparison
follows the aggregate.
