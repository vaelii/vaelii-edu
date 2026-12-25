# Relations, events and functions

- **Covers:** the relation between a copy and its collection, with its argument types
  and properties; the loan as an event with its participants; the kind of loan of one
  copy as a function, read by the shipped `may`.
- **Not here:** the rule that grants a member permission to borrow →
  [Rules](../../textbook/rules.md); a loan's dates and its due date →
  [Time](../../textbook/time.md); the collection a copy is in at one time →
  [Time](../../textbook/time.md#time-from-the-slice).
- **Assumes:** [Belief, separations and overlaps](belief-separations-and-overlaps.md).

Units 2 to 4 minted types. Unit 1's facts already used two shipped relations: `memberOf`,
which takes an agent and an organization, and `worksFor`, which society.txt places below
it. This unit adds the relations the library needs beyond those: which collection a copy
is in, the loan of a copy, and the permission to borrow one copy.

## Readings

- [The predicate hierarchy](../../textbook/predicate-hierarchy.md)
- [Argument types](../../textbook/argument-types.md)
- [Relation properties](../../textbook/relation-properties.md)
- [Events](../../textbook/events.md)
- [Claims about kinds](../../textbook/claims-about-kinds.md)
- [Functions](../../textbook/functions.md)

## The project step

### Search first

The search for each relation runs as unit 2's did, over the shipped files:

```sh
git grep -nwiE 'lend\w*|borrow\w*|loans?|collections?' -- resources/kb
git grep -nE '^\(comment (owns|actor|doneBy|performedBy|may) ' -- resources/kb
```

No shipped term names a loan, a lending or a collection. The second search finds three
terms the theory places its relations against. society.txt's `owns` is legal ownership,
and takes a party first:

```clojure
(arg owns 1 party)
(arg owns 2 tangible)
```

abstract.txt's `actor` is the participant relation every event role sits below, and
life.txt's `may` is permission to be the doer of a kind of happening. CxTra builds a
permission to act on one resource from a function to a happening kind, and the theory
reuses that pattern in the last section:

```clojure
(comment WriteAccessFn "(WriteAccessFn ?resource) means the happening kind of changing ?resource's contents or state under a grant, a kind below write_access. A grant is stated as (able ?principal (WriteAccessFn ?resource)).")
```

### The collection a copy is in

A library's catalogue lists the copies in its collection, and the theory states the
listing as a relation between the copy and the library. The relation block follows
[The relation block](../../textbook/definitional-block.md#the-relation-block): a signature
and a definition, the relation kind, the rigidity kind, the argument types, a parent where
one is true, and the properties.

- **Argument types.** Every filler of position 1 is a collection copy, by the meaning of
  `collection_copy`. Position 2 takes `organization`, the narrowest shipped type every
  library is a member of (**As tight as the truth allows**). No rule of the theory reads a
  library type, so the theory mints none.
- **No parent.** A library owns most of its copies, and `(genlInverse inCollectionOf
  owns)` would read each listing as ownership. The argument types admit the edge: `owns`
  takes a `party` first, and an organization is a party. The edge is false of a copy
  another library deposits, which is in the collection that lists it and is owned by
  another library.
- **functional.** A copy is listed in one collection at a time, and a transfer moves it
  between branches. The relation takes the mark, and each value belongs in the time slice
  it holds in ([functional](../../textbook/relation-properties.md#functional)).
- **A requirement on every collection copy.** Each collection copy is listed in some
  collection, and no rule can name the library for a copy the facts do not place.
  **The predAll family** records the requirement as a *Specified* declaration, which an
  audit checks and which derives nothing.

```clojure composed
(comment inCollectionOf "(inCollectionOf ?copy ?library) means that ?library's catalogue lists ?copy in its collection. A copy another library deposits is in the collection that lists it, whoever owns it.")
(set/monotonic (instance_relation_predicate inCollectionOf))
(set/monotonic (time_varying_relation inCollectionOf))
(arg inCollectionOf 1 collection_copy)
;; No type below organization names a library, and no rule of the theory reads one.
(arg inCollectionOf 2 organization)
;; Not (genlInverse inCollectionOf owns): a deposited copy is in a collection whose
;; library does not own it.
;; A copy is in one collection at a time and moves between branches, so each value is
;; stated in the time slice it holds in.
(set/monotonic (functional inCollectionOf))
(predAllSpecified inCollectionOf collection_copy)
```

The session states one listing and reads the types the declarations conclude. It then
lists the copy at a second library, gives position 2 a number, and runs the audit the
requirement declares.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(unary_predicate book-copy) 'CxLibrary)
(v/assert kb '(genl book-copy made) 'CxLibrary {:strength :monotonic})
(v/assert kb '(unary_predicate collection_copy) 'CxLibrary)
(v/assert kb '(genl collection_copy book-copy) 'CxLibrary {:strength :monotonic})
(doseq [s '[(instance_relation_predicate inCollectionOf) (time_varying_relation inCollectionOf)
            (arg inCollectionOf 1 collection_copy) (arg inCollectionOf 2 organization)
            (functional inCollectionOf)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))
(v/assert kb '(predAllSpecified inCollectionOf collection_copy) 'CxLibrary)

;; the declarations type both arguments
(v/assert kb '(inCollectionOf Copy1 DoverLibrary) 'CxDover)
(map #(v/ask? kb % 'CxDover) '[(collection_copy Copy1) (book-copy Copy1) (organization DoverLibrary)])
;=> (true true true)
(v/subsumption-status kb 'person 'organization 'CxLibrary)          ;=> :disjoint

;; a second collection at the default strength is a dilemma
(v/assert kb '(inCollectionOf Copy1 LeedsLibrary) 'CxDover)
(map (juxt :kind :sentence) (v/contradictions kb 'CxDover))
;=> ([:functional (contradicts (inCollectionOf Copy1 DoverLibrary) (inCollectionOf Copy1 LeedsLibrary))])

;; a number in position 2 is held inert
(v/assert kb '(inCollectionOf Copy3 5) 'CxDover)
(:reason (v/why-not kb '(inCollectionOf Copy3 5) 'CxDover))         ;=> :inert
(map :sentence (filter #(= :inert-argument (:violation %)) (v/violations kb)))
;=> ((inCollectionOf Copy3 5))

;; a collection copy no listing places
(v/assert kb '(collection_copy Copy4) 'CxDover)
(v/specified-violations kb 'inCollectionOf 'collection_copy 'CxDover)
;=> {:status :audited, :violations #{Copy4}}
```

The two listings of Copy1 are a dilemma and not a merge: two symbols at the default
strength may name one library or two, and **functional** merges only known-true values.

### The loan

A loan of a copy runs from the checkout to the return. It happens over that time with no
gap, so the theory places it below shipped `event`, "an occurrence located in time, with
no gap, whose state changes". "Loan" alone also names a loan of money, so the type's name
says what is lent. A loan is a loan for as long as it exists, so the type is rigid.

Each participant gets a relation that takes the event first (**event arg1**), and each sits
below `actor`. abstract.txt makes every binary spec of `actor` a `situation_predicate`, so
the roles take their rigidity from that mark. **Placing a relation under a more general
one** asks for the tightest true parent, and the borrower's relation shows why `actor` is
that parent. `doneBy` names the one who brought a happening about. A parent who checks out
a copy on a child's card brings the loan about, and the child is the borrower, so
`(genl borrowerOf doneBy)` is false of that loan.

**functional** holds of the borrower and of the lender: one card and one library per loan.
It fails for the copy. A book-club kit of ten copies in one bag is checked out as one loan,
so the theory banks the declined mark (**Banking a declined property**).

```clojure composed
(unary_predicate copy_loan)
(comment copy_loan "An event in which a library lends a collection copy to a borrower, from the checkout to the return. A renewal extends the loan, and a copy returned and checked out again starts a second loan.")
(set/monotonic (time_invariant_relation copy_loan))
(positiveExampleComment copy_loan "Ann's three-week loan of a paperback of Moby-Dick from the Dover branch")
(negativeExampleComment copy_loan "reading a reference copy at a desk in the branch, which lends nothing")
(set/monotonic (genl copy_loan event))

(comment loanedCopyOf "(loanedCopyOf ?loan ?copy) means that ?copy is a copy lent in ?loan.")
(set/monotonic (instance_relation_predicate loanedCopyOf))
(arg loanedCopyOf 1 copy_loan)
(arg loanedCopyOf 2 collection_copy)
(set/monotonic (genl loanedCopyOf actor))
;; A book-club kit of ten copies in one bag is checked out as one loan.
(not (functional loanedCopyOf))

(comment borrowerOf "(borrowerOf ?loan ?person) means that ?person is the borrower in ?loan: the holder of the card the loan is recorded against.")
(set/monotonic (instance_relation_predicate borrowerOf))
(arg borrowerOf 1 copy_loan)
(arg borrowerOf 2 person)
;; Not (genl borrowerOf doneBy): a parent who checks out a copy on a child's card brings
;; the loan about, and the child is the borrower.
(set/monotonic (genl borrowerOf actor))
(set/monotonic (functional borrowerOf))

(comment lenderOf "(lenderOf ?loan ?library) means that ?library lends the copy in ?loan.")
(set/monotonic (instance_relation_predicate lenderOf))
(arg lenderOf 1 copy_loan)
(arg lenderOf 2 organization)
(set/monotonic (genl lenderOf actor))
(set/monotonic (functional lenderOf))
```

The session describes one loan and reads its participants through `actor`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(unary_predicate collection_copy) 'CxLibrary)
(v/assert kb '(unary_predicate copy_loan) 'CxLibrary)
(v/assert kb '(genl copy_loan event) 'CxLibrary {:strength :monotonic})
(doseq [[r t] '[[loanedCopyOf collection_copy] [borrowerOf person] [lenderOf organization]]]
  (v/assert kb (list 'instance_relation_predicate r) 'CxLibrary {:strength :monotonic})
  (v/assert kb (list 'arg r 1 'copy_loan) 'CxLibrary)
  (v/assert kb (list 'arg r 2 t) 'CxLibrary)
  (v/assert kb (list 'genl r 'actor) 'CxLibrary {:strength :monotonic}))

(v/assert kb '(loanedCopyOf Loan1 Copy2) 'CxDover)
(v/assert kb '(borrowerOf Loan1 Ann) 'CxDover)
(v/assert kb '(lenderOf Loan1 DoverLibrary) 'CxDover)

;; every role answers an actor goal, and the declarations type each filler
(set (v/ask kb '(actor Loan1 ?x) 'CxDover))
;=> #{{?x DoverLibrary} {?x Copy2} {?x Ann}}
(map #(v/ask? kb % 'CxDover) '[(copy_loan Loan1) (happening Loan1) (person Ann) (collection_copy Copy2)])
;=> (true true true true)
(v/ask? kb '(situation_predicate borrowerOf) 'CxLibrary)          ;=> true
(v/ask? kb '(doneBy Loan1 Ann) 'CxDover)                          ;=> false
```

### The kind of loan of one copy

The librarian's rules permit a member to borrow one copy and not another: a reference
copy is not lent. `may` takes a kind of happening second, so a permission to borrow one
copy needs a kind whose members are the loans of that copy. CxTra names such a kind with a
function per resource, and the theory follows its pattern (**don't skip the predicate**):

- The function `CopyLoanFn` maps a copy to the kind of its loans, and `genlResult` places
  each value below `copy_loan`.
- The function is `reifiable_function`. Each application denotes a kind, and the
  applications are bounded by the copies in the collections (**Reifiable or structural**).
- `loanKindOf` is the corresponding predicate, the copy first and the kind second.

```clojure composed
;; CxTra names the happening kind of acting on one resource with a function, and states
;; a grant as (able ?principal (WriteAccessFn ?resource)). The theory follows the pattern
;; for the permission to borrow one copy, which may reads.
(comment CopyLoanFn "(CopyLoanFn ?copy) means the happening kind of a loan of ?copy, a kind below copy_loan. A permission to borrow the copy is stated as (may ?person (CopyLoanFn ?copy)).")
(reifiable_function CopyLoanFn)
(unary_function CopyLoanFn)
(functionCorrespondingBinaryPredicate CopyLoanFn loanKindOf)
(arg CopyLoanFn 1 collection_copy)
(genlResult CopyLoanFn copy_loan)

(comment loanKindOf "(loanKindOf ?copy ?kind) means that ?kind is the happening kind of a loan of ?copy: (CopyLoanFn ?copy) is ?kind.")
(binary_predicate loanKindOf)
(set/monotonic (time_invariant_relation loanKindOf))
(arg loanKindOf 1 collection_copy)
(genlArg loanKindOf 2 copy_loan)
(set/monotonic (functional loanKindOf))
```

The session states one permission and reads what `may`'s declarations carry from it.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxDover CxLibrary) 'CxUniverse)
(v/assert kb '(unary_predicate collection_copy) 'CxLibrary)
(v/assert kb '(unary_predicate copy_loan) 'CxLibrary)
(v/assert kb '(genl copy_loan event) 'CxLibrary {:strength :monotonic})
(doseq [s '[(reifiable_function CopyLoanFn) (unary_function CopyLoanFn)
            (functionCorrespondingBinaryPredicate CopyLoanFn loanKindOf)
            (arg CopyLoanFn 1 collection_copy) (genlResult CopyLoanFn copy_loan)
            (binary_predicate loanKindOf) (arg loanKindOf 1 collection_copy)
            (genlArg loanKindOf 2 copy_loan) (functional loanKindOf)]]
  (v/assert kb s 'CxLibrary))

(v/assert kb '(may Ann (CopyLoanFn Copy2)) 'CxDover)

;; the value is a kind below copy_loan, and the predicate answers it
(map #(v/ask? kb % 'CxDover)
     '[(genl (CopyLoanFn Copy2) copy_loan) (loanKindOf Copy2 (CopyLoanFn Copy2)) (collection_copy Copy2)])
;=> (true true true)

;; may carries the permission up to the broader kinds, and to no other copy
(map #(v/ask? kb (list 'may 'Ann %) 'CxDover) '[copy_loan event (CopyLoanFn Copy3)])
;=> (true true false)

;; a loan of Copy2 is a member of the kind
(v/assert kb '((CopyLoanFn Copy2) Loan1) 'CxDover)
(v/ask? kb '(copy_loan Loan1) 'CxDover)                           ;=> true
```

The permission to borrow Copy2 is a permission for a kind of loan, and `may`'s
`transitiveInArg` declaration carries it to `copy_loan` and every kind above. Nothing
carries it to Copy3, whose loans are another kind. Unit 7 writes the rules that conclude
these permissions from membership, and their exceptions.

## Exercises

### On paper

**5.1.** A colleague states `(genlInverse inCollectionOf owns)`, so that a question about
what a library owns finds its collection. Name the case the edge is false of, and say what
the theory can write instead.

**5.2.** A colleague places `borrowerOf` below `doneBy`, so that the shipped `may` reads the
borrower as the doer. Name the loans for which the edge is false, and say where the
default that a borrower brings the loan about belongs.

**5.3.** A colleague proposes `DueDateFn`, a function from a loan to the date the copy is
due back. A renewal moves the due date. Decide whether the function denotes one thing per
loan, and what the theory states instead.

**5.4.** The librarian says "reference copies are not lent". Decide whether the sentence is
a claim about the kind `reference_copy` or about its members, citing **Kinds and members
are different claims**, and name the vocabulary of this unit it is written in.

### At the REPL

**5.5.** Write a session that states `(functional loanedCopyOf)`, checks out a book-club
kit of two copies as one loan, and reads the reports. Then state the theory's banked
decision in place of the mark, and read them again.

**5.6.** Write a session with two collection copies, one listed in a collection and one
not, that runs the audit `predAllSpecified` declares. Then list the second copy and run
the audit again.
