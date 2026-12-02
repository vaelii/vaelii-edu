# Unknown pairs

- **Covers:** reading `disjointness-audit`; ranking the type pairs nobody has decided;
  measuring what a removed or narrowed separation gives up; `empty` and `nonempty`, and why
  the audit asks whether a shared subtype has a member.
- **Not here:** writing a separation → [Disjointness](disjointness.md),
  [Covers and partitions](covers.md); writing an overlap → [Overlap](overlap.md); the order of the
  audit steps across a whole change → [The audit sequence](audit-sequence.md); what a vocabulary
  change reports → [The vocabulary change](vocab-pr.md).
- **Assumes:** [Disjointness](disjointness.md), [Covers and partitions](covers.md),
  [Overlap](overlap.md).

The disjointness audit classifies every unordered pair of types against the whole
hierarchy. A pair the KB has a decision for reads `:genl`, `:spec`, `:disjoint` or
`:orthogonal`. A pair with no decision reads `:unknown`. A pair with two contradictory
decisions reads `:inconsistent`. The `:unknown` pairs are the KB's open questions about
which kinds can share a member, and this chapter is about keeping that list short and
true.

## Reading the audit

**Practice.** Run `(v/disjointness-audit kb)` before and after a vocabulary change, and
read `:by-status` first, then the `:inconsistent` entries of `:pairs-data`, then the
`:unknown` ones.

**Example.** The call returns `{:types :pairs :by-status :pairs-data}`. Each entry of
`:pairs-data` carries `:a`, `:b`, the resolved `:status` and the raw `:statuses` set. An
entry whose statuses hold `:orthogonal` also carries `:witness`, one of `:declared`,
`:shared-instance`, `:shared-spec` or `:unwitnessed-spec`, and for the last three `:via`,
the instance or subtype found.

**What the engine concludes.** The session needs no shipped vocabulary, so it opens a
bare KB with six kinds under three parents and one separation. It reads the counts and
one entry. The change places a type under both separated sides.

```clojure run
(def kb (v/open-kb {}))
(doseq [s '[(genl dog animal) (genl cat animal) (genl oak plant) (genl elm plant)
            (genl house building) (genl barn building) (disjoint animal building)]]
  (v/assert kb s 'CxAudit))
(def audit (v/disjointness-audit kb 'CxAudit))
(dissoc audit :pairs-data)
;=> {:types 9, :pairs 36, :by-status {:disjoint 9, :spec 3, :unknown 21, :genl 3}}
(first (:pairs-data audit))                 ;=> {:a animal, :b barn, :statuses #{:disjoint}, :status :disjoint}

;; a type placed under both separated sides
(v/assert kb '(genl doghouse dog) 'CxAudit)
(v/assert kb '(genl doghouse house) 'CxAudit)
(def audit (v/disjointness-audit kb 'CxAudit))
(:by-status audit)                          ;=> {:disjoint 11, :spec 3, :inconsistent 4, :unknown 24, :genl 3}
(map (juxt :a :b :statuses) (filter #(= :inconsistent (:status %)) (:pairs-data audit)))
;=> ([animal doghouse #{:disjoint :spec}] [building doghouse #{:disjoint :spec}]
;    [dog doghouse #{:disjoint :spec}] [doghouse house #{:disjoint :genl}])
```

<!-- figure {:term doghouse :ctx CxAudit} -->
![The four types above `doghouse` are the four types the audit reads `:inconsistent` with it.](figures/unknowns-1.svg)

**Why.**

- *Engine.* The audit sweeps the types visible from its vantage context, `CxWell` by
  default, so a type only an opt-in theory such as `CxTra` holds is outside the sweep. A
  relation that a `genl` edge between relations names, such as `performedBy` under
  `doneBy`, is a node of the hierarchy and not a type, and the audit leaves it out.
- *Engine.* `genl?` reads the global closure, while the separations and the
  `:orthogonal` witnesses are read from the vantage. The shared-instance check is a
  facts-only query, so the sweep over every pair expands no rule. The audit writes
  nothing.
- *Maintenance.* An `:inconsistent` pair is a defect in the KB: the same pair is, say,
  genl-related and disjoint, as `doghouse` is with four types above, or declared
  `orthogonal` beside a separation that does not defeat the declaration
  ([Overlap](overlap.md#orthogonal)). Fix those before
  decision on unknowns, since a decision over an inconsistent region inherits the
  inconsistency.

**Why not the other ways.** Checking one pair at a time with `subsumption-status` answers
the question for that pair and says nothing about the pairs a decision would also settle.
The whole sweep is what shows where the open questions cluster.

**Audit.** The change states `:by-status` before and after, and lists every new
`:inconsistent` pair.

## top unknowns
*Report the top unknowns with every disjointness audit*

**Practice.** Beside the inconsistencies, report the five `:unknown` pairs whose decision
would settle the most other open pairs, each with a proposed decision: `disjoint`,
`orthogonal` with a witness, or a missing `genl`.

**Example.** For each `:unknown` pair `(a, b)`, count the `:unknown` pairs `(a′, b′)` with
`a′` in `(v/specs kb a 'CxWell)` and `b′` in `(v/specs kb b 'CxWell)`, read from the
audit's vantage. That count is the number of open
pairs a `(disjoint a b)` decision would settle. Rank the pairs by the count and propose a
decision for the top five. A proposed `orthogonal` settles one pair and needs a named
witness; a proposed `genl` moves `a` under a type whose separations already reach `b`
(**classify before you constrain**, [Disjointness](disjointness.md)).

**What the engine concludes.** `specs` takes a type and a context and answers the type
and every type below it that the context sees. The session ranks the unknown pairs of
the audit's bare KB by the count each would settle. The change decides the top pair.

```clojure run
(def kb (v/open-kb {}))
(doseq [s '[(genl dog animal) (genl cat animal) (genl oak plant) (genl elm plant)
            (genl house building) (genl barn building) (disjoint animal building)]]
  (v/assert kb s 'CxAudit))
(v/specs kb 'animal 'CxAudit)               ;=> #{cat dog animal}

(defn unknowns [] (filter #(= :unknown (:status %)) (:pairs-data (v/disjointness-audit kb 'CxAudit))))
(defn settles [us {:keys [a b]}]
  (let [as (v/specs kb a 'CxAudit) bs (v/specs kb b 'CxAudit)]
    (count (filter #(or (and (as (:a %)) (bs (:b %))) (and (bs (:a %)) (as (:b %)))) us))))
(defn top [n]
  (let [us (unknowns)]
    (take n (sort-by (comp - last) (map (juxt :a :b (partial settles us)) us)))))
(top 3)                                     ;=> ([animal plant 9] [building plant 9] [animal elm 3])

;; deciding the top pair settles every pair below it
(count (unknowns))                          ;=> 21
(v/assert kb '(disjoint animal plant) 'CxAudit)
(count (unknowns))                          ;=> 12
(top 3)                                     ;=> ([building plant 9] [barn plant 3] [building elm 3])
```

**Why.**

- *Logical.* A separation is closed under `genl`. A decision that `a` and `b` are disjoint
  is a decision about every subtype of `a` against every subtype of `b`, so a decision high in
  the hierarchy settles many pairs at once. `(disjoint animal plant)` settled nine of the
  21 unknown pairs.
- *Logical.* An overlap is not inherited ([Overlap](overlap.md)), so an `orthogonal`
  decision settles its own pair alone. The ranking therefore favours the pairs where a
  separation is the candidate.
- *Maintenance.* Thousands of unknown pairs are too many to read. Five ranked pairs with a
  proposed decision are a list a reviewer can decide, and each decision shrinks the list
  the next audit produces.

**Why not the other ways.** An unranked list of unknowns spends review on leaf pairs that
one higher decision settles together. A count of unknowns with no pairs named gives a
reviewer nothing to decide.

**Audit.** The change lists its top five unknown pairs, the count each would settle, and
the proposed decision for each.

## measure a removed separation
*Measure a removed separation before shipping it*

**Practice.** Before removing or narrowing a `disjoint`, `partition` or `separating`, run
`disjointness-audit` before and after. List the pairs that turn `:unknown`, and restate at
the tightest true level each separation among them that still holds.

**Example.** `abstract.txt` states `(set/monotonic (disjoint mechanism organism))`, and
the comment beside it says that the separation reaches `machine`, `electronic_device` and
every kind below them. Removing it turns `:unknown` every pair of a kind below `mechanism`
with a kind below `organism` that no other separation divides, `machine × dog` among them.
The pair counts before and after show the size of the loss. A removal made because a
witness overlaps two particular kinds is restated as the narrower separations that
remain true.

**What the engine concludes.** The session reads the audit before and after a narrowing,
in the bare KB of the previous sessions: the separation of `animal` from `building` is
retracted and restated of `animal` and `house`. It lists the pairs the narrowing turned
`:unknown`. [Revising a theory](revising.md) introduces `preview`, which reads the belief
a batch would add and remove without keeping the batch.

```clojure run
(def kb (v/open-kb {}))
(doseq [s '[(genl dog animal) (genl cat animal) (genl oak plant) (genl elm plant)
            (genl house building) (genl barn building)]]
  (v/assert kb s 'CxAudit))
(def separation (v/assert kb '(disjoint animal building) 'CxAudit))
(defn statuses [] (into {} (map (juxt (juxt :a :b) :status))
                        (:pairs-data (v/disjointness-audit kb 'CxAudit))))
(def before (statuses))

;; narrow the separation to house
(v/retract! kb separation)
(v/assert kb '(disjoint animal house) 'CxAudit)
(def after (statuses))
(map #(frequencies (vals %)) [before after])   ;=> ({:unknown 21, :disjoint 9, :spec 3, :genl 3} {:unknown 27, :disjoint 3, :spec 3, :genl 3})
(sort (for [[p s] before :when (and (= s :disjoint) (= :unknown (after p)))] p))
;=> ([animal barn] [animal building] [barn cat] [barn dog] [building cat] [building dog])
```

**Why.**

- *Logical.* A separation reaches far below the pair it names. The pairs it settles are
  every subtype of one side against every subtype of the other, and its removal reopens
  all of them. The narrowing above kept three of nine pairs and reopened six.
- *Engine.* `disjointness_audit_test`'s `disjointness-coverage-ratchet` holds the starter
  KB's audit at its current values: a floor on the `:disjoint` pair count, a floor on the
  disjoint fraction, and a ceiling on the unknown fraction. A removed separation lowers all
  three. A type added in the same change whose pairs are mostly `:disjoint` raises the
  disjoint fraction, so the count floor catches a removal the two fractions pass. Lowering
  a floor is the change that names the pairs given up.
- *Maintenance.* A removal made to fix one pair silently reopens hundreds of unrelated
  ones, and nothing else in the KB reports them. The before-and-after counts make the loss
  visible at review.

**Why not the other ways.** Removing the separation and fixing the one witness that
prompted the removal leaves every other reopened pair `:unknown` with no decision.
Weakening a separation to `:default` reopens no pair at the contexts that believe it, and
it lets a context that denies the separation `:monotonic` defeat it there
([Strength](strength.md#catbus-principle)). The weakening is a decision about fiction,
not a removal.

**Audit.** The change states the `:disjoint` and `:unknown` pair counts before and after,
and names the lost pairs it does not restate.

## empty and nonempty

**Practice.** State `(nonempty T)` for a type known to have a member the KB does not name,
in the context where it has one. A type with a believed member, or a believed member of a
subtype, is answered nonempty with no sentence. State `(empty T)` only for a type that has
no member in the context it is stated in. Do not count a shared subtype as evidence of
overlap unless the subtype is known to be nonempty.

**Example.** `core.txt` partitions the unary predicates by emptiness and carries each
half along `genl` in the direction that is true by the definition of `genl`:

```clojure
(set/monotonic (partition unary_predicate empty nonempty))
(set/monotonic (transitiveInArgInverse empty 1 genl))
(set/monotonic (transitiveInArg nonempty 1 genl))
(set/forwardRule (implies (and (disjoint ?type ?type) (unary ?type))
                          (empty ?type)))
```

The `comment` on `empty` says that an empty claim holds for the context it is stated in:
`(empty hobbit)` holds in a context about the actual world, and `(nonempty hobbit)` in a
context about Middle-earth during a period when hobbits exist.

**What the engine concludes.** The session states one dog in the shipped KB, and reads
`nonempty` up and across the hierarchy with the support `argue` names. It places a type
below two separated types, states an `empty` type with a member, and then retracts the
dog.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxKinds CxWell) 'CxUniverse)
(def rex (v/assert kb '(dog Rex) 'CxKinds))

;; nonempty is computed from a believed member, up the genl edges
(map #(v/ask? kb (list 'nonempty %) 'CxKinds) '[dog mammal animal cat])   ;=> (true true true false)
(v/handle-of kb '(nonempty dog) 'CxKinds)                                  ;=> nil
(let [a (v/argue kb '(nonempty mammal) 'CxKinds)]
  (map :sentence (first (-> a :for-derivation first :supports))))
;=> ((dog Rex) (genl dog mammal))

;; a type below two separated types is concluded empty
(v/assert kb '(unary_predicate robot_dog) 'CxKinds)
(v/assert kb '(genl robot_dog dog) 'CxKinds {:strength :monotonic})
(v/assert kb '(genl robot_dog machine) 'CxKinds {:strength :monotonic})
(v/ask? kb '(empty robot_dog) 'CxKinds)                                    ;=> true
(:level (v/escalate kb '(empty robot_dog) 'CxKinds))                       ;=> 2

;; a stored empty beside a computed nonempty is no clash
(v/assert kb '(empty unicorn) 'CxKinds)
(v/assert kb '(unicorn Uni1) 'CxKinds)
(map #(v/ask? kb (list % 'unicorn) 'CxKinds) '[empty nonempty])           ;=> (true true)
(v/contradictions kb)                                                      ;=> []

;; retracting the member withdraws every nonempty answer it gave
(v/retract! kb rex)
(map #(v/ask? kb (list 'nonempty %) 'CxKinds) '[dog mammal animal cat])   ;=> (false false false false)
```

A second session reads the audit's witnesses in a bare KB. Two shared subtypes have no
known member, and the change states one subtype `nonempty` and names a member of the
other:

```clojure run
(def kb (v/open-kb {}))
(doseq [s '[(genl dog animal) (genl house building) (genl robot machine)
            (genl robot_dog dog) (genl robot_dog robot)
            (genl houseboat house) (genl houseboat vessel)]]
  (v/assert kb s 'CxAudit))
(defn witness [a b]
  (let [p (first (filter #(= #{a b} #{(:a %) (:b %)})
                         (:pairs-data (v/disjointness-audit kb 'CxAudit))))]
    [(:status p) (:witness p) (:via p)]))

;; a shared subtype that may be empty
(witness 'animal 'machine)                  ;=> [:orthogonal :unwitnessed-spec robot_dog]
(witness 'building 'vessel)                 ;=> [:orthogonal :unwitnessed-spec houseboat]

;; a known member of the subtype, and a named instance of both
(v/assert kb '(nonempty robot_dog) 'CxAudit)
(v/assert kb '(houseboat Ark) 'CxAudit)
(witness 'animal 'machine)                  ;=> [:orthogonal :shared-spec robot_dog]
(witness 'building 'vessel)                 ;=> [:orthogonal :shared-instance Ark]
```

**Why.**

- *Logical.* `(disjoint c c)` holds exactly when `c` has no instance, so an empty type is
  disjoint from everything, itself included. An empty type is also a subtype of every
  type. A shared subtype of `a` and `b` therefore shows an overlap only when it has a
  member.
- *Engine.* The forward rule concludes `(empty c)` for a type below two separated types,
  which the separation check reads as separated from itself. The rule needs the type
  declared `unary_predicate` and both edges `:monotonic`, and stores `(empty robot_dog)`
  in the context of the edges, where it answers at level 2. A stated `(disjoint c c)` is
  refused by `wff`. Emptiness descends `genl` and nonemptiness climbs it through the two
  preservation declarations.
- *Engine.* The engine answers `(nonempty c)` for a type with a believed member in a
  context the asking context sees, a member of a subtype included, and stores nothing for
  the answer
  ([inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md#what-a-computed-answer-rests-on)).
  `argue` names the member and the `genl` edges, and the answer withdraws when one of
  them goes, as every answer from `Rex` did.
- *Engine.* `disjointness-audit` reads a shared subtype with a known `(nonempty c)` as a
  `:shared-spec` witness. A shared subtype not provably empty and not known nonempty still
  reads `:orthogonal`, marked `:unwitnessed-spec`: the two types can overlap and the KB
  names no instance in the overlap. A pair whose only shared subtypes are provably empty
  stays `:unknown`. In the second session, `Ark` turns `building` and `vessel` from
  `:unwitnessed-spec` to `:shared-instance`.
- *Maintenance.* One type stated both `empty` and `nonempty` in contexts one reader sees is
  a disjointness clash through the partition, so a contradiction about emptiness is
  reported like any other. The engine does not detect a stored `(empty c)` beside a
  computed `(nonempty c)`: the partition check reads stored memberships, and the computed
  answer is not stored. `unicorn` answers both, and `contradictions` is empty.

**Why not the other ways.** Without emptiness named, an empty shared subtype would count as
an overlap witness, and the audit would report two disjoint types as overlapping. A
`(nonempty T)` stated in `CxUniverse` for a kind that exists only in some worlds claims
the kind has members in every context; the claim belongs to a context bounded to the world
and time where it holds.

**Audit.** For each `:unwitnessed-spec` entry, either state `(nonempty c)` for the shared
subtype in the context where it has a member, or name an instance of both types. No clash
reports a believed member beside a stated emptiness, so check each `(empty c)` the change
states by hand: `(v/ask? kb '(nonempty c) context)` at the same context answers false.
