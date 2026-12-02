# The theory as one file

- **Covers:** the theory's file; loading it; the two integrity runs and each finding
  fixed or kept; the theory described as a vocabulary change; one revision, previewed and
  landed.
- **Not here:** the common-sense tests a shipped change adds → [The vocabulary
  change](../../textbook/vocab-pr.md#common-sense-tests).
- **Assumes:** [Names, quantities and time](names-quantities-and-time.md).

## Readings

- [File layout](../../textbook/file-layout.md)
- [The audit sequence](../../textbook/audit-sequence.md)
- [The vocabulary change](../../textbook/vocab-pr.md)
- [Revising a theory](../../textbook/revising.md)

## The project step

### The file

[library/CxLibrary.txt](library/CxLibrary.txt) holds the theory. **Where a file goes**
puts a theory in a middle file named `Cx<Name>.txt`, one context per file, so the file is
named for CxLibrary and loads into it. **The header comment** opens the file with a `;;`
block that names the file, says what it holds, and states which contexts the theory sees
and which see it:

```clojure composed
;; CxLibrary — theory of a lending library: its works and copies, its members and staff,
;; and its loans. The course "Knowledge engineering with inference" builds the theory one
;; unit at a time. CxLibrary sees CxTra, which holds conceptual_work, carries and
;; digital_artifact. A branch's individuals and facts belong in a context below CxLibrary,
;; never here: a real branch's context sees CxRealWorld too, and a fiction's sees CxWell.
```

The header also states what no sentence of the file states: no context sees CxLibrary
until a branch places itself below it.

**Term-centric blocks** groups every sentence about one term into one block, and the file
does: `git grep -n 'callNumberOf' library/CxLibrary.txt` returns one run of seven lines. The practice also runs the blocks in natural sort order by
term. The file runs them by topic instead, in the order the units built them, as
`CxTra.txt` does. **The two strength and storage spellings** wraps each known-true
sentence in `set/monotonic`, and **A note that names the exception** puts the
`acknowledgedFinding` for `(genl book-copy tangible)` in that edge's block.

### The load and the audit

The session holds the file as unit 9 left it, in a quoted vector, and writes it to a
temporary directory for `load-text!`. Before the load it reads the separation counts
CxLibrary would see without the theory, which are CxTra's (**Separation counts**). It
runs both `kb-integrity` calls of **One run of the tools** over the theory's terms in
CxLibrary. The review call's census reads the whole KB, so the session keeps the findings
that name the theory's terms.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(def theory
 '[
  ;; CxLibrary — theory of a lending library: its works and copies, its members and staff,
  ;; and its loans. The course "Knowledge engineering with inference" builds the theory one
  ;; unit at a time. CxLibrary sees CxTra, which holds conceptual_work, carries and
  ;; digital_artifact. A branch's individuals and facts belong in a context below CxLibrary,
  ;; never here: a real branch's context sees CxRealWorld too, and a fiction's sees CxWell.

  ;; CxLibrary builds on CxTra's conceptual_work, carries and digital_artifact, and on
  ;; upper terms every context sees. CxWell does not see CxLibrary, which would carry CxTra
  ;; into every everyday context: a branch opts in with its own edge.
  (genlCx CxLibrary CxTra)
  ;; The genlCx edges name CxLibrary in CxUniverse, so its comment is stated there too.
  (ist CxUniverse (comment CxLibrary "The theory of a lending library: the works it holds, the copies that carry them, the people who borrow and work there, and the loans of copies to borrowers. A branch's individuals and facts are stated in a context below CxLibrary."))

  ;; ==== works and copies =====================================================
  ;; "Book" names two concepts: the work, which is information, and a copy, which is a
  ;; made thing that carries the work. A search for book in resources/kb finds no term,
  ;; and CxTra's conceptual_work comment draws the same line, so each concept is a sense
  ;; below the near match it was found beside.

  (set/monotonic (unary_predicate book-work))
  (comment book-work "A conceptual work of written text published as one whole, such as a novel, a cookbook or an atlas. The work is the same work in every copy that carries its text.")
  (set/monotonic (time_invariant_relation book-work))
  (positiveExampleComment book-work "the novel Moby-Dick")
  (positiveExampleComment book-work "a cookbook with no named author")
  (negativeExampleComment book-work "a newspaper article, which is published inside an issue")
  (negativeExampleComment book-work "a copy of Moby-Dick on a shelf, which carries the work")
  (set/monotonic (genl book-work conceptual_work))

  (set/monotonic (unary_predicate book-copy))
  (comment book-copy "A made thing of printed or written pages bound together, which carries one or more book-works. A copy stays a book-copy while it exists: one with a torn cover and lost pages is still one.")
  (set/monotonic (time_invariant_relation book-copy))
  (positiveExampleComment book-copy "a paperback of Moby-Dick")
  (positiveExampleComment book-copy "a water-damaged copy withdrawn from the shelves")
  (negativeExampleComment book-copy "a file of Moby-Dick on an e-reader, which is information and not a made thing")
  (negativeExampleComment book-copy "a magazine issue, whose pages carry articles and no book-work")
  ;; The walk down from made: clothing is worn on the body, a container holds objects in
  ;; its interior, an electronic device is built around a circuit, furniture is for use in
  ;; a room, a machine has parts an energy source moves, and a vehicle transports people
  ;; or goods. A book-copy is none of these, so made is its tightest parent.
  (set/monotonic (genl book-copy made))
  ;; abstract.txt's (partition tangible made natural) is a default, so a separation from an
  ;; intangible type undercuts made's edge to tangible. A copy is tangible in every context.
  (set/monotonic (genl book-copy tangible))
  (acknowledgedFinding :derivable-stated-edge (Quote (genl book-copy tangible)) "made reaches tangible through a default partition, and a book-copy is tangible in every context")
  (seeAlso book-copy book-work)
  ;; Every copy carries some book-work, which the catalogue may not have identified yet. No
  ;; reader needs the work named, so the requirement is an Exists declaration.
  (predAllExists carries book-copy book-work)

  ;; ==== separations of a copy and a work =====================================
  ;; Each separation is stated at the highest level at which it is true. mechanism holds
  ;; machine and electronic_device, and biological holds organism. made overlaps both, so
  ;; the copy's side climbs no higher. A sound book contains an electronic device and is
  ;; not one, and a vellum binding was part of an animal and is not part of one now.
  (set/monotonic (disjoint book-copy mechanism))
  (set/monotonic (disjoint book-copy biological))
  (set/monotonic (disjoint book-copy clothing))
  (set/monotonic (disjoint book-copy furniture))
  (set/monotonic (disjoint book-copy vehicle))
  ;; The talking library books of the film The Pagemaster are copies with social agency,
  ;; so the separation is a default a fiction may deny. The real world restates it.
  (disjoint book-copy person)
  (ist CxRealWorld (set/monotonic (disjoint book-copy person)))
  ;; A book safe is a copy whose pages are cut hollow to hold valuables. Gluing the hollow
  ;; shut ends it as a container and leaves the copy, and pulping ends it as both.
  (set/monotonic (orthogonal book-copy container))
  ;; conceptual_work's comment says a work stays the same in each encoding of it, and a
  ;; digital_artifact is an encoding. CxTra states no separation for the pair.
  (set/monotonic (disjoint conceptual_work digital_artifact))

  ;; ==== copy statuses ========================================================
  ;; The catalogue marks each copy in the collection reference or circulating. A copy
  ;; passes between the marks and stays the same copy, so each status is anti-rigid.

  (set/monotonic (unary_predicate collection_copy))
  (comment collection_copy "A book-copy that a library's catalogue lists in its collection, marked reference or marked for circulation. A copy the library withdraws and sells stops being a collection copy and stays the same copy.")
  (set/monotonic (time_varying_relation collection_copy))
  (positiveExampleComment collection_copy "a paperback of Moby-Dick on the branch's open shelves")
  (negativeExampleComment collection_copy "a member's own copy brought to a reading group")
  (set/monotonic (genl collection_copy book-copy))
  ;; Every collection copy holds one of the two marks, and a copy the catalogue moves holds
  ;; each in turn, so the marks cover the collection and do not separate it. The cover
  ;; installs each status's edge to collection_copy.
  (set/monotonic (covering collection_copy reference_copy circulating_copy))
  ;; A default rather than a mark per copy: a copy newly catalogued, hypothesized or in a
  ;; story's library circulates unless the catalogue marks it reference.
  (exceptWhen (reference_copy ?c)
    (set/defaultRule (set/forwardRule (implies (and (collection_copy ?c)) (circulating_copy ?c)))))

  (set/monotonic (unary_predicate reference_copy))
  (comment reference_copy "A book-copy that its library's catalogue marks reference. A copy the catalogue moves to the open shelves stops being a reference copy and stays the same copy.")
  (set/monotonic (time_varying_relation reference_copy))
  (positiveExampleComment reference_copy "the branch's one copy of a county atlas, kept at the desk")
  (negativeExampleComment reference_copy "a second copy of the same atlas on the open shelves")

  (set/monotonic (unary_predicate circulating_copy))
  (comment circulating_copy "A book-copy that its library's catalogue marks for circulation. A copy out on loan, or back on the shelf, is a circulating copy until the catalogue changes its mark.")
  (set/monotonic (time_varying_relation circulating_copy))
  (positiveExampleComment circulating_copy "a paperback of Moby-Dick out on loan")
  ;; A copy passes between the two marks and stays the same copy. A disjoint would make
  ;; every copy the catalogue moves a clash, since memberships are checked without time.
  (set/monotonic (diachronicallyDisjoint reference_copy circulating_copy))
  (termsRelated reference_copy circulating_copy)

  ;; A first edition is rigid, so it sits below book-copy and not below reference_copy:
  ;; "first editions are reference copies" is a default about shelving, stated as a rule.
  (set/monotonic (unary_predicate first_edition_copy))
  (comment first_edition_copy "A book-copy from the first printing of the first edition of a book-work it carries. Rigid: a first edition stays one for as long as it exists, on whichever shelf the library keeps it.")
  (set/monotonic (time_invariant_relation first_edition_copy))
  (positiveExampleComment first_edition_copy "an 1851 copy of Moby-Dick from the first printing")
  (negativeExampleComment first_edition_copy "a copy from a later printing of the first edition")
  (set/monotonic (genl first_edition_copy book-copy))

  ;; ==== the collection =======================================================

  (comment inCollectionOf "(inCollectionOf ?copy ?library) means that ?library's catalogue lists ?copy in its collection. A copy another library deposits is in the collection that lists it, whoever owns it.")
  (set/monotonic (instance_relation_predicate inCollectionOf))
  (set/monotonic (time_varying_relation inCollectionOf))
  (set/monotonic (arg inCollectionOf 1 collection_copy))
  ;; No type below organization names a library, and no rule of the theory reads one.
  (set/monotonic (arg inCollectionOf 2 organization))
  ;; Not (genlInverse inCollectionOf owns): owns takes a person first, and a deposited
  ;; copy is in a collection whose library does not own it.
  ;; A copy is in one collection at a time and moves between branches, so each value is
  ;; stated in the time slice it holds in.
  (set/monotonic (functional inCollectionOf))
  (predAllSpecified inCollectionOf collection_copy)

  ;; ==== loans ================================================================
  ;; A loan runs from the checkout to the return with no gap, so it is an event. Each
  ;; participant relation takes the loan first and sits below actor, and abstract.txt makes
  ;; every binary spec of actor a situation_predicate.

  (set/monotonic (unary_predicate copy_loan))
  (comment copy_loan "An event in which a library lends a collection copy to a borrower, from the checkout to the return. A renewal extends the loan, and a copy returned and checked out again starts a second loan.")
  (set/monotonic (time_invariant_relation copy_loan))
  (positiveExampleComment copy_loan "Ann's three-week loan of a paperback of Moby-Dick from the Dover branch")
  (negativeExampleComment copy_loan "reading a reference copy at a desk in the branch, which lends nothing")
  (set/monotonic (genl copy_loan event))

  (comment loanedCopyOf "(loanedCopyOf ?loan ?copy) means that ?copy is a copy lent in ?loan.")
  (set/monotonic (instance_relation_predicate loanedCopyOf))
  (set/monotonic (arg loanedCopyOf 1 copy_loan))
  (set/monotonic (arg loanedCopyOf 2 collection_copy))
  (set/monotonic (genl loanedCopyOf actor))
  ;; A book-club kit of ten copies in one bag is checked out as one loan.
  (not (functional loanedCopyOf))

  (comment borrowerOf "(borrowerOf ?loan ?person) means that ?person is the borrower in ?loan: the holder of the card the loan is recorded against.")
  (set/monotonic (instance_relation_predicate borrowerOf))
  (set/monotonic (arg borrowerOf 1 copy_loan))
  (set/monotonic (arg borrowerOf 2 person))
  ;; Not (genl borrowerOf doneBy): a parent who checks out a copy on a child's card brings
  ;; the loan about, and the child is the borrower.
  (set/monotonic (genl borrowerOf actor))
  (set/monotonic (functional borrowerOf))

  (comment lenderOf "(lenderOf ?loan ?library) means that ?library lends the copy in ?loan.")
  (set/monotonic (instance_relation_predicate lenderOf))
  (set/monotonic (arg lenderOf 1 copy_loan))
  (set/monotonic (arg lenderOf 2 organization))
  (set/monotonic (genl lenderOf actor))
  (set/monotonic (functional lenderOf))

  ;; ==== the kind of loan of one copy =========================================
  ;; CxTra names the happening kind of acting on one resource with a function, and states
  ;; a grant as (able ?principal (WriteAccessFn ?resource)). The theory follows the pattern
  ;; for the permission to borrow one copy, which may reads.

  (comment CopyLoanFn "(CopyLoanFn ?copy) means the happening kind of a loan of ?copy, a kind below copy_loan. A permission to borrow the copy is stated as (may ?person (CopyLoanFn ?copy)).")
  (set/monotonic (reifiable_function CopyLoanFn))
  (set/monotonic (unary_function CopyLoanFn))
  (set/monotonic (functionCorrespondingBinaryPredicate CopyLoanFn loanKindOf))
  (set/monotonic (arg CopyLoanFn 1 collection_copy))
  (set/monotonic (genlResult CopyLoanFn copy_loan))

  (comment loanKindOf "(loanKindOf ?copy ?kind) means that ?kind is the happening kind of a loan of ?copy: (CopyLoanFn ?copy) is ?kind.")
  (set/monotonic (binary_predicate loanKindOf))
  (set/monotonic (time_invariant_relation loanKindOf))
  (set/monotonic (arg loanKindOf 1 collection_copy))
  (set/monotonic (genlArg loanKindOf 2 copy_loan))
  (set/monotonic (functional loanKindOf))

  ;; ==== call numbers =========================================================
  ;; The argument check decides a literal value by a :monotonic definition whose conjuncts
  ;; are evaluable, stated as a sufficient and necessary pair. The edge to string makes the
  ;; kind decide what the definition leaves open.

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

  ;; ==== the right to borrow ==================================================
  ;; The branch's lending policy. A rule concludes each permission, since memberOf and may
  ;; relate different kinds of thing and no edge joins them.

  (comment suspendedFrom "(suspendedFrom ?person ?library) means that ?library has suspended ?person's right to borrow from it. The suspension ends when the library lifts it.")
  (set/monotonic (instance_relation_predicate suspendedFrom))
  (set/monotonic (time_varying_relation suspendedFrom))
  (set/monotonic (arg suspendedFrom 1 person))
  (set/monotonic (arg suspendedFrom 2 organization))

  ;; A member may borrow from the library it belongs to, unless the library suspended it.
  ;; One conclusion per member, and the exception and the dilemma read it, so it is forward.
  (exceptWhen (suspendedFrom ?p ?lib)
    (set/defaultRule (set/forwardRule (implies (and (memberOf ?p ?lib)) (may ?p copy_loan)))))
  ;; The excepted case's own conclusion.
  (set/defaultRule (set/forwardRule (implies (and (suspendedFrom ?p ?lib)) (not (may ?p copy_loan)))))
  ;; Staff may borrow for their work, under their employment. A suspended staff member is a
  ;; dilemma between this rule and the one above, and the theory ranks neither.
  (set/defaultRule (set/forwardRule (implies (and (worksFor ?p ?lib)) (may ?p copy_loan))))

  ;; Per copy: a circulating copy may be borrowed, and a reference copy may not. The extent
  ;; is members times copies, and no read needs it stored, so both rules are backward.
  (implies (and (may ?p copy_loan) (circulating_copy ?c)) (may ?p (CopyLoanFn ?c)))
  (implies (and (may ?p copy_loan) (reference_copy ?c)) (not (may ?p (CopyLoanFn ?c))))

  ;; A member who keeps three or more copies past their due dates is suspended until one is
  ;; returned. The suspension is the member rule's exception, and no rule concludes memberOf
  ;; or keepsOverdue from may, so the rule set stays stratified.
  (set/forwardRule
    (implies (and (memberOf ?p ?lib) (agg/count ?n ?c (keepsOverdue ?p ?c)) (lessThan 2 ?n))
             (suspendedFrom ?p ?lib)))

  ;; ==== overdue copies and the loan state ====================================
  ;; A loan is a happening, and core.txt concludes every type below happening
  ;; time_invariant_relation, so the overdue state is a relation between the member and
  ;; the copy and not a type of loan.

  (comment keepsOverdue "(keepsOverdue ?person ?copy) means that ?person borrowed ?copy and has kept it past its due date. The relation ends when ?copy is returned.")
  (set/monotonic (instance_relation_predicate keepsOverdue))
  (set/monotonic (time_varying_relation keepsOverdue))
  (set/monotonic (arg keepsOverdue 1 person))
  (set/monotonic (arg keepsOverdue 2 collection_copy))

  ;; The circulation system records each checkout and return as an event with its moment,
  ;; and the desk asks whether a copy was out at a moment between them, so the state is a
  ;; fluent. A branch states the narrative with happens, initiates and terminates.
  (comment OnLoanFn "(OnLoanFn ?copy) means the state of ?copy being out on loan: a checkout starts it and a return ends it.")
  (set/monotonic (reifiable_function OnLoanFn))
  (set/monotonic (unary_function OnLoanFn))
  (set/monotonic (arg OnLoanFn 1 collection_copy))
  (set/monotonic (result OnLoanFn fluent))

  ;; ==== fines ================================================================
  ;; The shipped KB has no currency. A cent is a hundredth of a dollar by definition, so
  ;; both units ship with the theory. dimensionOf concludes (physical_dimension Money), and
  ;; the shipped KB has no wider type for a dimension.

  (comment Money "The dimension of an amount of money in United States currency. Its base unit is USDollar.")
  (set/monotonic (dimensionOf USDollar Money))
  (set/monotonic (conversionFactor USDollar USDollar 1))
  (set/monotonic (dimensionOf USCent Money))
  (set/monotonic (conversionFactor USCent USDollar 0.01))

  (comment balanceOwedBy "(balanceOwedBy ?person ?amount) means that ?person owes the library ?amount in fines.")
  (set/monotonic (instance_relation_predicate balanceOwedBy))
  (set/monotonic (time_varying_relation balanceOwedBy))
  (set/monotonic (arg balanceOwedBy 1 person))
  (set/monotonic (arg balanceOwedBy 2 measure))
  (set/monotonic (functional balanceOwedBy))

  ;; A member who owes more than five dollars is suspended until the balance is paid down.
  (set/forwardRule
    (implies (and (memberOf ?p ?lib) (balanceOwedBy ?p ?amt)
                  (quantityGreaterThan ?amt (QuantityFn 5 USDollar)))
             (suspendedFrom ?p ?lib)))])

;; what CxLibrary would see without the theory
(:by-status (v/disjointness-audit kb 'CxTra))
;=> {:genl 1918, :disjoint 49121, :unknown 8443, :orthogonal 1057, :spec 1942}

(def dir (doto (java.io.File/createTempFile "theory" "") (.delete) (.mkdir)))
(spit (java.io.File. dir "CxLibrary.txt") (clojure.string/join "\n" (map pr-str theory)))
(select-keys (v/load-text! kb dir) [:contexts :sentences :files])
;=> {:contexts 1, :sentences 145, :files ["CxLibrary.txt"]}

(def terms '#{book-work book-copy collection_copy reference_copy circulating_copy
              first_edition_copy inCollectionOf copy_loan loanedCopyOf borrowerOf lenderOf
              CopyLoanFn loanKindOf call_number callNumberOf suspendedFrom keepsOverdue OnLoanFn
              Money USDollar USCent balanceOwedBy})
(defn defaults [r]
  {:status (:status r)
   :specified (into {} (for [[k {:keys [violations]}] (merge (:all-specified-violations r)
                                                            (:type-specified-violations r))]
                         [k violations]))
   :undeclared (set (map :term (:undeclared-term r)))
   :clashes (set (map :sentences (:rule-clash r)))})
(def review #{:twin-genls :derivable-stated-edge :disjoint-could-be-partition :missing-arg
              :open-sibling-pair :undecided-relation-property :taxonomy-island
              :rule-clash-review :rule-macro-review})
(defn reviews [r]
  {:undecided (set (keep (comp terms :predicate) (:undecided-relation-property r)))
   :open-pairs (set (for [{:keys [pairs]} (:open-sibling-pair r) p pairs :when (some terms p)] p))
   :stated-edges (set (for [{:keys [stated acknowledged]} (:derivable-stated-edge r)
                            :when (= 'CxLibrary (:context stated))]
                        [(:sentence stated) (some? acknowledged)]))
   :reviewed-clashes (count (filter #(some terms (flatten (:sentences %))) (:rule-clash-review r)))
   :partitions (set (for [{:keys [disjoint suggest]} (:disjoint-could-be-partition r)
                          :when (some terms (:sentence disjoint))]
                      suggest))})

(defaults (v/kb-integrity kb terms 'CxLibrary))
;=> {:status :gap,
;    :specified {[predAllQuotedSpecified comment symbol] #{USCent USDollar book-copy},
;                [typeAllSpecified rigidity_kind relation] #{OnLoanFn book-copy}},
;    :undeclared #{Money USCent USDollar},
;    :clashes #{[(implies (and (able ?var3 ?var4) (may ?var3 ?var4)) (can ?var3 ?var4))
;                (implies (and (reference_copy ?c) (may ?p copy_loan)) (not (may ?p (CopyLoanFn ?c))))]
;               [(implies (and (able ?var3 ?var4) (may ?var3 ?var4)) (can ?var3 ?var4))
;                (implies (suspendedFrom ?p ?lib) (not (may ?p copy_loan)))]
;               [(implies (and (circulating_copy ?c) (may ?p copy_loan)) (may ?p (CopyLoanFn ?c)))
;                (implies (and (reference_copy ?c) (may ?p copy_loan)) (not (may ?p (CopyLoanFn ?c))))]
;               [(implies (suspendedFrom ?p ?lib) (not (may ?p copy_loan)))
;                (implies (worksFor ?p ?lib) (may ?p copy_loan))]}}
(reviews (v/kb-integrity kb terms 'CxLibrary {:categories review}))
;=> {:undecided #{keepsOverdue suspendedFrom},
;    :open-pairs #{[collection_copy first_edition_copy] [circulating_copy reference_copy]
;                  [acausal_event copy_loan] [causal_event copy_loan] [copy_loan image_viewing]
;                  [copy_loan spatial_event] [copy_loan tool_invocation]
;                  [call_number ip_address] [call_number timezone]
;                  [book-copy food] [book-copy substance]},
;    :stated-edges #{[(genl book-copy tangible) true]},
;    :reviewed-clashes 1,
;    :partitions #{}}
;; the fixes, each stated in CxLibrary
(doseq [[s o] '[[(comment USDollar "The base unit of money in United States currency: one dollar.") {}]
                [(unit_of_measure USDollar) {}]
                [(comment USCent "A hundredth of a United States dollar.") {}]
                [(unit_of_measure USCent) {}]
                [(physical_dimension Money) {}]
                [(time_invariant_relation OnLoanFn) {:strength :monotonic}]
                [(not (functional keepsOverdue)) {}]
                [(not (functional suspendedFrom)) {}]
                [(orthogonal collection_copy first_edition_copy) {:strength :monotonic}]
                [(genl copy_loan causal_event) {:strength :monotonic}]
                [(disjoint copy_loan tool_invocation) {:strength :monotonic}]
                [(disjoint copy_loan travelling) {:strength :monotonic}]
                [(disjoint call_number ip_address) {:strength :monotonic}]
                [(disjoint call_number timezone) {:strength :monotonic}]
                [(disjoint book-copy food) {:strength :monotonic}]
                [(disjoint book-copy substance) {:strength :monotonic}]]]
  (v/assert kb s 'CxLibrary o))
(v/retract! kb (v/handle-of kb '(genl copy_loan event) 'CxLibrary))

;; the four rule pairs kept, each with its reason
(def can-rule '(implies (and (able ?var3 ?var4) (may ?var3 ?var4)) (can ?var3 ?var4)))
(def reference-rule '(implies (and (reference_copy ?c) (may ?p copy_loan))
                              (not (may ?p (CopyLoanFn ?c)))))
(def circulating-rule '(implies (and (circulating_copy ?c) (may ?p copy_loan))
                                (may ?p (CopyLoanFn ?c))))
(def suspension-rule '(implies (suspendedFrom ?p ?lib) (not (may ?p copy_loan))))
(def staff-rule '(implies (worksFor ?p ?lib) (may ?p copy_loan)))
(def can-reason "The can rule fires only on the permission this rule denies, so the two clash only where the permission and its denial already do.")
(doseq [[r1 r2 reason]
        [[can-rule reference-rule can-reason]
         [can-rule suspension-rule can-reason]
         [circulating-rule reference-rule "The catalogue marks a copy reference or for circulation at any one time, so both antecedents hold only for a copy a branch states both, and the clash then reports that error."]
         [suspension-rule staff-rule "A suspended member of staff is left a dilemma: the desk decides, and the brave and cautious readings answer it both ways."]]]
  (v/assert kb (list 'acknowledgedFinding :rule-clash
                     (list 'RulePairFn (list 'Quote r1) (list 'Quote r2)) reason)
            'CxLibrary))

(defaults (v/kb-integrity kb terms 'CxLibrary))
;=> {:status :gap,
;    :specified {[predAllQuotedSpecified comment symbol] #{book-copy},
;                [typeAllSpecified rigidity_kind relation] #{book-copy}},
;    :undeclared #{},
;    :clashes #{}}
(v/ask kb '(comment book-copy ?c) 'CxRealWorld)                   ;=> ()
(reviews (v/kb-integrity kb terms 'CxLibrary {:categories review}))
;=> {:undecided #{},
;    :open-pairs #{[circulating_copy reference_copy]},
;    :stated-edges #{[(genl book-copy tangible) true]},
;    :reviewed-clashes 5,
;    :partitions #{(partition causal_event copy_loan travelling)}}
[(v/contradictions kb) (v/conflicts kb)]                          ;=> [[] []]

;; the separation counts with the theory, and five pairs it leaves unknown
(:by-status (v/disjointness-audit kb 'CxLibrary))
;=> {:genl 1982, :disjoint 51611, :unknown 8727, :orthogonal 1060, :spec 1961}
(map (fn [[a b]] (v/subsumption-status kb a b 'CxLibrary))
     '[[book-work sempiternal] [book-work aspatial] [book-work logical]
       [book-work expression] [book-work temporal]])
;=> (:unknown :unknown :unknown :unknown :unknown)
```

### What each finding asked

The default call found four kinds of defect, and the `book-copy` row holds two of them:

| Finding | Fix, or the reason it stays |
|---|---|
| `USDollar` and `USCent` have no `comment` | a comment each, as `measure.txt` comments every unit (**match the siblings**) |
| `Money`, `USDollar` and `USCent` are `:undeclared-term`: each membership rests on a use | `(unit_of_measure U)` for each unit and `(physical_dimension Money)`, as `measure.txt` states its own |
| `OnLoanFn` has no rigidity kind | `(time_invariant_relation OnLoanFn)`, as time.txt states for `CxTimeFn`: a copy's application names one state for as long as the copy exists |
| `book-copy` has no comment and no rigidity kind | kept, with a `;;` note. Unit 6 states `(disjoint book-copy person)` in CxRealWorld, which does not see CxLibrary, and the session reads no comment for `book-copy` there. Every branch that reads the known-true copy also sees CxLibrary. |
| four rule pairs clash | each kept with an `acknowledgedFinding` and its reason (**Acknowledged findings**) |

The review call found the rest:

| Finding | Fix, or the reason it stays |
|---|---|
| `keepsOverdue` and `suspendedFrom` decide no relation property | `(not (functional keepsOverdue))` and `(not (functional suspendedFrom))`, banked: a member keeps several copies overdue, and two libraries can suspend one member (**Banked decisions**) |
| `collection_copy` and `first_edition_copy` are open | `orthogonal`: a branch lends a first edition |
| `circulating_copy` and `reference_copy` are open | kept: unit 4 states them `diachronicallyDisjoint`, which the engine does not enforce ([#189](https://github.com/vaelii/vaelii/issues/189)) |
| `copy_loan` and `causal_event` are open, and so are `copy_loan` and `acausal_event` | `(genl copy_loan causal_event)`: a loan takes the copy off the shelf and, when late, brings a fine, so it is a cause. The new edge derives the edge to `event`, which the session retracts (**state it once**). |
| `copy_loan` and `spatial_event` are open, and so are `copy_loan` and `image_viewing` | settled by the new parent: `copy_loan` is no longer a direct spec of `event`, so neither `event` spec is its sibling |
| `copy_loan` and `tool_invocation` are open, and so are `copy_loan` and `travelling`, its sibling below the new parent | `disjoint`: a loan is no software call and no journey |
| `call_number` and `ip_address` are open, and so are `call_number` and `timezone` | `disjoint`: no string has the call-number form and either other form |
| `book-copy` and `food` are open, and so are `book-copy` and `substance` | `disjoint`: a copy is a countable made thing, and no one eats it |
| after the fixes, `(disjoint copy_loan travelling)` could be `(partition causal_event copy_loan travelling)`, since the two are the only specs of `causal_event` | declined, with a `;;` note: a fire is a causal event and neither a loan nor a journey |

After the fixes the default call reports `book-copy` alone. The review call reports the
one open pair kept, the partition declined, and five reviewed rule pairs: the four
acknowledged and the member rule's pair with its exception.

### The vocabulary change

**The vocabulary change** lists what a description states beside the diff. For the whole
theory, against what CxLibrary sees without it:

- **Separation counts.** The session reads them at both revisions:

  | Status | Without the theory | With it |
  |---|---|---|
  | `:disjoint` | 48,849 | 51,332 |
  | `:unknown` | 8,376 | 8,659 |
  | `:genl` | 1,908 | 1,972 |
  | `:spec` | 1,940 | 1,959 |
  | `:orthogonal` | 1,055 | 1,058 |

  The theory removes no separation, so no pair moved from `:disjoint` to `:unknown`. The
  unknown count grows by 283: the theory's types add unknown pairs with shipped types, and
  its separation of `conceptual_work` from `digital_artifact` settles some shipped pairs.
- **The top unknowns**, in the order of the open pairs each decision settles, with the
  decision proposed. Each one places `conceptual_work`, so the proposal is to state it on
  `conceptual_work` in CxTra.
  1. `book-work` and `sempiternal`: `disjoint`. A work does not exist before it is written.
  2. `book-work` and `aspatial`: `genl`. A work has no location; its copies have one.
  3. `book-work` and `logical`: `disjoint`. A work is not a relation, a proposition or a
     context.
  4. `book-work` and `expression`: `disjoint`. A work is not a written form of the KB's
     own language.
  5. `book-work` and `temporal`: `genl`. A work begins when it is written, so it is in
     time.
- **Banked decisions.** `(not (functional loanedCopyOf))` from unit 5,
  `(orthogonal book-copy container)` from unit 4, and this unit's
  `(not (functional keepsOverdue))`, `(not (functional suspendedFrom))` and
  `(orthogonal collection_copy first_edition_copy)`. The partition of `causal_event` into
  loans and journeys is declined in a `;;` note, since the KB has no sentence that states
  a declined partition.
- **The integrity run.** Both calls answer `:status :gap`. The default call's one finding
  stays with its note. The review call's findings are the acknowledged edge, the five
  reviewed rule pairs, the one open pair kept and the partition declined.
- **Acknowledged findings.** The four rule pairs, and `(genl book-copy tangible)` from
  unit 4.
- **Open cases.** A suspended member of staff is a dilemma: CxDover holds the permission
  and its denial as a contradiction, the cautious reading withholds the permission, and
  the desk's context commits one side (unit 7). `(physical_dimension Money)` is concluded,
  and money has no physical extent: the shipped KB has no wider type for a dimension. A
  ground goal for a per-copy permission, `(may Ann (CopyLoanFn Copy2))`, is not proved,
  while the open goal `(may Ann ?k)` answers it (unit 7).
- **Common-sense tests.** The theory does not ship, so the course's sessions stand in for
  them: `EDU_SESSIONS=courses/engineering lein test` runs every session of every unit.

### The revision

The branch begins to catalogue new acquisitions by the Library of Congress scheme, and its
first such call number is "PS2384 .M6". Unit 7 stated the class-number form known-true
while no other form was known (**room for theory revision**), so the definition holds the
new value inert. **consistent at each commit** lands the revision as one batch: a second
sufficient condition for the new form, and the necessary condition widened to both forms.
The session restates the call-number block, previews the batch, and lands it with
`edit-with-consequences!`.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxLibrary CxTra) 'CxLibrary)
(doseq [cx '[CxRealWorld CxLibrary]] (v/assert kb (list 'genlCx 'CxDover cx) 'CxUniverse))
(def dewey "\\d{3}(\\.\\d+)? [A-Z]{3}")
(def lc "[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?")
(doseq [s [(list 'unary_predicate 'collection_copy) '(unary_predicate call_number)
           '(genl call_number string) (list 'defnSufficient 'call_number (list 'matchesPattern '?x dewey))
           (list 'defnNecessary 'call_number (list 'matchesPattern '?x dewey))
           '(instance_relation_predicate callNumberOf) '(time_varying_relation callNumberOf)
           '(arg callNumberOf 1 collection_copy) '(arg callNumberOf 2 call_number)
           '(functional callNumberOf)]]
  (v/assert kb s 'CxLibrary {:strength :monotonic}))
(v/assert kb '(callNumberOf Copy1 "813.3 MEL") 'CxDover)
(v/assert kb '(callNumberOf Copy7 "PS2384 .M6") 'CxDover)
(:reason (v/why-not kb '(callNumberOf Copy7 "PS2384 .M6") 'CxDover))  ;=> :inert

(defn moved [diff]
  {:added (mapv :sentence (:believed-added diff)) :removed (mapv :sentence (:believed-removed diff))})
(def sufficient [(list 'defnSufficient 'call_number (list 'matchesPattern '?x lc)) 'CxLibrary
                 {:strength :monotonic}])
(def revision
  {:add [sufficient
         [(list 'defnNecessary 'call_number (list 'matchesPattern '?x (str dewey "|" lc))) 'CxLibrary
          {:strength :monotonic}]]
   :remove [(v/handle-of kb (list 'defnNecessary 'call_number (list 'matchesPattern '?x dewey))
                         'CxLibrary)]})

;; the sufficient condition alone, previewed
(let [p (v/preview kb {:add [sufficient]})] [(moved p) (:contradictions p)])
;=> [{:added [(callNumberOf Copy7 "PS2384 .M6") (collection_copy Copy7)
;             (defnSufficient call_number (matchesPattern ?x "[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?"))]
;     :removed []}
;    []]

;; the whole batch, previewed and then landed
(moved (v/preview kb revision))
;=> {:added [(callNumberOf Copy7 "PS2384 .M6") (collection_copy Copy7)
;            (defnNecessary call_number (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}|[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?"))
;            (defnSufficient call_number (matchesPattern ?x "[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?"))
;            (implies (call_number ?x) (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}|[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?"))]
;    :removed [(defnNecessary call_number (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}"))
;              (implies (call_number ?x) (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}"))]}
(moved (v/edit-with-consequences! kb revision))
;=> {:added [(callNumberOf Copy7 "PS2384 .M6") (collection_copy Copy7)
;            (defnNecessary call_number (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}|[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?"))
;            (defnSufficient call_number (matchesPattern ?x "[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?"))
;            (implies (call_number ?x) (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}|[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?"))]
;    :removed []}

(map #(v/ask? kb % 'CxDover)
     '[(callNumberOf Copy7 "PS2384 .M6") (callNumberOf Copy1 "813.3 MEL") (not (call_number "Moby-Dick"))])
;=> (true true true)
(:status (v/kb-integrity kb #{"813.3 MEL" "PS2384 .M6" "Moby-Dick"} 'CxLibrary
                         {:categories #{:definition-inconsistencies}}))
;=> :audited
[(v/contradictions kb) (v/conflicts kb)]                          ;=> [[] []]
```

The preview of the sufficient condition alone adds the same call number and lists no
clash. The two definitions then disagree about "PS2384 .M6": it passes the new sufficient
condition and fails the old necessary one. The engine decides that
membership at the read, so the preview lists it nowhere (**consistent at each commit**,
*Limits*). The preview of the whole batch withdraws only the old necessary condition and the rule it
stands for. The landed batch reports the same additions and an empty removed list: the
batch deletes the old condition, and a landed batch lists no sentence it deleted. The
integrity run over the three strings answers `:audited`.

The revised block in [library/CxLibrary.txt](library/CxLibrary.txt):

```clojure composed
(set/monotonic (defnSufficient call_number (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}")))
(set/monotonic (defnSufficient call_number (matchesPattern ?x "[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?")))
(set/monotonic (defnNecessary call_number (matchesPattern ?x "\\d{3}(\\.\\d+)? [A-Z]{3}|[A-Z]{1,2}\\d+( \\.[A-Z]\\d+)?")))
```

## Exercises

### On paper

**10.1.** A colleague appends the whole theory to `resources/kb/upper/abstract.txt` to
save a file. Name what every context then reads, and what a branch's edge to CxLibrary no
longer decides.

**10.2.** An export of CxLibrary with `export-text!` holds no `genlCx` sentence, though the
file states `(genlCx CxLibrary CxTra)`. Explain the absence, and name the line of the file
that carries the edge for a reader of the export.

**10.3.** A reviewer runs the default call with `{:max-work 5}`, reads no finding, and
writes "integrity run clean" in the description. State what the description should have
quoted, and why.

**10.4.** A colleague lands the revision in two commits: the sufficient condition first,
the widened necessary condition a day later. State what the KB holds about "PS2384 .M6"
in between, and the read that finds it.

### At the REPL

**10.5.** The desk wants to hear of each suspension as it happens. Write a session that
watches `(suspendedFrom ?p ?lib)` in CxDover while Ann's third copy goes overdue and is
then returned, and read the events.

**10.6.** Load the member rule, its exception, the count rule and Ann's three overdue
copies into two KBs, in two orders, and compare the loads with `kb-diff`.
