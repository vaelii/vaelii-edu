# Asking the KB

- **Covers:** what a write leads to; which read answers which question, and the modelling
  choice behind each; the level a goal is answered at; tracing an answer or an absence;
  an answer a bound cut short; the sessions' context.
- **Not here:** how strength decides a clash, and where a defeat holds →
  [Belief and defeat](belief-and-defeat.md); negation as failure and closed extents →
  [Negation](negation.md); choosing a rule's direction → [Rules](rules.md#forward-or-backward).
- **Assumes:** [True and useful](true-and-useful.md),
  [Truth, not provability](truth-not-provability.md).

Each read asks a different question of the KB. `ask?` asks whether the stored facts, the
taxonomy and the declarations answer a goal. `query` with a depth and `prove` also expand
rules. `why`, `why-not` and `argue` return the reasons behind an answer or behind its
absence. Every later chapter shows its practice as a session that writes sentences and
reads the engine's answers back, and each read those sessions call is introduced here.
[Truth, not provability](truth-not-provability.md) states how to read a goal the engine
does not answer: as unknown, never as false.

## A context of the session's own

**Practice.** Write a session's individuals and facts into a context of its own, placed
below `CxWell` by one `genlCx` edge, and ask every read from that context.

**Example.** The test-world places its two data contexts below CxWell
(`test/vaelii/world.clj`):

```clojure
(genlCx CxNaturalWorld CxWell)
(genlCx CxSocialWorld CxWell)
```

**What the engine concludes.** The session opens the shipped KB, places `CxAsk` below
CxWell, and states one dog there. A second dog goes into `CxBare`, a context no `genlCx`
edge names.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxAsk CxWell) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxAsk)
(v/ask? kb '(animal Rex) 'CxAsk)        ;=> true
(v/ask? kb '(mortal Rex) 'CxAsk)        ;=> true
(v/ask? kb '(dog Rex) 'CxWell)          ;=> false

;; a context no genlCx edge names sees itself and CxUniverse
(v/assert kb '(dog Max) 'CxBare)
(v/ask? kb '(animal Max) 'CxBare)       ;=> true
(v/ask? kb '(mortal Max) 'CxBare)       ;=> false
```

**Why.**

- *Logical.* A context holds the sentences a reader there takes as given. The session's
  facts hold in `CxAsk` and say nothing about any other context.
- *Engine.* A read at a context sees that context and its `genlCx` ancestor set. `CxAsk`
  sees CxWell, CxWell sees the seven middle theories, and every context sees CxUniverse.
  `(animal Rex)` follows from the `genl` edges in CxUniverse, so it holds for both dogs.
- *Engine.* `(mortal Rex)` is the conclusion of CxBiology's default rule. A forward firing
  is placed at a context that sees the rule and every antecedent fact. `CxAsk` is such a
  context. `CxBare` does not see CxBiology, so the firing over `Max` has no placement, and
  the engine records it as a `:no-placement` violation.
- *Maintenance.* The only sentence the session stores outside `CxAsk` is its `genlCx`
  edge. No other context sees `CxAsk`, so a read from CxWell or a theory answers nothing
  about the session's individuals.

**Why not the other ways.** A session that writes into CxUniverse makes its individuals
visible to every context in the KB, a fiction's context included. A context that no
`genlCx` edge names reads CxUniverse alone, so the middle theories' rules place nothing
there, as `(mortal Max)` shows.

**Audit.** For each session or test a change adds, name the context it writes into and the
`genlCx` edge that places that context. Check that the context sees each theory whose
rules the expected answers need: `(v/ask? kb '(genlCx CxAsk CxBiology) 'CxAsk)` answers
`true`.

## stored, not believed

*Read a write as stored, not believed: a write is stored and believed, stored and not believed, or refused*

**Practice.** Read the handle `assert` returns as "stored", never as "believed". Ask
belief with a read from the context that matters, and ask `why-not` for the reason a
stored sentence is not believed. Catch a refused write as an `ex-info` and branch on its
`:type`.

**Example.** `CxBiology.txt` states a default with an exception, and `life.txt` types the
year of a birth:

```clojure
(exceptWhen (penguin ?x)
  (set/defaultRule (set/forwardRule (implies (and (bird ?x)) (able ?x flying)))))
(arg birthYearOf 2 integer)
```

**What the engine concludes.** The session writes one sentence for each outcome and reads
the reason back.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxAsk CxWell) 'CxUniverse)

;; stored and believed
(v/assert kb '(bird Tweety) 'CxAsk)
(v/ask? kb '(able Tweety flying) 'CxAsk)                ;=> true

;; excepted: the rule fired, and its exceptWhen query holds
(v/assert kb '(penguin Pingu) 'CxAsk)
(v/ask? kb '(able Pingu flying) 'CxAsk)                 ;=> false
(select-keys (v/why-not kb '(able Pingu flying) 'CxAsk) [:reason :exception])
;=> {:reason :excepted, :exception (penguin Pingu)}

;; defeated: a known-true denial outranks the default conclusion
(v/assert kb '(not (able Tweety flying)) 'CxAsk {:strength :monotonic})
(v/ask? kb '(able Tweety flying) 'CxAsk)                ;=> false
(let [r (v/why-not kb '(able Tweety flying) 'CxAsk)]
  [(:reason r) (map :sentence (:contradicted-by r))])
;=> [:defeated ((not (able Tweety flying)))]

;; inert: the year is a string, and the declaration types it integer
(v/assert kb '(birthYearOf Tweety "2019") 'CxAsk)
(v/ask? kb '(birthYearOf Tweety "2019") 'CxAsk)         ;=> false
(:reason (v/why-not kb '(birthYearOf Tweety "2019") 'CxAsk))   ;=> :inert

;; superseded: an equality merge restates the fact under the representative
(v/assert kb '(sameAs Bobby Robert) 'CxAsk)
(v/assert kb '(dog Robert) 'CxAsk)
(let [r (v/why-not kb '(dog Robert) 'CxAsk)]
  [(:reason r) (:sentence (:superseded-by r))])
;=> [:superseded (dog Bobby)]

;; stored, believed and reported: two defaults contradict each other
(v/assert kb '(bird Polly) 'CxAsk)
(v/assert kb '(not (able Polly flying)) 'CxAsk)
[(v/ask? kb '(able Polly flying) 'CxAsk) (v/ask? kb '(not (able Polly flying)) 'CxAsk)]
;=> [true true]
(map :sentence (v/contradictions kb))
;=> ((contradicts (able Polly flying) (not (able Polly flying))))
(v/conflicts kb)                                        ;=> []

;; refused: an underscored functor names a type, and a type takes one argument
(try (v/assert kb '(lives_in Tweety Dover) 'CxAsk)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :naming
```

**Why.**

- *Logical.* The KB stores `(able Tweety flying)` and its denial together, and no reader
  can hold both true. Belief is the part of the stored content that the strength classes,
  the exceptions, the argument types and the equality merges leave standing.
- *Engine.* `assert` checks the sentence, stores it, chains, settles and returns the
  handle. It returns a handle for each stored outcome above. `why-not` names the reason a
  stored sentence is not believed: `:excepted` with the blocking fact, `:defeated` with
  the sentences that contradict it, `:inert` with the argument check's conviction, and
  `:superseded` with the restatement that displaced it.
- *Engine.* A clash between members of equal strength is stored and left believed.
  `contradictions` reports a tie of `:default` members, and `conflicts` reports a tie of
  `:monotonic` ones ([Belief and defeat](belief-and-defeat.md#three-verdicts)).
- *Engine.* A refusal throws an `ex-info` whose `ex-data` carries `:type`, and nothing is
  stored. `check` returns the same problem without writing
  ([The kind of term](kind-of-term.md#spelling-is-role)). The engine's
  [troubleshooting.md](https://github.com/vaelii/vaelii/blob/main/docs/troubleshooting.md#assert-refused-it)
  lists every `:type`.
- *Maintenance.* A sentence believed today can go out of belief at a later write: an
  exception's blocker, a stronger contrary or an equality merge arrives. A test that reads
  belief catches the change, and a test that reads the handle does not.

**Why not the other ways.** A test that counts a returned handle as a believed sentence
passes for `(able Tweety flying)` after its defeat. Matching a refusal's message text
instead of its `:type` fails when the message is reworded. The engine's troubleshooting
page names `:type` as the key to discriminate on.

**Audit.** For each sentence a change states, read it with `ask?` from the context the
change targets. For each one not believed, record the `why-not` reason, and check that the
reason is the one the author intends. Read `contradictions` and `conflicts` after the
load: each entry is a clash the change leaves standing.

## Which read reaches the answer

*`ask`, `query` and `prove`*

**Practice.** Ask with `ask?` or `ask` when the answer follows from stored facts, the
taxonomy and the declarations. Ask with `query` and a `:max-depth`, or with `prove`, when
a backward rule concludes the answer. Read a `false` from any of them as "this read found
no answer".

**Example.** `CxKinship.txt` states a predicate edge, a forward rule and a backward rule:

```clojure
(genl parentOf ancestorOf)
(set/forwardRule (implies (and (parentOf ?x ?y) (parentOf ?y ?z)) (grandparentOf ?x ?z)))
(set/backwardRule
  (implies (and (birthYearOf ?x ?bx) (birthYearOf ?y ?by) (lessThan ?bx ?by))
           (olderThan ?x ?y)))
```

`life.txt` marks ancestry transitive:

```clojure
(set/monotonic (transitive ancestorOf))
```

**What the engine concludes.**

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxAsk CxWell) 'CxUniverse)
(v/assert kb '(parentOf Ann Bob) 'CxAsk)
(v/assert kb '(parentOf Bob Cid) 'CxAsk)
(v/assert kb '(birthYearOf Ann 1950) 'CxAsk)
(v/assert kb '(birthYearOf Bob 1980) 'CxAsk)

;; the predicate edge and the transitive mark: ask answers
(set (v/ask kb '(ancestorOf Ann ?y) 'CxAsk))            ;=> #{{?y Bob} {?y Cid}}

;; the forward rule stored its conclusion at the write: ask answers
(v/ask? kb '(grandparentOf Ann Cid) 'CxAsk)             ;=> true

;; the backward rule: only a read that expands rules answers
(v/ask? kb '(olderThan Ann Bob) 'CxAsk)                 ;=> false
(v/query? kb '(olderThan Ann Bob) 'CxAsk)               ;=> false
(v/query? kb '(olderThan Ann Bob) 'CxAsk {:max-depth 1})   ;=> true
(v/provable? kb '(olderThan Ann Bob) 'CxAsk)            ;=> true
(set (v/prove kb '(olderThan ?x ?y) 'CxAsk))            ;=> #{{?x Ann, ?y Bob}}
```

**Why.**

- *Logical.* The three forms state true things about kinship and age. They differ in when
  the engine computes a conclusion, and the time of computation decides which read finds
  it.
- *Engine.* `ask` runs the prover registry. The registry reads stored facts up the
  `genlCx` ancestor set, the `genl` closure over types and predicates, the transitive
  closure, separations, inverses and arithmetic, and it expands no rule. A forward rule's
  conclusion is stored at the write, so `ask` finds it as a fact.
- *Engine.* A backward rule concludes only while a search looks for its consequent.
  `query` with no `:max-depth` is `ask`. With a `:max-depth` it expands rules up to that
  many rewrites, and it has no default depth. `prove` expands rules with no bound and
  terminates on the data.
- *Engine.* `prove` returns one solution per derivation, so two derivations of one answer
  return two equal maps, and `set` gives the answer set
  ([api.md](https://github.com/vaelii/vaelii/blob/main/docs/api.md#choosing-a-query-function)).
- *Maintenance.* A rule's direction decides which reads see its conclusions. An
  `exceptWhen` query and an `unknown` antecedent read with `ask`'s registry, so a
  conclusion only a backward rule reaches neither blocks nor satisfies them
  ([Rules](rules.md#forward-or-backward)).

**Why not the other ways.** Reading `ask?`'s `false` for `(olderThan Ann Bob)` as a denial
states a falsehood about two people whose birth years the KB holds. Counting the result of
`prove` as answers counts derivations instead.

**Audit.** For each conclusion a change expects, record the read that answers it. A
conclusion that only `query` with a depth or `prove` answers comes from a backward rule.
Check that no `exceptWhen` or `unknown` condition in the change needs to read it.

## The level that answers

*`escalate` and the eight levels*

**Practice.** To find the mechanism an answer rests on, ask `escalate` for the first level
that answers the goal, and read the level as that mechanism. Ask `explain-levels` for the
count each level yields.

**Example.** The engine's
[levels.md](https://github.com/vaelii/vaelii/blob/main/docs/levels.md) names eight levels,
each adding one mechanism to the level below it. The modelling choice in the last column is the one a goal answered first at
that level rests on.

| Level | Name | Adds | The choice it answers |
|---|---|---|---|
| 0 | `:raw` | handles at an index location | — |
| 1 | `:extent` | one context's extent of the predicate | — |
| 2 | `:local` | unification in one context | a fact stated in the reading context, or a forward conclusion placed there |
| 3 | `:visible` | the `genlCx` ancestor set | a fact stated in a context the reader sees |
| 4 | `:typed` | the `genl` walk over types and predicates | a `genl` edge |
| 5 | `:closed` | transitive closure | a `transitive` mark |
| 6 | `:solved` | the rest of the prover registry | a separation, an inverse, an argument-preservation declaration, arithmetic |
| 7 | `:proved` | rule expansion | a backward rule |

**What the engine concludes.**

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxAsk CxWell) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxAsk)
(v/assert kb '(parentOf Ann Bob) 'CxAsk)
(v/assert kb '(parentOf Bob Cid) 'CxAsk)
(v/assert kb '(birthYearOf Ann 1950) 'CxAsk)
(v/assert kb '(birthYearOf Bob 1980) 'CxAsk)
(defn level [goal] (:level (v/escalate kb goal 'CxAsk)))

(level '(dog Rex))                      ;=> 2
(level '(mortal Rex))                   ;=> 2
(level '(genlCx CxAsk CxWell))          ;=> 3
(level '(animal Rex))                   ;=> 4
(level '(ancestorOf Ann Bob))           ;=> 4
(level '(ancestorOf Ann Cid))           ;=> 5
(level '(not (building Rex)))           ;=> 6
(level '(olderThan Ann Bob))            ;=> 7

(map (juxt :level :count) (v/explain-levels kb '(ancestorOf Ann ?y) 'CxAsk))
;=> ([0 0] [1 0] [2 0] [3 0] [4 1] [5 2] [6 2] [7 2])
```

**Why.**

- *Engine.* Each level adds one mechanism to the level below it, so an answer that appears
  at level *n* and not at level *n*−1 rests on the mechanism level *n* adds.
  `(animal Rex)` rests on the `genl` edges above `dog`, `(ancestorOf Ann Cid)` on the
  `transitive` mark, `(not (building Rex))` on abstract.txt's
  `(set/monotonic (disjoint animal building))`, and `(olderThan Ann Bob)` on the backward
  rule.
- *Engine.* `escalate` starts at level 2. Level 1 ignores the goal's arguments and level 0
  ignores belief, so either reports a hit for a goal it cannot verify. `ask` runs level 6,
  and `query` with a depth and `prove` run level 7.
- *Engine.* `(mortal Rex)` answers at level 2, the level of a stated fact, because the
  forward firing stored it in `CxAsk`. `why` tells a stored conclusion from a premise
  (next section).
- *Engine.* `explain-levels` counts each level's answers in full. For `(ancestorOf Ann ?y)`
  level 4 finds `Bob` through the edge from `parentOf`, and level 5 adds `Cid` through
  the closure.

**Why not the other ways.** Reading the mechanism off the sentences that mention a
predicate misses the routes the engine reads: no sentence names `ancestorOf` with `Ann`,
and `(ancestorOf Ann Bob)` answers through the edge from `parentOf`. An `escalate` started
at level 0 names a storage level for a goal no stored sentence answers.

**Audit.** For each expected conclusion of a change, record beside its query the level
`escalate` reports. When a later change moves that level, the answer rests on another
mechanism, and the change says which.

## The support of an answer

*`why`, `argue` and `why-not`*

**Practice.** Trace a stored conclusion to its premises with `why` and
`{:content? true}`. Trace an answer the store does not hold with `argue`, which carries the
derivation under `:for-derivation`. Ask an absent conclusion for the rule that came
closest with `why-not` and `{:nearest n}`.

**Example.** The grandparent rule and the age rule of `CxKinship.txt`, and the
`transitive` mark on `ancestorOf`, quoted in the previous sections.

**What the engine concludes.**

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxAsk CxWell) 'CxUniverse)
(v/assert kb '(parentOf Ann Bob) 'CxAsk)
(v/assert kb '(parentOf Bob Cid) 'CxAsk)
(v/assert kb '(birthYearOf Ann 1950) 'CxAsk)
(v/assert kb '(birthYearOf Bob 1980) 'CxAsk)

;; a stored conclusion: why, by content
(def grandparent (v/handle-of kb '(grandparentOf Ann Cid) 'CxAsk))
(let [g (v/why kb grandparent {:content? true})
      s (first (get-in g [:nodes (:root g) :support]))]
  [(:root g) (:because s)])
;=> [(ist CxAsk (grandparentOf Ann Cid))
;    [(ist CxUniverse (genlCx CxAsk CxWell)) (ist CxUniverse (genlCx CxWell CxKinship))
;     (ist CxAsk (parentOf Ann Bob)) (ist CxAsk (parentOf Bob Cid))]]

;; a closure answer: no handle, and argue names the records it was read from
(v/handle-of kb '(ancestorOf Ann Cid) 'CxAsk)           ;=> nil
(let [a (v/argue kb '(ancestorOf Ann Cid) 'CxAsk)]
  [(:verdict a) (set (map :sentence (-> a :for-derivation first :supports first)))])
;=> [:true #{(parentOf Ann Bob) (parentOf Bob Cid) (transitive ancestorOf)}]

;; a backward conclusion: argue with a depth carries the proof tree
(let [a (v/argue kb '(olderThan Ann Bob) 'CxAsk {:max-depth 1})
      d (first (:for-derivation a))]
  [(:verdict a) (:via d) (map :goal (:because d))])
;=> [:true :rule ((birthYearOf Ann ?var0) (birthYearOf Bob ?var1) (lessThan ?var0 ?var1))]

;; an absent conclusion: the nearest rule, and what it lacks
(let [r (v/why-not kb '(olderThan Bob Cid) 'CxAsk {:nearest 1})]
  [(:reason r) (:missing (first (:nearest r)))])
;=> [:not-stored [(birthYearOf Cid ?by) (lessThan ?bx ?by)]]
```

**Why.**

- *Engine.* `why` reads the justification graph from a stored sentex down to its premises.
  With `{:content? true}` every node is named `(ist Cx S)` and no handle appears.
- *Engine.* The grandparent firing rests on the two `parentOf` facts and on the two
  `genlCx` edges through which `CxAsk` sees the rule's context. A justification names
  every reachability its firing rests on, so retracting either edge withdraws the
  conclusion.
- *Engine.* An answer from a closure, an argument-preservation reading or a backward rule
  is computed at the read and stored nowhere, so `handle-of` answers `nil` and `why` has no
  graph to read. `argue` searches instead: with no `:max-depth` it reads as `ask` does,
  and with one as `query` does. `:for-derivation` is the proof tree, and a leaf a prover
  answered names the stored records under `:supports`.
- *Engine.* `why-not` on a sentence nothing stores answers `:not-stored`. `:unmentioned`
  names each predicate the asking context has never seen. `:stored-in` names the contexts
  that store it out of the reader's view, `nil` when the KB names it nowhere, or
  `:unscanned` when its postings exceed the walk's bound. The key rides `why-not`'s
  sentence arity, every `query-status` depth, and the first step of `ask-within` and
  `prove-within`. With `{:nearest n}` it runs a bounded backward search and lists the n
  rules that came closest, each with its satisfied and `:missing` antecedents in the
  rule's own variable names. The search runs only when the option asks for it.
- *Maintenance.* Handles are allocated in assertion order, so a trace that prints handles
  names other numbers after the same KB loads in another order
  ([Reflection](reflection.md#content-not-handle)). A trace by content compares across
  loads with `=`.

**Why not the other ways.** Storing `(ancestorOf Ann Cid)` as a premise to give it a
handle makes it a claim that rests on nothing: retracting `(parentOf Bob Cid)` leaves the
stored copy believed. Reading a `why` graph by handle ties the reading to one load order.

**Audit.** For each conclusion a change adds, keep its trace by content: `why` with
`{:content? true}` for a stored one, and `argue`'s `:for-derivation` for a computed one.
For each expected conclusion that does not follow, run `why-not` with `{:nearest 3}` and
name the missing antecedent before changing a rule.

## cut, not false

*Read a search a bound cut short as cut, not as false*

**genlPrinciple:** truth, not provability

**Practice.** Before reading an empty or partial answer as complete, read whether a bound
cut the search: `query-status`'s `:truncated?`, and a bounded read's `:status`. Read
`argue`'s `:unknown` as unknown, and only its `:false` as a denial the KB holds.

**Example.** `abstract.txt` separates animals from buildings, which gives the KB a denial
nobody states:

```clojure
(set/monotonic (disjoint animal building))
```

**What the engine concludes.**

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxAsk CxWell) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxAsk)
(v/assert kb '(parentOf Ann Bob) 'CxAsk)
(v/assert kb '(parentOf Bob Cid) 'CxAsk)
(v/assert kb '(birthYearOf Ann 1950) 'CxAsk)
(v/assert kb '(birthYearOf Bob 1980) 'CxAsk)

;; argue's verdicts
(:verdict (v/argue kb '(dog Rex) 'CxAsk))                           ;=> :true
(:verdict (v/argue kb '(building Rex) 'CxAsk))                      ;=> :false
(:verdict (v/argue kb '(olderThan Ann Bob) 'CxAsk))                 ;=> :unknown
(:verdict (v/argue kb '(olderThan Ann Bob) 'CxAsk {:max-depth 1}))  ;=> :true
(:verdict (v/argue kb '(olderThan Bob Ann) 'CxAsk {:max-depth 1}))  ;=> :unknown

;; a depth bound that admits no rule
(select-keys (v/prove-within kb '(olderThan Ann Bob) 'CxAsk {:max-depth 0})
             [:status :truncated? :count])
;=> {:status :complete, :truncated? true, :count 0}
(:count (v/prove-within kb '(olderThan Ann Bob) 'CxAsk {:max-depth 1}))   ;=> 1

;; the same empty answer, cut and then complete
(select-keys (v/query-status kb '(knows ?x ?y) 'CxAsk {:max-depth 1}) [:status :count])
;=> {:status :truncated, :count 0}
(select-keys (v/query-status kb '(knows ?x ?y) 'CxAsk {:max-depth 2}) [:status :count])
;=> {:status :complete, :count 0}

;; a cap on the number of results, and the rest of the search
(def first-step (v/ask-within kb '(ancestorOf Ann ?y) 'CxAsk {:max-results 1}))
[(:status first-step) (:count first-step)]                         ;=> [:capped 1]
(def next-step (v/resume first-step {}))
[(:status next-step) (:count next-step)]                           ;=> [:complete 1]
(set (concat (:results first-step) (:results next-step)))          ;=> #{{?y Bob} {?y Cid}}
```

**Why.**

- *Logical.* The KB is open-world: a sentence nothing states or derives is unknown
  (**truth, not provability**). A bound adds one more case: a sentence the KB may derive,
  past the point where the search stopped.
- *Engine.* `argue` answers `:true` when the sentence holds, `:false` when its denial
  holds, `:contradiction` when both hold, and `:unknown` when neither does. `:false` needs
  a believed denial or a mechanism that proves one, here the separation of animals from
  buildings. No sentence and no rule denies `(olderThan Bob Ann)`, so the verdict is
  `:unknown`. `argue` also reads a placed defeat for either side. A placed defeat of the
  argued sentence answers `:false` with `:defeated-by` where the sentence is not provable.
  When neither side is provable, a placed defeat of the opposite answers `:true` with a
  `:for-why` graph naming the defeat's winners and grounds.
- *Engine.* A `:max-depth` prunes. The search under the bound runs to its end, so
  `prove-within` reports `:complete`, and `:truncated? true` says that the bound refused a
  rule. `query-status` reports the same cut as `:status :truncated`. The flag is
  conservative: a cyclic rule set reads truncated at every depth.
- *Engine.* `:max-results` and `:max-ms` suspend the search. The step reports `:capped` or
  `:timeout` and carries a continuation that `resume` runs. Arrival order decides which
  answers a cap keeps, and the answers over all the steps are the same in every order
  ([anytime.md](https://github.com/vaelii/vaelii/blob/main/docs/anytime.md#the-one-idea-bound-a-lazy-stream-keep-the-tail)).
- *Maintenance.* A test that asserts an empty answer under a bound passes on a KB that
  derives the answer one rule further on. Asserting the status beside the answer makes
  such a test fail when the bound cut the search.

**Why not the other ways.** Storing `(not S)` because a bounded search found no `S` writes
a denial nothing established. When a later search reaches `S`, the KB holds a clash with
a side that rests on a bound.

**Audit.** For each query an audit or a test runs under a bound, record the status beside
the answer. An empty answer whose status is not `:complete`, or whose `:truncated?` is
true, is a question to rerun with a larger bound, not a negative.
