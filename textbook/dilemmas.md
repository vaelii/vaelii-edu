# Dilemmas and choices

- **Covers:** a dilemma between two default rules; brave and cautious readings; two exceptions that
  block both sides; one resolution committed in a context; a choice the world leaves open,
  solved with `do/label`; what a solve writes.
- **Not here:** a default with known exceptions → [Exceptions](exceptions.md); the verdict
  between two strengths → [Belief and defeat](belief-and-defeat.md); the solver backends →
  [asp.md](https://github.com/vaelii/vaelii/blob/main/docs/asp.md); answer set programming
  as the starting point → [from-asp.md](https://github.com/vaelii/vaelii/blob/main/docs/from-asp.md).
- **Assumes:** [Asking the KB](asking.md), [Belief and defeat](belief-and-defeat.md),
  [Strength](strength.md), [Rules](rules.md), [Exceptions](exceptions.md).

A **dilemma** is a clash whose weakest strength, `:default`, several members share. The
engine believes every member and picks no side
([Belief and defeat](belief-and-defeat.md#a-dilemma-left-standing)). This chapter takes
the dilemma two default rules produce, where the conclusions of each side are believed
too.

An author has four things to do with such a dilemma. The first is to leave it standing and
read it bravely or cautiously. The second is to state that neither side applies, with two
exceptions. The third is to commit one side inside a context of the application's own. The
fourth is to state the knowledge that settles it, after which the clash is an ordinary
defeat. A choice the world leaves open is a different case: no belief is in conflict, and
the KB is asked to pick among alternatives under constraints. The last two sections state
that case and solve it. The chapters after this one return to stating rules, beginning
with the rules a definition expands into ([Definitions](definitions.md)).

## Two rules, one case

**Practice.** When two default rules conclude contrary sentences about one case, and the KB
holds no fact that ranks one above the other, state both rules as they are and leave the
pair standing. Do not delete a rule, make one strict, or add rules on one side to make the
clash go away.

**Example.** The pair is the Nixon diamond of the defeasible-reasoning literature. A Quaker
is typically a pacifist, and a Republican typically is not:

```clojure composed
(set/defaultRule (set/forwardRule (implies (quaker ?x) (pacifist ?x))))
(set/defaultRule (set/forwardRule (implies (republican ?x) (not (pacifist ?x)))))
(set/forwardRule (implies (pacifist ?x) (war_opponent ?x)))
```

A person who is both is the case neither rule settles.

**What the engine concludes.** The session states the three rules in a context of its own
and one person both defaults reach. The change adds a third default rule that concludes
the pacifist side.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxElection CxWell) 'CxUniverse)
(v/assert kb '(set/defaultRule (set/forwardRule (implies (quaker ?x) (pacifist ?x))))
          'CxElection)
(v/assert kb '(set/defaultRule (set/forwardRule (implies (republican ?x) (not (pacifist ?x)))))
          'CxElection)
(v/assert kb '(set/forwardRule (implies (pacifist ?x) (war_opponent ?x))) 'CxElection)
(v/assert kb '(quaker Ann) 'CxElection {:strength :monotonic})
(v/assert kb '(republican Ann) 'CxElection {:strength :monotonic})

(v/ask? kb '(pacifist Ann) 'CxElection)                      ;=> true
(v/ask? kb '(not (pacifist Ann)) 'CxElection)                ;=> true
(v/ask? kb '(war_opponent Ann) 'CxElection)                  ;=> true
(map :sentence (:sides (first (v/contradictions kb 'CxElection))))
;=> ((not (pacifist Ann)) (pacifist Ann))
(:verdict (v/argue kb '(pacifist Ann) 'CxElection))         ;=> :contradiction

(v/assert kb '(set/defaultRule (set/forwardRule (implies (mennonite ?x) (pacifist ?x))))
          'CxElection)
(v/assert kb '(mennonite Ann) 'CxElection {:strength :monotonic})
(v/ask? kb '(not (pacifist Ann)) 'CxElection)                ;=> true
(def pacifist-side
  (first (filter #(= '(pacifist Ann) (:sentence %))
                 (:sides (first (v/contradictions kb 'CxElection))))))
(count (:justifications pacifist-side))                      ;=> 2
(count (v/contradictions kb 'CxElection))                    ;=> 1
```

<!-- figure {:page :why :sentence (pacifist Ann) :ctx CxElection} -->
![`(pacifist Ann)` rests on two justifications, one through the `quaker` rule and one through the `mennonite` rule.](figures/dilemmas-1.svg)

Both conclusions are believed, and so is the conclusion that rests on the pacifist side.
The third rule gives `(pacifist Ann)` a second justification and leaves the one dilemma as
it was.

**Why.**

- *Logical.* Each rule is a true default, and each conclusion follows from a true default
  and a true fact. No fact in the KB prefers one. A belief that picked one side would
  claim knowledge the KB does not hold.
- *Engine.* The settle places the two conclusions as a nogood, and two `:default`
  members tie, so both stay believed. The consequences of each side fire.
  `(war_opponent Ann)` rests on the pacifist side alone, and belief holds no mark that it
  rests on one side of an open question. The next section reads that mark.
- *Engine.* The verdict compares the members' strengths and does not count their
  justifications, so a third rule for one side leaves the tie
  ([from-defeasible-logic.md](https://github.com/vaelii/vaelii/blob/main/docs/from-defeasible-logic.md#a-tie-is-believed-not-withheld)).
- *Maintenance.* The dilemma is reported by `contradictions` until knowledge that ranks
  the sides arrives. That knowledge settles it with no edit to either rule.

**Why not the other ways.** Deleting one rule loses its conclusion for every person only
that rule reaches. Making one rule strict ranks it above the other for every case, and its
conclusions then defeat every later contrary default ([Strength](strength.md)). Adding
rules on one side adds justifications, which no verdict counts, as the session shows.

**Audit.** After a load, read `contradictions` for each context the change writes to. For
each entry, decide which of four cases applies. The dilemma is meant; a fact that ranks
the sides is missing; the theory says neither side applies; or an application needs one
side committed. `kb-integrity` reports a rule pair that can clash under `:rule-clash`. A
pair left to clash on purpose is recorded with `acknowledgedFinding` and the reason, as
[Belief and defeat](belief-and-defeat.md#a-dilemma-left-standing) shows.

## Brave and cautious readings

**Practice.** When an application needs to know whether a conclusion holds however the
dilemmas it depends on are resolved, ask `(cautiously S)` for "in every resolution" and
`(bravely S)` for "in some resolution". Leave the dilemmas stored while asking.

**Example.** Two rules read the pacifist question from either side:

```clojure composed
(set/forwardRule (implies (pacifist ?x) (decided_on_war ?x)))
(set/forwardRule (implies (not (pacifist ?x)) (decided_on_war ?x)))
```

**What the engine concludes.** The session introduces the `:brave-cautious` reasoner, which
answers the two operators once `add-reasoner` registers it. `add-reasoner` returns the KB,
so the session binds `kb` to its result rather than print the whole KB. The change retracts
Ann's Republican membership.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :brave-cautious))
(v/assert kb '(genlCx CxElection CxWell) 'CxUniverse)
(v/assert kb '(set/defaultRule (set/forwardRule (implies (quaker ?x) (pacifist ?x))))
          'CxElection)
(v/assert kb '(set/defaultRule (set/forwardRule (implies (republican ?x) (not (pacifist ?x)))))
          'CxElection)
(v/assert kb '(set/forwardRule (implies (pacifist ?x) (war_opponent ?x))) 'CxElection)
(v/assert kb '(set/forwardRule (implies (pacifist ?x) (decided_on_war ?x))) 'CxElection)
(v/assert kb '(set/forwardRule (implies (not (pacifist ?x)) (decided_on_war ?x))) 'CxElection)
(v/assert kb '(quaker Ann) 'CxElection {:strength :monotonic})
(v/assert kb '(republican Ann) 'CxElection {:strength :monotonic})

(v/ask? kb '(bravely (pacifist Ann)) 'CxElection)            ;=> true
(v/ask? kb '(cautiously (pacifist Ann)) 'CxElection)         ;=> false
(v/ask? kb '(cautiously (war_opponent Ann)) 'CxElection)     ;=> false
(v/ask? kb '(cautiously (decided_on_war Ann)) 'CxElection)   ;=> true
(v/ask? kb '(cautiously (quaker Ann)) 'CxElection)           ;=> true
(count (v/contradictions kb 'CxElection))                    ;=> 1

(v/retract! kb (v/handle-of kb '(republican Ann) 'CxElection))
(v/ask? kb '(cautiously (pacifist Ann)) 'CxElection)         ;=> true
```

`(war_opponent Ann)` rests on one side, so it holds in one resolution and not the other.
`(decided_on_war Ann)` follows from either side, so every resolution keeps it. A sentence no
dilemma moves, such as `(quaker Ann)`, reads as ordinary belief. With the Republican
membership gone, the denial has no support, and the pacifist conclusion holds in every
resolution.

**Why.**

- *Logical.* A resolution of a set of dilemmas is a smallest set of members whose
  withdrawal leaves no nogood with every member believed. `(cautiously S)` is the
  skeptical reading: S is believed under every resolution. `(bravely S)` is the credulous
  one: S is believed under at least one.
- *Engine.* The reasoner computes the resolutions from the JTMS dependency graph, so it
  needs no solver backend
  ([labeling.md](https://github.com/vaelii/vaelii/blob/main/docs/labeling.md#the-solve-free-bracket)).
  A member a defeat drops by cascade counts as withdrawn, so a conclusion that rests on
  one side is read with that side. The classification is per asking context: a dilemma
  placed in a context the asker does not see moves nothing for it. Each classification
  is held until the next write.
- *Engine.* The read commits nothing. Belief, `contradictions` and the stored content
  are the same after the ask as before it.
- *Engine.* `S` is a ground sentence. The operators are refused in a stored sentence,
  and in a rule antecedent an answer carries no support, so it derives nothing.

**Why not the other ways.** `ask?` answers from belief, which holds both sides, so it
answers true for every conclusion of either side. An application that acted on
`(war_opponent Ann)` would act on one side of an open question. Resolving the dilemma in
order to ask the question removes the dilemma the question is about.

**Audit.** For each conclusion an application acts on, compare `ask?` with
`(cautiously S)` in the application's context. A conclusion believed and not cautious
rests on one side of a dilemma, and the application decides whether to act on it.

## Neither side wins

**Practice.** When the theory says that neither of two clashing defaults applies to a case
both reach, give each rule the other's antecedent as its exception. The pair then concludes
nothing for the shared case and keeps its conclusions for the cases one rule alone reaches.

**Example.** Each rule is excepted for the other's case:

```clojure composed
(exceptWhen (republican ?x)
  (set/defaultRule (set/forwardRule (implies (quaker ?x) (pacifist ?x)))))
(exceptWhen (quaker ?x)
  (set/defaultRule (set/forwardRule (implies (republican ?x) (not (pacifist ?x))))))
```

**What the engine concludes.** The session states the excepted pair, the downstream rule,
Ann in both kinds and Bo in one. The change retracts Ann's Republican membership.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxElection CxWell) 'CxUniverse)
(v/assert kb '(exceptWhen (republican ?x)
                (set/defaultRule (set/forwardRule (implies (quaker ?x) (pacifist ?x)))))
          'CxElection)
(v/assert kb '(exceptWhen (quaker ?x)
                (set/defaultRule (set/forwardRule
                                  (implies (republican ?x) (not (pacifist ?x))))))
          'CxElection)
(v/assert kb '(set/forwardRule (implies (pacifist ?x) (war_opponent ?x))) 'CxElection)
(v/assert kb '(quaker Ann) 'CxElection {:strength :monotonic})
(v/assert kb '(republican Ann) 'CxElection {:strength :monotonic})
(v/assert kb '(quaker Bo) 'CxElection {:strength :monotonic})

(v/ask? kb '(pacifist Ann) 'CxElection)                      ;=> false
(v/ask? kb '(not (pacifist Ann)) 'CxElection)                ;=> false
(v/ask? kb '(war_opponent Ann) 'CxElection)                  ;=> false
(v/contradictions kb 'CxElection)                            ;=> []
(:reason (v/why-not kb '(pacifist Ann) 'CxElection))         ;=> :excepted
(:verdict (v/argue kb '(pacifist Ann) 'CxElection {}))       ;=> :unknown
(v/ask? kb '(war_opponent Bo) 'CxElection)                   ;=> true

(v/retract! kb (v/handle-of kb '(republican Ann) 'CxElection))
(v/ask? kb '(pacifist Ann) 'CxElection)                      ;=> true
(v/ask? kb '(war_opponent Ann) 'CxElection)                  ;=> true
```

**Why.**

- *Logical.* Each exception undercuts its rule for the shared case: the rule concludes
  nothing there, so no contrary conclusion exists and nothing clashes. The pair is
  ambiguity blocking, the skeptical reading of defeasible logic, stated for this pair
  alone. Nothing downstream of either side fires for Ann, and `argue` reads the question
  open.
- *Engine.* Each firing for Ann is stored with a guard defeat resting on the fact the
  exception holds through, and `why-not` answers `:excepted` with the rule and the
  exception ([Exceptions](exceptions.md#the-exception-goes-on-the-rule)). Retracting the
  blocker takes the defeat out, and the conclusion is believed again with nothing
  re-chained.
- *Maintenance.* The decision that neither side wins is stated in the KB, beside the
  rules it constrains. A third rule concluding `pacifist` needs its own exception, because
  each exception names one rule.

**Why not the other ways.** The bare pair of the first section believes both sides and
fires the consequences of each. Deleting both rules loses them for Bo and for every
person only one rule reaches. An exception on one rule alone states that the other rule
wins for the shared case, which is the superiority relation of defeasible logic compiled
into an exception
([from-defeasible-logic.md](https://github.com/vaelii/vaelii/blob/main/docs/from-defeasible-logic.md#superiority-compiles-into-exceptwhen)),
a different claim from "neither wins".

**Audit.** For each pair of exceptions written to block each other, check that each
exception names the other rule's antecedent. Query a case only one rule reaches, and
confirm that the rule still concludes for it.

## Committing one resolution

**Practice.** When an application must act on one side of a dilemma, commit a resolution
with `(do/labeling Ctx)` into a context the application reads, and leave the dilemma
standing in the context it was stated in.

**Example.** One imperative, given to `assert` in the context that holds the dilemma:

```clojure composed
(do/labeling CxAnnDecided)
```

**What the engine concludes.** The session introduces `do/labeling`. A `do/` form is an
imperative that `assert` runs once and never stores. `do/labeling` returns a map: the
context it wrote, the classification it took before writing, and the handles of the
copies it asserted. The change retracts those copies.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxElection CxWell) 'CxUniverse)
(v/assert kb '(set/defaultRule (set/forwardRule (implies (quaker ?x) (pacifist ?x))))
          'CxElection)
(v/assert kb '(set/defaultRule (set/forwardRule (implies (republican ?x) (not (pacifist ?x)))))
          'CxElection)
(v/assert kb '(set/forwardRule (implies (pacifist ?x) (war_opponent ?x))) 'CxElection)
(v/assert kb '(quaker Ann) 'CxElection {:strength :monotonic})
(v/assert kb '(republican Ann) 'CxElection {:strength :monotonic})

(def chosen (v/assert kb '(do/labeling CxAnnDecided) 'CxElection))
(:context chosen)                                            ;=> CxAnnDecided
(update-vals (:classification chosen) count)                 ;=> {:true 0 :supportable 2 :false 0}
(v/ask? kb '(pacifist Ann) 'CxAnnDecided)                    ;=> true
(v/ask? kb '(not (pacifist Ann)) 'CxAnnDecided)              ;=> false
(v/ask? kb '(war_opponent Ann) 'CxAnnDecided)                ;=> true
(v/contradictions kb 'CxAnnDecided)                          ;=> []
(v/ask? kb '(not (pacifist Ann)) 'CxElection)                ;=> true
(count (v/contradictions kb 'CxElection))                    ;=> 1

(run! #(v/retract! kb %) (:handles chosen))
(v/ask? kb '(not (pacifist Ann)) 'CxAnnDecided)              ;=> true
(count (v/contradictions kb 'CxAnnDecided))                  ;=> 1
```

Inside `CxAnnDecided` Ann is a pacifist and an opponent of war. In `CxElection` both sides
are still believed. The classification found both sides `:supportable`, each one of two
equal resolutions. Retracting the copies brings the dilemma back inside `CxAnnDecided`.

**Why.**

- *Logical.* `CxAnnDecided` is one world: it sees everything `CxElection` holds and adds
  the kept side as known-true. A world built from one resolution decides the dilemma, and
  the context that holds the dilemma still states the question open.
- *Engine.* `do/labeling` makes the context a `genlCx` specialization of the context
  the imperative was asserted in, and re-asserts each kept member there at `:monotonic`.
  The copy and the other side form a nogood whose vantage is `CxAnnDecided`, so readers
  in that context and below find one side and readers above it find both
  ([labeling.md](https://github.com/vaelii/vaelii/blob/main/docs/labeling.md#the-commitment-is-scoped-to-ctx)).
- *Order independence.* The resolution kept is the one whose members sort first by
  content, never by handle or arrival
  ([labeling.md](https://github.com/vaelii/vaelii/blob/main/docs/labeling.md#determinism)).
- *Engine.* The classification is taken before the copies are written. A copy is a
  stored assertion and outranks the other side, so a classification taken afterwards
  would read the kept side `:true` and the other `:false`.
- *Maintenance.* The copies are the commitment, and retracting them undoes it. Two
  `do/labeling` calls naming two contexts give two sibling worlds, each deciding the
  dilemma its own way.

**Why not the other ways.** Asserting one side known-true in `CxElection` decides the
question for every reader of that context, and it states as knowledge a choice an
application made. A copy at `:default` ties with the other side again and recreates the
dilemma one context down. A context written by hand records no classification, so a
reader cannot tell a forced side from a picked one.

**Audit.** For each labeling context, `contradictions` in the base context still reports
the dilemma, the application reads its answers from the labeling context, and the
classification the call returned is kept with the application's record of the choice.

## A choice the world leaves open

**Practice.** When the KB is to pick among alternatives that are not beliefs in conflict,
such as a seating, a schedule or an assignment, state the alternatives and the constraints
on them, and solve:

- each alternative is the head of a `set/assumptionRule`, whose antecedents say when it is
  offered;
- what may not stand together is a `set/hardConstraint`, a `functional` declaration, or a
  bound such as `asp/atMost`;
- a preference is a `set/softConstraint`, which a solution may break at a cost;
- `(do/label Base Into)` solves, and `(do/classify Into)` reads which choices every
  solution shares.

**Example.** Three guests and two tables. Every guest may take either table, a guest sits
at one table, two guests who quarrel may not share one, and Bo would rather sit with Ann:

```clojure composed
(set/assumptionRule (implies (and (person ?p) (dinner_table ?t)) (seatedAt ?p ?t)))
(functional seatedAt)
(set/hardConstraint
 (implies (and (quarrelsWith ?a ?b) (seatedAt ?a ?t) (seatedAt ?b ?t))
          (quarrelAtTable ?a ?b)))
(set/softConstraint
 (implies (and (wantsToSitWith ?a ?b) (seatedAt ?a ?t) (not (seatedAt ?b ?t)))
          (seatedApart ?a ?b)))
```

**What the engine concludes.** The session introduces `assert-many`, which writes a
vector of sentences into one context at one strength and settles once. It introduces
`do/label` and `do/classify`, both imperatives given to `assert`. `do/label` solves with clingo or clasp, and without one
installed it answers `:count 0` with `:reason :no-backend`
([asp.md](https://github.com/vaelii/vaelii/blob/main/docs/asp.md#getting-a-solver)). The
change limits `TableTwo` to one guest.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDinner CxWell) 'CxUniverse)
(v/assert-many kb '[(person Ann) (person Bo) (person Cy)
                    (dinner_table TableOne) (dinner_table TableTwo)
                    (quarrelsWith Ann Cy) (wantsToSitWith Bo Ann)]
               'CxDinner {:strength :monotonic})
(v/assert kb '(set/assumptionRule
               (implies (and (person ?p) (dinner_table ?t)) (seatedAt ?p ?t)))
          'CxDinner)
(v/assert kb '(functional seatedAt) 'CxDinner)
(v/assert kb '(set/hardConstraint
               (implies (and (quarrelsWith ?a ?b) (seatedAt ?a ?t) (seatedAt ?b ?t))
                        (quarrelAtTable ?a ?b)))
          'CxDinner)
(v/assert kb '(set/softConstraint
               (implies (and (wantsToSitWith ?a ?b) (seatedAt ?a ?t) (not (seatedAt ?b ?t)))
                        (seatedApart ?a ?b)))
          'CxDinner)

(def plan (v/assert kb '(do/label CxDinner CxSeating) 'CxDinner))
(:count plan)                                                ;=> 2
(set (map (comp set :true) (:labelings plan)))
;=> #{#{(seatedAt Ann TableOne) (seatedAt Bo TableOne) (seatedAt Cy TableTwo)}
;     #{(seatedAt Ann TableTwo) (seatedAt Bo TableTwo) (seatedAt Cy TableOne)}}
(def classes (v/assert kb '(do/classify CxSeating) 'CxDinner))
(:forced classes)                                            ;=> []
(count (:supportable classes))                               ;=> 6

(v/assert kb '(asp/atMost 1 ?p (seatedAt ?p TableTwo)) 'CxDinner)
(def plan (v/assert kb '(do/label CxDinner CxSeating) 'CxDinner))
(:count plan)                                                ;=> 1
(def classes (v/assert kb '(do/classify CxSeating) 'CxDinner))
(set (:forced classes))
;=> #{(seatedAt Ann TableOne) (seatedAt Bo TableOne) (seatedAt Cy TableTwo)}
```

The two optimal seatings mirror each other: Ann and Bo share a table and Cy takes the
other. No seat is forced, because each seat is taken in one solution and left in the
other. With one place at `TableTwo`, one seating remains, and every seat in it is forced.

**Why.**

- *Logical.* An `assumptionRule` is a choice rule, `{head} :- body` in answer set
  programming: when the body holds, the head may be chosen true or false. A hard constraint
  excludes every solution in which its body holds. A soft constraint costs one per binding
  that holds, and an optimal solution has the least cost. Among solutions of equal cost, an
  optimal one keeps as many choices as the hard constraints allow.
- *Engine.* A choice rule chains in neither direction, so `(seatedAt Ann TableOne)` is
  never believed in `CxDinner`. `do/label` proves each choice rule's antecedents over what
  `CxDinner` believes, grounds the constraints over the choices, and solves
  ([solving.md](https://github.com/vaelii/vaelii/blob/main/docs/solving.md#dolabel-base-into-mode)).
  `functional seatedAt` makes two tables for one guest a clash among the choices. The
  grounding is held in memory and stored nowhere.
- *Engine.* `asp/atMost` reaches the solver as one cardinality constraint per group, so
  a bound of 10 over 30 choices is one constraint and not one per 11-member subset.
- *Order independence.* The program is keyed on content, so the same rules and facts in
  any order give the same set of solutions.

**Why not the other ways.** A rule with a disjunctive head is refused at `assert`, and the
refusal names `assumptionRule`. A default rule per table states each seating as a belief, so
every guest is a dilemma that belief never settles. Writing one seating as facts states a
decision as knowledge and discards the alternatives the constraints admitted. A cap
written as a hard constraint per subset of guests grows as the number of subsets of size
k + 1.

**Audit.** For each solve, read `:count`. A count of 0 carries a `:reason`: `:no-choices`
(no choice rule's antecedents held), `:no-backend` (no solver installed) or
`:unsatisfiable` (the hard constraints admit no solution). Read `do/classify`'s `:forced`
before acting on one labeling: a forced choice holds in every optimal solution, and a
`:supportable` one is one option among several.

## What a solve writes

**Practice.** Read a solve's answers from the contexts it writes, as stored content, and
keep the base context as the record of what is known. Take `(do/label Base Into :one)` when
one solution is wanted and nothing is to be stored.

**Example.** The two calls differ in their third argument:

```clojure composed
(do/label CxDinner CxSeating)
(do/label CxDinner CxSeating :one)
```

**What the engine concludes.** The session introduces `sentexes-in-context`, which reads a
context's stored sentexes without filtering them by belief. The change asks for one
solution in `:one` mode.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxDinner CxWell) 'CxUniverse)
(v/assert-many kb '[(person Ann) (person Bo) (dinner_table TableOne) (dinner_table TableTwo)
                    (quarrelsWith Ann Bo)]
               'CxDinner {:strength :monotonic})
(v/assert kb '(set/assumptionRule
               (implies (and (person ?p) (dinner_table ?t)) (seatedAt ?p ?t)))
          'CxDinner)
(v/assert kb '(functional seatedAt) 'CxDinner)
(v/assert kb '(set/hardConstraint
               (implies (and (quarrelsWith ?a ?b) (seatedAt ?a ?t) (seatedAt ?b ?t))
                        (quarrelAtTable ?a ?b)))
          'CxDinner)

(def plan (v/assert kb '(do/label CxDinner CxSeating) 'CxDinner))
(set (map :context (:labelings plan)))                       ;=> #{CxSeating1 CxSeating2}
(v/ask? kb '(seatedAt Ann TableOne) 'CxDinner)               ;=> false
(v/ask? kb '(seatedAt Ann TableOne) 'CxSeating1)             ;=> false
(defn stored [context] (set (map :sentence (v/sentexes-in-context kb context))))
(filter #(= 'labelingOf (first %)) (stored 'CxSeating1))     ;=> ((labelingOf CxSeating1 CxSeating 1))
(set (for [{:keys [context]} (:labelings plan)]
       (set (remove #(= 'labelingOf (first %)) (stored context)))))
;=> #{#{(seatedAt Ann TableOne) (not (seatedAt Ann TableTwo))
;       (seatedAt Bo TableTwo) (not (seatedAt Bo TableOne))}
;     #{(seatedAt Ann TableTwo) (not (seatedAt Ann TableOne))
;       (seatedAt Bo TableOne) (not (seatedAt Bo TableTwo))}}
(v/contradictions kb 'CxDinner)                              ;=> []

(def one (v/assert kb '(do/label CxDinner CxScratch :one) 'CxDinner))
[(:count one) (:context (first (:labelings one)))]           ;=> [1 nil]
(v/sentexes-in-context kb 'CxScratch1)                       ;=> []
```

<!-- figure {:page :vantage :q (seatedAt ?p ?t) :ctx CxDinner} -->
![Each labeling context stores a value for every choice and believes none of them.](figures/dilemmas-2.svg)

Neither context believes a seat: `ask?` answers false in the base and in the labeling
context. The labeling context's stored content holds a value for every choice and a marker
naming the context, the run's `Into` and the solution's number. The `:one` run returns its
solution and writes no context.

**Why.**

- *Logical.* A solution is a choice, not a fact about the world. The base context keeps
  stating only what is known, and each labeling context states one choice.
- *Engine.* Under `:all`, the default mode, each optimal solution becomes a context
  `<Into>1`, `<Into>2` placed under the base by a `genlCx` edge. It holds `(head)` for a
  chosen head, `(not head)` for one left out, and a `labelingOf` marker that records which
  run wrote it. The truth values are stored with no justification and without the inert
  mark: indexed and readable, never believed. `why-not` reads each one `:unsupported`. A
  belief-filtered read such as `ask?` therefore does not answer from them, and the
  labelings of one run coexist without clashing
  ([solving.md](https://github.com/vaelii/vaelii/blob/main/docs/solving.md#inspecting-a-solve)).
- *Engine.* Re-running `do/label` with the same `Into` replaces the run before it,
  located through the markers rather than the context names. `:one` and `:sat` return one
  solution and write nothing; `:sat` skips the objective that leaves out as few choices
  as possible.
- *Engine.* `do/labeling` of the previous-but-one section writes believed
  `:monotonic` copies and decides a dilemma inside its context. `do/label` writes inert
  content and decides nothing in any context.

**Why not the other ways.** Asserting a solution's choices as ordinary facts in the base
context makes a pick part of what the KB knows, and two rival solutions in one context
clash. Reading a labeling context with `ask?` reads belief, which holds none of the
solution's values, and reports every choice false.

**Audit.** For each application of a solve, check that it reads the labeling contexts'
content (`sentexes-in-context`) and that no write copies a choice into the base context.
