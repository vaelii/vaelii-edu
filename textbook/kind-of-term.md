# The kind of term

- **Covers:** choosing whether a new term is an individual, a type, a predicate, a
  function or a context; the spelling that states the choice; why a value that wants a
  hierarchy is not an individual; and when a property is a type.
- **Not here:** what distinguishes a type from its siblings → [The differentia](differentia.md);
  functions and their corresponding predicates → [Functions](functions.md); contexts →
  [Contexts](contexts.md).
- **Assumes:** [The definitional block](definitional-block.md).

Every term plays one role, and in Vaelii the role is written into the name. `assert` reads
a symbol's role off its spelling and refuses a sentence that uses a symbol against its
role. Choosing the kind of a term is therefore the first decision a block records, and the
spelling makes the decision visible in every sentence that uses the term.

## Spelling is role

**Practice.** Spell each term for its role:

| role | spelling | examples |
|---|---|---|
| individual | CapitalCamelCase, underscores and hyphens allowed | `Muffet`, `Tweety`, `South-Pole` |
| type (a unary predicate) | snake_case | `dog`, `electronic_device` |
| predicate (arity 2 or more) | camelCase, lowercase first | `parentOf`, `locatedIn` |
| function | CapitalCamelCase ending in `Fn`, underscores and hyphens allowed | `TimeOfFn`, `StartFn`, `QuantityFn` |
| context | `Cx` then CapitalCamelCase, underscores and hyphens allowed | `CxUniverse`, `CxBiology`, `CxStory-Time` |
| sense | a type, a dash, a lowercase disambiguator | `abrasive-grit` |
| lexeme | the `lex/` namespace | `lex/fool's_gold` |

The individuals are the test-world's, and the sense and the lexeme are illustrations from
[naming.md](https://github.com/vaelii/vaelii/blob/main/docs/naming.md); the other examples are shipped terms.

Write a membership as the type applied to the individual, `(dog Muffet)`. An underscore
names a type, which takes one argument; an interior capital names a relation, which takes
two or more. A bare lowercase word such as `dog`, `alive` or `likes` fits both conventions,
and its arity decides its role. A capitalized name may carry an underscore or a hyphen and
stays an individual, as `Baby_Penguin` and `South-Pole` do. The `Cx` prefix and the `Fn`
suffix are markers: a name starting with `Cx` names a context, a name ending in `Fn` names
a function, and a name carrying a marker without matching its role is refused.

**Example.** A membership, a fact relating two individuals, and a declaration typing a
relation's value position (the declaration is life.txt's):

```clojure composed
(dog Muffet)
(livesIn Tweety Antarctica)
(arg birthDate 2 uninterrupted_time)
```

**What the engine concludes.** The session asks `check` about four sentences that break
the spelling rules and one that keeps them. It then writes a membership as a two-place
`isa`, which breaks no rule, and the change writes the same membership as the type applied
to the individual. This chapter introduces `check`, which answers the problems `assert`
would refuse a sentence for, as a vector, and writes nothing. The session needs no shipped
vocabulary, so it opens a bare KB.

```clojure run
(def kb (v/open-kb {}))
(defn problems [s] (map :type (v/check kb s 'CxKind)))
(problems '(dog Muffet))                                ;=> ()
(problems '(lives_in Tweety Antarctica))                ;=> (:naming)
(problems '(warmBlooded Muffet))                        ;=> (:naming)
(problems '(implies (dog ?x) (warmBlooded ?x)))         ;=> (:naming)
(problems '(binary_predicate dog_like))                 ;=> (:length-against-spelling)
(try (v/assert kb '(lives_in Tweety Antarctica) 'CxKind)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :naming

;; a membership written as a two-place isa
(v/assert kb '(genl dog animal) 'CxKind)
(v/assert kb '(isa Muffet Dog) 'CxKind)
(v/isa? kb 'Muffet 'animal 'CxKind)                     ;=> false

;; the membership as the type applied to the individual
(v/assert kb '(dog Muffet) 'CxKind)
(v/isa? kb 'Muffet 'animal 'CxKind)                     ;=> true
```

**Why.**

- *Logical.* Arity is part of meaning: a one-place predicate classifies a term, and a
  predicate of two or more places relates terms. The spelling records which one a name
  is, so a reader knows the arity from the name alone.
- *Engine.* The naming check reads every literal of a sentence, a rule's antecedents and
  consequent included, and holds each functor to the biconditional: snake_case at arity 1
  only, camelCase at arity 2 and above only. `lives_in` at arity 2 and `warmBlooded` at
  arity 1 each break one direction, and the rule breaks it in its consequent. Under the
  default `:strict` policy a breach is refused with `:type :naming`, and the message names
  the literal and the spelling to use instead. A length binding is held to the spelling
  too, so `(binary_predicate dog_like)` is refused `:length-against-spelling`.
- *Engine.* `(isa Muffet Dog)` breaks no invariant: `isa` is a bare lowercase word at
  arity 2, and `Dog` is spelled as an individual. The engine stores it and logs once that
  it is probably not what was meant, with the rewrite. No type reads a two-place `isa`, so
  `isa?` answers `false` until `(dog Muffet)` is stated, and the `genl` edge then reaches
  `animal`.
- *Maintenance.* A reader of any sentence sees each term's role, and a role mistake is
  refused at the write instead of surfacing as a query that answers nothing.

**Why not the other ways.** A membership written as a binary relation between an
individual and a capitalized kind name stores a two-place fact that no type reads, as the
session's `isa?` answer shows. A relation spelled with an underscore, or a property
spelled camelCase at arity 1, is refused outright.

**Audit.** The naming check runs on every write, and `check` runs it without writing:
`(v/check kb '(dog Muffet) 'CxUniverse)`. A reviewer reads each new name in the
change against the table.

## Choosing the kind

**Practice.** Pick the role by what the term denotes:

- an **individual** is one particular thing, which has types and fills argument positions
  and has no instances;
- a **type** is a kind or a one-place property, which has instances and takes `genl` edges;
- a **predicate** relates two or more terms;
- a **function** builds a term that denotes a thing from its arguments, such as the time
  a thing occupies;
- a **context** is a theory, a setting or a vantage that sentences hold in.

**Example.** time.txt names the time a thing occupies as a function, so the KB can name
that time without knowing when it is, and states the relation the function corresponds
to:

```clojure
(reifiable_function TimeOfFn)
(unary_function TimeOfFn)
(functionCorrespondingBinaryPredicate TimeOfFn timeOf)
(arg TimeOfFn 1 temporal)
(result TimeOfFn time)
```

**What the engine concludes.** The session asks `check` to place an individual where a
type belongs, then asks for a type of the time Muffet occupies. The change states one fact
that names that time through `TimeOfFn`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxKind CxWell) 'CxUniverse)
(v/assert kb '(dog Muffet) 'CxKind)
(map :type (v/check kb '(genl Muffet dog) 'CxKind))     ;=> (:not-well-formed)
(map :type (v/check kb '(disjoint Muffet cat) 'CxKind)) ;=> (:not-well-formed)
(v/ask? kb '(time (TimeOfFn Muffet)) 'CxKind)           ;=> false

;; a fact names the time Muffet occupies before the KB knows when it is
(v/assert kb '(before (TimeOfFn Muffet) (TimeOfFn Rex)) 'CxKind)
(v/ask? kb '(time (TimeOfFn Muffet)) 'CxKind)           ;=> true
(v/ask? kb '(intangible (TimeOfFn Muffet)) 'CxKind)     ;=> true
(v/ask? kb '(timeOf Muffet (TimeOfFn Muffet)) 'CxKind)  ;=> true
```

**Why.** Each role takes a different set of sentences. An individual takes memberships and
fills arguments. `wff` refuses an individual in any position that names a type, read off
its spelling, so `Muffet` can never take a `genl` edge or a `disjoint`; the refusal's
`:type` is `:not-well-formed`. A type takes `genl`, separations and argument declarations
that name it. A function takes `result`, its own `arg` declarations and a corresponding
predicate. A stored sentence that uses `(TimeOfFn Muffet)` mints a constant for the
application, and `(result TimeOfFn time)` types the constant `time`, so `intangible`
through `time`'s `genl` edges. The correspondence relates the constant to Muffet, so
`(timeOf Muffet (TimeOfFn Muffet))` holds without being stated. Choosing the role chooses
which of these mechanisms the term can join.

**Why not the other ways.** An individual named for the role, such as `MuffetsLifetime`,
takes no `result` declaration and corresponds to no predicate. A fact about it types it
only by the fact's own argument declarations, so the KB concludes it `temporal` from a
`before` fact and never `time` or `intangible`, and nothing relates it to Muffet:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxKind CxWell) 'CxUniverse)
(v/assert kb '(before MuffetsLifetime RexsLifetime) 'CxKind)
(v/ask? kb '(temporal MuffetsLifetime) 'CxKind)         ;=> true
(v/ask? kb '(time MuffetsLifetime) 'CxKind)             ;=> false
(v/ask? kb '(timeOf Muffet MuffetsLifetime) 'CxKind)    ;=> false
```

**Audit.** For each new term, the change states which role it has and what it denotes, in
the comment's first sentence.

## nesting values aren't individuals

*Model values that nest as types, since individuals don't nest*

**Practice.** Individuals take no `genl`. When an enumeration of individuals starts to want
an entailment between its members, such as "write access implies read access", the
members were the wrong representation. Make the distinctions predicates, with a predicate
`genl` between them, or types, with a type `genl`.

**Example.** The KB states ordered distinctions as predicates under predicates (abstract.txt,
CxBiology.txt):

```clojure
(genl performedBy doneBy)
(genl properPartOf partOf)
(genl livesIn locatedIn)
```

The same form serves an access hierarchy. With two illustrative binary predicates the KB
does not ship, `hasWriteAccess` and `hasReadAccess`, `(genl hasWriteAccess hasReadAccess)`
makes every write-access tuple a read-access tuple. An ability hierarchy takes the type
form, since the abilities are event kinds: `(genl flying travelling)`.

**What the engine concludes.** The session states the access hierarchy as two
predicates and one `genl` edge between them. The change retracts the edge. The session
needs no shipped vocabulary, so it opens a bare KB.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(genl hasWriteAccess hasReadAccess) 'CxKind)
(v/assert kb '(hasWriteAccess Ann Repo1) 'CxKind)
(v/ask kb '(hasReadAccess ?who Repo1) 'CxKind)          ;=> ({?who Ann})
(:level (v/escalate kb '(hasReadAccess Ann Repo1) 'CxKind))  ;=> 4

;; the edge is retracted
(v/retract! kb (v/handle-of kb '(genl hasWriteAccess hasReadAccess) 'CxKind))
(v/ask kb '(hasReadAccess ?who Repo1) 'CxKind)          ;=> ()
```

**Why.**

- *Logical.* "Write implies read" is a subsumption between two distinctions. Subsumption
  holds between predicates or between types, and an individual has no extension for it to
  hold over.
- *Engine.* A predicate `genl` edge places every tuple of the narrower predicate under
  the broader one, so a query for `hasReadAccess` answers the write-access tuple with no
  read-access tuple stored. `escalate` reports level 4, the `genl` walk
  ([Asking the KB](asking.md#the-level-that-answers)). Rules over the broader predicate
  fire on the narrower one's facts. Retracting the edge withdraws the read-access answer
  ([The predicate hierarchy](predicate-hierarchy.md#placing-a-relation-under-a-more-general-one)
  gives the edge's strength).
- *Maintenance.* With the distinctions as individuals, each implication has to be a
  rule, and the rules multiply as access kinds are added. With predicates or types, a new
  kind is one `genl` edge.

**Why not the other ways.** An individual per access kind, related to its holder by one
binary predicate, leaves "admin implies write" with nowhere to live except a hand-written
rule per pair. `wff` refuses an individual on either side of `genl`, once per side, and
the write access then answers no question about read access:

```clojure run
(def kb (v/open-kb {}))
(map :type (v/check kb '(genl WriteAccess ReadAccess) 'CxKind))
;=> (:not-well-formed :not-well-formed)
(v/assert kb '(hasAccess Ann WriteAccess) 'CxKind)
(v/ask? kb '(hasAccess Ann ReadAccess) 'CxKind)         ;=> false
```

Denotational functions are the other route, and **don't skip the predicate**
([Functions](functions.md)) gives each function its corresponding predicates, which then
take the `genl` edges.

**Audit.** For each enumeration of individuals in a change, ask whether any member should
entail another. If one should, the change states the distinctions as predicates or types.

## When a property is a type

**Practice.** A one-place property that a thing has or lacks is a type: a unary predicate,
spelled snake_case or as one lowercase word, with a `genl` to the kind of thing it can be
true of. A property that takes a value is a binary predicate whose second argument is
typed by the value's kind.

**Example.** life.txt places each biology property under the kind it can hold of, and
types the value of a property that takes one:

```clojure
(set/monotonic (genl asleep animal))
(set/monotonic (genl alive organism))
(arg birthDate 2 uninterrupted_time)
```

**What the engine concludes.** The session reads the shipped `asleep` against
`formation`, then mints a property `drowsy` with no parent and states one rock both
`drowsy` and a `formation`. The change gives `drowsy` its parent, `animal`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxKind CxWell) 'CxUniverse)
(v/subsumption-status kb 'asleep 'formation 'CxKind)    ;=> :disjoint

;; drowsy: a property with no parent
(v/assert kb '(unary_predicate drowsy) 'CxKind)
(v/assert kb '(drowsy Rock1) 'CxKind)
(v/assert kb '(formation Rock1) 'CxKind)
(v/subsumption-status kb 'drowsy 'formation 'CxKind)    ;=> :orthogonal
(v/contradictions kb 'CxKind)                           ;=> []

;; only an animal can be drowsy
(v/assert kb '(genl drowsy animal) 'CxKind {:strength :monotonic})
(v/subsumption-status kb 'drowsy 'formation 'CxKind)    ;=> :disjoint
(v/ask? kb '(animal Rock1) 'CxKind)                     ;=> true
(map :sentence (v/contradictions kb 'CxKind))
;=> ((contradicts (alive Rock1) (formation Rock1))
;    (contradicts (awake Rock1) (formation Rock1))
;    (contradicts (breathes_air Rock1) (formation Rock1))
;    (contradicts (drowsy Rock1) (formation Rock1))
;    (contradicts (formation Rock1) (mortal Rock1)))
```

**Why.**

- *Logical.* Only a living thing can be alive, and only an animal can be asleep, so each
  property entails the kind.
- *Engine.* A type is any unary predicate, and the engine reads a property exactly as it
  reads a kind. With no parent, `drowsy` is separated from nothing, so the engine takes
  the rock as a shared instance of the two types (`:orthogonal`) and places no clash. The
  `genl` to `animal` makes the rock an animal. abstract.txt's
  `(separating tangible formation biological)` separates `formation` from `biological`,
  which core.txt places above `organism` and `animal`, so each membership pair is a
  nogood. CxBiology's default rules conclude
  `alive`, `awake`, `breathes_air` and `mortal` of the new animal, so each of those
  conclusions clashes with `formation` too. Every member is `:default`, so each clash is a
  dilemma ([Belief and defeat](belief-and-defeat.md#three-verdicts)).
- *Engine.* A value-bearing property typed by its value's kind, such as `integer`, is
  checked by that kind: a value carries its type in its syntax, so the declaration derives
  no membership. A fact with a value of another kind is stored and held inert, never
  believed, while `try-assert` refuses it
  ([Belief and defeat](belief-and-defeat.md#the-same-knowledge-in-any-order);
  [Asking the KB](asking.md#stored-not-believed) shows `(birthYearOf Tweety "2019")`).
- *Maintenance.* A property with a parent is placed in the hierarchy like any other type,
  so the audits read it. A kind may sit below a property it always has, and
  [Identity](identity.md) gives the rule for when it may.

**Why not the other ways.** A property kept free of `genl` edges, on the rule that a
property is not a type, lets the property hold of anything and leaves its relations to the
kinds unknown: the rock is `drowsy` with no clash. A value-bearing property written as
one type per value turns each value into a separate predicate with no order between them.

**Audit.** For each new one-place property, the block states the kind it is true of as its
`genl`. `disjointness-audit` after the change reads its pairs with the kinds it excludes as
`:disjoint`.
