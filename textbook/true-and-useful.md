# True and useful

- **Covers:** the terms every later chapter uses; the two tests every modelling choice
  answers to, truth and inference work; the boundary test for "does X belong in concept
  Y?"; the six calls every session is built from.
- **Not here:** where a choice is stated (the KB, code or prose) →
  [Representation over code over prose](representation.md); how to find what separates a type from its neighbours →
  [The differentia](differentia.md).
- **Assumes:** the book's opening, which defines a KB, an ontology and OE
  ([Vaelii](README.md)). This chapter opens the
  textbook.

Every chapter uses the terms below. Each is defined once here, and later chapters define
the terms they add where they first use them.

- A **sentence** is a Clojure list whose first element is a **predicate** and whose other
  elements are the predicate's **arguments**: `(bird Tweety)`, `(able Tweety flying)`. A
  predicate's **arity** is the number of arguments it takes. `bird` has arity 1, and
  `able` has arity 2.
- A **term** is a name a sentence uses. To **mint** a term is to add a new one to the KB.
- An **individual** names one thing, and its name is CapitalCamelCase: `Tweety`, `Unit7`.
- A **type** is a predicate of arity 1, and its members are the things it holds of:
  `(bird Tweety)` states that Tweety is a member of `bird`. A type's name is one lowercase
  word or words joined by underscores: `bird`, `warm_blooded`. A predicate of arity 2 or
  more is a **relation**, and its name is camelCase when it joins words: `able`, `livesIn`.
- `(genl penguin bird)` states that every member of `penguin` is a member of `bird`.
  `bird` is a **genl** (generalization) of `penguin`, and `penguin` is a **spec**
  (specialization) of `bird`. The types and their `genl` edges form the **taxonomy**, with
  `thing` at its top. A type's `genl` **closure** is every type a chain of `genl` edges
  reaches upward from it, and its `specs` closure is every type below it.
- `(disjoint A B)` is a **separation**: it states that nothing is a member of both
  types, and so nothing is a member of a spec of each.
- A **variable** is a symbol starting with `?` and stands for any term. A **rule**
  concludes a sentence, its **consequent**, for each binding of its variables that
  satisfies its **antecedents**. The prose writes a rule as antecedents ⇒ consequent:
  `(friendOf ?x ?y)` ⇒ `(trusts ?x ?y)`. A **forward** rule concludes when a sentence
  matching its antecedents is written. A **backward** rule concludes when a question asks
  for its consequent.
- `(arg doneBy 1 happening)` is an **argument declaration**: it states that the first
  argument of every `doneBy` sentence is a member of `happening`.
- A **context** is the theory a sentence holds in, and every stored sentence holds in
  exactly one. A context's name starts with `Cx`. `(genlCx CxA CxB)` places `CxA` below
  `CxB`, and a read at `CxA` sees what `CxB` holds. `CxUniverse` is the top context.
- To **assert** a sentence is to store it in a context. The engine returns a **handle**,
  the integer it stores the sentence under. A stored sentence together with its context is
  a **sentex**. An asserted sentence is a **premise**.
- **Inference** is the engine's work of drawing sentences nobody stated. Each sentence it
  draws is a **conclusion**, and the premises and rules it rests on are its **support**. A
  sentence **entails** another when the second is true in every case the first is.
  `(penguin Pingu)` and `(genl penguin bird)` entail `(bird Pingu)`.
- **Truth maintenance** records each conclusion's support. When a premise is retracted,
  every conclusion that rests on it is withdrawn.
- A sentence's **strength** is `:monotonic` for a sentence known to be true, and
  `:default` for one that holds typically and may have exceptions. A shipped file marks a
  monotonic sentence `(set/monotonic …)`. When two sentences contradict each other, the
  engine may **defeat** one: it stays stored and is not believed
  ([Belief and defeat](belief-and-defeat.md)).

The engine draws conclusions in five ways, and later chapters treat each. It follows
`genl` edges up the taxonomy, fires rules, reports a member of two disjoint types as a
contradiction,
concludes the type an argument declaration names, and keeps every conclusion under truth
maintenance. A modelling choice is good when it is true and when it gives that machinery
something to do. The two principles below are the first questions a reviewer asks of any
change, and later chapters specialize them. Part I holds the tests every later Part
applies: whether a choice is true and useful, where it is stated, what an answer from the
engine means, how to ask for one, and how to state a fact once.

Each section of the book shows its practice in a session: a program that writes the
practice to a fresh KB and reads the engine's answers back, each answer stated as a `;=>`
comment. This chapter's sessions introduce the six calls every later session is built
from. The first section introduces `open-kb`, `starter/load-into`, `assert`, `ask?` and
`retract!`, and the second introduces `assert-rule`.

## no OE calligraphy

*Model what is true and useful, not OE calligraphy*

OE calligraphy is a distinction drawn in the vocabulary that no rule, query or check
reads: it changes how the KB reads to a person and nothing the engine concludes.

**Practice.** Weigh each modelling option on two counts: whether it is true, and what it
lets the engine do. For each option, list the derivations it licenses, the clashes it lets
the KB detect, the conclusions it carries forward over time, and the cases it forbids.
Choose a true option that does inference work. An option that is true and licenses
nothing loses to one that is true and licenses conclusions. A type defined so narrowly
that almost nothing can be a member also loses, because no rule over it ever fires.

**Example.** The shipped KB has no `ability` type. An ability is the ability to be the
doer of an event of some kind, so the second argument of `able` and
`abilityType` is an event kind, and the event kinds carry the hierarchy (abstract.txt,
life.txt, CxBiology.txt):

```clojure
(set/monotonic (genl flying travelling))
(set/monotonic (genl travelling causal_event))
(transitiveInArg able 2 genl)
(abilityType bird flying)
```

The `transitiveInArg` declaration carries an `able` claim up the `genl` hierarchy of
event kinds. The fact that travelling is a `causal_event` is stated once and holds for the
events and for the abilities together.

**What the engine concludes.** The session opens an empty KB in memory with `open-kb`,
and `starter/load-into` loads the shipped ontology into it. `assert` writes a sentence into
a context and returns the sentence's handle, the integer the engine stores it under.
`ask?` answers whether a goal holds at a context. `retract!` takes a handle and removes
the premise stored under it. The session writes into `CxTrue`, a context of its own below
CxWell, so that its reads see CxBiology's rules
([Asking the KB](asking.md#a-context-of-the-sessions-own)). It states a bird and a
penguin, and then retracts the bird.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxTrue CxWell) 'CxUniverse)
(def tweety (v/assert kb '(bird Tweety) 'CxTrue))

;; the flight rule fires, and the genl edges above flying carry the ability up
(v/ask? kb '(able Tweety flying) 'CxTrue)               ;=> true
(v/ask? kb '(able Tweety travelling) 'CxTrue)           ;=> true
(v/ask? kb '(able Tweety causal_event) 'CxTrue)         ;=> true

;; a penguin: the flight rule's exceptWhen holds, so nothing reaches travelling
(v/assert kb '(penguin Pingu) 'CxTrue)
(v/ask? kb '(bird Pingu) 'CxTrue)                       ;=> true
(v/ask? kb '(able Pingu travelling) 'CxTrue)            ;=> false

;; retracting the bird withdraws the flight and the travelling answer together
(v/retract! kb tweety)
(v/ask? kb '(able Tweety flying) 'CxTrue)               ;=> false
(v/ask? kb '(able Tweety travelling) 'CxTrue)           ;=> false
```

**Why.**

- *Logical.* A sentence is useful for what it entails beyond itself. `(genl flying
  travelling)` entails that every flying event is a travelling event, and, read through
  `able`'s declaration, that whatever can fly can travel. An ability modelled as
  an individual entails neither, because an individual has no subtypes for an entailment
  to run along.
- *Engine.* `(able Tweety flying)` is the conclusion of CxBiology's default flight rule,
  stored at the write. The two answers above it are stored nowhere: `transitiveInArg`
  reads the `genl` edges above `flying` at retrieval. Pingu is a bird through the `genl`
  edges above `penguin`. The flight rule carries `exceptWhen (penguin ?x)`, a condition
  under which the rule does not fire ([Exceptions](exceptions.md)), so the rule concludes
  no flight for Pingu and the
  retrieval has no flight to read from. Retracting `(bird Tweety)` withdraws the rule's
  conclusion under truth maintenance, and the answers read from the conclusion go with it.
- *Engine.* Vaelii acts on structure in the same way elsewhere. Matching a unary
  antecedent fans out over the `specs` closure, so a rule on `(animal ?x)` fires on a
  stored `(dog Muffet)`. A separation of two types separates every subtype of each. An
  argument declaration derives the declared type for each argument that fills the
  position. A distinction stated in these forms produces conclusions and clash checks. A
  distinction held only in a string, or only in the spelling of an individual's name,
  produces neither.
- *Maintenance.* A representation that licenses conclusions is tested by every query
  that reaches it, so a mistake in it surfaces as a wrong answer or a reported
contradiction. A
  representation that licenses nothing is read by no query, and a mistake in it stays
  until a person happens to read the line. New content also benefits: an event kind added
  below `travelling` gets the ability inference with no further sentence.

**Why not the other ways.**

- **True and inert.** A sentence that is true and licenses nothing still costs a stored
  sentex, a line for every reviewer and an entry in every audit report, and returns no
  conclusion. A type defined as "necessarily part of something" is the standard case: it
  sounds like a classification, and almost nothing follows from membership in it.
- **Useful and false.** An option that licenses many conclusions licenses false ones when
  it is not true. `doneBy` declares `thing` at its second argument, because a machine, a
  process or a storm brings events about. Under the entailing reading of argument types
  ([Argument types](argument-types.md#arg-and-genlarg)), a narrower type such as `agent`
  at that position concludes every doer a member of it, a machine included. Inference work
  counts only when the conclusions are true.

The session below states the narrower declaration in a context of its own, beside the
shipped one, and a stand mixer becomes an agent:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxTrue CxWell) 'CxUniverse)
(v/assert kb '(machine Mixer1) 'CxTrue)
(v/assert kb '(doneBy Whisking1 Mixer1) 'CxTrue)
(v/ask? kb '(agent Mixer1) 'CxTrue)                     ;=> false

;; a narrower declaration at the doer's position
(v/assert kb '(arg doneBy 2 agent) 'CxTrue)
(v/ask? kb '(agent Mixer1) 'CxTrue)                     ;=> true
```

**Audit.** For each option a vocabulary change weighs, write out the conclusions it adds
and the cases it rules out as queries a reviewer can run, and run them with `ask` and
`why` ([Asking the KB](asking.md)). Two `kb-quality` readings
([The audit sequence](audit-sequence.md)) point at sentences that license nothing on the
KB as it stands. `:rules` lists the rules that never fired (`:never`) and the rules whose
every conclusion is defeated (`:all-defeated`). `:declarations` lists under `:typed-thing`
the argument declarations that type a position `thing`, which derive no membership. A rule
in `:never` is a finding to explain: the change names the facts the rule is for.

## does it have rules?

*Decide whether X belongs in concept Y by whether each side has rules of its own*

**genlPrinciple:** no OE calligraphy

**Practice.** For a boundary question, such as "are prosthetics body parts?" or "is a
sentient construct a human?", list the facts and rules that are true of X-with-Y and of
X-without-Y.

- A side with nothing true of it beyond the membership, or with only exceptions to what
  is true of the other side, is not a concept to represent.
- When both sides carry facts and rules of their own, the question names two concepts,
  and often one of them is a type and the other a role relation.
- A word in English that names each side is weak supporting evidence, because natural
  language draws its boundaries loosely.

**Example.** `person` and `human` are two concepts, and the KB says how they relate
(organism.txt, society.txt):

```clojure
(set/monotonic (genl human mammal))
(set/monotonic (genl human person))
(arg friendOf 1 person)
(arg marriedTo 1 person)
```

The boundary question is whether a sentient construct belongs in `human`. The rules true
of humans come from `mammal` and the kinds above it: CxBiology concludes every organism
alive and mortal by default, and every mammal warm-blooded through `(genl mammal
warm_blooded)`. None of those holds of a construct. The rules true of persons come from
the social relations, whose arguments are typed `person`, and all of those apply to a
construct. Both sides carry rules of their own, so the KB holds two types, with `human`
below `person`, and the comment on `person` names the construct as the case that makes
`person` broader.

**What the engine concludes.** `assert-rule` writes a rule into a context from a vector
of antecedents and a consequent. With `{:direction :forward}`, the engine concludes the
consequent at the write of each fact the antecedents match. The session places a type
`sentient_construct` below `person`, states one human and one construct, and reads the
rules of each side. The change adds a rule over `friendOf`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxTrue CxWell) 'CxUniverse)
(v/assert kb '(genl sentient_construct person) 'CxTrue)
(v/assert kb '(human Ann) 'CxTrue)
(v/assert kb '(sentient_construct Unit7) 'CxTrue)
(v/assert kb '(friendOf Unit7 Ann) 'CxTrue)

;; the rules true of humans reach Ann and not the construct
(map #(v/ask? kb (list % 'Ann) 'CxTrue) '[alive mortal warm_blooded])     ;=> (true true true)
(map #(v/ask? kb (list % 'Unit7) 'CxTrue) '[alive mortal warm_blooded])   ;=> (false false false)
(v/ask? kb '(person Unit7) 'CxTrue)                                       ;=> true

;; a rule over a social relation reaches the construct as it reaches any person
(v/ask? kb '(trusts Unit7 Ann) 'CxTrue)                                   ;=> false
(v/assert-rule kb '[(friendOf ?x ?y)] '(trusts ?x ?y) 'CxTrue {:direction :forward})
(v/ask? kb '(trusts Unit7 Ann) 'CxTrue)                                   ;=> true
```

**Why.**

- *Logical.* A type is a predicate, and two predicates with different entailments are
  two concepts. Folding one side into the other makes the folded side's rules true of
  members they are false of.
- *Engine.* Ann's three answers come from rules stated on kinds above `human`:
  CxBiology's two `organism` defaults conclude `alive` and `mortal`, and `(genl mammal
  warm_blooded)` answers the third. No kind above `sentient_construct` carries those
  rules, so none reaches Unit7. The construct is a `person` through its one `genl` edge.
  The rule over `friendOf`, a relation whose arguments are typed `person`, fires on the
  construct's friendship at the rule's write.
- *Engine.* Matching fans out over `specs`, as the first section's Why states, so
  placing a type in the hierarchy is a claim about which rules apply to its members. The
  engine acts on that claim at the next write.
- *Maintenance.* A side that holds only exceptions turns every later rule on the
  concept into a rule with an `exceptWhen` for that side. A rule written by an author who
  does not know about the exception concludes the falsehood with no warning. Two concepts
  with a stated relation between them need no such exception.

**Why not the other ways.** Placing the construct under `human` makes the `organism`
defaults in CxBiology fire on it, and the KB concludes it alive and mortal:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxTrue CxWell) 'CxUniverse)
(v/assert kb '(genl sentient_construct human) 'CxTrue)
(v/assert kb '(sentient_construct Unit7) 'CxTrue)
(map #(v/ask? kb (list % 'Unit7) 'CxTrue) '[alive mortal warm_blooded])   ;=> (true true true)
```

Deciding by the word alone admits a prosthetic leg into
`body_part` because English calls it an artificial leg. The shipped `body_part` comment
defines a body part by growth: "A part an organism grew. It stays a body part once
transplanted into another organism or shed from its own." The rules true of grown parts
come from `biological` and are false of a device. A prosthetic shares with a leg the work
it does for a body, and a role relation between the device and the body states that work,
typed by what each filler is. Deciding by a definition alone also fails, because a
definition can admit or exclude a case and still license nothing. **differentia from
near-misses** ([The differentia](differentia.md)) tests the definition, and this principle
tests whether any rule or fact holds of the concept's members.

**Audit.** For each boundary decision, the change lists the facts and rules true of each
side and where each is stated. `describe` on a type ([Search first](search-first.md))
answers its `:genls`, `:specs` and `:disjoint` lines and `:predicates-for-type`, the
predicates whose argument declarations admit it, which is the list of relations that say
something about its members. For rules that would contradict each other if both fired,
`kb-quality`'s `:clashes` reading lists the pairs and marks with `:excepted` a pair
already carrying an `exceptWhen`. A concept whose rules each need such an exception for
one side is the "only exceptions" case.
