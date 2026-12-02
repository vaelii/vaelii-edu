# Claims about kinds

- **Covers:** relations whose arguments are kinds; carrying a claim along `genl` with
  `transitiveInArg` and `transitiveInArgInverse`; how a claim about a nearer kind stops an
  inherited one; why a claim about a kind does not reach its members; the `predAll`
  family, which states how each position of a binary relation is quantified.
- **Not here:** argument types for kinds (`genlArg`) → [Argument types](argument-types.md);
  rules with exceptions → [Exceptions](exceptions.md); rules generated from a declaration →
  [Generators](generators.md); skolem witnesses → [Existentials](existentials.md).
- **Assumes:** [The predicate hierarchy](predicate-hierarchy.md), [Argument types](argument-types.md),
  [Relation properties](relation-properties.md).

`(typeLargerThan dog cat)` is a claim about two kinds. Whether the claim also holds of a kind
of dog and a kind of cat is not decidable from the sentence. The claim distributes for
some relations and not for others: a chihuahua is a kind of dog, a maine coon a kind of
cat, and the maine coon is bigger. The KB therefore states the distribution per relation
and per position.

## Preservation is declared, per relation and per position

**Practice.** For a relation between kinds, decide for each position whether a claim about
a kind holds of the kind's subkinds, of its supertypes, or of neither. Declare each
direction that holds with `transitiveInArgInverse` (down `genl`, to subkinds) or
`transitiveInArg` (up `genl`, to supertypes).

**Example.** `abstract.txt` declares downward preservation on both positions of
`typeLargerThan` at `:monotonic`:

```clojure
(set/monotonic (type_relation_predicate typeLargerThan))
(set/monotonic (transitive typeLargerThan))
(set/monotonic (asymmetric typeLargerThan))
(set/monotonic (transitiveInArgInverse typeLargerThan 1 genl))
(set/monotonic (transitiveInArgInverse typeLargerThan 2 genl))
```

`life.txt` declares the two positions of `abilityType` in opposite directions:

```clojure
(set/monotonic (transitiveInArgInverse abilityType 1 genl))
(transitiveInArg abilityType 2 genl)
```

Its `comment` says the first carries a claim about a kind down to its subkinds ("a kind of
bird flies with nothing written about it") and the second carries it up the hierarchy of
happening kinds ("flying is a kind of travelling, so a kind that can fly can travel").
`partType` in `abstract.txt` is declared on the first position only; its `comment` says
"birds having wings says nothing about which kinds of wing they have."

**What the engine concludes.** The session places two new kinds, `collie` under `dog` and
`siamese` under `cat`, and states `(typeLargerThan dog cat)`. It reads the three shipped
relations' declarations at work, and retracts the collie's edge.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxKind CxWell) 'CxUniverse)
(v/assert kb '(genl collie dog) 'CxKind)
(v/assert kb '(genl siamese cat) 'CxKind)
(v/assert kb '(typeLargerThan dog cat) 'CxKind)

;; both positions carry the claim down genl, and nothing is stored
(v/ask? kb '(typeLargerThan collie siamese) 'CxKind)    ;=> true
(v/handle-of kb '(typeLargerThan collie siamese) 'CxKind) ;=> nil
(:level (v/escalate kb '(typeLargerThan collie siamese) 'CxKind)) ;=> 6
(v/ask? kb '(typeLargerThan mammal cat) 'CxKind)        ;=> false

;; abilityType: down on position 1, up on position 2; partType: position 1 only
(v/ask? kb '(abilityType crow travelling) 'CxKind)      ;=> true
(v/assert kb '(genl tail_feather feather) 'CxKind)
(v/ask? kb '(partType crow feather) 'CxKind)            ;=> true
(v/ask? kb '(partType bird tail_feather) 'CxKind)       ;=> false

;; the relation a declaration walks must be transitive
(try (v/assert kb '(transitiveInArg partType 2 nearTo) 'CxKind)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-well-formed

;; retracting the edge withdraws the inherited claim
(v/retract! kb (v/handle-of kb '(genl collie dog) 'CxKind))
(v/ask? kb '(typeLargerThan collie siamese) 'CxKind)    ;=> false
```

**Why.**

- *Logical.* `(transitiveInArgInverse P n R)` licenses `(P … A …)` from a stored `(P … W …)`
  when `(R A W)` holds, and `transitiveInArg` licenses it when `(R W A)` holds. With `R` =
  `genl`, the first is downward inheritance and the second upward. The names match the
  direction of Cyc's `transitiveViaArgInverse` and `transitiveViaArg`; the argument order
  is `(P n R)`.
- *Engine.* The prover reads the declarations at query time and stores nothing, and
  `escalate` names level 6, where argument preservation answers
  ([Asking the KB](asking.md#the-level-that-answers)). A downward declaration reaches no
  supertype, so `mammal` is not larger than `cat`. `(abilityType crow travelling)` moves
  position 1 down from `bird` and position 2 up from `flying`. `partType` declares no
  second position, so `tail_feather` gains nothing from `feather`.
- *Engine.* `R` must be transitive. `assert` refuses a declaration naming a relation that is
  neither `genl`, `genlCx` nor declared `(transitive R)`, as `:not-well-formed`, because the
  reach is walked to a fixpoint and would manufacture a composition nobody declared.
  Retracting `(transitive R)` withdraws the inheritance while the declaration stays stored.
- *Engine.* A declaration is read for the goal's own predicate and does not descend to a
  sub-predicate. A sub-predicate's facts still answer the super-predicate's goals, so facts
  travel up the predicate hierarchy and licences do not travel down it.
- *Maintenance.* A kind added below `dog` is larger than `cat` from the moment its `genl`
  edge holds, with nothing written about it, and loses the claim when the edge goes.

**Why not the other ways.** A rule that copies a kind-level claim to every subkind stores
one sentex per subkind and has no notion of a nearer claim stopping it. In a bare KB, the
copying rule meets the penguin's denial as a dilemma:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(set/forwardRule
                (implies (and (abilityType ?k ?h) (genl ?s ?k)) (abilityType ?s ?h)))
          'CxRule)
(v/assert kb '(abilityType bird flying) 'CxRule)
(v/assert kb '(genl crow bird) 'CxRule)
(v/assert kb '(genl penguin bird) 'CxRule)
(v/assert kb '(not (abilityType penguin flying)) 'CxRule)
(some? (v/handle-of kb '(abilityType crow flying) 'CxRule)) ;=> true
(map :sentence (v/contradictions kb))
;=> ((contradicts (abilityType penguin flying) (not (abilityType penguin flying))))
```

An undeclared distribution assumed by the engine would be false for the relations it does
not hold of, and nothing in a sentence says which case it is in.

**Audit.** For each relation between kinds, each position has either a preservation
declaration or a banked denial. `core.txt` banks the four denials for `orthogonal`
([Overlap](overlap.md)).

## A nearer claim stops an inherited one

**Practice.** State an exception to a kind-level claim as a claim about the nearer kind.
Do not write a rule exception for an inherited claim.

**Example.** `CxBiology.txt`:

```clojure
(abilityType bird flying)
(not (abilityType penguin flying))
(abilityType butterfly flying)
(not (abilityType caterpillar flying))
```

The note above the first pair reads "an inherited default is undercut by a claim about the
nearer kind, so stating that penguins do not fly stops the inheritance at penguin and
leaves its siblings flying."

**What the engine concludes.** The session reads the shipped pair below a new kind of
penguin, then builds a `gannet` below two incomparable kinds that disagree about flight.
The one change removes one of the gannet's two edges.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxKind CxWell) 'CxUniverse)

;; the claim about penguin stops the inherited one, and no clash is reported
(v/ask? kb '(abilityType crow flying) 'CxKind)          ;=> true
(v/assert kb '(genl emperor_penguin penguin) 'CxKind)
[(v/ask? kb '(abilityType emperor_penguin flying) 'CxKind)
 (v/ask? kb '(not (abilityType emperor_penguin flying)) 'CxKind)]
;=> [false true]
(v/contradictions kb)                                   ;=> []

;; two incomparable claims: the prover answers neither side
(v/assert kb '(genl seabird bird) 'CxKind)
(v/assert kb '(abilityType seabird flying) 'CxKind)
(v/assert kb '(genl diving_bird bird) 'CxKind)
(v/assert kb '(not (abilityType diving_bird flying)) 'CxKind)
(v/assert kb '(genl gannet seabird) 'CxKind)
(v/assert kb '(genl gannet diving_bird) 'CxKind)
[(v/ask? kb '(abilityType gannet flying) 'CxKind)
 (v/ask? kb '(not (abilityType gannet flying)) 'CxKind)]
;=> [false false]
(:verdict (v/argue kb '(abilityType gannet flying) 'CxKind)) ;=> :unknown

;; with one edge gone, the seabird claim is the only one in reach
(v/retract! kb (v/handle-of kb '(genl gannet diving_bird) 'CxKind))
(v/ask? kb '(abilityType gannet flying) 'CxKind)        ;=> true
```

**Why.**

- *Engine.* The specific claim undercuts the general one: the inherited claim does not
  fire for that pair, nothing is derived, and `contradictions` stays empty
  ([Belief and defeat](belief-and-defeat.md#undercut-and-rebut)). Two claims are compared
  along the relation the inheritance travels down, here `genl`, so a claim about `penguin`
  is nearer than one about `bird` because `penguin` is below `bird`.
- *Engine.* `seabird` and `diving_bird` are both below `bird` and neither is below the
  other, so their claims are incomparable. The prover reads them as `:ambiguous` and
  answers nothing, and `argue` answers `:unknown`.
- *Engine.* A reading is as strong as its weakest reason: the general claim, the
  declaration and each `genl` edge it crosses. A `:default` reading, as every reading from
  `(abilityType bird flying)` is, yields to the nearer claim. A `:monotonic` reading is
  never undercut, and a contrary specific claim is then the weaker member of a nogood,
  stored and not believed ([Belief and defeat](belief-and-defeat.md#three-verdicts)).
- *Maintenance.* The note in `CxBiology.txt` gives the reason the negative is a stated
  sentence: it is a positive claim that penguins are flightless, which an application can
  query and argue from, where the absence of a flight claim says nothing.

**Why not the other ways.** An `exceptWhen` has nothing to bite on here: the reach is the
taxonomy's, and there is no rule to block. A `:monotonic` general claim beside a known
exception makes the exception lose when every edge the reading crosses is `:monotonic`
too:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxKind CxWell) 'CxUniverse)
(v/assert kb '(abilityType seabird swimming) 'CxKind {:strength :monotonic})
(v/assert kb '(genl seabird bird) 'CxKind {:strength :monotonic})
(v/assert kb '(genl frigatebird seabird) 'CxKind {:strength :monotonic})
(v/assert kb '(not (abilityType frigatebird swimming)) 'CxKind)
(v/ask? kb '(abilityType frigatebird swimming) 'CxKind) ;=> true
(:reason (v/why-not kb '(not (abilityType frigatebird swimming)) 'CxKind)) ;=> :defeated
(map :sentence (:winners (first (v/conflicts kb {:defeats? true}))))
;=> ((abilityType seabird swimming) (genl frigatebird seabird)
;    (transitiveInArgInverse abilityType 1 genl))
```

**Audit.** For each inherited claim with a known exception, confirm the general claim is
`:default` and the exception is stated about the nearest kind it is true of.

## Kinds and members are different claims

**Practice.** Keep a claim about a kind on the kind. Carry it to the kind's members only
with a rule written where the kinds are, and choose the quantifier reading the rule
encodes.

**Example.** `CxAnatomy.txt` states what kinds of thing have what kinds of part, as
`partType` claims such as `(partType bird wing)`, and concludes nothing about an
individual. `CxBiology.txt` writes the descent for flight as a default rule with its
exception:

```clojure
(exceptWhen (penguin ?x)
  (set/defaultRule (set/forwardRule (implies (and (bird ?x)) (able ?x flying)))))
```

**What the engine concludes.** The session states that seabirds swim, as a claim about the
kind, and places one seabird. The one change states that the seabird is a penguin.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxKind CxWell) 'CxUniverse)
(v/assert kb '(genl seabird bird) 'CxKind)
(v/assert kb '(abilityType seabird swimming) 'CxKind)
(v/assert kb '(seabird Sully) 'CxKind)

;; the claim about the kind reaches no member
(v/ask? kb '(abilityType seabird swimming) 'CxKind)     ;=> true
(v/ask? kb '(able Sully swimming) 'CxKind)              ;=> false

;; flight reaches Sully through the rule, which reads the membership
(v/ask? kb '(able Sully flying) 'CxKind)                ;=> true
(let [g (v/why kb (v/handle-of kb '(able Sully flying) 'CxKind) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxKind (genl seabird bird)) (ist CxUniverse (genlCx CxKind CxWell))
;    (ist CxUniverse (genlCx CxWell CxBiology)) (ist CxKind (seabird Sully))]

;; the rule's exception reaches the member, and the claims about kinds stay
(v/assert kb '(penguin Sully) 'CxKind)
(v/ask? kb '(able Sully flying) 'CxKind)                ;=> false
(v/ask? kb '(abilityType seabird flying) 'CxKind)       ;=> true
```

**Why.**

- *Logical.* "Birds have wings" and "this bird has a wing" are two claims. Going from the
  first to the second needs a quantifier reading, every bird or some bird, and the
  sentence does not fix one.
- *Engine.* Preservation moves an argument along a relation and leaves the predicate and
  its level alone, so `(abilityType seabird swimming)` concludes nothing about Sully. The
  flight rule is the descent `CxBiology.txt` writes, and `why` names the membership it
  read and no `abilityType` claim.
- *Engine.* `relation_kind` is a `disjoint_metatype` over `type_relation_predicate` and
  `instance_relation_predicate`, so one predicate that related kinds and things at once
  would be a clash. `typeToInstancePred` records which kind-level and thing-level
  predicates pair, and the engine infers nothing from it.
- *Maintenance.* A guessed quantifier reading turns a claim about kinds into a false claim
  about individuals, and nothing reports it.

**Why not the other ways.** One symbol read at both levels has to declare one argument
check for each position, and `life.txt`'s `comment` on `abilityType` says that choice
"mistypes whichever half it was not written for." The metatypes refuse the second level
outright:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxKind CxWell) 'CxUniverse)
(try (v/try-assert kb '(type_relation_predicate tangiblePartOf) 'CxKind)
     (catch clojure.lang.ExceptionInfo e (select-keys (ex-data e) [:type :violation])))
;=> {:type :definitional-clash, :violation :disjoint}
```

**Audit.** For each kind-level relation, name its thing-level partner if one exists, and
confirm any descent between them is a rule with a stated quantifier reading.

## The predAll family

**Practice.** When a binary relation's positions are quantified over collections, state
the quantifier pattern with the `predAll` family instead of a rule with a variable in its
consequent. Choose the class by what the KB should do: an *Instance* declaration generates
a rule, an *Exists* declaration records a requirement and derives nothing, and a
*Specified* declaration states a requirement checked by an audit. State the expected data
before the instance facts arrive: a `predAllSpecified` sentence turns a one-off sweep into
a requirement the audit checks on every later change.

**Example.** `core.txt` states two *Specified* requirements of the upper ontology itself:

```clojure
(predAllSpecified typeGenl at_least_metatype)
(predAllSpecified genl unary_predicate)
```

The note above them reads "Every at_least_metatype names a type its instances specialize,
and every unary_predicate names a genl." A third requirement is quoted: it quantifies over
the names the KB writes rather than over the members of a type
([predall.md](https://github.com/vaelii/vaelii/blob/main/docs/predall.md#quoted-specified-the-population-as-written)).

```clojure
;; Every name the KB writes has a comment.  A quotation is not a name, so a quoted
;; sentence owes none.
(predAllQuotedSpecified comment symbol)
```

**What the engine concludes.** The session states one declaration of each class and
introduces the three audits: `exists-violations`, `specified-violations` and
`all-specified-violations`. The one change states the facts the audits ask for.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxKind CxWell) 'CxUniverse)

;; Instance: the declaration generates a rule, and a member fires it
(v/assert kb '(predAllInstance nativeTo kiwi NewZealand) 'CxKind)
(v/assert kb '(kiwi Kiri) 'CxKind)
(v/ask? kb '(nativeTo Kiri NewZealand) 'CxKind)         ;=> true

;; Exists: a record that derives nothing, audited on request
(v/assert kb '(predAllExists owns shepherd dog) 'CxKind)
(v/assert kb '(shepherd Ann) 'CxKind)
(set (v/ask kb '(owns Ann ?d) 'CxKind))                 ;=> #{}
(v/exists-violations kb '(predAllExists owns shepherd dog) 'CxKind)
;=> {:status :audited, :violations #{Ann}}

;; Specified: audited against the predicate's own argument declarations
(v/assert kb '(predAllSpecified birthYearOf shepherd) 'CxKind)
(v/specified-violations kb 'birthYearOf 'shepherd 'CxKind)
;=> {:status :audited, :violations #{Ann}}
(v/assert kb '(predAllSpecified favouriteTuneOf shepherd) 'CxKind)
(v/specified-violations kb 'favouriteTuneOf 'shepherd 'CxKind)
;=> {:status :gap, :gap :missing-slot-typing, :pred favouriteTuneOf, :position 2}

;; the facts arrive, and the sweep keeps the entries that still fail
(v/assert kb '(owns Ann Fido) 'CxKind)
(v/assert kb '(dog Fido) 'CxKind)
(v/assert kb '(birthYearOf Ann 1950) 'CxKind)
(set (keys (v/all-specified-violations kb 'CxKind)))
;=> #{[predAllSpecified favouriteTuneOf shepherd] [predAllQuotedSpecified comment symbol]}
```

**Why.**

- *Engine.* `predAllInstance` and `predInstanceAll` are rule generators: `core.txt`'s
  declaration beside each one is a rule whose consequent is a rule, so each fact grounds a
  concrete rule with a concrete functor. The four *Exists* relations derive nothing, and
  `exists-violations` audits one declaration when asked. `predAllSpecified` and
  `predSpecifiedAll` derive the required filler type from the predicate's own argument
  declarations and are audited by `specified-violations` and
  `all-specified-violations`, which read the KB and store nothing.
  `all-specified-violations` audits the quoted twins, `predAllQuotedSpecified` and
  `predSpecifiedAllQuoted`, beside the pair.
- *Engine.* `favouriteTuneOf` declares no type for position 2, so its audit is `{:status
  :gap …}` with no `:violations` key. The sweep drops each declaration that holds and keeps
  every gap. The quoted requirement stays in the sweep because the names the session wrote
  carry no `comment`.
- *Engine.* Whether a filler satisfies a *Specified* requirement or only an *Exists* one
  turns on whether the filler is determinate. The difference shows on the witnesses an
  existential rule invents, which no session here writes, so
  [Existentials](existentials.md#existence-or-a-determinate-filler) states it.
- *Maintenance.* A requirement stated as a sentence is visible to the next author and
  checked at each audit, where a requirement held only in a reviewer's head is neither.
- *Engine.* An invariant is checked in each maximal context that can see both its
  declaration and the assertion it assesses. A narrower context can miss an assertion the
  invariant governs, so `all-specified-violations` reads the context named to it and the
  contexts above it.

**Why not the other ways.** A rule with a variable functor in its consequent is filed
under the catch-all for concluding rules, and the query planner then sees a candidate rule
for every predicate in the KB.

**Audit.** Run `all-specified-violations` from the context the change targets, and
discriminate on `:status`: a `{:status :gap …}` entry carries no `:violations` key and
reports a declaration whose predicate has no visible slot typing. `kb-integrity` composes
the same audit under `:all-specified-violations`.
