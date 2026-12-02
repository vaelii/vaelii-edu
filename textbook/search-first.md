# Search first

- **Covers:** searching every place a definition can live before minting a term, and what
  to do when the search finds a near match.
- **Not here:** the block a new term ships with → [The definitional block](definitional-block.md); the
  spelling that fixes a new term's role → [The kind of term](kind-of-term.md).
- **Assumes:** [The economy of statements](economy.md) (**DRY**).

Minting a term takes one block of sentences, and merging two terms moves every sentence
stated with either. Nothing in Vaelii stops a second name for a concept the KB already
has, and once facts and rules accumulate under both names the merge touches all of them.
The search before minting is the check the engine does not run. Part II covers minting a
term: the search, the block of sentences a new term ships with, its comment, the kind of
term its spelling declares, and the differentia that separates it from its neighbours.

## look before you mint

*Look before you mint: search everywhere a definition can live*

**genlPrinciple:** DRY

**Practice.** Before declaring a term new, search every place a definition can live:

- the shipped KB files, `resources/kb/upper/` and `resources/kb/middle/`, and every
  overlay or knowledge directory a deployment loads;
- setup and migration code, which may assert vocabulary of its own;
- the test fixtures, which show the intended use of a term even where no KB file states it;
- every branch, since a term may be proposed on one and not yet landed;
- the live KB a change will land in;
- the discussion history where vocabulary is proposed and declined.

Search by meaning as well as by name. A concept may be spelled with another word, as a
sense, or under a broader type whose comment names the case. A term "not found" in one
place is often defined in another.

**Example.** A change that wants an `artifact` type finds, in abstract.txt, that the KB
already divides tangibles by origin and names the artifact kinds by structure:

```clojure
(partition tangible made natural)
(set/monotonic (genl machine mechanism))
(set/monotonic (genl container made))
```

The search is a set of commands, each answering one of the places above:

```sh
git grep -nwE 'artifact|made|mechanism' -- resources/kb
git log --all --oneline -S 'artifact' -- resources/kb
git grep -nw 'artifact' -- test
```

Against the live KB, `describe` answers what the KB holds about a candidate name, and a
match over comments finds a concept by the words that define it:

```clojure
(v/describe kb 'made 'CxUniverse)
(v/ask kb '(comment ?term ?text) 'CxUniverse)
```

**What the engine concludes.** The session mints `artifact` in a context of its own
without the search, as a duplicate of the shipped `made`. It states a hammer an
`artifact`, and a striking the hammer did whose output is a nail. It then merges the
duplicate into `made`, the term the search would have found, and reads the answers again.
This chapter introduces four reads. `isa?` answers whether an individual is a member of a
type through the `genl` closure. `subsumption-status` answers how the closure and the
separations relate two types. `describe` answers what the KB holds about one term, and
`merge-terms!` restates every premise that uses one term under another.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSearch CxWell) 'CxUniverse)

;; artifact, minted without the search, duplicates made
(v/assert kb '(unary_predicate artifact) 'CxSearch)
(v/assert kb '(genl artifact tangible) 'CxSearch)
(v/assert kb '(artifact Hammer1) 'CxSearch)
(v/assert kb '(tangibleOutput Striking1 Nail1) 'CxSearch)
(v/assert kb '(doneBy Striking1 Hammer1) 'CxSearch)

(v/isa? kb 'Hammer1 'made 'CxSearch)                    ;=> false
(v/ask? kb '(made Nail1) 'CxSearch)                     ;=> false
(v/subsumption-status kb 'artifact 'natural 'CxSearch)  ;=> :unknown
(defn siblings-of-made []
  (->> (:definitional-block (v/describe kb 'made 'CxSearch))
       (some #(when (= :siblings (:part %)) (:value %)))
       :rows
       (filter #(#{'artifact 'natural} (:term %)))))
(siblings-of-made)
;=> ({:term artifact, :separation :missing} {:term natural, :separation :disjoint})

;; the merge restates the three premises that use artifact under made
(select-keys (v/merge-terms! kb '{artifact made}) [:restated :retracted])
;=> {:restated 3, :retracted 3}
(v/isa? kb 'Hammer1 'made 'CxSearch)                    ;=> true
(v/ask? kb '(made Nail1) 'CxSearch)                     ;=> true
(v/ask? kb '(not (natural Hammer1)) 'CxSearch)          ;=> true
(siblings-of-made)
;=> ({:term natural, :separation :disjoint})
```

**Why.**

- *Logical.* Two names for one concept are two predicates. Nothing in the KB says they
  have the same extension, so a fact stated with one name is not a fact about the other.
- *Engine.* The naming check reads a symbol's spelling and nothing else, so a
  well-formed `snake_case` type passes whether or not the KB already has the concept. A
  sense spelled `physical-object` and a type spelled `physical_object` are two terms, and
  no check compares a sense's word half with the types already stored. Canonical form
  merges sentences that differ only in variable names or argument order, never two
  symbols.
- *Engine.* A duplicate type splits what the engine does with the concept. `isa?`
  answers `false` for the hammer because no `genl` path leads from `artifact` to `made`.
  abstract.txt's rule that a made doer's output is made fires on `(made ?d)`, so it
  concludes nothing about the nail. abstract.txt's `(partition tangible made natural)`
  separates `made` from `natural`, and no separation reaches `artifact`, so the pair reads
  `:unknown`. `describe` on `made` lists `artifact` as a sibling under `tangible` with no
  separation between them.
- *Maintenance.* A duplicate found late has facts, rules, argument declarations and
  separations under both names. `merge-terms!` restates every premise using the duplicate
  under the survivor in one `edit!` ([Revising a theory](revising.md)). After the merge
  the hammer is `made`, the rule concludes the nail `made`, and the partition denies the
  hammer `natural`. The merge refuses two disjoint types, a relation and a type, or two
  arities as `:incompatible-terms`
  ([api.md](https://github.com/vaelii/vaelii/blob/main/docs/api.md#contract-notes-term-operations)).
  The author still chooses the survivor and checks each restated rule against the
  survivor's meaning, where the search before minting would have cost one query.

**Why not the other ways.**

- **Searching only the file being edited.** The upper and middle files are term-centric
  and split by subject, so a concept used in one file is often defined in another.
- **Searching by name only.** A synonym, a sense or a broader type with the case in its
  comment is missed, and those are the duplicates that last longest.
- **Recalling the vocabulary.** Memory of a KB is a snapshot of an older KB. **walk down**
  ([The parent](parent.md)) asks for the direct specs to be queried for the same reason.

**Audit.** The change lists, for each new term, where it searched and what it found, with
the reason each near match was not reused. A reviewer runs `describe` on each new term and
on each near match the change names, and compares their `:genls`, `:specs` and comments.
A new term that duplicates a near match appears in the near match's `:siblings` row with
`:separation :missing`, as `artifact` does under `made`.

## When the search finds a near match

**Practice.** Decide among four outcomes, in this order:

1. **Reuse.** The existing term means what the change needs. Use it.
2. **Specialize.** The change needs a narrower kind. Mint it below the existing term, with
   its `genl`, its separations from siblings and its comment ([The definitional block](definitional-block.md)).
3. **Disambiguate.** One word names two concepts. Mint a sense for each meaning, spelled
   as the word, a dash and a lowercase disambiguator, and record what each means.
4. **Mint.** Nothing found means the same thing or a broader thing. Mint the term, and
   state in the change why the near matches do not fit.

**Example.** The search for an `ability` type finds `able` and the event kinds
in abstract.txt, and the outcome is reuse: an ability is an event kind, so the change
writes no new type and states the ability with the existing relation (CxBiology.txt):

```clojure
(abilityType bird flying)
```

A word read from text with two meanings takes the third outcome: `abandonment-romantic`
and `abandonment-dual` are two senses, each a type with its own `genl` and comment. A
surface form whose meaning is not yet decided is a lexeme in the `lex/` namespace, such as
`lex/fool's_gold`, until a sense replaces it.

**What the engine concludes.** The search for a gull type finds `bird`, and the outcome
is to specialize. The session mints `gull` below `bird` and states one gull. The change
retracts the `genl` edge, which leaves `gull` minted beside its near match with no
relation between them.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxSearch CxWell) 'CxUniverse)
(v/assert kb '(unary_predicate gull) 'CxSearch)
(v/assert kb '(genl gull bird) 'CxSearch)
(v/assert kb '(gull Gus) 'CxSearch)

(v/isa? kb 'Gus 'vertebrate 'CxSearch)                  ;=> true
(v/ask? kb '(able Gus flying) 'CxSearch)                ;=> true
(v/subsumption-status kb 'gull 'bird 'CxSearch)         ;=> :genl
(v/subsumption-status kb 'gull 'mammal 'CxSearch)       ;=> :disjoint

;; minted beside bird: the edge is retracted
(v/retract! kb (v/handle-of kb '(genl gull bird) 'CxSearch))
(v/isa? kb 'Gus 'vertebrate 'CxSearch)                  ;=> false
(v/ask? kb '(able Gus flying) 'CxSearch)                ;=> false
(v/subsumption-status kb 'gull 'bird 'CxSearch)         ;=> :unknown
(v/subsumption-status kb 'gull 'mammal 'CxSearch)       ;=> :unknown
```

**Why.**

- *Logical.* Reuse and specialization keep one representation per concept, and a
  specialization's `genl` states exactly how the new concept relates to the old one.
- *Engine.* A specialization joins everything the KB already does with its parent.
  `subsumption-status` answers `:genl` because `gull` is a subtype of `bird`. CxBiology's
  default rule that a bird is able to fly fires on the gull, and `vertebrate_class`
  separates `bird` from `mammal`, so the separation reaches `gull` with nothing stated
  about it. A sense is a type like any other, so the hierarchy holds two senses apart as
  it holds any two types apart.
- *Maintenance.* A reviewer who sees the near matches and the reason for each decision
  can check the decision. A reviewer who sees only the new term has to repeat the search.

**Why not the other ways.** Minting beside a near match without a relation between them
leaves two unrelated nodes for related concepts. With the edge retracted, the gull is no
vertebrate, no rule on `bird` reaches it, and both pairs read `:unknown`. Overloading the
existing term with the second meaning makes every rule on it true of one meaning and
false of the other, which **does it have rules?** ([True and useful](true-and-useful.md))
rules out.

**Audit.** For each new term with a near match, the change states which of the four
outcomes it took and why. `disjointness-audit` ([Disjointness](disjointness.md)) run after
the change shows each new term's pairs with its near matches: a pair that reads `:unknown`
is a relation the change has not stated. `subsumption-status` answers one pair, and
`disjointness-audit` answers it for every pair of types the audit context sees.
