# Existence, change and counts

- **Covers:** the work every copy carries; the generator the theory does not need; a
  copy on loan as a fluent; a suspension from a count of copies kept overdue.
- **Not here:** a loan's dates as calendar dates and its length →
  [Time](../../textbook/time.md) and [Durations](../../textbook/durations.md); a fine
  → [Quantities and units](../../textbook/quantities.md).
- **Assumes:** [Rules, exceptions and dilemmas](rules-exceptions-dilemmas.md).

## Readings

- [Existentials](../../textbook/existentials.md)
- [Generators](../../textbook/generators.md)
- [Change over time](../../textbook/change-over-time.md)
- [Agents and hypotheses](../../textbook/agents-and-hypotheses.md)

## The project step

### The work a copy carries

`book-copy`'s comment says a copy carries one or more book-works. The catalogue names the
work of most copies, and a donated pamphlet can wait months for a cataloguer to identify
its work. **Existence or a determinate filler** decides the form: the theory requires that
some work exist, and no reader needs the work named, so the requirement is an *Exists*
declaration and not `predAllSpecified`. **The *Exists* declarations** states it with no
witness minted. `carries` takes the carrier first.

```clojure composed
;; Every copy carries some book-work, which the catalogue may not have identified yet.
(predAllExists carries book-copy book-work)
```

The session audits the declaration over two copies. The pamphlet's work is then named by
the declaration's placeholder, which meets the requirement without a determinate term.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(doseq [s '[(unary_predicate book-work) (genl book-work conceptual_work)
            (unary_predicate book-copy) (genl book-copy made)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))
(v/assert kb '(predAllExists carries book-copy book-work) 'CxLibrary)
(doseq [s '[(book-copy Copy1) (book-work MobyDick) (carries Copy1 MobyDick) (book-copy Pamphlet1)]]
  (v/assert kb s 'CxDover))
(v/exists-violations kb '(predAllExists carries book-copy book-work) 'CxDover)
;=> {:status :audited, :violations #{Pamphlet1}}

;; one change: the placeholder names the pamphlet's work
(v/assert kb '(carries Pamphlet1 (PredAllExistsFn carries book-copy book-work Pamphlet1)) 'CxDover)
(v/exists-violations kb '(predAllExists carries book-copy book-work) 'CxDover)
;=> {:status :audited, :violations #{}}
(v/ask? kb '(book-work (PredAllExistsFn carries book-copy book-work Pamphlet1)) 'CxDover)
;=> true
```

### The generator the theory does not need

**One generator, not a rule per pair** replaces a family of rules that differ only in
predicates, types or fillers that facts name. The theory's rules come in pairs and
singles, and each pair differs in more than a predicate. The member rule and the staff rule
differ in the exception the member rule carries. The two per-copy rules differ in their
sign. The theory therefore states each rule as it is, and states no generator.

### The copy on loan

The circulation system records each checkout and each return as an event with its moment.
The desk asks whether a copy was on loan at a moment between them, when a member says a
copy came back before a due date. **A fluent or a time slice** chooses a fluent when the
source gives the events that start and end a state and an application asks about a moment
between them. The shipped KB has no fluent function for a loan, so the theory mints one
(**A state that changes is a fluent**):

```sh
git grep -hE '^\((set/monotonic \()?result [A-Za-z]+Fn fluent' -- resources/kb
```

```clojure composed
(comment OnLoanFn "(OnLoanFn ?copy) means the state of ?copy being out on loan: a checkout starts it and a return ends it.")
(set/monotonic (reifiable_function OnLoanFn))
(set/monotonic (unary_function OnLoanFn))
(set/monotonic (arg OnLoanFn 1 collection_copy))
(set/monotonic (result OnLoanFn fluent))
```

**The narrative states four things**: the branch states each checkout and return with
`happens`, `initiates` and `terminates`, and the orderings of their moments with
`instantBefore`. `instantBefore` is transitive, so the three links order every pair of
moments. The session asks `holdsAt` with a read that expands rules (**Inertia and its two
directions**).

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(doseq [s '[(unary_predicate collection_copy) (reifiable_function OnLoanFn) (unary_function OnLoanFn)
            (arg OnLoanFn 1 collection_copy) (result OnLoanFn fluent)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))
(doseq [s '[(happens Checkout1 T1) (initiates Checkout1 (OnLoanFn Copy2) T1)
            (happens Return1 T3) (terminates Return1 (OnLoanFn Copy2) T3)
            (instantBefore T1 T2) (instantBefore T2 T3) (instantBefore T3 T4)]]
  (v/assert kb s 'CxDover))

;; on loan between the checkout and the return, and not after the return
(map #(v/provable? kb (list 'holdsAt '(OnLoanFn Copy2) %) 'CxDover) '[T2 T4])
;=> (true false)
(v/ask? kb '(clipped T2 (OnLoanFn Copy2) T4) 'CxDover)            ;=> true
```

`CxChange` states the inertia rules, and CxDover sees it through CxWell. The theory states
no `holdsAt`, so a loan's state at each moment follows from the events alone.

### A suspension from a count

The branch suspends a member who keeps three or more copies past their due dates. **A
count or a sum in a rule** writes the count as an `agg/count` antecedent after a generator
that binds the member, with the comparison after the count.

The overdue state cannot be a type of loan that a loan enters and leaves. A loan is a
happening, and core.txt's `(partition situation fluent happening)` concludes every type
below `happening` `time_invariant_relation`. The session reads that conclusion for a type
below `copy_loan`, so an `overdue_loan` marked `time_varying_relation` would meet a
known-true contrary. The state is a relation between the member and the copy instead,
which the desk states when a due date passes and retracts at the return:

```clojure composed
(comment keepsOverdue "(keepsOverdue ?person ?copy) means that ?person borrowed ?copy and has kept it past its due date. The relation ends when ?copy is returned.")
(set/monotonic (instance_relation_predicate keepsOverdue))
(set/monotonic (time_varying_relation keepsOverdue))
(set/monotonic (arg keepsOverdue 1 person))
(set/monotonic (arg keepsOverdue 2 collection_copy))

;; A member who keeps three or more copies past their due dates is suspended until one
;; is returned.
(set/forwardRule
  (implies (and (memberOf ?p ?lib) (agg/count ?n ?c (keepsOverdue ?p ?c)) (lessThan 2 ?n))
           (suspendedFrom ?p ?lib)))
```

The suspension is the member rule's exception, and **The exception is a query** accepts
the conclusion of a forward rule as stored content. The count rule concludes the
suspension from `memberOf` and `keepsOverdue`, and no rule concludes either from `may`, so
the rule set stays stratified (**Stratification**).

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(doseq [s '[(unary_predicate collection_copy) (unary_predicate copy_loan) (genl copy_loan event)
            (instance_relation_predicate keepsOverdue) (time_varying_relation keepsOverdue)
            (arg keepsOverdue 1 person) (arg keepsOverdue 2 collection_copy)
            (instance_relation_predicate suspendedFrom) (arg suspendedFrom 1 person)
            (arg suspendedFrom 2 organization)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))

;; a type below copy_loan is concluded time-invariant
(v/assert kb '(unary_predicate overdue_loan) 'CxLibrary {:strength :monotonic})
(v/assert kb '(genl overdue_loan copy_loan) 'CxLibrary {:strength :monotonic})
(v/ask? kb '(time_invariant_relation overdue_loan) 'CxLibrary)   ;=> true

(doseq [r '[(exceptWhen (suspendedFrom ?p ?lib)
              (set/defaultRule (set/forwardRule (implies (and (memberOf ?p ?lib)) (may ?p copy_loan)))))
            (set/forwardRule
              (implies (and (memberOf ?p ?lib) (agg/count ?n ?c (keepsOverdue ?p ?c)) (lessThan 2 ?n))
                       (suspendedFrom ?p ?lib)))]]
  (v/assert kb r 'CxLibrary))
(v/assert kb '(memberOf Ann DoverLibrary) 'CxDover)
(doseq [c '[Copy1 Copy2 Copy3]] (v/assert kb (list 'keepsOverdue 'Ann c) 'CxDover))
(map #(v/ask? kb % 'CxDover) '[(suspendedFrom Ann DoverLibrary) (may Ann copy_loan)])
;=> (true false)
[(v/contradictions kb) (v/conflicts kb)]                          ;=> [[] []]

;; one change: Ann returns Copy3, and the count drops to two
(v/retract! kb (v/handle-of kb '(keepsOverdue Ann Copy3) 'CxDover))
(map #(v/ask? kb % 'CxDover) '[(suspendedFrom Ann DoverLibrary) (may Ann copy_loan)])
;=> (false true)
```

## Exercises

### On paper

**8.1.** A colleague states the work requirement as a forward rule with the head
`(exists ?w (and (book-work ?w) (carries ?c ?w)))`. Name what the rule stores for a
collection of 60,000 copies, and the practice that decides against it.

**8.2.** The desk asks only whether a copy is out now, and never about a past moment.
Decide how the theory states a copy on loan.

**8.3.** Ann tells the desk she returned Copy2 at T2. The circulation system records the
return at T3. State her account, and the read that finds it from CxDover.

**8.4.** A colleague writes the count over `(borrowerOf ?l ?p)`, and the comparison
before the count. Name the two faults.

### At the REPL

**8.5.** Write a session in which Copy2 is returned at T3 and checked out again at T5,
and read the loan state at T4 and T6.

**8.6.** Every loan must name its borrower. Write the requirement with the practice of
**Existence or a determinate filler**, and audit a loan that names none.
