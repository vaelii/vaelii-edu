# The definitional block

- **Covers:** the set of sentences every new term ships with, for a type and for a
  relation, and what the engine does with each part.
- **Not here:** what the comment in the block says → [Comments](comments.md); choosing the
  parent → [The parent](parent.md); choosing the separations → [Disjointness](disjointness.md);
  typing the arguments → [Argument types](argument-types.md).
- **Assumes:** [Search first](search-first.md).

A term is evaluated by what the KB says about it. A symbol with no block around it has no
parent, no separations and no argument types, so a reviewer cannot tell what it entails,
whether it duplicates an existing term, or what it rules out. The block is the unit a
vocabulary change proposes and a reviewer reads.

## no naked terms

*Propose no naked term: every term comes with its definitional block*

**Practice.** Every proposed term, including one in a thought experiment or a review
comment, ships as a block. The block holds the term's arity class, its metatype, its
rigidity kind, its `genl`, every `arg`, its `disjoint`, `separating` or `orthogonal`
relations to its siblings, and its `comment`.
Where they apply, the block also carries relation properties (`transitive`, `functional`,
…), example annotations and `termsRelated` or `seeAlso` links. Each predicate a block is
written in is a `definitional_predicate` in core.txt, and `vocabulary-audit` requires the
engine to answer for each one as enforced or inert.

**Example.** abstract.txt ships `electronic_device` as a complete type block:

```clojure
(comment electronic_device "A mechanism built around an electronic circuit: the circuit and the parts that carry it make up the whole object. An organism with an implanted circuit contains an electronic device but is not one. Defined by how it is built, not by what it does, so it is rigid: a dead phone or an unplugged board is still one.")
(unary_predicate electronic_device)
(set/monotonic (time_invariant_relation electronic_device))
(positiveExampleComment electronic_device "a phone")
(positiveExampleComment electronic_device "a dead phone")
(positiveExampleComment electronic_device "an unplugged board")
(set/monotonic (genl electronic_device made))
(set/monotonic (genl electronic_device mechanism))
(set/monotonic (orthogonal electronic_device machine))
(comment (orthogonal electronic_device machine) "A fan-cooled desktop computer is both, a wind-up clock is a machine but not electronic, and a single-board computer is electronic but not a machine.")
```

The block states no `disjoint` of its own because the separations it needs are inherited:
`(disjoint mechanism organism)` and `(disjoint mechanism substance)` reach it through its
`genl` to `mechanism`. The comment's "so it is rigid" is also stated as a sentence, the
`time_invariant_relation` membership ([Identity](identity.md#rigid-and-anti-rigid-types)).

**What the engine concludes.** The session declares `gadget` `unary_predicate`, states one
thing both a `gadget` and an `organism`, and writes no block. It then adds the block's
comment, rigidity kind and parent, and reads the answers again. `kb-integrity`
([The economy of statements](economy.md#dry)) runs the passes its `:categories` option
names. `describe`'s `:definitional-block` answers the block's parts as rows, one per part,
and `block` below collects the rows into a map.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDef CxWell) 'CxUniverse)
(defn block [term]
  (into {} (map (juxt :part :value)) (:definitional-block (v/describe kb term 'CxDef))))
(defn not-under-thing []
  (select-keys (v/kb-integrity kb #{'gadget} 'CxDef {:categories #{:not-under-thing}})
               [:status :not-under-thing]))

;; gadget: an arity class and two facts, and no block
(v/assert kb '(unary_predicate gadget) 'CxDef)
(v/assert kb '(gadget G1) 'CxDef)
(v/assert kb '(organism G1) 'CxDef)
(:role (v/describe kb 'gadget 'CxDef))                  ;=> :predicate
(not-under-thing)            ;=> {:status :gap, :not-under-thing [{:term gadget}]}
(v/subsumption-status kb 'gadget 'organism 'CxDef)      ;=> :orthogonal
(v/contradictions kb 'CxDef)                            ;=> []

;; the block's comment, rigidity kind and parent
(v/assert kb '(comment gadget "A small mechanism held in the hand.") 'CxDef)
(v/assert kb '(time_invariant_relation gadget) 'CxDef {:strength :monotonic})
(v/assert kb '(genl gadget mechanism) 'CxDef {:strength :monotonic})
(:role (v/describe kb 'gadget 'CxDef))                  ;=> :type
(select-keys (block 'gadget) [:parents :siblings])
;=> {:parents {:terms [mechanism], :total 1, :exact? true, :sorted? true},
;    :siblings {:total 2, :exact? true, :sorted? true,
;               :rows [{:term electronic_device, :separation :missing}
;                      {:term machine, :separation :missing}]}}
(not-under-thing)                                       ;=> {:status :audited}
(v/subsumption-status kb 'gadget 'organism 'CxDef)      ;=> :disjoint
(map :sentence (v/contradictions kb 'CxDef))
;=> ((contradicts (alive G1) (gadget G1))
;    (contradicts (gadget G1) (mortal G1))
;    (contradicts (gadget G1) (organism G1)))
```

**Why.**

- *Logical.* A term means what the sentences about it entail. A bare symbol entails
  nothing, so a claim stated with it says nothing checkable.
- *Engine.* Without a `genl` edge, `gadget` is no node of the type hierarchy.
  `describe` then reads it by its spelling, and a bare lowercase word spells a predicate
  first, so the term is described as a predicate of arity 1. `kb-integrity` reports it
  `:not-under-thing`, because no `genl` path leads from it to `thing`.
- *Engine.* Nothing separates the naked `gadget` from `organism`, so the engine takes
  the stored instance of both as a witness of an overlap: `subsumption-status` answers
  `:orthogonal`, and no clash is placed. The `genl` to `mechanism` places the term in the closure, and abstract.txt's
  `(disjoint mechanism organism)` reaches it. The two memberships of `G1` are then a
  nogood. CxBiology's default rules conclude `alive` and `mortal` of an organism, and
  each conclusion clashes with the `gadget` membership too. Every member is `:default`,
  so the three clashes are dilemmas that `contradictions` reports
  ([Belief and defeat](belief-and-defeat.md#three-verdicts)).
- *Engine.* Each other part of the block feeds one mechanism. The arity class tells the
  rules guarded on `(unary ?t)` that the term is a type. The rigidity kind meets
  core.txt's `(typeAllSpecified rigidity_kind relation)`. The argument declarations of a
  relation derive its arguments' types. The comment is what `describe` returns under
  `:comment`, and what the gloss composer reads
  ([Comments](comments.md#meaning-not-name)). The `:siblings` rows still read `:missing`:
  the block above states no separation from `machine` or `electronic_device`.
- *Maintenance.* A reviewer who reads a block can run every audit in this textbook on
  it. A reviewer who reads a bare term has to reconstruct the block, and two reviewers
  reconstruct it two ways.

**Why not the other ways.** Proposing a term by name and filling in the block later
produces a discussion about a term nobody has defined: each participant argues about the
block they imagine. A term asserted without its block is also live content from the first
write, so facts accumulate under it before anyone has decided what it rules out. `G1` is
stored a `gadget` and an `organism` with no clash until the parent arrives.

**Audit.** Every new term in a change carries the parts of the block that apply, and the
change states why each missing part does not apply. `kb-integrity` over the new terms
reports `:not-under-thing` for a type with no `genl` path to `thing` and `:implicit-genl`
for an edge a cover forces on it ([The parent](parent.md#broad-under-thing)). With
`:categories #{:missing-arg}`, it reports each argument position of a declared predicate
that no declaration types. `disjointness-audit` after the change lists the new type's
`:unknown` pairs, which are the separations the block has not decided.

## The type block

**Practice.** A type's block holds these parts, in this order in its file:

| part | sentence | shipped instance |
|---|---|---|
| meaning | `comment` | `(comment arachnid "An eight-legged animal.")` |
| arity class | `unary_predicate` | `(unary_predicate hollow)` |
| rigidity | a membership in `time_invariant_relation`, `time_agnostic_relation` or `time_varying_relation`, stated or reached through a metatype | `(set/monotonic (time_varying_relation hollow))` |
| examples | `positiveExampleComment`, `negativeExampleComment` | `(negativeExampleComment hollow "a box crushed flat")` |
| parent | `genl` to the tightest true parent, or a cover that installs it | `(genl hollow spatiotemporal)` |
| separations | `disjoint`, `separating`, `partition`, `orthogonal` to siblings | `(set/monotonic (disjoint hollow substance))` |
| order | `type` or `metatype`, when a metatype or `typeGenl` requires it | `(type substance)` |
| links | `seeAlso`, `termsRelated` | `(termsRelated empty nonempty disjoint orthogonal)` |

The arity class of a type is `unary_predicate`. Each shipped KB file states
`(unary_predicate X)` beside the type's definition, in the context that defines it. No
loader computes the mark, so a type block without it reads as no type to every rule
guarded on its arity.

**Example.** organism.txt's `arachnid` block carries its arity class, meaning, examples,
a parent and a membership in the metatype that separates it from its siblings:

```clojure
(unary_predicate arachnid)
(comment arachnid "An eight-legged animal.")
(positiveExampleComment arachnid "a spider")
(negativeExampleComment arachnid "an insect, which has six legs")
(set/monotonic (genl arachnid invertebrate))
(set/monotonic (invertebrate_class arachnid))
```

`invertebrate_class` is a `disjoint_metatype`, so the one membership separates `arachnid`
from `insect` and from every other member, and from every kind below each. The membership
also gives `arachnid` its rigidity kind. organism.txt's `separating` declaration over
`folk_biological_class` places `invertebrate_class` below it, and organism.txt states
`(genl folk_biological_class time_invariant_relation)`. Every member of the three class
metatypes is therefore time-invariant, with no sentence per class.

**What the engine concludes.** The session reads `arachnid`'s block, then mints
`myriapod` below `invertebrate` with a parent and an arity class and no metatype
membership. The change adds the one membership in `invertebrate_class`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDef CxWell) 'CxUniverse)
(defn block [term]
  (into {} (map (juxt :part :value)) (:definitional-block (v/describe kb term 'CxDef))))

(select-keys (block 'arachnid) [:kind :siblings])
;=> {:kind {:terms [invertebrate_class], :total 1, :exact? true, :sorted? true},
;    :siblings {:total 1, :exact? true, :sorted? true,
;               :rows [{:term insect, :separation :disjoint}]}}
(v/ask? kb '(time_invariant_relation arachnid) 'CxDef)  ;=> true

;; myriapod: a parent and an arity class
(v/assert kb '(unary_predicate myriapod) 'CxDef)
(v/assert kb '(genl myriapod invertebrate) 'CxDef {:strength :monotonic})
(select-keys (block 'myriapod) [:kind :siblings])
;=> {:kind :missing,
;    :siblings {:total 2, :exact? true, :sorted? true,
;               :rows [{:term arachnid, :separation :missing}
;                      {:term insect, :separation :missing}]}}
(v/ask? kb '(time_invariant_relation myriapod) 'CxDef)  ;=> false

;; the membership in the class metatype
(v/assert kb '(invertebrate_class myriapod) 'CxDef)
(select-keys (block 'myriapod) [:kind :siblings])
;=> {:kind {:terms [invertebrate_class], :total 1, :exact? true, :sorted? true},
;    :siblings {:total 2, :exact? true, :sorted? true,
;               :rows [{:term arachnid, :separation :disjoint}
;                      {:term insect, :separation :disjoint}]}}
(v/ask? kb '(time_invariant_relation myriapod) 'CxDef)  ;=> true
```

**Why.**

- *Logical.* A type is a unary predicate, and the engine reads a type through its arity,
  its place in the closure and its separations.
- *Engine.* `invertebrate_class` is a `disjoint_metatype`, so the one membership
  separates `myriapod` from every other member, and both `:siblings` rows turn from
  `:missing` to `:disjoint`. The same membership reaches a rigidity kind: the
  `separating` declaration over `folk_biological_class` places `invertebrate_class` below
  it, and `folk_biological_class` is a `genl` of `time_invariant_relation`. `ask?` answers
  the rigidity kind through those edges. The `:kind` row lists only the memberships stored
  of the term, so it names `invertebrate_class` and not the kind the edges reach.
- *Engine.* `kb-integrity`'s undeclared-arity pass reports a `genl` node with no arity,
  because a rule guarded on `(unary ?t)` reads such a term as no type and skips it.
  core.txt's `(predAllSpecified genl unary_predicate)` states in the KB that every unary
  predicate names a `genl`, and `kb-integrity`'s specified pass audits every visible
  `predAllSpecified` declaration. core.txt's `(typeAllSpecified rigidity_kind relation)`
  states that the KB must know each relation's rigidity kind, a type included.
  `kb-integrity`'s type-specified pass reports each relation no rigidity kind is believed
  of, under `:type-specified-violations`. Before the membership, `myriapod` is one.

**Why not the other ways.** A block can state `(disjoint myriapod arachnid)`,
`(disjoint myriapod insect)` and `(time_invariant_relation myriapod)` in place of the one
metatype membership. Those are three sentences the membership entails
(**state it once**, [The economy of statements](economy.md#state-it-once)). A class added
to `invertebrate_class` later is then separated from `myriapod` only by another sentence
written by hand. A block without its arity class reads as no type to every rule guarded on
`(unary ?t)`.

**Audit.** Read each new type's block against the table, and run `kb-integrity` with the
new types as candidates. `(v/describe kb 'hollow 'CxUniverse)` answers the block as
`:definitional-block` rows, and a part the KB holds nothing for reads `:missing`. The
`:kind` row lists the memberships stored of the term, so it shows `hollow`'s stated
rigidity kind. A rigidity kind reached through a metatype is not stored, and
`(v/ask? kb '(time_invariant_relation arachnid) 'CxUniverse)` checks it.

## The relation block

**Practice.** A relation's block holds its comment, written as a signature and a
definition, and its relation kind, rigidity kind and arity. It also holds an `arg` (or
`genlArg` for a position that holds a type) for every position, its `genl` to a broader
relation where one is true, and its relation properties.

**Example.** life.txt's `siblingOf`:

```clojure
(comment siblingOf
         "(siblingOf ?first ?second) means ?first and ?second are siblings, genetically or by choice. Half-siblings count.")
(implementationNote siblingOf "Declared symmetric, so one assertion answers both orders and the two spellings store as one sentex.")
(set/monotonic (instance_relation_predicate siblingOf))
(arg siblingOf 1 causal)
(arg siblingOf 2 causal)
(set/monotonic (symmetric siblingOf))
(unqualified_kinship_predicate siblingOf)
```

`siblingOf` takes its rigidity kind from its metatype: core.txt states
`(set/monotonic (genl unqualified_kinship_predicate time_agnostic_relation))`, so every
member of `unqualified_kinship_predicate` is time-agnostic. The comment keeps the
definition and the hard cases. The sentence on what the `symmetric` declaration does to
storage describes the engine, so it is an `implementationNote` ([Comments](comments.md)).

**What the engine concludes.** The session reads `siblingOf`'s block and states one
sibling pair. The change states a tuple of three under the same relation.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDef CxWell) 'CxUniverse)
(defn block [term]
  (into {} (map (juxt :part :value)) (:definitional-block (v/describe kb term 'CxDef))))

(select-keys (block 'siblingOf) [:arity :arg-constraints :props])
;=> {:arity {:exact 2, :via siblingOf},
;    :arg-constraints [{:position 1, :quoted? false, :rest? false,
;                       :cell [{:kind :instance, :type causal}]}
;                      {:position 2, :quoted? false, :rest? false,
;                       :cell [{:kind :instance, :type causal}]}],
;    :props [{:kind :symmetric, :sentence (symmetric siblingOf), :context CxUniverse}]}
(v/assert kb '(siblingOf Ann Bob) 'CxDef)
(v/ask? kb '(siblingOf Bob Ann) 'CxDef)                 ;=> true
(v/ask? kb '(causal Bob) 'CxDef)                        ;=> true

;; a tuple of three
(v/assert kb '(siblingOf Ann Bob Cid) 'CxDef)
(v/ask? kb '(siblingOf Ann Bob Cid) 'CxDef)             ;=> false
(let [r (v/why-not kb '(siblingOf Ann Bob Cid) 'CxDef)]
  [(:reason r) (select-keys (:binding r) [:via :length])])
;=> [:inert {:via siblingOf, :length 2}]
```

**Why.**

- *Logical.* The signature fixes which argument is which, and the properties state the
  inferences the relation licenses.
- *Engine.* `symmetric` makes the two argument orders one sentex, so `(siblingOf Bob
  Ann)` answers from the one stored fact. Each `arg` declaration derives the declared type
  for its filler under the entailing reading, so `Bob` is `causal`.
  `instance_relation_predicate` binds the relation to two arguments through core.txt's
  `:monotonic` edge from that mark to `binary_predicate`. A tuple of three is therefore
  stored and held inert, never believed, and `why-not` names the length the relation is
  bound to and the relation the binding comes from. `try-assert` refuses such a tuple
  before storing it, as a `:definitional-clash` on `:arity`
  ([Belief and defeat](belief-and-defeat.md#the-same-knowledge-in-any-order)).
- *Engine.* `transitive` hands a relation to a closure prover that answers chains
  without storing them. `functional` makes a second distinct value a contradiction, or a
  merge of two names for one value, as the `comment` on `functional` in core.txt
  describes.
- *Maintenance.* A relation without argument types accepts any filler, and the facts
  written under it are typed by nothing until someone declares the types and the
  declarations reach back over them.

**Why not the other ways.** A forward rule that copies each pair into the other order
does the work of the `symmetric` declaration and stores each pair twice, as a fact and a
conclusion. The relation's block then states no property, and `describe` shows a reviewer
none:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDef CxWell) 'CxUniverse)
(v/assert kb '(binary_predicate pairedWith) 'CxDef)
(v/assert-rule kb '[(pairedWith ?a ?b)] '(pairedWith ?b ?a) 'CxDef {:direction :forward})
(v/assert kb '(pairedWith Ann Bob) 'CxDef)
(v/ask? kb '(pairedWith Bob Ann) 'CxDef)                ;=> true
(= (v/handle-of kb '(pairedWith Ann Bob) 'CxDef)
   (v/handle-of kb '(pairedWith Bob Ann) 'CxDef))       ;=> false
(some #(when (= :props (:part %)) (:value %))
      (:definitional-block (v/describe kb 'pairedWith 'CxDef)))
;=> :missing
```

**Audit.** `describe` on a new relation answers `:arity`, `:arg-constraints` and `:props`.
Each empty one is a part of the block the change either supplies or explains.
