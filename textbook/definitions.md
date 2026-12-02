# Definitions

- **Covers:** stating a type's membership condition with `defnNecessary`, `defnSufficient`
  and `defnIff`; the forward rules a definition expands into; a condition built from
  computed predicates; the open-world reading and the one negative answer a definition
  gives; a `:monotonic` definition deciding a literal value at the argument check; and the
  audit that finds a definition whose two halves disagree.
- **Not here:** stating a term's comment as facts and rules in general →
  [Comments](comments.md); the `genl` parent and the differentia of a type →
  [The differentia](differentia.md), [The parent](parent.md); argument-type declarations →
  [Argument types](argument-types.md); a negative conclusion drawn from absence →
  [Negation](negation.md).
- **Assumes:** [Asking the KB](asking.md), [Argument types](argument-types.md),
  [Strength](strength.md), [Rules](rules.md).

A type is a unary predicate, and `genl` places it among other types. Neither says what it
takes to be a member. The three `defn*` relations do: each names a type and a condition
on the member, written over the variable `?x`, and points the condition in one direction
or both.

| sentence | reading | expands to |
|---|---|---|
| `(defnNecessary T C)` | every member satisfies `C` | `(implies (T ?x) C)` |
| `(defnSufficient T C)` | whatever satisfies `C` is a member | `(implies C (T ?x))` |
| `(defnIff T C)` | both | both rules, nothing more |

## Necessary, sufficient or both

*The definitional form of **represent the definition***

**Practice.** When a type's comment states a condition every member meets, state it as a
`defnNecessary`. When the comment states a condition that makes a thing a member, state
it as a `defnSufficient`. Write the condition over `?x` and over no other free variable.
When the condition is a single type literal, state a `genl` edge instead.

**Example.** `core.txt` defines each sign-refined integer type both ways:

```clojure
(defnSufficient positive_integer (and (integer ?x) (greaterThan ?x 0)))
(defnNecessary  positive_integer (and (integer ?x) (greaterThan ?x 0)))
```

**What the engine concludes.** The session states a necessary condition of residence,
one member and one resident. The change adds the sufficient direction.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(defnNecessary dover_resident (livesIn ?x Dover)) 'CxDefn)
(v/assert kb '(dover_resident Ann) 'CxDefn)
(v/assert kb '(livesIn Bob Dover) 'CxDefn)

;; a necessary condition runs from the member to the condition only
[(v/ask? kb '(livesIn Ann Dover) 'CxDefn) (v/ask? kb '(dover_resident Bob) 'CxDefn)]
;=> [true false]

;; a condition that does not name ?x is refused
(try (v/assert kb '(defnNecessary dover_resident (livesIn Ann Dover)) 'CxDefn)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-well-formed

;; the sufficient direction makes the condition enough for membership
(v/assert kb '(defnSufficient dover_resident (livesIn ?x Dover)) 'CxDefn)
(v/ask? kb '(dover_resident Bob) 'CxDefn)                   ;=> true
```

**Why.**

- *Logical.* A necessary condition and a sufficient one are different claims. Ann is a
  member, so she lives in Dover. Bob lives in Dover, and the necessary condition alone
  does not make him a member. Stating each direction the meaning has, and no direction it
  lacks, keeps the KB from concluding membership for a thing that merely meets an
  obligation of members.
- *Engine.* A condition that does not mention `?x` is refused with
  `:type :not-well-formed`. Such a condition says nothing about the member. It would
  expand to a rule that concludes its consequent for every member (necessary) or to a rule
  that is not range-restricted (sufficient).
- *Maintenance.* A reviewer identifies a `defn*` fact as a definition from its functor,
  and the query-time provers, the argument check and `kb-integrity` treat it as one. They
  treat a hand-written rule with the same content as a rule.

**Why not the other ways.** A `defnNecessary` whose condition is one type literal says
what a `genl` edge says. The edge is held in the cached `genl` closure and answers a
membership in the supertype by subsumption, with nothing stored per member. The
definition expands to a forward rule that stores one derived membership per member, and
`disjointness-audit`, `direct-genls` and every separation check read the edge, not the
rule. A sufficient condition stated only because it is true, with no reader that needs
the membership, is paid on every load. `core.txt`'s note on the exact arity classes
records the price of six such conditions, `binary_predicate` from an arity of 2 among
them: 36 memberships and 748 justifications in the shipped starter, and 600 ms on a 3.2 s
load. The file states none of the six.

**Audit.** For each sentence of a new type's comment that states a membership condition,
the block holds the `defn*` fact in the direction the sentence states, or a `genl` edge
for a single-literal condition.

## The expansion is a derived rule

**Practice.** State a definition whose condition reads stored predicates in the context
whose facts it should reach, at the strength its truth has. Let the expansion produce the
rules; do not also write them.

**Example.** The `comment` on `defnSufficient` in `core.txt` states the expansion:
"Expands to the forward rule (implies ?condition (?collection ?x)), so a thing meeting the
condition is concluded a member." A composed residence definition over `life.txt`'s
`livesIn`:

```clojure composed
(defnSufficient tmp_dover_resident (livesIn ?x TmpDover))
```

**What the engine concludes.** The session states one resident before a sufficient
definition and one after it, then a denial, a context below the definition's and a context
that does not see it. The change retracts the definition.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(livesIn Bob Dover) 'CxDefn)
(def dh (v/assert kb '(defnSufficient dover_resident (livesIn ?x Dover)) 'CxDefn))
(v/assert kb '(livesIn Cy Dover) 'CxDefn)

;; both arrival orders conclude, each from the condition fact alone
[(v/ask? kb '(dover_resident Bob) 'CxDefn) (v/ask? kb '(dover_resident Cy) 'CxDefn)]
;=> [true true]
(let [g (v/why kb (v/handle-of kb '(dover_resident Bob) 'CxDefn) {:content? true})]
  (map :because (get-in g [:nodes (:root g) :support])))
;=> ([(ist CxDefn (livesIn Bob Dover))])

;; the minted rule is :default, so a :monotonic denial defeats its conclusion
(v/assert kb '(not (dover_resident Cy)) 'CxDefn {:strength :monotonic})
(:reason (v/why-not kb '(dover_resident Cy) 'CxDefn))       ;=> :defeated

;; a context below the definition's is reached, and a context that does not see it is not
(v/assert kb '(genlCx CxTown CxDefn) 'CxUniverse)
(v/assert kb '(livesIn Dee Dover) 'CxTown)
(v/assert kb '(livesIn Eve Dover) 'CxSuburb)
[(v/ask? kb '(dover_resident Dee) 'CxTown) (v/ask? kb '(dover_resident Eve) 'CxSuburb)]
;=> [true false]

;; retracting the definition withdraws every conclusion of its rule
(v/retract! kb dh)
[(v/ask? kb '(dover_resident Bob) 'CxDefn) (v/ask? kb '(dover_resident Dee) 'CxTown)]
;=> [false false]
```

**Why.**

- *Engine.* The companion rule is justified by the `defn*` fact alone. `why` of a
  membership names the condition fact the rule fired on.
  Retracting the definition takes the rule out, and the JTMS relabel takes out every
  conclusion the rule licensed.
- *Engine.* The mint's strength is capped at the definition's own class, so a `:default`
  definition mints a `:default` rule, and a `:monotonic` denial defeats what it concludes
  ([Belief and defeat](belief-and-defeat.md#three-verdicts)). A conjunctive necessary
  condition splits into one rule per conjunct, and a disjunctive sufficient condition into
  one rule per alternative ([Rules](rules.md#canonical-form)).
- *Context.* The companion rule is stored in the definition's context. It fires on a
  fact in any context below, and places the conclusion where the rule and the fact are
  both seen ([Rules](rules.md#placement-a-rule-names-no-target-context)). A definition in
  one context does not reach a member stated in a context that does not see it.
- *Order independence.* Asserting the definition seeds its rule over the facts already
  stored, and a fact arriving later triggers the indexed rule, so Bob and Cy are concluded
  alike.

**Why not the other ways.** A hand-written rule beside the definition is a second source
for the same conclusions. Retracting the definition then leaves the hand-written rule
concluding:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(livesIn Bob Dover) 'CxDefn)
(def dh (v/assert kb '(defnSufficient dover_resident (livesIn ?x Dover)) 'CxDefn))
(v/assert kb '(set/forwardRule (implies (livesIn ?x Dover) (dover_resident ?x))) 'CxDefn)
(v/retract! kb dh)
(v/ask? kb '(dover_resident Bob) 'CxDefn)                   ;=> true
```

`kb-integrity`'s `:definition-inconsistencies` and the definition provers never read the
hand-written rule.

**Audit.** `git grep` the change for a rule whose antecedent and consequent restate a
`defn*` fact in the same file, and drop it.

## A computed condition

**Practice.** The two definition provers read bare `defnSufficient` and `defnNecessary`
facts and do not read a `defnIff`. While that absence holds, state a condition whose every
conjunct is computed (a value kind such as `integer` or `string`, a comparison,
`matchesPattern`) as the bare pair, as `core.txt` does.

**Example.** `core.txt` states each sign-refined integer type as the pair:

```clojure
(defnSufficient non_negative_integer (and (integer ?x) (greaterThan ?x -1)))
(defnNecessary  non_negative_integer (and (integer ?x) (greaterThan ?x -1)))
```

**What the engine concludes.** The session defines a digit by a `defnIff` over computed
predicates. The change states the same condition as the bare pair.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(defnIff digit (and (integer ?x) (greaterThan ?x -1) (lessThan ?x 10))) 'CxDefn)
[(v/ask? kb '(digit 4) 'CxDefn) (v/ask? kb '(not (digit 12)) 'CxDefn)]   ;=> [false false]

;; the bare pair: the two definition provers answer at the read
(v/assert kb '(defnSufficient digit (and (integer ?x) (greaterThan ?x -1) (lessThan ?x 10))) 'CxDefn)
(v/assert kb '(defnNecessary digit (and (integer ?x) (greaterThan ?x -1) (lessThan ?x 10))) 'CxDefn)
[(v/ask? kb '(digit 4) 'CxDefn) (v/ask? kb '(not (digit 12)) 'CxDefn)]   ;=> [true true]
(:level (v/escalate kb '(digit 4) 'CxDefn))                 ;=> 6
(v/handle-of kb '(digit 4) 'CxDefn)                         ;=> nil
```

**Why.**

- *Engine.* A computed predicate has no stored extent, so no conjunct of such a condition
  binds `?x`, and the sufficient half expands to no forward rule, so `(digit 4)` has no
  handle. Membership is answered where the question is asked, at level 6, the registry
  without rule expansion ([Asking the KB](asking.md#the-level-that-answers)).
  `DefnSufficientProver` substitutes the goal's argument into the sufficient conditions
  of `T` and of each type below `T`. `DefnNecessaryNegationProver` answers a ground
  `(not (T a))` from a necessary condition of `T` or of a type above it that evaluates
  false for `a`.
- *Engine.* Both provers read the bare `defnSufficient` and `defnNecessary` facts only.
  The argument check reads a `defnIff` as both halves, and neither prover reads it, so the
  `defnIff` alone answered neither `(digit 4)` nor `(not (digit 12))`.
- *Logical.* The pair states the same two claims a `defnIff` states.

**Why not the other ways.** A forward rule cannot fire on a condition nothing stores.
Asserting the computed memberships as facts (`(digit 4)` and so on) stores one sentex per
value for a set the evaluables already decide.

**Audit.** For each `defnIff` in the change, check whether a conjunct of its condition is
a stored predicate. When none is, restate the definition as the bare pair while the
provers read no `defnIff`.

## Open world, and the one negative answer

**Practice.** Read a `defnIff` and a `defnSufficient` as open-world. Over a stored
predicate, `DefnNecessaryNegationProver` reads a missing condition fact as failing and
denies membership. While the prover reads absence that way, keep a bare `defnNecessary` to
a condition the evaluables decide. When an
application needs a negative conclusion from the absence of a condition, state the
negation as knowledge: an `unknown` antecedent, or a `disjoint` declaration and a stated
`not` ([Negation](negation.md)).

**Example.** The `comment` on `defnIff` in `core.txt` states the open-world reading: "it
does not close the collection's complement, so a thing whose condition is merely unknown
is neither concluded a member nor concluded a non-member".

**What the engine concludes.** The session states a residence `defnIff` and the digit
pair, and asks about a term the KB is silent about. The change states a digit the
necessary condition rules out.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(defnIff dover_resident (livesIn ?x Dover)) 'CxDefn)
(v/assert kb '(defnSufficient digit (and (integer ?x) (greaterThan ?x -1) (lessThan ?x 10))) 'CxDefn)
(v/assert kb '(defnNecessary digit (and (integer ?x) (greaterThan ?x -1) (lessThan ?x 10))) 'CxDefn)

;; silence about the condition: neither a member nor a non-member
(:verdict (v/argue kb '(dover_resident Zed) 'CxDefn))      ;=> :unknown

;; a necessary that evaluates false: a denial computed at the read
(:verdict (v/argue kb '(digit 12) 'CxDefn))                 ;=> :false
(v/handle-of kb '(not (digit 12)) 'CxDefn)                  ;=> nil

;; a stated member against the failing necessary: the KB answers both
(v/assert kb '(digit 12) 'CxDefn)
(:verdict (v/argue kb '(digit 12) 'CxDefn))                 ;=> :contradiction
(v/contradictions kb)                                       ;=> []
```

A bare `defnNecessary` over a stored predicate reads the absence of its condition as a
failure. The second session asks about a term the KB says nothing about, then states the
condition of it:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(defnNecessary voter (registeredIn ?x Dover)) 'CxDefn)
(:verdict (v/argue kb '(voter Zed) 'CxDefn))                ;=> :false
(v/assert kb '(registeredIn Zed Dover) 'CxDefn)
(:verdict (v/argue kb '(voter Zed) 'CxDefn))                ;=> :unknown
```

**Why.**

- *Logical.* A `defnIff` is the conjunction of its two rules, and neither rule says "and
  nothing else is a member". Zed is a thing the KB is silent about, so `argue` answers
  `:unknown` ([Asking the KB](asking.md#cut-not-false)).
- *Engine.* The one negative answer comes from `DefnNecessaryNegationProver`. It climbs
  the reflexive `genl` ancestor set and answers `(not (T a))` at the first necessary
  condition that does not hold for `a`. The answer is computed at the read, so
  `(not (digit 12))` has no handle. A KB that states `(T a)` against a failing necessary
  keeps both, `argue` answers `:contradiction`, and `contradictions` lists no nogood,
  because the denial is not stored.
- *Engine.* The prover reads the condition two-valued: a condition not derivable at
  level 6 counts as failing. Over computed predicates, not derivable and false are the
  same answer. Over a stored predicate, the absence of the condition fact answers the
  denial, and stating the fact withdraws it, as the voter session shows.
- *Engine.* The engine's open-world contract for the definition relations says the
  absence of a condition concludes nothing
  ([defns.md](https://github.com/vaelii/vaelii/blob/main/docs/defns.md#open-world-and-the-one-negative-answer)).
  The denial over a stored predicate departs from that contract.

**Why not the other ways.** A bare `defnNecessary` over a stored predicate denies
membership to every term whose condition fact the KB lacks, while the prover reads absence
as failure. The arrival of the fact withdraws the denial, as the voter session shows. Each
such negative reports a condition fact the KB lacks, not a property of the term.

**Audit.** For each negative conclusion the change expects from a definition, name the
necessary condition that fails, or the `unknown` or `disjoint` that states it. For each
bare `defnNecessary` whose condition reads a stored predicate, `argue` membership of a term
the KB says nothing about; a `:false` there is the absence reading.

## A definition at the argument check

**Practice.** When an argument position takes literal values of a type the KB defines,
state the type's definition at `:monotonic` with every conjunct evaluable, so the
argument check decides each value by the definition.

**Example.** A composed definition of a temporary string type placed under `thing`, with
an argument declaration that reads it:

```clojure composed
(genl tmp_zip_code thing)
(set/monotonic (defnSufficient tmp_zip_code (matchesPattern ?x "\\d{5}")))
(set/monotonic (defnNecessary tmp_zip_code (matchesPattern ?x "\\d{5}")))
(arg tmpPostalCodeOf 2 tmp_zip_code)
```

**What the engine concludes.** The session places the type under `thing`, states the
definition at `:default` and two values. The change states the definition at
`:monotonic` in its place.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDefn CxWell) 'CxUniverse)
(v/assert kb '(genl tmp_zip_code thing) 'CxDefn)
(def sh (v/assert kb '(defnSufficient tmp_zip_code (matchesPattern ?x "\\d{5}")) 'CxDefn))
(def nh (v/assert kb '(defnNecessary tmp_zip_code (matchesPattern ?x "\\d{5}")) 'CxDefn))
(v/assert kb '(arg tmpPostalCodeOf 2 tmp_zip_code) 'CxDefn)
(v/assert kb '(tmpPostalCodeOf Dover "19901") 'CxDefn)
(v/assert kb '(tmpPostalCodeOf Ely "CB7") 'CxDefn)

;; a :default definition decides nothing, and the value's kind convicts both
[(v/ask? kb '(tmpPostalCodeOf Dover "19901") 'CxDefn) (v/ask? kb '(tmpPostalCodeOf Ely "CB7") 'CxDefn)]
;=> [false false]
(let [r (v/why-not kb '(tmpPostalCodeOf Dover "19901") 'CxDefn)]
  [(:reason r) (:expected (:conviction r))])
;=> [:inert tmp_zip_code]

;; the same definition at :monotonic admits the value its pattern matches
(v/retract! kb sh)
(v/retract! kb nh)
(v/assert kb '(defnSufficient tmp_zip_code (matchesPattern ?x "\\d{5}")) 'CxDefn {:strength :monotonic})
(v/assert kb '(defnNecessary tmp_zip_code (matchesPattern ?x "\\d{5}")) 'CxDefn {:strength :monotonic})
[(v/ask? kb '(tmpPostalCodeOf Dover "19901") 'CxDefn) (v/ask? kb '(tmpPostalCodeOf Ely "CB7") 'CxDefn)]
;=> [true false]
```

**Why.**

- *Engine.* An argument declaration judges a literal value by its kind. `tmp_zip_code`
  sits under `thing` with no `genl` edge to `string`, so the kind convicts every string
  under it, and `assert` holds both facts inert
  ([Argument types](argument-types.md#arg-and-genlarg)).
- *Engine.* A `:monotonic` definition decides before the kind. A failing necessary of a
  strict supertype convicts first. Otherwise a sufficient of the type or a subtype, true
  on the value, admits. Otherwise the type's own failing necessary convicts, and otherwise
  the value's kind decides. `"19901"` matches the pattern and is admitted, and `"CB7"`
  fails the necessary and stays inert.
- *Engine.* A `:default` definition is defeasible, so it decides nothing. A conjunct naming
  a stored predicate cannot be tested on a literal and decides nothing either.

**Why not the other ways.** A `genl` edge from the type to `string` admits every string,
so the declaration would admit a value the pattern rejects.

**Audit.** For each argument position typed by a defined type, confirm the definition's
strength with `find-sentexes` and that each conjunct is evaluable.

## The two halves agree

**Practice.** Run `kb-integrity` over a finite set of candidate values for every defined
type the change adds or edits, and resolve each `:definition-inconsistencies` finding.

**Example.** One call checks the defined types a context sees over three candidate values:

```clojure composed
(v/kb-integrity kb #{-3 4 12} 'CxTmpDefn {:categories #{:definition-inconsistencies}})
```

**What the engine concludes.** The session states a digit's sufficient condition without
its lower bound, beside the full necessary condition. The change replaces the sufficient
condition with one the necessary agrees with.

```clojure run
(def kb (v/open-kb {}))
(def bad (v/assert kb '(defnSufficient digit (and (integer ?x) (lessThan ?x 10))) 'CxDefn))
(v/assert kb '(defnNecessary digit (and (integer ?x) (greaterThan ?x -1) (lessThan ?x 10))) 'CxDefn)

;; the sufficient admits -3 and the necessary denies it
[(v/ask? kb '(digit -3) 'CxDefn) (v/ask? kb '(not (digit -3)) 'CxDefn)]   ;=> [true true]
(map (juxt :collection :term)
     (:definition-inconsistencies
      (v/kb-integrity kb #{-3 4 12} 'CxDefn {:categories #{:definition-inconsistencies}})))
;=> ([digit -3])

;; a sufficient condition inside the necessary one
(v/retract! kb bad)
(v/assert kb '(defnSufficient digit (and (integer ?x) (greaterThan ?x -1) (lessThan ?x 10))) 'CxDefn)
[(v/ask? kb '(digit -3) 'CxDefn) (v/ask? kb '(not (digit -3)) 'CxDefn)]   ;=> [false true]
(map (juxt :collection :term)
     (:definition-inconsistencies
      (v/kb-integrity kb #{-3 4 12} 'CxDefn {:categories #{:definition-inconsistencies}})))
;=> ()
```

**Why.** A finding is a `[type term]` pair for which a sufficient condition of the type or
a subtype passes and the type's own necessary condition fails, so the definition provers
answer both `(T a)` and `(not (T a))`. The category covers every type a visible
`defnSufficient` names and each type above it, and reads only. The finding names `-3`
from the candidate set, and `4` and `12` pass or fail both halves alike.

**Why not the other ways.** A definition reviewed by reading its two halves misses a value
one half admits and the other denies, as `-3` is for the first sufficient condition. A
`defnIff` states one condition for both halves, and over computed predicates no prover
reads it ([above](#a-computed-condition)).

**Audit.** The `:definition-inconsistencies` category is empty for the change's
candidate terms, or each finding has its fix in the diff.
