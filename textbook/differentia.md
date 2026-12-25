# The differentia

- **Covers:** finding the property that separates a type's members from everything else
  under its parent; the refinement audit a proposed classifier passes; why a type is
  defined by what its members are and not by what they are for; why a union type or a
  disjunctive argument usually marks a needed refactor; and why discreteness makes a poor
  differentia.
- **Not here:** placing the type once its differentia is known → [The parent](parent.md);
  what ends a member of a kind → [Identity](identity.md); writing the differentia as a
  definition the engine applies → [Definitions](definitions.md).
- **Assumes:** [True and useful](true-and-useful.md), [Comments](comments.md),
  [The kind of term](kind-of-term.md).

A type is its parent plus a differentia: the property every member has and no other
member of the parent has. The comment states the differentia, the examples test it, and
where Vaelii can express it the differentia is a rule. The three principles below find the
differentia, keep purpose out of it, and keep it stable under parts and slices.

## differentia from near-misses

*Find a type's differentia from its near-misses*

**genlPrinciple:** no OE calligraphy

**Practice.** List the members of the proposed type. Then list the near-misses: things
under the same parent that are not members. A property is the differentia only if every
member has it and no near-miss does. If no property survives, the type has no differentia
and the KB gains nothing by reifying it. The near-misses are often members of other kinds,
and each such kind is a type the new one needs a stated relation to.

**Example.** `formation` sits under `natural`. Its members are a rock, a crystal, a river, a
star and a dune. Its near-misses under `natural` are a wild sheep and a coral reef, which
are natural and grown. The surviving differentia is that the form came from physical
processes, neither grown nor made. The near-misses also name a kind the type must be
related to: they are `biological`, a type under `tangible` that crosses the origin division
(abstract.txt's note says an engineered bacterium is made and biological), and the KB
separates `formation` from it (abstract.txt):

```clojure
(comment formation "A natural tangible whose form came from physical processes, neither grown nor made.")
(set/monotonic (genl formation natural))
(set/monotonic (separating tangible formation biological))
```

`made`'s differentia, "a tangible shaped by an agent's action, or by something made", is
stated as two rules, one per half of the definition (abstract.txt, with the notes above
each rule):

```clojure
(set/forwardRule (implies (and (tangibleOutput ?e ?x) (performedBy ?e ?d)) (made ?x)))
(set/forwardRule (implies (and (tangibleOutput ?e ?x) (doneBy ?e ?d) (made ?d)) (made ?x)))
```

The notes record the cases each rule decides. Growth is never intentionally initiated, so
a calf is not made by its mother. A widget a factory machine pressed is made, though no
agent's action shaped it directly, and the second rule covers that case.

**What the engine concludes.** The session states three outputs: a chair an agent
carved, a widget a machine pressed, and a calf its mother bore. It reads which of them
the two `made` rules conclude, then states a reef both a `formation` and `biological`.
The change retracts the agent of the carving.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDiff CxWell) 'CxUniverse)
(defn made? [x] (v/ask? kb (list 'made x) 'CxDiff))

;; a chair an agent carved
(v/assert kb '(tangibleOutput Carving1 Chair1) 'CxDiff)
(v/assert kb '(performedBy Carving1 Ann) 'CxDiff)
;; a widget a machine pressed
(v/assert kb '(machine Press1) 'CxDiff)
(v/assert kb '(tangibleOutput Pressing1 Widget1) 'CxDiff)
(v/assert kb '(doneBy Pressing1 Press1) 'CxDiff)
;; a near-miss: a calf its mother bore
(v/assert kb '(mammal Cow1) 'CxDiff)
(v/assert kb '(tangibleOutput Birth1 Calf1) 'CxDiff)
(v/assert kb '(doneBy Birth1 Cow1) 'CxDiff)

(map made? '[Chair1 Widget1 Calf1])                     ;=> (true true false)
(:verdict (v/argue kb '(made Calf1) 'CxDiff))           ;=> :unknown
(let [g (v/why kb (v/handle-of kb '(made Chair1) 'CxDiff) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxDiff (performedBy Carving1 Ann)) (ist CxDiff (tangibleOutput Carving1 Chair1))]

;; a near-miss kind named as a sibling
(v/assert kb '(formation Reef1) 'CxDiff)
(v/assert kb '(biological Reef1) 'CxDiff)
(map :sentence (v/contradictions kb 'CxDiff))
;=> ((contradicts (biological Reef1) (formation Reef1)))

;; the carving's agent is retracted
(v/retract! kb (v/handle-of kb '(performedBy Carving1 Ann) 'CxDiff))
(map made? '[Chair1 Widget1 Calf1])                     ;=> (false true false)
```

**Why.**

- *Logical.* A differentia is a condition relative to the parent. The near-misses share
  every property of the parent, so they are the cases that can falsify a candidate
  condition. Familiar members cannot, because a wrong condition usually holds of them too.
- *Engine.* A differentia stated as rules makes membership a conclusion. The first rule
  concludes the chair `made`, and `why` names the two facts the conclusion rests on. The
  second rule concludes the widget `made`, because the press is a `machine` and so
  `made` itself. The calf's mother is no made thing, so neither rule fires on the calf.
- *Engine.* The calf's answer is `:unknown`, not `:false`: no sentence denies that the
  calf is made, and the engine reads open-world. A conclusion leaves with its premise, so
  the chair stops being `made` when the carving's agent is retracted, and the widget
  stays.
- *Engine.* A near-miss named as a sibling becomes a separation. abstract.txt's
  `(separating tangible formation biological)` makes a term stated both a `formation`
  and `biological` a nogood instead of two compatible memberships. Both memberships are
  `:default`, so `contradictions` reports a dilemma
  ([Belief and defeat](belief-and-defeat.md#three-verdicts)).
- *Maintenance.* A type without a stated differentia gathers members by association, and
  each new case reopens the question of what the type means. A differentia with its
  near-misses settles new cases the same way for every reviewer.

**Why not the other ways.** Defining a type by a list of familiar members tests nothing,
because a list does not say what the next member must have. Defining it by a feature the
members happen to share, such as a typical size or a common use, admits near-misses that
share the feature and excludes members that lack it.

**Audit.** The change lists each new type's members and near-misses and states the
differentia that separates them, and records them as `positiveExampleComment` and
`negativeExampleComment` lines. Each near-miss that is a kind gets a stated separation or a
stated `orthogonal`.

### The refinement audit

Run these six steps before accepting a proposed classifier.

1. **State what membership means under the parent**, and not only a list of familiar
   members. Where a word has episodic, habitual or modal uses, fix the intended reading and
   the context. `hollow` fixes the episodic reading in its first words: "Has, at that time,
   an interior space".
2. **Give positive controls and close non-members under that parent**, with the reason each
   belongs or does not. Challenge the proposed differentia with cases that share its
   arity, its argument types or its variation over time, since those features need not
   capture its meaning.
3. **Separate essential meaning from accidental association.** A relation may be
   asserted, learned or changed in a happening without describing a happening itself. For
   a proposed happening classifier, contrast an occurrence with a held state, as core.txt's
   partition of `uninterrupted_situation` into `static_situation` ("a held state") and
   `event` ("whose state changes") does, and not merely a changing truth value with a fixed
   one.
4. **Ask what each classification lets the KB conclude or rule out** (**does it have
   rules?**, [True and useful](true-and-useful.md)). Examples test a proposed definition, and a
   finite list does not establish that it is necessary or sufficient. Revise the
   definition when a real counterexample defeats it.
5. **State the defining facts or rules where possible** (**represent the definition**,
   [Representation over code over prose](representation.md)). For two encodings, make their argument and role mapping
   and their context or temporal correspondence explicit. Do not substitute an unrelated
   existential witness, and do not assume a unique occurrence from the same participants.
6. **Distinguish the semantic criterion from what the engine can check** (**truth, not
   provability**, [Truth, not provability](truth-not-provability.md)). Record which expected conclusions
   derive, which exclusions have explicit support, and which cases remain open. A failure
   to derive membership does not prove that a negative control is a non-member: the engine
   reads open-world, and `ask` answers unknown, not false, for a membership nothing
   establishes. The calf in the session above is such a case: `argue` answers `:unknown`.

## no teleology

*No teleology: define a type by what its members are, not by what they are for*

**Practice.** A type says what a thing is, not what it is for. A type defined by purpose,
by capacity for a role or by a designer's intent sweeps in every idle instance and every
thing that is put to the use once. When a comment defines membership by purpose or role,
make the purpose a relation, put the role's rules on the relation, and type the relation's
arguments by what the fillers are.

The verb test reads the verb that defines membership. A process or agency verb (operates,
is used, serves, does work) brings purpose in. A stative verb (contains, has as a part, is
made of) defines by structure, and a type defined by structure is rigid: a member stays a
member while it exists. The type's block states the rigidity as a `time_invariant_relation`
membership, as `machine`'s does ([Identity](identity.md#rigid-and-anti-rigid-types)).

**Example.** abstract.txt defines its mechanism kinds by construction and says so in each
comment:

```clojure
(comment machine "A mechanism with parts that move relative to each other, driven by an energy source. Defined by its parts, not its use, so a stopped clock is still one.")
(positiveExampleComment machine "a stopped clock")
(positiveExampleComment electronic_device "a dead phone")
(comment output
         "(output ?happening ?thing) means that ?happening gave ?thing the form or content it has, as something it left behind. Whether that was the point of the happening does not matter.")
```

The defining verbs are stative: a machine has parts that move, and an electronic device is
built around a circuit. A stopped clock and a dead phone are members. A candidate `device`
defined as "operates when powered" fails the verb test: it admits a brick warming in
sunlight and a one-piece whistle. A candidate `tool` defined as "used to perform work"
admits a rock used once as a hammer.

**What the engine concludes.** The session states a stopped clock a `machine`. It then
mints `tool`, defined by use and placed under `made`, and states a rock used once as a
hammer a `tool`. The change states the use as a relation instead, with CxTra's
`agentHasTool`, so the session's context sees CxTra as well as CxWell.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDiff CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDiff CxTra) 'CxUniverse)

;; a stopped clock
(v/assert kb '(machine Clock1) 'CxDiff)
(v/isa? kb 'Clock1 'mechanism 'CxDiff)                  ;=> true
(v/ask? kb '(not (organism Clock1)) 'CxDiff)            ;=> true

;; tool, defined by use
(v/assert kb '(unary_predicate tool) 'CxDiff)
(v/assert kb '(genl tool made) 'CxDiff {:strength :monotonic})
(v/assert kb '(formation Rock1) 'CxDiff)
(v/assert kb '(tool Rock1) 'CxDiff)
(map :sentence (v/contradictions kb 'CxDiff))
;=> ((contradicts (formation Rock1) (tool Rock1)))

;; the use as a relation
(v/retract! kb (v/handle-of kb '(tool Rock1) 'CxDiff))
(v/assert kb '(agentHasTool Ann Rock1) 'CxDiff)
(v/contradictions kb 'CxDiff)                           ;=> []
(v/ask? kb '(formation Rock1) 'CxDiff)                  ;=> true
```

**Why.**

- *Logical.* A purpose is a relation between a thing, a use and usually an agent. A type is
  one-place, so a purpose-defined type hides the second and third arguments and makes
  membership depend on intentions that are not facts about the thing. Most pacemakers are
  nobody's body part: they are in a warehouse or in a landfill.
- *Engine.* A structural type keeps its members while they exist, so a separation over
  it is true. The stopped clock is a `machine`, and so a `mechanism`, and
  `(disjoint mechanism organism)` denies it `organism`: the separation holds because a
  mechanism is defined by how it is built.
- *Engine.* A purpose type admits members of every kind. `tool` under `made` takes in a
  rock used as a hammer, and the partition of `tangible` into `made` and `natural` makes
  the rock's two memberships a nogood: a separation involving the purpose type is false
  of that rock. The engine reads a membership's time from its context's `cxTimeOf`; a
  context that states no time has no `cxTimeOf`, and the membership is read at every
  time. So the engine stores a membership that holds only while a thing is in use as if
  it always held. The role as a relation carries the use, and the rock stays a
  `formation` with no clash.
- *Maintenance.* The members of a purpose type change whenever uses change, and none of
  those changes is recorded in the KB. A structural type changes members only when things
  are made or destroyed.

**Why not the other ways.** A purpose type placed under `thing` instead of `made` meets no
separation, so a rock stated a `tool` there clashes with nothing, and the type still
admits the brick in sunlight and every thing put to the use once. A separation or a rule
stated over such a type is false of some member, which **does it have rules?**
([True and useful](true-and-useful.md#does-it-have-rules)) rules out.

**Audit.** For each new type, read the verb its comment defines membership with. If it is a
process or agency verb, restate the type by structure or make the purpose a relation. The
comment of a structural type names an idle member as a positive example, as `machine`
names a stopped clock.

## unions are a smell

*A union type or a disjunctive argument usually marks a needed refactor*

**Practice.** When a type is defined as the union of two kinds, or an argument accepts
either of two kinds, look for the split. A union type usually separates into two coherent
types. A predicate whose argument takes either of two kinds usually overloads two
predicates, or wants the common parent of the two kinds.

**Example.** `CxTra.txt` separates what an agent claims from what a carrier carries, rather
than one relation whose first argument takes either an author or a carrier:

```clojure
(arg agentClaims 1 agent)
(arg agentClaims 2 thing)
(arg carries 1 temporal)
(arg carries 2 information)
```

`agentClaims` relates an author to a sentence, and `carries` relates a temporal carrier to
the information it bears.

**What the engine concludes.** The session reads the argument types the two relations
declare, then states one relation over their common parent. The change adds the union
predicate.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDiff CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDiff CxTra) 'CxUniverse)

;; each relation declares the type of its own position
(v/ask kb '(arg agentClaims 1 ?t) 'CxDiff)               ;=> ({?t agent})
(v/ask kb '(arg carries 1 ?t) 'CxDiff)                   ;=> ({?t temporal})
(v/ask kb '(arg carries 2 ?t) 'CxDiff)                   ;=> ({?t information})

;; the change: one relation over the parent of both kinds
(v/assert kb '(binary_predicate claims) 'CxDiff)
(v/assert kb '(arg claims 1 thing) 'CxDiff)
(v/assert kb '(arg claims 2 thing) 'CxDiff)
(v/ask kb '(arg claims 1 ?t) 'CxDiff)                    ;=> ({?t thing})
```

**Why.**

- *Logical.* A union type says that two kinds are one kind, and a reader cannot tell which
  kind a member is. The split names each kind, and a query or a rule that needs one kind
  reads it alone.
- *Engine.* An argument declaration states one type per position, so a position typed by
  the common parent admits a filler of either kind. Two predicates declare each position's
  type, and a query on one predicate reaches only its kind.
- *Maintenance.* A new kind added to the union changes every reader of the union, where a
  new predicate states the new kind once.

**Why not the other ways.** A common parent keeps one predicate when both kinds share the
relation's meaning. Choose the parent when the two kinds differ only in a property the
relation ignores, and the split when each kind carries a different relation.

**Audit.** For every union type, every argument typed by a union and every `or` in a
definition, name the split or the common parent that removes the union, or state why
neither exists.

## beware entity

*Beware "entity": discreteness and countability are no differentia*

**Practice.** Do not make discreteness or countability a type's differentia. Temporal and
spatial slices of a thing ("Einstein while at the patent office", "Einstein minus his left
pinky toe") behave almost exactly like the thing. Pick a differentia that slices and parts
inherit (made, grown, alive, has mass), or say explicitly in the comment how slices and
parts are treated.

**Example.** core.txt's `tangible` and abstract.txt's `made` define membership by
properties a part or a slice shares with the whole:

```clojure
(comment tangible "Something with mass. Having mass, it necessarily has a location in space and time too, so it is spatiotemporal.")
(comment made "A tangible shaped by an agent's action, or by something made. Contrast natural.")
```

A slice of a made thing was shaped by the same action, and a part of a thing with mass has
mass. A differentia written as "discrete objects whose form came from being made" would
exclude the slice. `made`'s differentia, found with **differentia from near-misses**, holds
of the slice as of the whole.

**What the engine concludes.** The session states a wing a part of a penguin, and reads
which types the part is concluded a member of. The change retracts the parthood fact.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDiff CxWell) 'CxUniverse)
(defn wing-is [] (map #(v/ask? kb (list % 'LeftWing) 'CxDiff) '[tangible penguin]))
(v/assert kb '(penguin Pingu) 'CxDiff)
(v/assert kb '(tangiblePartOf LeftWing Pingu) 'CxDiff)
(wing-is)                                               ;=> (true false)

;; the parthood fact is retracted
(v/retract! kb (v/handle-of kb '(tangiblePartOf LeftWing Pingu) 'CxDiff))
(wing-is)                                               ;=> (false false)
```

**Why.**

- *Logical.* Whether a portion counts as one discrete object depends on how it is cut, so
  discreteness is not a property the thing carries. A differentia that parts and slices
  inherit makes membership independent of the cut.
- *Engine.* The KB relates a part to its whole with `tangiblePartOf`, `subSituationOf`
  and `partOf`. `tangiblePartOf` declares `tangible` at both positions, so under the
  entailing reading the parthood fact derives `(tangible LeftWing)`, and the membership
  leaves with the fact. A wing is not a penguin, and nothing concludes that it is: the
  part takes the memberships its parthood entails and no other. A differentia that the
  part shares keeps those derived memberships consistent with the type's definition. A
  discreteness differentia would make the derived part a member of `tangible` and leave
  its membership in the discrete type undecided, with no rule to settle it.
- *Maintenance.* Each new slice or part reopens the membership question for a
  discreteness type, and reviewers answer it case by case.

**Why not the other ways.** A type named `entity` looks like a natural kind and draws
members of every kind, since nearly anything can be counted one way or another, so no
separation or rule over it is true across its members.

**Audit.** For each new type, ask whether a part of a member, and a temporal slice of a
member, are members. If the differentia says no, the comment says how they are treated.
