# Negation

- **Covers:** the choice between a stated `not` and negation as failure; `unknown`,
  `thereExists` and `forall` in a rule antecedent; the closed, bound form each one needs;
  the `closed_extent_predicate` and `closedExtentForArg` grants; and the denial a
  separation answers with no stored negative.
- **Not here:** recording a declined modelling decision as a `not` →
  [The vocabulary change](vocab-pr.md); a rule-level exception → [Exceptions](exceptions.md); the
  negative answer a definition gives → [Definitions](definitions.md); the separations
  themselves → [Disjointness](disjointness.md).
- **Assumes:** [Truth, not provability](truth-not-provability.md), [Asking the KB](asking.md),
  [Rules](rules.md), [Exceptions](exceptions.md).

The KB is open-world. A sentence nobody stated and nothing derives is unknown, not false
(**truth, not provability**). Three mechanisms let a KB say otherwise, each in a
different place: a stated `(not S)` is a fact, an `(unknown S)` antecedent makes one rule
read absence, and a closed-extent grant makes one predicate's extent complete in one
context.

## A stated `not` or an `unknown`

**Practice.** When `S` is false, state `(not S)` or a rule that concludes it. When a rule
should conclude only while `S` is not derivable, write `(unknown S)` as its antecedent.

**Example.** `CxBiology.txt` concludes a stated negative:

```clojure
(set/forwardRule (implies (and (dead ?x)) (not (alive ?x))))
```

`CxChange.txt` states with negation as failure that a fluent the narrative states as the
case initially holds at a moment unless an event ended it at a moment the KB does not
place at or after that one. [Change over
time](change-over-time.md#inertia-and-its-two-directions) quotes the companion rule for a
fluent an event starts.

```clojure
(set/backwardRule
  (implies (and (initially ?fluent)
                (time_point ?instant2)
                (unknown (thereExists (?ender ?instant1)
                                      (and (happens ?ender ?instant1)
                                           (terminates ?ender ?fluent ?instant1)
                                           (unknown (equals ?instant1 ?instant2))
                                           (unknown (instantBefore ?instant2 ?instant1))
                                           (unknown (instantNotBefore ?instant1 ?instant2))))))
           (holdsAt ?fluent ?instant2)))
```

**What the engine concludes.** The session states a dead dog and a rule that flags a dog
while no licence is derivable. The change states the licence, retracts it, and then states
it again under a `:monotonic` denial.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxNeg CxWell) 'CxUniverse)
(v/assert kb '(set/forwardRule (implies (and (dog ?x) (unknown (licensed ?x))) (needs_licence ?x)))
          'CxNeg)
(v/assert kb '(dog Rex) 'CxNeg)
(v/assert kb '(dead Rex) 'CxNeg)

;; the stated negative is a claim about Rex
(:verdict (v/argue kb '(alive Rex) 'CxNeg))                 ;=> :false

;; the unknown antecedent is a claim about the KB, and denies nothing
(v/ask? kb '(needs_licence Rex) 'CxNeg)                     ;=> true
(:verdict (v/argue kb '(licensed Rex) 'CxNeg))              ;=> :unknown

;; the licence arrives: the conclusion is withdrawn, and no nogood forms
(def lh (v/assert kb '(licensed Rex) 'CxNeg))
(let [r (v/why-not kb '(needs_licence Rex) 'CxNeg)] [(:reason r) (map :verdict (:support r))])
;=> [:unsupported (:guard)]
(v/contradictions kb)                                       ;=> []

;; the licence leaves, and the conclusion returns
(v/retract! kb lh)
(v/ask? kb '(needs_licence Rex) 'CxNeg)                     ;=> true

;; a stored licence that is defeated is not believed, so the unknown still holds
(v/assert kb '(licensed Rex) 'CxNeg)
(v/assert kb '(not (licensed Rex)) 'CxNeg {:strength :monotonic})
(v/ask? kb '(needs_licence Rex) 'CxNeg)                     ;=> true
```

**Why.**

- *Logical.* `(not (alive Rex))` is a claim about Rex, and it gives `argue` a `:false`.
  `(unknown (licensed Rex))` is a claim about the KB: it holds while no licence is
  derivable, and it is withdrawn when one arrives. The rule's conclusion leaves
  `(licensed Rex)` `:unknown`.
- *Engine.* An `(unknown S)` antecedent is the per-literal form of `exceptWhen`. In a
  forward rule it shares the evaluation point, the re-check index and the guard defeat,
  so `why-not` reports the blocked firing with a `:guard` support. Blocking produces no
  nogood, because undercutting contradicts nothing
  ([Belief and defeat](belief-and-defeat.md#undercut-and-rebut)). In a backward rule, as
  in `CxChange`, the literal is evaluated when a query reaches the rule. A firing of a
  rule with an `unknown` antecedent confers `:default`
  ([Strength](strength.md#a-conclusion-is-as-strong-as-what-it-rests-on)).
- *Engine.* A Justification has no out-list. Nothing about a negation-as-failure
  condition is stored, and the condition is re-evaluated on the triggers an exception
  uses, so retracting the licence restores the conclusion. `unknown` reads belief, so
  `(unknown S)` holds of a stored `S` that is defeated.

**Why not the other ways.** An `unknown` antecedent where the author knows `S` false
makes the conclusion retract the moment `S` is stated by mistake or by another theory,
and gives a query for `(not S)` no answer. A stated `(not S)` where the author knows only
that nothing says `S` asserts a fact nobody established.

**Audit.** For each `unknown` in the change, state in one sentence what the rule
concludes while the literal is absent, and check that the conclusion is meant to retract
when it arrives.

## Closed and bound

**Practice.** Bind every variable of an `unknown` literal with an earlier antecedent that
generates bindings. To negate an existential, close its variable with `thereExists`
inside the `unknown`. Read `forall` as the nested `unknown` it stands for.

**Example.** A composed rule over `life.txt`'s `parentOf`, with a temporary consequent:

```clojure composed
(set/forwardRule
  (implies (and (person ?x)
                (forall ?y (implies (parentOf ?x ?y) (asleep ?y))))
           (tmp_all_children_asleep ?x)))
```

The `forall` is canonicalized to
`(unknown (thereExists ?y (and (parentOf ?x ?y) (unknown (asleep ?y)))))`, so the
sugared rule and the nested rule written by hand are one rule with one handle.

**What the engine concludes.** The session states the rule, a parent of a sleeping child,
a person with no children and a parent of a child the KB does not state asleep. The
change gives the first parent a second child.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxNeg CxWell) 'CxUniverse)
(def rule (v/assert kb '(set/forwardRule
                          (implies (and (person ?x) (forall ?y (implies (parentOf ?x ?y) (asleep ?y))))
                                   (all_children_asleep ?x)))
                    'CxNeg))
(doseq [s '[(person Ann) (person Cid) (person Dee) (parentOf Ann Bob) (asleep Bob) (parentOf Dee Eve)]]
  (v/assert kb s 'CxNeg))
(mapv #(v/ask? kb (list 'all_children_asleep %) 'CxNeg) '[Ann Cid Dee])   ;=> [true true false]

;; a child not known to be asleep
(v/assert kb '(parentOf Ann Fay) 'CxNeg)
(mapv #(v/ask? kb (list 'all_children_asleep %) 'CxNeg) '[Ann Cid Dee])   ;=> [false true false]

;; the nested form written by hand is the same rule
(= rule (v/assert kb '(set/forwardRule
                        (implies (and (person ?x)
                                      (unknown (thereExists ?y (and (parentOf ?x ?y) (unknown (asleep ?y))))))
                                 (all_children_asleep ?x)))
                  'CxNeg))
;=> true

;; an open unknown, a quantifier variable used outside it, and a negated unknown are refused
(defn refusal [s]
  (try (v/assert kb s 'CxNeg) (catch clojure.lang.ExceptionInfo e (:type (ex-data e)))))
(refusal '(set/forwardRule (implies (and (person ?x) (unknown (parentOf ?x ?y))) (childless ?x))))
;=> :naf-not-closed
(refusal '(set/forwardRule (implies (and (parentOf ?x ?y) (unknown (thereExists ?y (asleep ?y))))
                                    (watched ?x))))
;=> :quantifier-not-local
(refusal '(set/forwardRule (implies (and (person ?x) (not (unknown (asleep ?x)))) (watched ?x))))
;=> :not-well-formed
```

**Why.**

- *Logical.* An `unknown` over a literal with an unbound variable asks for every value
  that fails the literal, a search over the complement of the domain. `thereExists`
  projects its variable out and binds nothing outside, so
  `(unknown (thereExists ?c (parentOf ?c Tom)))` is a closed test ("Tom has no known
  parent"). A `forall` over an empty domain holds, so Cid, who has no children, satisfies
  the rule. Eve and Fay are not known to be asleep, so Dee and then Ann fail it.
- *Engine.* `sentex/check-naf-closed` refuses at assert a rule whose `unknown` literal
  has a free variable nothing binds (`:naf-not-closed`), a `forall` or `thereExists`
  variable that appears elsewhere in the rule (`:quantifier-not-local`), and a quantifier
  that binds a constant. A disjunctive body inside `unknown` is refused, and two `unknown`
  antecedents state "neither". `(not (unknown S))` is refused at any depth, because `S`
  itself states it.
- *Engine.* The condition runs at level 6, as an exception's condition does
  ([Exceptions](exceptions.md#the-exception-is-a-query)). A forward-derived fact counts,
  and a fact reachable only through a backward rule does not, so the predicates an
  `unknown` reads need stored facts or forward rules.

**Why not the other ways.** A rule that needs "every child is asleep" and states it as a
conjunction over the children it knows of concludes from a partial list. Writing a
negated existential as an `unknown` over an open literal is refused, so the author has
to name the binding anyway.

**Audit.** For each predicate an `unknown`, `thereExists` or `forall` reads, name the
facts or the forward rule that supply it.

## A closed extent

**Practice.** When a predicate's believed extent is complete in a context, so that every
true instance is stored or forward-derived, state `(closed_extent_predicate P)` in that
context. When the extent is complete only for one argument value, state
`(closedExtentForArg P n v)`.

**Example.** `measure.txt` closes the three sign values:

```clojure
(closed_extent_predicate sign_value)
```

The file states `SignNegative`, `SignZero` and `SignPositive` as the members, and the
comment of `sign_value` says that exactly one holds of any quantity.

**What the engine concludes.** The session states two board members in a context that two
others see, grants the closed extent in one of them, and states a rule that reads the
negative. The change states a third member.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(genlCx CxClub CxMembers) 'CxUniverse)
(v/assert kb '(genlCx CxRival CxMembers) 'CxUniverse)
(v/assert kb '(board_member Ann) 'CxMembers)
(v/assert kb '(board_member Bob) 'CxMembers)
(v/assert kb '(closed_extent_predicate board_member) 'CxClub)

;; the grant answers the denial where it is seen, and stores nothing
[(v/ask? kb '(not (board_member Cid)) 'CxClub) (v/ask? kb '(not (board_member Cid)) 'CxRival)]
;=> [true false]
(v/handle-of kb '(not (board_member Cid)) 'CxClub)          ;=> nil

;; a negative antecedent under the grant reads the extent
(v/assert kb '(set/forwardRule (implies (and (person ?m) (not (board_member ?m))) (non_voting ?m)))
          'CxClub)
(v/assert kb '(person Ann) 'CxClub)
(v/assert kb '(person Cid) 'CxClub)
[(v/ask? kb '(non_voting Ann) 'CxClub) (v/ask? kb '(non_voting Cid) 'CxClub)]   ;=> [false true]

;; a rule concluding the predicate from its own closed negative is refused
(try (v/assert kb '(set/forwardRule (implies (and (person ?m) (not (board_member ?m))) (board_member ?m)))
               'CxClub)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))
;=> :not-stratified

;; a new member leaves the extent's complement
(v/assert kb '(board_member Cid) 'CxMembers)
[(v/ask? kb '(not (board_member Cid)) 'CxClub) (v/ask? kb '(non_voting Cid) 'CxClub)]
;=> [false false]
```

The per-argument grant closes one value's extent and leaves the others open:

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(memberOf Ann ChessClub) 'CxClub)
(v/assert kb '(closedExtentForArg memberOf 2 ChessClub) 'CxClub)
[(v/ask? kb '(not (memberOf Cid ChessClub)) 'CxClub) (v/ask? kb '(not (memberOf Cid GolfClub)) 'CxClub)]
;=> [true false]
```

**Why.**

- *Logical.* A closed extent is a claim the author makes about the predicate, not about
  the KB's state of knowledge: the members stated are all the members there are.
- *Engine.* Under a visible grant, `ClosedExtentProver` answers a ground `(not (P a))`
  while nothing answers `(P a)` at level 6. Nothing is stored, and a member that is
  retracted or defeated leaves the extent. A negative antecedent `(not (P ?m))` whose
  variable another antecedent binds is read as negation as failure under the grant. It
  is decided at derive time in the placement context and re-decided when the extent
  changes, so Cid's membership withdrew `(non_voting Cid)`. A reader below the placement
  decides the literal at its own context: a member stated there blocks the conclusion
  there and not above
  (`naf_test/a-closed-extent-antecedent-is-read-at-each-reader-below-its-placement`).
- *Context.* The grant is a policy of the context that states it, read from the asking
  context's `genlCx` ancestor set. `CxRival` reads the same members and stays
  open-world.
- *Stratification.* A closed-extent negative is a negative edge on `P`, so a rule
  concluding `P` from `(not (P …))` under the grant is refused `:not-stratified`
  ([Exceptions](exceptions.md#stratification)). So is a grant that would close such a
  cycle over rules already stored.

**Why not the other ways.** Stating every non-member as a `not` stores one sentex per
non-member, and the list is never finished. An `unknown` antecedent in each rule that
needs the closure states the policy once per rule, and a rule written later without one
reads the extent as open.

**Audit.** For each grant, confirm that every member is stored or forward-derived in the
granting context. A member derivable only through a backward rule is outside the extent
the grant calls complete.

## A denial from a separation

**Practice.** When non-membership follows from membership in a kind that excludes the
type, state the separation and rely on it. Do not add a closed-extent grant or stated
negatives for it.

**Example.** `CxRealWorld.txt` states the separation of animals from vehicles at
`:monotonic`:

```clojure
(set/monotonic (disjoint animal vehicle))
```

**What the engine concludes.** The session places a context below `CxRealWorld` and
states a car. The change retracts the car's membership.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxNeg CxRealWorld) 'CxUniverse)
(def car (v/assert kb '(vehicle Car) 'CxNeg))

;; a member of one kind is a non-member of the other, with nothing stored
(:verdict (v/argue kb '(animal Car) 'CxNeg))                ;=> :false
(v/handle-of kb '(not (animal Car)) 'CxNeg)                 ;=> nil

;; one change: the denial follows the membership it rests on
(v/retract! kb car)
(:verdict (v/argue kb '(animal Car) 'CxNeg))                ;=> :unknown
```

**Why.**

- *Logical.* A separation states that no thing is in both kinds, so a member of one is a
  non-member of the other. The denial comes from a positive claim about the thing, and
  goes when the claim goes.
- *Engine.* `DisjointnessNegationProver` answers a ground `(not (T x))` from a believed
  `(S x)` and a separation between `S` and `T`, and stores nothing. The read climbs only
  `:monotonic` `genl` edges on both sides
  ([Disjointness](disjointness.md#what-a-separation-commits-the-kb-to)).
- *Engine.* The answer is computed at the read, so retracting `(vehicle Car)` leaves
  `(animal Car)` `:unknown`.

**Why not the other ways.** A stated `(not (animal Car))` repeats per individual what the
separation states once, and stays when `Car`'s membership is retracted:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxNeg CxRealWorld) 'CxUniverse)
(def car (v/assert kb '(vehicle Car) 'CxNeg))
(v/assert kb '(not (animal Car)) 'CxNeg)
(v/retract! kb car)
(:verdict (v/argue kb '(animal Car) 'CxNeg))                ;=> :false
```

**Audit.** For each stated negative membership in the change, check whether a separation
and a positive membership already answer it; when they do, drop the stated negative.
