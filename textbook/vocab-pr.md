# The vocabulary change

- **Covers:** what a vocabulary change states at review: the separation counts, the pairs
  it gives up and the top unknowns; the banked decisions; the integrity run and the
  findings it keeps; the open cases; the common-sense tests.
- **Not here:** the steps that produce these results → [The audit sequence](audit-sequence.md);
  why a removed separation reaches far below its pair → [Unknown pairs](unknowns.md); the
  file the change edits → [File layout](file-layout.md); the common-sense questions the
  suite asks per subsystem → [commonsense.md](https://github.com/vaelii/vaelii/blob/main/docs/commonsense.md).
- **Assumes:** [Unknown pairs](unknowns.md), [The audit sequence](audit-sequence.md),
  [Representation over code over prose](representation.md).

A vocabulary change is reviewed from its description and its diff. The diff shows the
sentences. The description states what the sentences do to the KB as a whole, which the
diff does not show. The description names the type pairs that moved from disjoint to
unknown and the decisions weighed and declined. The description also names the expected
conclusions the engine does not derive.

The sessions call reads earlier chapters introduce. A session needing no shipped
vocabulary opens a bare KB, so every finding it reads is the session's own.

## Separation counts

*The report **measure a removed separation** asks for*

**Practice.** Run `disjointness-audit` at the base revision and at the change, in the
same context, and state the counts by status for both. When a separation was removed or
narrowed, list every pair that moved to `:unknown`, restate at the tightest true level
each one that still holds, and name the ones the change gives up.

**Example.** The counts come from one read per revision:

```clojure
(:by-status (v/disjointness-audit kb 'CxWell))
```

The description then carries one line per status, base and change side by side, and
the list of pairs that moved.

**What the engine concludes.** The session of
[measure a removed separation](unknowns.md#measure-a-removed-separation) computes the
description's content for a narrowed separation: the counts by status at both revisions,
and the six pairs that moved from `:disjoint` to `:unknown`.

**Why.**

- *Logical.* A `disjoint`, `partition` or `separating` declaration rules out every pair of
  subtypes below its two sides, so removing one turns unknown every pair that only it
  separated. The pair it names is one of many it governs.
- *Engine.* `disjointness-audit` reads the `subsumption-status` of every unordered pair of
  types visible from the context, and reports each as `:coextensional`, `:genl`, `:spec`,
  `:disjoint`, `:orthogonal`, `:unknown` or `:inconsistent`. The shared-instance query it runs for an
  open pair expands no rule, so the sweep reads the stored knowledge rather than a proof
  search. The `disjointness-coverage-ratchet` test holds a floor on the disjoint pair count
  and on the disjoint share, and a ceiling on the unknown share, so a change that drops
  coverage fails the test until the floor is lowered.
- *Maintenance.* Lowering the ratchet's floor is a deliberate edit in the same change, and
  the description names the pairs that edit gives up. A reviewer then reads a list of
  pairs and decides each, instead of a count that moved.

**Why not the other ways.** Stating only the separation removed leaves the reviewer to
discover which pairs below it changed status. The narrowing in that session moved six
pairs with one retraction and one restatement. Stating only the totals hides which pairs
moved: a change can remove twenty disjoint pairs and add twenty others, and the totals
read unchanged.

**Audit.** The description states the disjoint and unknown pair counts before and after,
and names each lost pair it does not restate.

## The top unknowns

*The report **top unknowns** asks for*

**Practice.** Beside the counts, list five type pairs whose relationship is unknown,
ranked by how many open pairs one decision about the pair settles. Give each the decision
the author proposes: a `disjoint`, an `orthogonal` with its witness, or a `genl`.

**Example.** The pairs come from the audit's `:pairs-data`:

```clojure composed
(filter #(= :unknown (:status %)) (:pairs-data (v/disjointness-audit kb 'CxWell)))
```

**What the engine concludes.** The session of [top unknowns](unknowns.md#top-unknowns)
ranks each unknown pair by the open pairs one decision about it settles, and reads the
count before and after the top decision.

**Why.** An `:unknown` pair is a question the KB has not answered: neither disjoint, nor
`genl`-related, nor declared `orthogonal` or witnessed by a shared instance. One decision
high in the hierarchy settles every pair below it: in that session, separating `animal`
from `plant` settled nine of 21 unknown pairs. The ranking therefore puts the decision with
the widest reach first. The audit reads a declared `orthogonal` pair as `:orthogonal`, never
`:unknown`, so the list holds only real open questions once settled overlaps are declared.

**Why not the other ways.** A change that reports only its own inconsistencies leaves
the unknowns to grow unread. A list of unknowns with no proposed decision hands the
decision back to the reviewer with no starting position.

**Audit.** The description lists five unknown pairs from `disjointness-audit`'s
`:pairs-data` with `:status :unknown`, each with a proposed decision. The ranking is the
author's.

## Banked decisions

*The report **bank the decision** asks for*

**Practice.** List each property, edge or declaration the change weighed and declined,
with the `(not …)` sentence that states the decision in the KB, or the `(orthogonal A B)`
for a declined separation.

**Example.** `abstract.txt` banks the decision that `partOf` is not antisymmetric:

```clojure
(not (anti_symmetric partOf))
```

Two coextensive regions stay two regions, so `partOf` relates two distinct things in both
directions.

**What the engine concludes.** [Relation properties](relation-properties.md#banking-a-declined-property)
shows a later mark meeting the banked `(not (anti_symmetric partOf))`. The session banks a
declined separation as an `orthogonal` instead. The one change is a later author's
separation of the same pair.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxFarm CxWell) 'CxUniverse)
(v/assert kb '(genl pet animal) 'CxFarm {:strength :monotonic})
(v/assert kb '(genl working_animal animal) 'CxFarm {:strength :monotonic})
(v/assert kb '(orthogonal pet working_animal) 'CxFarm)
(v/subsumption-status kb 'pet 'working_animal 'CxFarm)  ;=> :orthogonal

;; one change: a later author separates the pair
(v/assert kb '(disjoint pet working_animal) 'CxFarm)
(v/subsumption-status kb 'pet 'working_animal 'CxFarm)  ;=> :inconsistent
(map :sentence (v/contradictions kb))
;=> ((contradicts (disjoint pet working_animal) (orthogonal pet working_animal)))
```

**Why.** Absence is not negation: a missing `(anti_symmetric partOf)` says only that
nobody stated it. A stated negation or `orthogonal` is visible to the engine and to the
next reviewer, so a later change that would reverse the decision meets it. The session's
later separation meets the banked `orthogonal` as a dilemma `contradictions` lists
([Identity](identity.md#what-ends-a-member)). Listing the decisions in the description lets
a reviewer check that each one stands for a decision made in this change, and not for a
gap filled by guesswork.

**Why not the other ways.** A decision recorded only in the review thread is invisible to
the KB, and the next author who weighs the same question finds a silence. A negation
asserted to fill a gap the change never weighed states a decision nobody made.

**Audit.** Each declined decision the description lists has its `(not …)` or `orthogonal`
in the diff, and each `(not …)` in the diff has its decision in the description.

## The integrity run

**Practice.** Quote the `:status` of the two `kb-integrity` runs over the new and changed
terms ([The audit sequence](audit-sequence.md)), and account for every finding: fixed in the
change, or kept with its reason ([Acknowledged findings](#acknowledged-findings)).

**Example.** The description quotes one value per run:

```clojure composed
(:status (v/kb-integrity kb #{'kite 'toy} 'CxToys))
```

**What the engine concludes.** The session runs the default sweep over a new type, then
the same sweep with a bound of five units of work:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(genl kite toy) 'CxToys {:strength :monotonic})
(:status (v/kb-integrity kb #{'kite 'toy} 'CxToys))      ;=> :gap
(let [r (v/kb-integrity kb #{'kite 'toy} 'CxToys {:max-work 5})]
  [(select-keys r [:status :reason :pass])
   (remove #{:status :reason :pass :candidate-count :work :elapsed-ms} (keys r))])
;=> [{:status :truncated, :reason :max-work, :pass :all-specified-violations} ()]
```

The bounded run stopped in its first pass and carries no finding.

**Why.** `kb-integrity` reports the defects nothing on the write path reports: a type
with no path to `thing`, a predicate `genl` that widens an argument type, a position no
declaration types, a stated edge that derives without itself. Each of these stores
without a violation, so the run is the one place they surface before a reviewer reads the
diff. A `:truncated` status means a bound ran out, and the findings it carries are
partial.

**Why not the other ways.** A description that says the run was clean without quoting the
status cannot be told from one that ran with a bound too small to finish. In the session,
the bounded run's findings read the same as a clean run's, and only `:status` tells them
apart.

**Audit.** The description quotes each run's `:status`, and a `:gap` finding with no fix
carries its reason, such as the **state it once** exception its note names.

## Acknowledged findings

*The record **bank the decision** asks for, for a finding the change keeps*

**Practice.** When a `:rule-macro`, `:rule-clash` or `:derivable-stated-edge` finding
stays, state an `acknowledgedFinding` with the reason, in the context the sweep reads it
from: the rule's context for `:rule-macro`, and the audit context for the other two. The
subject names the finding by its content. For a rule macro it is the suggested
declaration, `(Quote D)`. For a rule clash it is `(RulePairFn (Quote R1) (Quote R2))`. For
a derivable stated edge it is the stated `genl` or `disjoint`, `(Quote S)`, and the reason
names the **state it once** exception that keeps the edge. A finding in any other category
stays with its reason in the description, or in a `;;` note in the file
([File layout](file-layout.md)).

**Example.** `CxBiology.txt` keeps mortality a default rule and acknowledges the
`:rule-macro` finding with its reason:

```clojure
(set/defaultRule (set/forwardRule (implies (and (organism ?x)) (mortal ?x))))
(acknowledgedFinding :rule-macro (Quote (genl organism mortal))
                     "The rule is a default on purpose (life.txt's mortal comment): something known not to die defeats it, and the edge beside life.txt's (genl mortal organism) makes the two types one.")
```

`CxSocial.txt` declines the suggestion for its acquaintance rule with
`declined_rule_macro`, which records the same decision with no reason:

```clojure
(set/defaultRule (set/forwardRule (implies (and (kinOf ?x ?y) (person ?x) (person ?y)) (knows ?x ?y))))
(declined_rule_macro (Quote (genl kinOf knows)))
```

**What the engine concludes.** The session states two one-antecedent rules and reads the
`:rule-macro` findings in its own context. The one change acknowledges one finding with a
reason and declines the other with `declined_rule_macro`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLife CxWell) 'CxUniverse)
(v/assert kb '(set/forwardRule (implies (and (kitten ?x)) (cat ?x))) 'CxLife)
(v/assert kb '(set/forwardRule (implies (and (puppy ?x)) (dog ?x))) 'CxLife)
(defn own [k]
  (->> (v/kb-integrity kb #{'kitten 'puppy} 'CxLife {:categories #{:rule-macro :rule-macro-review}})
       k
       (filter #(= 'CxLife (:context %)))
       (map (juxt :declaration :acknowledged))))
[(own :rule-macro) (own :rule-macro-review)]
;=> [([(genl kitten cat) nil] [(genl puppy dog) nil]) ()]

;; one change: one finding acknowledged with a reason, one declined
(v/assert kb '(acknowledgedFinding :rule-macro (Quote (genl kitten cat))
                "documentation: the rule is the example the comment on kitten cites.")
          'CxLife)
(v/assert kb '(declined_rule_macro (Quote (genl puppy dog))) 'CxLife)
[(own :rule-macro) (own :rule-macro-review)]
;=> [() ([(genl kitten cat) "documentation: the rule is the example the comment on kitten cites."]
;        [(genl puppy dog) "Acknowledged via declined_rule_macro; no reason supplied."])]
```

**Why.**

- *Engine.* The sweep moves an acknowledged `:rule-macro` or `:rule-clash` finding to its
  category's review-only bucket, `:rule-macro-review` or `:rule-clash-review`, with the
  reason beside it as `:acknowledged`. The finding stays visible to a review run and no
  longer turns a default run's `:status` to `:gap`. A `:derivable-stated-edge` finding is
  review-only already, and carries the reason as `:acknowledged` in its own category
  ([File layout](file-layout.md#a-note-that-names-the-exception)). The record draws no
  inference, and every other category ignores it.
- *Engine.* `acknowledgedFinding` and `declined_rule_macro` are `eternal_predicate`s, so a
  record stated in a time slice ([Time](time.md#time-from-the-slice) introduces slices)
  is copied into the context the slice slices.
- *Engine.* The rule-macro pass reads every stored rule, so a run over the shipped KB lists
  the shipped rules' findings beside the change's. The session keeps the findings in its
  own context.
- *Maintenance.* The subject names the finding by content, so the record survives
  `export-text!` and a reload. An edit that changes the rule's shape changes the
  suggestion or the pair, and the finding comes back. Retracting the record brings it back
  too.
- *Engine.* The KB reads a `RulePairFn` subject as an unordered pair: `core.txt` states
  `(commutative RulePairFn)`, so the two orders store as one sentex, and nothing is sorted
  inside either quote. The sweep compares each quoted rule with the finding's rule by
  canonical sentence, so variable names and antecedent order do not change the match.
  That comparison is the sweep's own: everywhere else a quoted sentence matches only its
  spelling ([Reflection](reflection.md)). Quote the rules as the finding's `:sentences`
  report them, and the record matches under either reading.
- *Engine.* `declined_rule_macro` is sugar: a forward rule in `core.txt` concludes an
  `acknowledgedFinding` from it, with the reason "Acknowledged via declined_rule_macro; no
  reason supplied." The sweep reads only the acknowledgment.

**Why not the other ways.** A record that names the rule by `(sentexHandle H)` names a
handle of one store ([Reflection](reflection.md#content-not-handle)). The subject of
`acknowledgedFinding` is not a reference position, so `export-text!` counts such a record
under `:skipped` and writes nothing for it, and the record does not survive a reload. A
reason kept only in the review thread leaves every later run reporting `:gap` for a
decision already made. `declined_rule_macro` records the decision without its reason, so
the next reviewer reads that the finding stays and not why.

**Audit.** Run `kb-integrity` with `:categories #{:rule-macro-review :rule-clash-review
:derivable-stated-edge}` over the change. Each finding marked `:acknowledged` has its record in the diff and its
reason in the description, and each record in the diff matches a finding.

## Open cases

*The report **truth, not provability** and the refinement audit ask for*

**Practice.** State which conclusions the change expects the KB to draw, which ones the
engine derives, which exclusions have explicit support, and which cases remain open. Name
each open case with the sentence the engine does not derive and the reason it does not.

**Example.** The description lists each expected conclusion with the verdict `argue`
reads on it, and an open case with the reason `why-not` gives:

```clojure composed
(:verdict (v/argue kb '(able Rex flying) 'CxHounds))
(:reason (v/why-not kb '(able Rex flying) 'CxHounds))
```

**What the engine concludes.** A change adds `sighthound` below `dog`. The session reads
`argue`'s verdict on three expected conclusions: one that derives, one exclusion and one
case the KB leaves open. The one change adds a default rule that dogs do not fly.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxHounds CxWell) 'CxUniverse)
(v/assert kb '(genl sighthound dog) 'CxHounds {:strength :monotonic})
(v/assert kb '(sighthound Rex) 'CxHounds)
(defn verdicts []
  (map #(:verdict (v/argue kb % 'CxHounds))
       '[(mortal Rex) (cat Rex) (able Rex flying) (not (able Rex flying))]))
(verdicts)                                              ;=> (:true :false :unknown :unknown)
(:reason (v/why-not kb '(able Rex flying) 'CxHounds))   ;=> :not-stored

;; one change: an exclusion with explicit support
(v/assert kb '(set/defaultRule (set/forwardRule (implies (and (dog ?x)) (not (able ?x flying)))))
          'CxHounds)
(verdicts)                                              ;=> (:true :false :false :true)
```

**Why.** A definition is true or false independent of what the engine proves. A
conclusion the natural form states but the engine does not derive is an engine
limitation to surface, not a reason to change what the KB says (**ontology over quirk**).
A failure to derive a membership proves nothing about non-membership. `argue` reads
`:unknown` for both `(able Rex flying)` and its negation, so the case is reported as open,
not as a negative. `:false` is the verdict of an exclusion with support: the shipped
separation of cats from dogs, and after the change, the rule.

**Why not the other ways.** A description that lists only the conclusions that derive
leaves the reviewer no way to tell which expected conclusions are missing. Rewording the ontology until every expected conclusion
derives replaces the true form with the form the current engine proves.

**Audit.** For each expected conclusion the description lists, `query` or `prove` it in
the change's context and record whether it derives.

## Common-sense tests

*The check **does it have rules?** asks for, kept in the suite*

**Practice.** For each conclusion the change exists to license, add a test to
`test/vaelii/common_sense_test.clj`, or to `common_sense_qualitative_test.clj` for a
qualitative calculus. The test asks a question the KB holds no stored answer to, phrased
as a person would ask it, over the shipped schema and the test-world's cast. Individuals
and contingent facts the question needs come from the test-world files
(`test/vaelii/world.clj` and its two siblings, below `CxWell`) or from facts the test
states; every rule the answer uses is shipped. A gap the question exposes in the schema is
fixed in the shipped files.

**Example.** `which-of-two-animals-is-heavier-is-read-off-their-weights` asks whether a
dog outweighs a cat. The test states the dog's weight in kilograms and the cat's in grams,
and no sentence states `heavierThan`. `CxSize.txt`'s backward rule answers it from the two
measures:

```clojure
(set/backwardRule
  (implies (and (weightOf ?x ?wx) (weightOf ?y ?wy) (quantityGreaterThan ?wx ?wy))
           (heavierThan ?x ?y)))
```

**What the engine concludes.** The session asks the test's question of a fresh KB. The one
change retracts the cat's weight.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxPets CxWell) 'CxUniverse)
(v/assert kb '(weightOf Rex (QuantityFn 20 Kilogram)) 'CxPets)
(v/assert kb '(weightOf Tom (QuantityFn 4500 Gram)) 'CxPets)
(v/handle-of kb '(heavierThan Rex Tom) 'CxPets)         ;=> nil
[(v/query? kb '(heavierThan Rex Tom) 'CxPets {:max-depth 2})
 (v/query? kb '(heavierThan Tom Rex) 'CxPets {:max-depth 2})]
;=> [true false]

;; one change: the cat's weight retracted
(v/retract! kb (v/handle-of kb '(weightOf Tom (QuantityFn 4500 Gram)) 'CxPets))
(v/query? kb '(heavierThan Rex Tom) 'CxPets {:max-depth 2})   ;=> false
```

**Why.**

- A test that reads back what its fixture asserted tests storage. A question with no
  stored answer tests what the vocabulary adds: a membership nobody stated, a comparison
  nobody computed, a containment nobody wrote down. The KB stores no `heavierThan`
  sentence, and the backward rule answers from the two weights in two units. The answer
  holds exactly while both weights do.
- Both namespaces run in `lein gate`, so `lein gate` fails on a later change that stops
  the conclusion from deriving. The description's list of expected conclusions
  ([Open cases](#open-cases)) is read once, at review.
- The shipped files carry schema, and an individual is a fact about one world. The
  test-world holds the cast below `CxWell`, where every middle theory reaches it and no
  KB that loads the shipped files inherits it.

**Why not the other ways.** A fixture that asserts the answer passes whether or not the
vocabulary concludes anything. A rule written in the test to make the question answer
covers a gap that every other consumer of the shipped KB still has. An individual added
to a shipped file to give a test data puts a contingent fact in the schema every KB loads.
A test whose name needs the engine's vocabulary to make sense tests a subsystem, and
belongs beside that subsystem's tests.

**Audit.** For each conclusion the description lists as derived, name the common-sense
test that asks it, and read the test's fixture: it asserts no sentence the question reads
back.
