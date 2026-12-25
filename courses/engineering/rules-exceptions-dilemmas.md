# Rules, exceptions and dilemmas

- **Covers:** the right to borrow and its exception; the permission per copy; a suspended
  staff member as a dilemma, resolved for the desk; a defined call number; the branch's
  catalogue as a closed extent.
- **Not here:** a loan's dates and a fine → [Time](../../textbook/time.md) and
  [Quantities and units](../../textbook/quantities.md); loading and auditing the whole
  theory → [The audit sequence](../../textbook/audit-sequence.md).
- **Assumes:** [Contexts and strength](contexts-and-strength.md).

The theory so far states kinds and relations, and one default for an unmarked copy. This
unit states who may borrow what. Each rule comes from the branch's lending policy: a member
may borrow, a suspended member may not, a reference copy is not lent, and staff may borrow
for their work.

## Readings

- [Rules](../../textbook/rules.md)
- [Exceptions](../../textbook/exceptions.md)
- [Dilemmas and choices](../../textbook/dilemmas.md)
- [Definitions](../../textbook/definitions.md)
- [Negation](../../textbook/negation.md)

## The project step

### The right to borrow

**Rule, edge or declaration** asks first whether an edge or a declaration states the
policy. `memberOf` relates a person to an organization, and `may` relates a doer to a kind
of happening, so no `genl` edge joins them, and the policy is a rule. A member who is
suspended is the known class of exceptions, so **the exception goes on the rule**. The
suspension is a relation the shipped KB lacks:

```sh
git grep -niE 'suspend' -- resources/kb/upper resources/kb/middle
```

The search finds no term, so the theory mints `suspendedFrom`. **The excepted case's own
conclusion** states the denial a suspension carries as a rule beside the excepted one.

```clojure composed
(comment suspendedFrom "(suspendedFrom ?person ?library) means that ?library has suspended ?person's right to borrow from it. The suspension ends when the library lifts it.")
(set/monotonic (instance_relation_predicate suspendedFrom))
(set/monotonic (time_varying_relation suspendedFrom))
(set/monotonic (arg suspendedFrom 1 person))
(set/monotonic (arg suspendedFrom 2 organization))

;; A member may borrow from the library it belongs to, unless the library suspended it.
(exceptWhen (suspendedFrom ?p ?lib)
  (set/defaultRule (set/forwardRule (implies (and (memberOf ?p ?lib)) (may ?p copy_loan)))))
(set/defaultRule (set/forwardRule (implies (and (suspendedFrom ?p ?lib)) (not (may ?p copy_loan)))))
```

**Forward or backward** decides each rule's direction. The two rules conclude one sentence
per member, an extent the membership list bounds, and the desk reads the permission at
every checkout. The practice wraps such a rule `set/forwardRule`. **The exception is a
query** asks that the condition read stored content, and every suspension is a fact the
desk states.

The permission per copy follows from the permission to borrow and the copy's mark. One
conclusion per member and copy is an extent of members times copies, which no read needs
stored, so the two rules stay bare, and a read that expands rules answers them:

```clojure composed
;; Per copy: a circulating copy may be borrowed, and a reference copy may not.
(implies (and (may ?p copy_loan) (circulating_copy ?c)) (may ?p (CopyLoanFn ?c)))
(implies (and (may ?p copy_loan) (reference_copy ?c)) (not (may ?p (CopyLoanFn ?c))))
```

**Guarded antecedents** asks whether each argument of the conclusion has the type its
position needs. `memberOf`'s first argument is an `agent`, the type `may`'s first argument
declares, and `CopyLoanFn`'s argument is a `collection_copy`, which each status is below.
The session reads the guard and the conclusions.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(doseq [s '[(unary_predicate collection_copy) (unary_predicate reference_copy)
            (unary_predicate circulating_copy) (unary_predicate copy_loan) (genl copy_loan event)
            (covering collection_copy reference_copy circulating_copy)
            (reifiable_function CopyLoanFn) (unary_function CopyLoanFn)
            (arg CopyLoanFn 1 collection_copy) (genlResult CopyLoanFn copy_loan)
            (instance_relation_predicate suspendedFrom) (time_varying_relation suspendedFrom)
            (arg suspendedFrom 1 person) (arg suspendedFrom 2 organization)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))
(doseq [r '[(exceptWhen (suspendedFrom ?p ?lib)
              (set/defaultRule (set/forwardRule (implies (and (memberOf ?p ?lib)) (may ?p copy_loan)))))
            (set/defaultRule (set/forwardRule (implies (and (suspendedFrom ?p ?lib)) (not (may ?p copy_loan)))))
            (implies (and (may ?p copy_loan) (circulating_copy ?c)) (may ?p (CopyLoanFn ?c)))
            (implies (and (may ?p copy_loan) (reference_copy ?c)) (not (may ?p (CopyLoanFn ?c))))]]
  (v/assert kb r 'CxLibrary))
(v/ask? kb '(genl person agent) 'CxLibrary)                       ;=> true

(v/assert kb '(memberOf Ann DoverLibrary) 'CxDover)
(v/assert kb '(memberOf Cy DoverLibrary) 'CxDover)
(def suspension (v/assert kb '(suspendedFrom Cy DoverLibrary) 'CxDover))
(v/assert kb '(circulating_copy Copy2) 'CxDover)
(v/assert kb '(reference_copy Atlas1) 'CxDover)

;; the member rule fires for Ann, and the suspension excepts Cy
(map #(v/ask? kb % 'CxDover) '[(may Ann copy_loan) (may Cy copy_loan) (not (may Cy copy_loan))])
;=> (true false true)
(select-keys (v/why-not kb '(may Cy copy_loan) 'CxDover) [:reason :exception])
;=> {:reason :excepted, :exception (suspendedFrom Cy DoverLibrary)}
(v/contradictions kb 'CxDover)                                    ;=> []

;; the per-copy rules answer a read that expands rules
(set (v/query kb '(may Ann ?k) 'CxDover {:max-depth 2}))
;=> #{{?k (CopyLoanFn Copy2)} {?k copy_loan}}
(set (v/query kb '(not (may Ann ?k)) 'CxDover {:max-depth 2}))
;=> #{{?k (CopyLoanFn Atlas1)}}
;; the ground goal for the permission the open goal answers is not proved
(set (v/query kb '(may Ann (CopyLoanFn Copy2)) 'CxDover {:max-depth 2}))   ;=> #{}
(set (v/query kb '(may Cy ?k) 'CxDover {:max-depth 2}))          ;=> #{}

;; one change: the library lifts the suspension
(v/retract! kb suspension)
(v/ask? kb '(may Cy copy_loan) 'CxDover)                          ;=> true
```

A forward firing is placed in the maximal contexts that see the rule and the facts it
matched (**Placement: a rule names no target context**). The rules are in CxLibrary and the
memberships in CxDover, so each permission is placed in CxDover, and a second branch's
members get theirs in their own context.

### A suspended member who is also staff

The branch lets its staff borrow for their work, such as a display or a story time, under
their employment and not their membership. `worksFor` is society.txt's employment, and
CxSocial states `(genl worksFor memberOf)`, so a staff member is a member too, and the
member rule already reaches one who is not suspended. The staff rule decides the case of a
suspended staff member:

```clojure composed
;; Staff may borrow for their work, under their employment.
(set/defaultRule (set/forwardRule (implies (and (worksFor ?p ?lib)) (may ?p copy_loan))))
```

The staff rule and the suspension's denial are two defaults with contrary conclusions for
one case, and the theory holds no fact that ranks one above the other. **Two rules, one
case** states both rules and leaves the pair standing. **Brave and cautious readings**
answers the desk's two questions: whether some resolution lets the staff member borrow,
and whether every resolution does. **Committing one resolution** writes one resolution
into a context the desk application reads, and leaves the dilemma in CxDover.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def kb (v/add-reasoner kb :brave-cautious))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(doseq [s '[(unary_predicate copy_loan) (genl copy_loan event)
            (instance_relation_predicate suspendedFrom) (arg suspendedFrom 1 person)
            (arg suspendedFrom 2 organization)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))
(doseq [r '[(exceptWhen (suspendedFrom ?p ?lib)
              (set/defaultRule (set/forwardRule (implies (and (memberOf ?p ?lib)) (may ?p copy_loan)))))
            (set/defaultRule (set/forwardRule (implies (and (suspendedFrom ?p ?lib)) (not (may ?p copy_loan)))))
            (set/defaultRule (set/forwardRule (implies (and (worksFor ?p ?lib)) (may ?p copy_loan))))]]
  (v/assert kb r 'CxLibrary))
(v/assert kb '(memberOf Ann DoverLibrary) 'CxDover)
(v/assert kb '(worksFor Bo DoverLibrary) 'CxDover)
(v/assert kb '(suspendedFrom Bo DoverLibrary) 'CxDover)
(v/ask? kb '(memberOf Bo DoverLibrary) 'CxDover)                  ;=> true

;; the two defaults leave a dilemma on Bo, and Ann's permission stands apart from it
(map #(v/ask? kb % 'CxDover) '[(may Bo copy_loan) (not (may Bo copy_loan))])   ;=> (true true)
(map :sentence (:sides (first (v/contradictions kb 'CxDover))))
;=> ((may Bo copy_loan) (not (may Bo copy_loan)))
(:verdict (v/argue kb '(may Bo copy_loan) 'CxDover))              ;=> :contradiction
(map #(v/ask? kb % 'CxDover)
     '[(bravely (may Bo copy_loan)) (cautiously (may Bo copy_loan)) (cautiously (may Ann copy_loan))])
;=> (true false true)

;; one resolution, committed for the desk
(def chosen (v/assert kb '(do/labeling CxDoverDesk) 'CxDover))
(update-vals (:classification chosen) count)                      ;=> {:true 0, :supportable 2, :false 0}
(map #(v/ask? kb % 'CxDoverDesk) '[(may Bo copy_loan) (not (may Bo copy_loan)) (may Ann copy_loan)])
;=> (false true true)
[(v/contradictions kb 'CxDoverDesk) (count (v/contradictions kb 'CxDover))]   ;=> [[] 1]
```

The cautious reading answers the desk's question for an application that must not lend
on a disputed right: Ann may borrow in every resolution, and Bo in only some. The labeling
picks one side for Bo, and CxDover keeps the dilemma as the record of what the policy says.

### The call number

The catalogue gives each copy a call number: a class number, a space and three capital
letters, such as "813.3 MEL". A call number is a string, and the argument check should
hold a value of another form inert. **A definition at the argument check** states the type's
definition `:monotonic`, with every conjunct evaluable. **A computed condition** states it
as a `defnSufficient` and `defnNecessary` pair. The search for a string type finds two
below `string`, and neither is a call number:

```sh
git grep -hoE '\(genl [a-z_]+ (string|character_string)\)' -- resources/kb
```

```clojure composed
(set/monotonic (unary_predicate call_number))
(comment call_number "A string a library's catalogue shelves a copy by: a class number of three digits, an optional decimal part, a space, and three capital letters, such as \"813.3 MEL\".")
(set/monotonic (time_invariant_relation call_number))
(set/monotonic (genl call_number string))
(set/monotonic (defnSufficient call_number (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}")))
(set/monotonic (defnNecessary call_number (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}")))

(comment callNumberOf "(callNumberOf ?copy ?string) means that the catalogue of ?copy's library shelves ?copy by the call number ?string. A reclassified copy takes a new call number.")
(set/monotonic (binary_predicate callNumberOf))
(set/monotonic (instance_relation_predicate callNumberOf))
(set/monotonic (time_varying_relation callNumberOf))
(set/monotonic (arg callNumberOf 1 collection_copy))
(set/monotonic (arg callNumberOf 2 call_number))
(set/monotonic (functional callNumberOf))
```

The session states three values and runs **the two halves agree** over candidate values.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(doseq [s '[(unary_predicate collection_copy) (unary_predicate call_number) (genl call_number string)
            (defnSufficient call_number (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}"))
            (defnNecessary call_number (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}"))
            (binary_predicate callNumberOf) (instance_relation_predicate callNumberOf)
            (arg callNumberOf 1 collection_copy) (arg callNumberOf 2 call_number)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))

;; the definition admits the first value and convicts the second; the kind convicts the third
(v/assert kb '(callNumberOf Copy1 "813.3 MEL") 'CxDover)
(v/assert kb '(callNumberOf Copy2 "Moby-Dick") 'CxDover)
(v/assert kb '(callNumberOf Copy3 813) 'CxDover)
(map #(:reason (v/why-not kb % 'CxDover))
     '[(callNumberOf Copy1 "813.3 MEL") (callNumberOf Copy2 "Moby-Dick") (callNumberOf Copy3 813)])
;=> (nil :inert :inert)
(map :sentence (filter #(= :inert-argument (:violation %)) (v/violations kb)))
;=> ((callNumberOf Copy2 "Moby-Dick") (callNumberOf Copy3 813))

;; the two halves agree on every candidate, so the audit reports no finding
(select-keys (v/kb-integrity kb #{"813.3 MEL" "813 MEL" "Moby-Dick" "PS2384"} 'CxLibrary
                             {:categories #{:definition-inconsistencies}})
             [:status :candidate-count :definition-inconsistencies])
;=> {:status :audited, :candidate-count 4}
```

A `nil` reason is a believed sentence, and an inert one is stored and believed nowhere.

### The branch's catalogue

The branch's catalogue lists every copy in its collection, and the catalogue is the
source of every `inCollectionOf` fact the branch states. **A closed extent** grants that
completeness for the one argument value: `(closedExtentForArg inCollectionOf 2
DoverLibrary)`, stated in CxDover. The grant says nothing of another library's
collection, which CxDover does not list (**Closed and bound**).

```clojure composed
;; CxDover: the catalogue lists every copy in the branch's collection.
(closedExtentForArg inCollectionOf 2 DoverLibrary)
```

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(doseq [s '[(unary_predicate collection_copy) (instance_relation_predicate inCollectionOf)
            (arg inCollectionOf 1 collection_copy) (arg inCollectionOf 2 organization)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))
(v/assert kb '(inCollectionOf Copy1 DoverLibrary) 'CxDover)
(v/assert kb '(inCollectionOf Copy2 DoverLibrary) 'CxDover)
(v/ask? kb '(not (inCollectionOf Copy7 DoverLibrary)) 'CxDover)   ;=> false

;; one change: the grant
(v/assert kb '(closedExtentForArg inCollectionOf 2 DoverLibrary) 'CxDover)
(map #(v/ask? kb % 'CxDover) '[(not (inCollectionOf Copy7 DoverLibrary))
                                (not (inCollectionOf Copy1 DoverLibrary))
                                (not (inCollectionOf Copy7 LeedsLibrary))])
;=> (true false false)
(:verdict (v/argue kb '(inCollectionOf Copy7 DoverLibrary) 'CxDover))  ;=> :false
```

The grant's audit names the members: every `inCollectionOf` fact for the branch is stored
in CxDover, and no backward rule derives one.

## Exercises

### On paper

**7.1.** A colleague wraps the per-copy permission rule `set/forwardRule`. The branch has
4,000 members and 60,000 circulating copies. Count the conclusions the rule stores, and
name the practice that decides the direction.

**7.2.** The branch decides that a suspended staff member gets neither conclusion until a
manager rules. Write the two rules with **Neither side wins**.

**7.3.** A colleague states `(genl call_number string)` and drops the definition. Name the
values the argument check then admits.

**7.4.** A colleague states `(closed_extent_predicate inCollectionOf)` in CxDover in place
of the grant for one value. Name what CxDover then concludes about a copy in the Leeds
branch's collection.

### At the REPL

**7.5.** Write the session for Exercise 7.2: the rules for Bo, and Ann's and Cy's reads
unchanged.

**7.6.** A colleague adds the Library of Congress form, such as "PS2384 .M6", as a second
`defnSufficient` of `call_number`. Write a session that runs the two halves over
candidates, and fixes the finding.
