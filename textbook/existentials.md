# Existentials

- **Covers:** a rule whose consequent says that some filler exists; the skolem witness a
  forward firing mints for it; keeping the witness from re-firing its own rule; and the
  `predAll` *Exists* declarations, which record the same kind of requirement and derive
  nothing.
- **Not here:** a function that names a unique filler (`TimeOfFn`) →
  [Functions](functions.md); the `predAllSpecified` audit for a determinate filler and the
  `predAllInstance` generator → [Claims about kinds](claims-about-kinds.md); a negated existential
  in an antecedent → [Negation](negation.md).
- **Assumes:** [Claims about kinds](claims-about-kinds.md), [Functions](functions.md),
  [Rules](rules.md).

A KB often knows that something exists without knowing which thing it is: every mammal
has a parent, and the KB holds the parents of few. Two forms state that. A head
existential in a forward rule makes the engine mint a witness per member and reason about
it. An *Exists* declaration, one of the `predAll` family
([Claims about kinds](claims-about-kinds.md#the-predall-family)), records the requirement,
and an audit reports the members that lack a filler.

## A head existential

**Practice.** When every member of a type has some filler the KB does not name, and the
application needs to reason about that filler, write the consequent as
`(exists ?y C)` in a forward rule. Wrap the rule in `set/forwardRule`: a bare `implies` is
backward-only, and only a forward firing mints a witness.

**Example.** A composed rule over `organism.txt`'s `mammal` and `life.txt`'s `parentOf`:

```clojure composed
(set/forwardRule (implies (and (mammal ?x)) (exists ?p (parentOf ?p ?x))))
```

Fired on a believed `(mammal TmpRex)`, the rule derives `(parentOf K TmpRex)`, where `K`
is a `nat/` constant standing for the parent that exists.

**What the engine concludes.** The session fires the rule on one mammal, mints the same
witness in a second KB that receives the fact first, and states a bare rule and a
conjunctive consequent beside it. The change retracts the mammal.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(set/forwardRule (implies (and (mammal ?x)) (exists ?p (parentOf ?p ?x)))) 'CxEx)
(def rex (v/assert kb '(mammal Rex) 'CxEx))
(def k (get (first (v/query kb '(parentOf ?p Rex) 'CxEx)) '?p))

;; the witness is a NAT over the rule, its index and the frontier value
(let [f (get (first (v/query kb (list 'natFormula k '?f) 'CxEx)) '?f)] [(first f) (nth f 2) (nth f 3)])
;=> [SkolemFn 0 Rex]
[(v/ask? kb (list 'equals k 'Bob) 'CxEx) (v/ask? kb (list 'different k 'Bob) 'CxEx)]
;=> [false false]

;; the other arrival order mints the same constant
(def kb2 (v/open-kb {:space 2}))
(v/assert kb2 '(mammal Rex) 'CxEx)
(v/assert kb2 '(set/forwardRule (implies (and (mammal ?x)) (exists ?p (parentOf ?p ?x)))) 'CxEx)
(= k (get (first (v/query kb2 '(parentOf ?p Rex) 'CxEx)) '?p))   ;=> true

;; a bare rule proves the existence when asked, and mints nothing
(v/assert kb '(implies (and (bird ?x)) (exists ?p (parentOf ?p ?x))) 'CxEx)
(v/assert kb '(bird Tweety) 'CxEx)
[(v/query kb '(parentOf ?p Tweety) 'CxEx) (v/query? kb '(parentOf ?p Tweety) 'CxEx {:max-depth 1})]
;=> [() true]

;; a conjunction gives both conjuncts one witness
(v/assert kb '(set/forwardRule (implies (and (dog ?x)) (exists ?c (and (wears ?x ?c) (collar ?c)))))
          'CxEx)
(v/assert kb '(dog Fido) 'CxEx)
(count (v/query kb '[(wears Fido ?c) (collar ?c)] 'CxEx))   ;=> 1

;; an unmarked variable and a constant binder are refused
(defn refusal [s]
  (try (v/assert kb s 'CxEx) (catch clojure.lang.ExceptionInfo e (:type (ex-data e)))))
(map refusal '[(set/forwardRule (implies (and (mammal ?x)) (exists ?p (parentOf ?q ?x))))
               (set/forwardRule (implies (and (mammal ?x)) (exists Bob (parentOf Bob ?x))))])
;=> (:not-range-restricted :not-well-formed)

;; the witness's facts rest on the member's
(v/retract! kb rex)
[(v/query kb '(parentOf ?p Rex) 'CxEx) (v/query kb (list 'natFormula k '?f) 'CxEx)]
;=> [() ()]
```

**Why.**

- *Logical.* The consequent says "some `?p`", and the witness is a name for that some. The
  witness states no identity: the unique-name assumption is suspended for it, so neither
  `(equals K Bob)` nor `(different K Bob)` is provable until a `rewriteOf` or a merge
  identifies the two.
- *Engine.* The witness is the NAT `(SkolemFn <rule-digest> <index> <frontier values>)`,
  reified through the ordinary NAT path. The rule digest is a hash of the rule's
  canonical antecedents, consequent and context. The frontier values are the antecedent
  bindings of the consequent's other variables, here `Rex`. Re-firing on the same binding
  resolves to the same constant, so the forward fixpoint converges, and the second KB
  minted the witness under the same spelling.
- *Engine.* A bare `implies` is backward-only. A backward proof answers a goal with a
  fresh variable in the head variable's place, so `query?` at depth 1 answers true and no
  `(parentOf K Tweety)` is stored.
- *Engine.* Range restriction exempts only the variables the `exists` names, so a typo
  that leaves another consequent variable unbound is still refused
  `:not-range-restricted`. A constant in the binder is refused `:not-well-formed`.
- *Engine.* The witness's facts are justified by the antecedent facts and the rule, as any
  derived fact is. Retracting `(mammal Rex)` withdraws `(parentOf K Rex)`, and the NAT
  orphan sweep removes `K`'s `natFormula`.
- *Logical.* `(exists ?c (and (wears ?x ?c) (collar ?c)))` gives both conjuncts the
  same witness, so the rule states several facts about one filler.

**Why not the other ways.** A named individual per member, asserted by hand, states that
the parent is a determinate thing the author can name, and every member needs its own
sentence. A function applied to the member names one filler per member, which a type with
two parents per member does not have; a function belongs where the filler is determined.
A child can have more than one mother, so the KB ships no function naming a child's
mother, and a parent stays an existential ([Functions](functions.md)). A rule with an
unmarked variable in its consequent is refused at assert.

**Audit.** For each head existential, confirm that the rule is forward and that the
application reads the witness's facts. When nothing reads them, the requirement is an
*Exists* declaration instead (below).

## The witness does not re-fire its rule

**Practice.** Do not state in the consequent a fact about the witness that satisfies the
rule's own antecedent.

**Example.** The consequent below makes the witness a `mammal`, which the antecedent
reads:

```clojure composed
(set/forwardRule (implies (and (mammal ?x)) (exists ?p (and (parentOf ?p ?x) (mammal ?p)))))
```

**What the engine concludes.** The session states a rule whose witness is itself a mammal,
and one mammal. The change retracts the mammal.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(set/forwardRule (implies (and (mammal ?x)) (exists ?p (and (parentOf ?p ?x) (mammal ?p)))))
          'CxEx)
(def max-h (v/assert kb '(mammal Max) 'CxEx))

;; each witness fires the rule again, until the term-nesting bound stops the chain
[(count (v/query kb '(parentOf ?p ?c) 'CxEx)) (count (v/query kb '(mammal ?m) 'CxEx))]
;=> [8 9]

(v/retract! kb max-h)
[(count (v/query kb '(parentOf ?p ?c) 'CxEx)) (count (v/query kb '(mammal ?m) 'CxEx))]
;=> [0 0]
```

**Why.**

- *Logical.* "Every mammal has a mammal parent" is true, and an infinite model satisfies
  it. A finite KB cannot hold that model.
- *Engine.* The consequent makes `K` a `mammal`, which fires the rule on `K`, mints a
  parent for `K`, and repeats. Each round is a new binding, so each mints a new witness.
  The run stops only at the forward chainer's term-nesting bound (`:max-term-depth`, 8 by
  default), past which a firing places nothing. An explicit `forward-chain` run counts
  those firings in its `:term-cut` result.
- *Maintenance.* The cut chain holds 8 witnesses no author asked for, and the depth at
  which it stopped depends on the bound, not on the knowledge. The chain rests on Max, so
  retracting Max removes all of it.

**Why not the other ways.** State the witness's type with an argument declaration: with
`(arg parentOf 1 organism)` visible, the parent's type is read from the declaration at
the position it fills ([Argument types](argument-types.md)), and no rule fires on it:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(arg parentOf 1 organism) 'CxEx)
(v/assert kb '(set/forwardRule (implies (and (mammal ?x)) (exists ?p (parentOf ?p ?x)))) 'CxEx)
(v/assert kb '(mammal Max) 'CxEx)
(def k (get (first (v/query kb '(parentOf ?p Max) 'CxEx)) '?p))
(v/ask? kb (list 'organism k) 'CxEx)                        ;=> true
(count (v/query kb '(parentOf ?p ?c) 'CxEx))                ;=> 1
```

Where the type the witness needs would re-fire the rule, state the requirement as an
*Exists* declaration, which mints nothing.

**Audit.** For each conjunct of a head existential's consequent, check that no rule in the
same context takes it as an antecedent that leads back to the same rule.

## The *Exists* declarations

**Practice.** When the KB should record that every member has some filler, with no
witness minted, state the matching *Exists* declaration: `predAllExists`,
`predExistsAll`, `predExistsInstance` or `predInstanceExists`. Name a known filler with
the cell's placeholder functor when the author wants the requirement met in the KB
without a determinate term.

**Example.** A composed declaration over `life.txt`'s `childOf`, whose first argument is
the child:

```clojure composed
(predAllExists childOf mammal mammal)
```

It states that for every `x` in `mammal` there is a `y` in `mammal` with
`(childOf x y)`. `(PredAllExistsFn childOf mammal mammal TmpRex)` names the filler the
declaration requires of `TmpRex`.

**What the engine concludes.** The session states the declaration, two mammals and one
`childOf` tuple. The change names the second mammal's filler with the placeholder.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEx CxWell) 'CxUniverse)
(def decl '(predAllExists childOf mammal mammal))
(v/assert kb decl 'CxEx)
(v/assert kb '(mammal Rex) 'CxEx)
(v/assert kb '(mammal Max) 'CxEx)
(v/assert kb '(childOf Rex Max) 'CxEx)

;; the declaration derives nothing, and the audit names the member with no filler
(v/ask kb '(childOf Max ?y) 'CxEx)                          ;=> ()
(v/exists-violations kb decl 'CxEx)
;=> {:status :audited, :violations #{Max}}

;; a tuple to the placeholder for Max counts as a filler
(v/assert kb '(childOf Max (PredAllExistsFn childOf mammal mammal Max)) 'CxEx)
(v/exists-violations kb decl 'CxEx)
;=> {:status :audited, :violations #{}}
```

**Why.**

- *Logical.* The declaration states the same requirement a head existential states, with
  the universal outscoping the existential.
- *Engine.* The four *Exists* relations derive nothing ([Claims about
  kinds](claims-about-kinds.md#the-predall-family)), so the declaration answers no
  `childOf` goal. `exists-violations` returns the members of the universal collection with
  no believed tuple to a member of the filler collection. A tuple to the placeholder for
  that member counts as a filler, and so does a tuple to any member of the filler
  collection, a skolem witness included. `all-specified-violations` audits every visible
  *Exists* declaration beside the *Specified* ones ([Claims about
  kinds](claims-about-kinds.md)).
- *Engine.* The placeholders are `unreifiable_function`s, so a ground application stays a
  structural NAT the reader sees inside the sentence. The engine never asserts one.
- *Engine.* The audit reads once per member of the universal collection plus once per
  candidate filler, so it runs at a checkpoint and never at the write.

**Why not the other ways.** A head existential for a requirement nothing reasons from
mints one witness per member and stores its facts. A plain rule with a variable functor
in its consequent is a candidate for a goal on every predicate
([Claims about kinds](claims-about-kinds.md#the-predall-family)).

**Audit.** Run `exists-violations` for each new *Exists* declaration over the change's
test-world, and account for each member it returns.

## Existence or a determinate filler

**Practice.** Choose by what the requirement asks. When it asks that some filler exist,
use a head existential or an *Exists* declaration. When it asks that the KB name the
filler, use `predAllSpecified` ([Claims about kinds](claims-about-kinds.md)).

**Example.** A composed pair over temporaries states both requirements of one relation:
that every shepherd owns some dog, and that the KB names it.

```clojure composed
(predAllExists tmpOwnsDog tmp_shepherd dog)
(predAllSpecified tmpOwnsDog tmp_shepherd)
```

**What the engine concludes.** The session mints a dog for each shepherd and states both
audits of the requirement. The change names one shepherd's dog with the placeholder.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxEx CxWell) 'CxUniverse)
(v/assert kb '(set/forwardRule (implies (and (shepherd ?x)) (exists ?d (and (owns ?x ?d) (dog ?d)))))
          'CxEx)
(v/assert kb '(predAllExists owns shepherd dog) 'CxEx)
(v/assert kb '(predAllSpecified owns shepherd) 'CxEx)
(v/assert kb '(shepherd Ann) 'CxEx)
(v/assert kb '(shepherd Bob) 'CxEx)

;; the witnesses satisfy the existence requirement and not the determinate one
(v/exists-violations kb '(predAllExists owns shepherd dog) 'CxEx)
;=> {:status :audited, :violations #{}}
(v/specified-violations kb 'owns 'shepherd 'CxEx)
;=> {:status :audited, :violations #{Ann Bob}}

;; a placeholder an author wrote is determinate
(v/assert kb '(owns Ann (PredAllExistsFn owns shepherd dog Ann)) 'CxEx)
(v/specified-violations kb 'owns 'shepherd 'CxEx)
;=> {:status :audited, :violations #{Bob}}
```

**Why.** The two audits read the same tuples and disagree about one kind of filler. The
engine counts a skolem witness as a member of `indeterminate_term`, so the witness
satisfies an *Exists* audit and fails a *Specified* one. The membership is read off the
`SkolemFn` expression the witness was minted from and is never a stored fact.
[#285](https://github.com/vaelii/vaelii/issues/285) records that the quotation of a
witness, not the witness, is the indeterminate term. A placeholder an author wrote down is
determinate and satisfies both. A further kind joins the indeterminate category with
`(genl NewKind indeterminate_term)`.

**Why not the other ways.** A *Specified* declaration for a requirement that asks only for
existence reports every member whose filler is a witness, as Ann and Bob are reported,
though the source names no filler to add. An *Exists* declaration for a requirement that
asks the KB to name the filler passes every member a witness serves, and reports none.

**Audit.** For each requirement the change states, name the class it belongs to and the
audit that checks it.
