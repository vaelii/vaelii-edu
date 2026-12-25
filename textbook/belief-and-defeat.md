# Belief and defeat

- **Covers:** the three verdicts strength gives a clash; undercutting against rebutting;
  the vantage a defeat is placed at and read from; the reports of a defeat; a dilemma
  left standing; belief as a function of the stored content.
- **Not here:** the strength to write a sentence at → [Strength](strength.md); writing an
  exception → [Exceptions](exceptions.md); what a separation commits the KB to →
  [Disjointness](disjointness.md); where a context sits → [Contexts](contexts.md).
- **Assumes:** [Truth, not provability](truth-not-provability.md),
  [Asking the KB](asking.md).

`assert` stores every sentence it does not refuse, including sentences that cannot all
hold. Belief is the part of the stored content the engine leaves standing. A sentence
stays believed unless a stronger contrary defeats it, an exception undercuts the firing
that concluded it, an argument type convicts it, or an equality merge restates it. This
chapter shows how the engine decides a clash, where the decision holds, and the reads
that report it. Part IV adds what a KB states between types once each is placed: the
separations, the covers, the overlaps and the pairs left undecided. Every separation in
Part IV and every default rule after it relies on the decisions this chapter shows.

## Three verdicts

*Strength decides a clash*

**Practice.** Predict a clash's outcome from its members' strength classes. Read the
outcome back from the report that holds it: `why-not` for a defeated member,
`contradictions` for a tie of `:default` members, and `conflicts` for a tie of
`:monotonic` ones.

**Example.** `CxBiology.txt` states mortality as a default rule, and the `comment` on
`mortal` in `life.txt` says what a contrary does to it:

```clojure
(set/defaultRule (set/forwardRule (implies (and (organism ?x)) (mortal ?x))))
(comment mortal
         "(mortal ?organism) means that ?organism will die. Asserted as a default of every organism, so it is defeasible: something known not to die defeats it instead of contradicting the KB.")
```

**What the engine concludes.** One dog meets a known-true denial, one a default denial,
and one name is stated mortal and immortal, both known true.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxBel CxWell) 'CxUniverse)

;; a unique weakest member: the :default conclusion loses
(v/assert kb '(dog Rex) 'CxBel)
(v/assert kb '(not (mortal Rex)) 'CxBel {:strength :monotonic})
[(v/ask? kb '(mortal Rex) 'CxBel) (v/ask? kb '(not (mortal Rex)) 'CxBel)]
;=> [false true]
(:reason (v/why-not kb '(mortal Rex) 'CxBel))           ;=> :defeated

;; a tie of :default members: a dilemma
(v/assert kb '(dog Fido) 'CxBel)
(v/assert kb '(not (mortal Fido)) 'CxBel)
[(v/ask? kb '(mortal Fido) 'CxBel) (v/ask? kb '(not (mortal Fido)) 'CxBel)]
;=> [true true]
(map :sentence (v/contradictions kb))
;=> ((contradicts (mortal Fido) (not (mortal Fido))))

;; a tie of :monotonic members: a hard clash
(v/assert kb '(mortal Max) 'CxBel {:strength :monotonic})
(v/assert kb '(not (mortal Max)) 'CxBel {:strength :monotonic})
[(v/ask? kb '(mortal Max) 'CxBel) (v/ask? kb '(not (mortal Max)) 'CxBel)]
;=> [true true]
(map (juxt :sentence :defeat-class) (:sides (first (v/conflicts kb))))
;=> ([(mortal Max) :monotonic] [(not (mortal Max)) :monotonic])

;; retracting the winner: the defeated conclusion is believed again
(v/retract! kb (v/handle-of kb '(not (mortal Rex)) 'CxBel))
(v/ask? kb '(mortal Rex) 'CxBel)                        ;=> true
```

**Why.**

- *Logical.* A `:monotonic` sentence claims every case, and a `:default` one claims the
  typical case. Against a known-true contrary the typical claim gives way. Two typical
  claims against each other give no reason to choose. Two known-true contraries mean that
  one of them is false.
- *Engine.* A nogood is a set of believed sentexes that cannot all hold, and the settle
  resolves each nogood from its members' defeat-classes. A sentex's defeat-class is the
  strongest support it has: its premise strength, or the class a firing confers. The
  engine has two classes, `:monotonic` above `:default`, and derivation adds none.
- *Engine.* A unique weakest member loses. The settle stores `(defeat (sentexHandle L))`
  for the loser where it places the nogood, and a read subtracts the defeat.
  `(sentexHandle L)` is the term that names the stored sentex with handle `L`
  ([Reflection](reflection.md#content-not-handle)). The network keeps the loser IN, so
  the loser stays stored with its justifications.
- *Engine.* A minimum several `:default` members share is a dilemma: every member stays
  believed, and `contradictions` reports the nogood. A minimum several `:monotonic`
  members share is a hard clash: every member stays believed, `conflicts` reports it, and
  nothing throws.
- *Engine.* Defeat-class is the only axis. The engine ranks no default above another by
  specificity, recency or source
  ([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#there-is-no-second-axis)).
  Where one rule names the other's case, an exception undercuts instead (next section).
- *Maintenance.* A defeated sentence stays stored. Retracting the winner removes the
  defeat, and the loser is believed again with nothing re-derived.

**Why not the other ways.** A third class between the two would turn every unequal pair
into a three-way comparison, for a case `exceptWhen` already covers
([Exceptions](exceptions.md#the-exception-goes-on-the-rule)). Breaking a tie of defaults by
arrival order or by handle makes the winner a record of load history
([The same knowledge in any order](#the-same-knowledge-in-any-order)).

**Audit.** After a load, read `conflicts`: each entry is a pair of known-true sentences,
and at least one of them is false. Read `contradictions` and account for each dilemma
([A dilemma left standing](#a-dilemma-left-standing)).

## Undercut and rebut

*An exception stops a firing; a contrary contests a conclusion*

**Practice.** Read a conclusion an exception stops as undercut: `why-not` answers
`:excepted`, and no clash report names it. Read a conclusion beside a believed contrary
as rebutted: the strength verdict decides the pair, and a report names it.

**Example.** `CxBiology.txt` states flight of the kind `bird` and its denial of the kind
`penguin`, and the comment above them reads "an inherited default is undercut by a claim
about the nearer kind":

```clojure
(abilityType bird flying)
(not (abilityType penguin flying))
```

**What the engine concludes.**

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxBel CxWell) 'CxUniverse)

;; undercut at the kind: the claim about penguins stops the claim read from birds
(v/ask? kb '(abilityType eagle flying) 'CxBel)          ;=> true
(v/ask? kb '(abilityType penguin flying) 'CxBel)        ;=> false

;; undercut on the rule: the flight rule's exceptWhen holds for a penguin
(v/assert kb '(penguin Pingu) 'CxBel)
(:reason (v/why-not kb '(able Pingu flying) 'CxBel))    ;=> :excepted
(:verdict (v/argue kb '(able Pingu flying) 'CxBel))     ;=> :false

;; rebut: a stated default denial against the rule's default conclusion
(v/assert kb '(bird Polly) 'CxBel)
(v/assert kb '(not (able Polly flying)) 'CxBel)
(:verdict (v/argue kb '(able Polly flying) 'CxBel))     ;=> :contradiction

;; the rebuttal is the one nogood
(map :sentence (v/contradictions kb))
;=> ((contradicts (able Polly flying) (not (able Polly flying))))
```

<!-- figure {:page :why :sentence (able Pingu flying) :ctx CxBel} -->
![The exception `(penguin Pingu)` blocks the flight rule's justification of `(able Pingu flying)`.](figures/belief-and-defeat-1.svg)

**Why.**

- *Logical.* An undercutter attacks the step from the premises to the conclusion: the rule
  does not apply to this case. A rebutter attacks the conclusion: the contrary holds. An
  undercut leaves nothing to weigh, and a rebuttal leaves two claims to weigh.
- *Engine.* An `exceptWhen` query or an `unknown` antecedent that holds places a guard
  defeat on the firing, so the conclusion is stored and not believed. A stated claim about
  a nearer kind stops a `:default` claim inherited for that kind, and rebuts a
  `:monotonic` one ([Claims about kinds](claims-about-kinds.md#a-nearer-claim-stops-an-inherited-one)).
  A denial stops what a `:default` `genl` edge reads off one membership
  ([inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md#an-edges-reading)).
  None of the three undercuts forms a nogood.
- *Engine.* A rebuttal is a nogood: a believed `S` beside a believed `(not S)`, or two
  memberships a separation holds apart. The strength verdict decides it. `CxBiology.txt`
  concludes `(not (able Pingu flying))` by a rule of its own, and the exception keeps that
  conclusion from meeting a believed flight, so `argue` answers `:false` for Pingu.
- *Maintenance.* An undercut records which case the author meant to win. A rebuttal of two
  defaults records nothing about the author's intent and stays a dilemma.

**Why not the other ways.** A contrary default where the author knows which case wins
leaves a dilemma in `contradictions` for every member of the case, as Polly's pair shows.
[Exceptions](exceptions.md#the-excepted-cases-own-conclusion) gives the form that states
the excepted case's conclusion without a rebuttal.

**Audit.** For each pair in `contradictions` after a change, decide whether one side names
the other's case. If it does, the pair is an undercut stated as a rebuttal, and the rule
gains its `exceptWhen`.

## The vantage

*A defeat holds where one context sees both sides*

**Practice.** Read a defeat from the context the question is about. A defeat holds at its
vantage and at every context below it. A context that does not see the vantage still
believes the loser.

**Example.** `CxBiology.txt` places itself above CxWell, so its rules reach every data
context below CxWell:

```clojure
(genlCx CxBiology CxUniverse)
(genlCx CxWell CxBiology)
```

**What the engine concludes.** A story context below CxWell holds a bird, and one scene
below the story holds a known-true observation that the bird cannot fly.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStory CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxScene CxStory) 'CxUniverse)
(v/assert kb '(genlCx CxOtherScene CxStory) 'CxUniverse)
(v/assert kb '(bird Pip) 'CxStory)
(v/assert kb '(not (able Pip flying)) 'CxScene {:strength :monotonic})

;; the defeat holds in the scene that holds the observation
(v/ask? kb '(able Pip flying) 'CxScene)                 ;=> false

;; the story above it, and the scene beside it, still believe the flight
(v/ask? kb '(able Pip flying) 'CxStory)                 ;=> true
(v/ask? kb '(able Pip flying) 'CxOtherScene)            ;=> true
```

<!-- figure {:page :vantage :q (able Pip flying) :ctx CxStory} -->
![Of the three contexts, only `CxScene`, which stores the denial, reads the derived `(able Pip flying)` as defeated.](figures/belief-and-defeat-2.svg)

**Why.**

- *Logical.* A context holds the sentences a reader there takes as given. The story and
  the other scene hold the bird and no observation, so neither has a reason to give the
  flight up.
- *Engine.* A nogood's vantage is a most general context that sees every member, and for a
  definitional clash its grounds too. The flight is stored in CxStory, where the rule's
  firing is placed, and the denial in CxScene. CxScene is the one context that sees both,
  so the settle stores the `defeat` there. A read subtracts the defeats in force at its
  own context: those stored there and in the contexts it sees.
- *Engine.* A placed `defeat` removes the loser from belief at the vantage and at every
  context that sees the vantage, and nowhere else. A context's belief therefore depends on
  its own ancestor set and on nothing a context below it holds
  ([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#a-defeat-is-scoped-to-its-vantage)).
- *Maintenance.* An observation added in one scene changes no answer in the story above
  it or in a sibling scene, so each scene can hold its own observations.

**Why not the other ways.** A defeat stored where the loser is stored would let one
scene's observation remove the flight from every scene of the story. An observation
stated in the story context instead of the scene holds in every scene below the story.

**Audit.** For each observation a change states below a context holding a default, name
the contexts that should give the default up. Read the default from one of them and from
one context above the observation.

## The report of a defeat

*`conflicts` with `{:defeats? true}`, and `argue`'s `:defeated-by`*

**Practice.** Read a decided clash from its defeat report: the loser, the winners, the
rules that concluded each, and the contexts the decision is placed in.
`(conflicts kb {:defeats? true})` lists every decided nogood beside the hard clashes, and
`argue`'s `:defeated-by` lists the decided nogoods that defeat the argued sentence at the
argued context. A sentence whose opposite is defeated answers `:true` when neither side is
provable, with a `:for-why` graph naming the defeat's winners and grounds.

**Example.** The flight rule and its exception from `CxBiology.txt`, quoted in
[Asking the KB](asking.md#stored-not-believed).

**What the engine concludes.** The story and the scene of the previous session, read
through the reports.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStory CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxScene CxStory) 'CxUniverse)
(v/assert kb '(bird Pip) 'CxStory)
(v/assert kb '(not (able Pip flying)) 'CxScene {:strength :monotonic})

;; the reports of standing clashes hold nothing
[(v/contradictions kb) (v/conflicts kb)]                ;=> [[] []]

;; the defeat report
(let [r (first (v/conflicts kb {:defeats? true}))]
  [(:verdict r) (:placed-in r) (:sentence (:loser r)) (:context (:loser r))
   (map :sentence (:winners r))])
;=> [:defeat [CxScene] (able Pip flying) CxStory ((not (able Pip flying)))]

;; argue at the scene names the same decision and the rule behind the loser
(let [a (v/argue kb '(able Pip flying) 'CxScene)]
  [(:verdict a) (:rules (:loser (first (:defeated-by a))))])
;=> [:false [(implies (bird ?var0) (able ?var0 flying))]]

;; argue at the story names no defeat
(let [a (v/argue kb '(able Pip flying) 'CxStory)]
  [(:verdict a) (:defeated-by a)])
;=> [:true nil]
```

**Why.**

- *Engine.* A defeat report carries a clash report's keys, plus `:verdict :defeat`,
  `:placed-in` (the most general contexts that decide it, in content order), and `:loser`
  and `:winners`. Each side names its sentence, its context, its defeat-class and the rules
  whose firings conclude it
  ([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#observation-beats-expectation)).
- *Engine.* `contradictions` and `conflicts` with no option report the nogoods every
  member of which stays believed. A decided nogood leaves one member out of belief at the
  vantage, so neither read lists it.
- *Engine.* The loser stays believed in every context above `:placed-in`, so a read of the
  story answers the flight, and `argue` there names no defeat.
- *Engine.* `argue` reads the defeat for either side. A placed defeat of the argued
  sentence answers `:false` with `:defeated-by`, as at the scene. When neither side is
  provable and a placed defeat of the opposite is in force at the argued context, `argue`
  answers `:true` with a `:for-why` graph rooted at the sentence, its support entries
  naming each defeat's winners and grounds.
- *Engine.* Three expectations form no nogood, and no report names a defeat of one: a
  backward-only default, a `transitiveInArg` reading made at retrieval, and an evaluable.
  For the first, `argue` with a `:max-depth` finds both sides and answers
  `:contradiction`.

**Why not the other ways.** Reading `contradictions` and `conflicts` alone after a load
misses every decided clash, since a default the KB gave up appears in neither. Asking
`why-not` of each expected conclusion finds a defeat only for a sentence the reader
already suspects.

**Audit.** After a change, read `(conflicts kb {:defeats? true})` and account for each
`:defeat` entry. The loser is the sentence the author expects to give way, and
`:placed-in` names the contexts where the author expects it to.

## A dilemma left standing

*Two defaults with no reason to choose*

**Practice.** Read a tie of defaults as knowledge the KB holds: both members stay
believed, `contradictions` reports the pair, and `argue` answers `:contradiction`. Decide
it by adding the knowledge that ranks one side, and leave it standing until that
knowledge exists. Solving a dilemma inside a context is the subject of
[Dilemmas and choices](dilemmas.md).

**Example.** `CxBiology.txt` leaves one rule clash unexcepted on purpose, and records why:

```clojure
(acknowledgedFinding :rule-clash
  (RulePairFn
   (Quote (implies (penguin ?x) (not (able ?x flying))))
   (Quote (implies (and (able ?doer ?kind) (may ?doer ?kind)) (can ?doer ?kind))))
  "Left unexcepted on purpose. The membership rule (intersection can able may) generates concludes a spec of able, and this rule denies able of a penguin's flying. Both fire for one penguin only where the facts already contradict this rule: a penguin stated able to fly. The can rule restates an ability its own antecedent holds, so that clash is the one the facts owe, and an exception would hide it.")
```

**What the engine concludes.** A bird meets a default denial of its flight, and a later
write states the denial known-true.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxBel CxWell) 'CxUniverse)
(v/assert kb '(bird Polly) 'CxBel)
(v/assert kb '(not (able Polly flying)) 'CxBel)

;; both sides believed, at :default
(:verdict (v/argue kb '(able Polly flying) 'CxBel))     ;=> :contradiction
(map (juxt :sentence :defeat-class) (:sides (first (v/contradictions kb))))
;=> ([(able Polly flying) :default] [(not (able Polly flying)) :default])

;; the same denial, written known-true: a re-assert takes the stronger class
(v/assert kb '(not (able Polly flying)) 'CxBel {:strength :monotonic})
(:verdict (v/argue kb '(able Polly flying) 'CxBel))     ;=> :false
(v/contradictions kb)                                   ;=> []
```

**Why.**

- *Logical.* Two defaults that contradict each other are two reasons with nothing to rank
  them. The KB holds both reasons, and a reader who has no further knowledge has both.
- *Engine.* A dilemma's members stay believed at `:default`, so a read answers both `S`
  and `(not S)`, and `argue` returns both sides' support with `:contradiction`. The engine
  stores no choice. A labeling decides a dilemma inside a context of its own
  ([labeling.md](https://github.com/vaelii/vaelii/blob/main/docs/labeling.md)).
- *Engine.* A re-assert takes the stronger of the two strengths and never the weaker. The
  known-true denial makes the flight the unique weakest member, and the dilemma becomes a
  defeat.
- *Maintenance.* A dilemma in the KB is visible to every reader through `contradictions`.
  A choice made by hand, with no knowledge behind it, is invisible and holds for every
  reader.

**Why not the other ways.** Raising one side to `:monotonic` without knowing it true
states a guess as known-true, and every later contrary meets a hard clash. Retracting one
side discards a claim the KB had a reason for.

**Audit.** For each dilemma in `contradictions`, record whether the KB means it or owes a
fact, an exception or a strength that decides it. A dilemma the KB means is recorded with
its reason, as `CxBiology.txt` records the rule clash above.

## The same knowledge in any order

*Belief is a function of the stored content*

**Practice.** Read belief as a function of what is stored and in which contexts, with no
input from the order of the writes. Use `assert` for knowledge, and `try-assert` only
where the caller wants arrival order to decide what is stored.

**Example.** `abstract.txt` separates buildings from vehicles:

```clojure
(set/monotonic (disjoint building vehicle))
```

**What the engine concludes.** Two sibling contexts receive the same four writes in
opposite orders. Two more receive a building and a vehicle membership for one name
through `try-assert`, in opposite orders.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(doseq [cx '[CxFirst CxSecond CxBuildingFirst CxVehicleFirst]]
  (v/assert kb (list 'genlCx cx 'CxWell) 'CxUniverse))

(def writes '[[(bird Tweety) {}]
              [(not (able Tweety flying)) {:strength :monotonic}]
              [(building Hut) {}]
              [(vehicle Hut) {}]])
(doseq [[s opts] writes] (v/assert kb s 'CxFirst opts))
(doseq [[s opts] (reverse writes)] (v/assert kb s 'CxSecond opts))

(def goals '[(able Tweety flying) (not (able Tweety flying)) (building Hut) (vehicle Hut)])
(map #(v/ask? kb % 'CxFirst) goals)                     ;=> (false true true true)
(map #(v/ask? kb % 'CxSecond) goals)                    ;=> (false true true true)
(map (fn [r] [(:sentence r) (:context (first (:sides r)))]) (v/contradictions kb))
;=> ([(contradicts (building Hut) (vehicle Hut)) CxFirst]
;    [(contradicts (building Hut) (vehicle Hut)) CxSecond])

;; try-assert refuses the second membership, so the order decides what is stored
(defn try-write [s cx]
  (try (v/try-assert kb s cx) :stored
       (catch clojure.lang.ExceptionInfo e (:type (ex-data e)))))
[(try-write '(building Hut) 'CxBuildingFirst) (try-write '(vehicle Hut) 'CxBuildingFirst)]
;=> [:stored :definitional-clash]
[(try-write '(vehicle Hut) 'CxVehicleFirst) (try-write '(building Hut) 'CxVehicleFirst)]
;=> [:stored :definitional-clash]
[(v/ask? kb '(building Hut) 'CxBuildingFirst) (v/ask? kb '(building Hut) 'CxVehicleFirst)]
;=> [true false]
```

**Why.**

- *Logical.* A set of sentences has one meaning, and the order they arrive in is not part
  of it ([Truth, not provability](truth-not-provability.md#order-independence)).
- *Engine.* Belief at a context is a function of the stored premises and the context. The
  engine's reference semantics defines it over a set of premises, each a sentence, a
  context and a strength, and the order the premises arrived in is not part of that set
  ([reference.md](https://github.com/vaelii/vaelii/blob/main/docs/reference.md#the-function)).
- *Engine.* `assert` refuses no definitional clash. A membership that a separation holds
  apart from a stored one is stored, and the settle places the nogood with the verdict
  its members' classes give. A declaration such as a `disjoint` or a `partition` reads
  back over the content stored before it, so the separation and the memberships give the same nogoods
  whichever came first.
- *Engine.* Every tie-break keys on content (`solve/content-key`), never on a handle,
  because handles are allocated in assertion order. The sides of a clash report, and the list of reports, are
  ordered by sentence and then by context. `order_independence_test` enumerates every
  permutation of each of its scenarios and requires one outcome.
- *Engine.* `try-assert` refuses a write that clashes with believed content
  (`:definitional-clash`), so whether a write lands depends on what arrived before it.
  The property holds of belief over the stored knowledge, and `try-assert` changes what
  is stored.

**Why not the other ways.** A tie of defaults broken by arrival order, or by the smaller
handle, gives a KB loaded in another order another winner. `try-assert` in a loader makes
the content of the store a record of the load order.

**Audit.** The audit of [Truth, not provability](truth-not-provability.md#order-independence)
compares a change's answers across two load orders. The session above is its form: write
the change's sentences into two sibling contexts in two orders, and compare the reads and
the reports.
