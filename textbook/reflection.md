# Reflection

- **Covers:** talking about sentences, terms and names: use and mention, `(Quote X)`,
  choosing between `Quote` at the use and a `quotedArg` declaration on the position, the
  expression lattice `reflection.txt` declares, `denotes`, `expresses`, `means` and
  `proposition`, when a fact is about a sentence and when it is about the world, the
  quoted example annotations, and naming a stored sentex by a reference or by
  `(sentexHandle H)`.
- **Not here:** `quotedArg` as one of the argument declarations →
  [Argument types](argument-types.md); what an example annotation is for and when to write the string form →
  [Comments](comments.md); what an agent believes → [Agents and hypotheses](agents-and-hypotheses.md);
  `except` → [Contexts](contexts.md); one thing under two names →
  [Coreference](coreference.md); how the engine answers a kind of a quoted form →
  [argtypes.md](https://github.com/vaelii/vaelii/blob/main/docs/argtypes.md#what-a-quoted-form-is); the mention exemption from
  congruence → [equality.md](https://github.com/vaelii/vaelii/blob/main/docs/equality.md); a quoted sentence in a rule →
  [inference.md](https://github.com/vaelii/vaelii/blob/main/docs/inference.md).
- **Assumes:** [Comments](comments.md), [The kind of term](kind-of-term.md),
  [Argument types](argument-types.md), [Relation properties](relation-properties.md) (`functional`).

A sentence uses its terms: `dog` written in `(dog Muffet)` denotes the predicate, and
`Muffet` denotes the dog. A sentence about a term or a sentence mentions it, and in Vaelii
the mention is written `(Quote X)`, which denotes the expression X. `reflection.txt` gives
the KB a vocabulary for expressions, so a fact about a written form is an ordinary sentence
that queries, rules and audits read.

## use by default
*Use a term by default, and mention it only when the sentence is about the term*

**Practice.** Write a term unquoted when the sentence is about what the term names. Write
`(Quote X)` only when the sentence is about the written form X: its spelling, its kind, who
wrote it, or what it exemplifies. Never state an expression kind of an unquoted term.

**Example.** `core.txt` places the written forms under `linguistic` and separates them from
what they name, and the `Quote` annotation gives the contrast:

```clojure
(set/monotonic (separating nowhere_never logical linguistic quantitative))
(set/monotonic (genl symbol linguistic))
(positiveExampleComment Quote "(Quote Muffet), which names the symbol Muffet and not the dog")
```

**What the engine concludes.** The session reads the kinds of `dog` used and mentioned,
quotes a rule, and reads whether two dogs and their two names are different. The one
change merges the dogs.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWords CxWell) 'CxUniverse)
(v/assert kb '(dog Muffet1) 'CxWords)
(v/assert kb '(dog Fluffet1) 'CxWords)
(mapv #(v/ask? kb % 'CxWords) '[(predicate dog) (symbol (Quote dog)) (symbol dog)])
;=> [true true false]
(try (v/try-assert kb '(symbol dog) 'CxWords)
     (catch clojure.lang.ExceptionInfo e (select-keys (ex-data e) [:type :violation])))
;=> {:type :definitional-clash, :violation :disjoint}

;; a quoted rule is a closed term; the same rule unquoted leaves ?x free
(v/assert kb '(saidBy (Quote (implies (dog ?x) (animal ?x))) Ann1) 'CxWords)
(try (v/assert kb '(saidBy (implies (dog ?x) (animal ?x)) Ann1) 'CxWords)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))  ;=> :not-ground

(defn apart []
  (mapv #(v/ask? kb % 'CxWords)
        '[(different Muffet1 Fluffet1) (different (Quote Muffet1) (Quote Fluffet1))]))
(apart)                                                  ;=> [true true]

;; the change: Muffet1 and Fluffet1 are one dog
(v/assert kb '(sameAs Muffet1 Fluffet1) 'CxWords)
(apart)                                                  ;=> [false true]
```

**Why.**

- *Logical.* A symbol and the thing it names are two things. `dog` written plainly is the
  predicate, which is `logical`; `(Quote dog)` is the symbol, which is `linguistic`. The
  separation makes `symbol` and `predicate` share no instance, so `try-assert` refuses an
  unquoted `(symbol dog)`.
- *Engine.* `Quote` is fixed by the engine and takes no `arg`, `result` or metatype
  declaration; the kind of `(Quote X)` follows from how X is written. A variable inside
  `(Quote …)` is never free in the sentence around it, so the quoted rule is a closed
  fact, and the unquoted one is refused `:not-ground`.
- *Engine.* A quoted term is opaque to inference and canonicalization: no relation property
  applies inside a `Quote`, and no rule canonicalizes a quoted term's parts. A
  representation that needs inference over some parts keeps those parts outside the
  `Quote`. A `rewriteOf` still respells a quoted name, as the merge above shows.
- *Engine.* A merge leaves the two quoted names different, and a `rewriteOf` reaches
  inside a quotation ([Coreference](coreference.md#identity-not-likeness)).

**Why not the other ways.** A string `"dog"` names a string, which nothing connects to the
term `dog`. In the session below, a query for the quoted term does not find the string,
and a rename of the term restates the quotation and leaves the string as written:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWords CxWell) 'CxUniverse)
(v/assert kb '(wordOf Note1 "hound_dog") 'CxWords)
(v/assert kb '(wordOf Note2 (Quote hound_dog)) 'CxWords)
(v/ask kb '(wordOf ?n (Quote hound_dog)) 'CxWords)       ;=> ({?n Note2})

;; the change: hound_dog is respelled hunting_dog
(v/assert kb '(rewriteOf hunting_dog hound_dog) 'CxWords)
(set (v/ask kb '(wordOf ?n ?w) 'CxWords))
;=> #{{?n Note1, ?w "hound_dog"} {?n Note2, ?w (Quote hunting_dog)}}
```

A quotation added where the sentence is about the referent turns a claim about the world
into a claim about a name, and no rule over the referent fires on it.

**Audit.** Review: for each `(Quote X)` in the change, name what the sentence says of the
form X that it does not say of what X names, and confirm every argument of an expression
kind (`symbol`, `formula`, `sentence`) is quoted.

## Quote or quotedArg

**Practice.** When every filler of a position is a written form, declare
`(quotedArg R n K)` with an expression kind `K`, and write the filler unquoted. When a
position holds things of any kind and one sentence names a form, or when the form must stay
apart from its referent under identity merges and be matched exactly as written, write
`(Quote X)` at the use. Choose `K` from the kinds a spelling decides, and choose two kinds
the KB separates when the position must refuse the other one.

**Example.** `core.txt` declares three positions that hold written forms, and
`reflection.txt` separates formulas from terms:

```clojure
(quotedArg comment 1 closed_expression)
(quotedArg argN 3 formula)
(quotedArg argN 1 expression)
(set/monotonic (disjoint formula non_atomic_term))
```

**What the engine concludes.** The session declares a position for terms and fills it
with a function application, an application of a head the KB does not classify, and a
negation. It quotes a symmetric sentence, and names one dog in a `quotedArg` position and
in a quotation. The one change merges that dog with a second.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWords CxWell) 'CxUniverse)
(v/assert kb '(quotedArg spelledWith 2 non_atomic_term) 'CxWords)
(v/assert kb '(spelledWith Note1 (YearFn 2000)) 'CxWords)
(v/assert kb '(spelledWith Note2 (TeamFn Ann1)) 'CxWords)
(v/assert kb '(spelledWith Note3 (not (dog Fido1))) 'CxWords)
(set (map '?n (v/ask kb '(spelledWith ?n ?f) 'CxWords)))  ;=> #{Note1 Note2}
(select-keys (:conviction (v/why-not kb '(spelledWith Note3 (not (dog Fido1))) 'CxWords))
             [:type :expected])
;=> {:type :quoted-arg-type, :expected non_atomic_term}

;; the sentence canonicalizes, and its quotation matches as written
(v/assert kb '(kinOf Bob1 Ann1) 'CxWords)
(v/assert kb '(wordingOf Note4 (Quote (kinOf Bob1 Ann1))) 'CxWords)
(mapv #(v/ask? kb % 'CxWords) '[(kinOf Ann1 Bob1) (wordingOf Note4 (Quote (kinOf Ann1 Bob1)))])
;=> [true false]

(v/assert kb '(quotedArg nameOf 2 symbol) 'CxWords)
(v/assert kb '(nameOf Note5 Fido1) 'CxWords)
(v/assert kb '(wordingOf Note6 (Quote Fido1)) 'CxWords)
(defn named-rex []
  (mapv #(v/ask? kb % 'CxWords) '[(nameOf Note5 Rex1) (wordingOf Note6 (Quote Rex1))]))
(named-rex)                                              ;=> [false false]

;; the change: Rex1 and Fido1 are one dog
(v/assert kb '(sameAs Rex1 Fido1) 'CxWords)
(named-rex)                                              ;=> [true false]
```

**Why.**

- *Engine.* `quotedArg` reads the argument as written and is checked, never entailed. A
  compound there is held inert only where one of its kinds is separated from `K`: the
  negation is a `formula`, which the KB separates from `non_atomic_term`, and `why-not`
  names the `:quoted-arg-type` conviction. An application of an unclassified head, such as
  `TeamFn`, merely fails to reach `K`, and is believed.
- *Engine.* Only a quoting function and a `modal_predicate`'s proposition hold a term
  opaque to `sameAs` and `equals`. A merge rewrites a symbol in a `quotedArg` position, so
  `nameOf` answers for `Rex1` after the merge and the quotation does not.
- *Engine.* Canonicalization stops at a quoting function. `(kinOf Bob1 Ann1)` answers in
  either argument order, and its quotation matches only the spelling it was stored under,
  variable names included. A mark on the
  function holding a quoted form still sorts that application, since a quoted form is a
  constant: `(RulePairFn (Quote R1) (Quote R2))` stores in one order under `core.txt`'s
  `(commutative RulePairFn)`. The one reader that compares quoted rules by canonical
  sentence is `kb-integrity`'s, for an `acknowledgedFinding` subject
  ([The vocabulary change](vocab-pr.md#acknowledged-findings)).

**Why not the other ways.** `(arg R n symbol)` types what the argument denotes, and `symbol`
is mention-only: `parentOf` written there denotes a predicate. `try-assert` refuses the
fact, and `assert` under the entailing reading derives `(symbol parentOf)`, which the
separation of `logical` from `linguistic` contradicts. `conflicts` lists the clashes of
that membership with the kinds of `parentOf` as hard clashes
([Three verdicts](belief-and-defeat.md#three-verdicts)):

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWords CxWell) 'CxUniverse)
(v/assert kb '(arg nameOf 2 symbol) 'CxWords)
(try (v/try-assert kb '(nameOf Note1 parentOf) 'CxWords)
     (catch clojure.lang.ExceptionInfo e (select-keys (ex-data e) [:type :violation])))
;=> {:type :definitional-clash, :violation :arg-type}

;; the change: the same fact through assert
(v/assert kb '(nameOf Note1 parentOf) 'CxWords)
(mapv #(v/ask? kb % 'CxWords) '[(symbol parentOf) (predicate parentOf)])  ;=> [true true]
(set (map :kind (v/conflicts kb)))                       ;=> #{:cover :disjoint}
```

A `K` outside the expression lattice is read open-world and convicts nothing.

**Audit.** For each `quotedArg` in the change, name the kind and one filler the
declaration refuses. Run `try-assert` on that filler's sentence and read `:violation
:quoted-arg-type`; `check` does not report a fact's own argument conviction.

## Classify a form by its kind

**Practice.** In a rule over written forms, test the form's kind with a `reflection.txt`
type: `sentence`, `formula`, `predication`, `literal`, `non_atomic_term`,
`ill_formed_expression` and their open and closed halves. Test `sentence` for a closed
formula and `closed_predication` for a well-formed one, and never test `wff`,
`wff_sentence` or `wff_expression`. Join the kind with a stored fact that binds the form.

**Example.** `reflection.txt` cuts `expression` three ways, and each kind is a partition
member:

```clojure
(set/monotonic (partition expression atomic_expression non_atomic_expression))
(set/monotonic (partition expression wff_expression ill_formed_expression))
(set/monotonic (partition formula open_formula sentence))
(set/monotonic (partition literal predication negated_predication))
```

A composed rule over temporaries concludes who stated a closed formula:

```clojure composed
(set/forwardRule (implies (and (tmpSaid ?a ?q) (sentence ?q)) (tmpAsserter ?a)))
(tmpSaid TmpTom (Quote (not (dog Muffet))))
```

**What the engine concludes.** The session reads eight kinds of four forms, and joins
`closed_predication` with stated wordings in a rule. A second rule joins
`non_atomic_term` with a wording whose head the KB does not classify yet. The one change
states that the head is a function.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWords CxWell) 'CxUniverse)
(mapv #(v/ask? kb % 'CxWords)
      '[(sentence (Quote (not (dog Muffet1))))
        (open_formula (Quote (dog ?x)))
        (closed_predication (Quote (cat Tom1)))
        (ill_formed_expression (Quote (parentOf Ann1 Bob1 Cy1)))
        (closed_predication (Quote (parentOf Ann1 Bob1 Cy1)))
        (sentence (Quote (parentOf Ann1 Bob1 Cy1)))
        (wff_sentence (Quote (cat Tom1)))
        (negated_predication (Quote (not (dog Muffet1))))])
;=> [true true true true false true false false]

(v/assert kb '(set/forwardRule (implies (and (said ?a ?q) (closed_predication ?q)) (asserter ?a)))
          'CxWords)
(v/assert kb '(said Ann1 (Quote (cat Tom1))) 'CxWords)
(v/assert kb '(said Bob1 (Quote (dog ?x))) 'CxWords)
(v/assert kb '(said Cy1 (Quote (parentOf Ann1 Bob1 Cy1))) 'CxWords)
(v/ask kb '(asserter ?a) 'CxWords)                       ;=> ({?a Ann1})
(let [g (v/why kb (v/handle-of kb '(asserter Ann1) 'CxWords) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxUniverse (folk_species cat)) (ist CxUniverse (genl fixed_arity_predicate predicate))
;    (ist CxUniverse (genl folk_species type)) (ist CxUniverse (genl type fixed_order_type))
;    (ist CxUniverse (genl unary_predicate fixed_arity_predicate))
;    (ist CxUniverse (partition unary_predicate fixed_order_type variable_order_type))
;    (ist CxWords (said Ann1 (Quote (cat Tom1))))]

(v/assert kb '(set/forwardRule (implies (and (said ?a ?q) (non_atomic_term ?q)) (term_writer ?a)))
          'CxWords)
(v/assert kb '(said Di1 (Quote (TeamFn Ann1))) 'CxWords)
(v/ask kb '(term_writer ?a) 'CxWords)                    ;=> ()

;; the change: TeamFn is a function, stated after the wording
(v/assert kb '(function TeamFn) 'CxWords)
(v/ask kb '(term_writer ?a) 'CxWords)                    ;=> ({?a Di1})
(v/retract! kb (v/handle-of kb '(function TeamFn) 'CxWords))
(v/ask kb '(term_writer ?a) 'CxWords)                    ;=> ()
```

**Why.**

- *Engine.* `ExpressionKindProver` answers `(k (Quote X))` from X's spelling, and under a
  symbol head `R` from what the KB states of `R`: a predicate makes a predication, a
  function a `non_atomic_term`, and a length the argument count breaks an ill-formed form.
  `why` names the stored sentences that make `cat` a unary predicate, beside the `said`
  fact. `sentence` reads the shape alone, so it holds of the three-argument `parentOf`
  form, which is ill-formed and no `closed_predication`.
- *Engine.* A firing that read `R`'s membership fires in every arrival order and withdraws
  with it, as the `TeamFn` wording shows.
- *Engine.* No kind answers `wff_expression`, `wff` or `wff_sentence` for a formula, since
  the positive half of well-formedness needs every operator's length inside X. No read
  answers `negated_predication`, and forward chaining skips any type an author adds below
  `expression`.
- *Engine.* `(sentence (Quote (not (dog Muffet))))` holds by spelling alone and rests on no
  stored sentence, and a firing with no support is dropped. The stored `tmpSaid` fact
  supports the firing above, and retracting the fact withdraws the conclusion.

**Why not the other ways.** A predicate stated per form, such as a hand-written
`(sentence (Quote …))` fact, repeats an answer the prover computes from the spelling, and
the stored copy does not move when the head's arity or membership changes. In the session
below, a stated `closed_predication` keeps a conclusion after an arity declaration makes
the form ill-formed:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWords CxWell) 'CxUniverse)
(v/assert kb '(set/forwardRule (implies (and (said ?a ?q) (closed_predication ?q)) (asserter ?a)))
          'CxWords)
(v/assert kb '(said Cy1 (Quote (gaveTo Ann1 Bob1 Cy1))) 'CxWords)
(v/assert kb '(closed_predication (Quote (gaveTo Ann1 Bob1 Cy1))) 'CxWords)
(v/ask kb '(asserter ?a) 'CxWords)                       ;=> ({?a Cy1})

;; the change: gaveTo takes two arguments
(v/assert kb '(arity gaveTo 2) 'CxWords)
[(v/ask kb '(asserter ?a) 'CxWords)
 (v/ask? kb '(ill_formed_expression (Quote (gaveTo Ann1 Bob1 Cy1))) 'CxWords)]
;=> [({?a Cy1}) true]
```

**Audit.** For each rule in the change with an expression-kind antecedent, confirm the
kind is in the lattice and a stored antecedent binds the form. Run `why` on one
conclusion and confirm it names the fact.

## denotes, expresses, means

**Practice.** Relate a term to what it names with `(denotes (Quote T) X)`, and a sentence
to what it says with `(expresses (Quote S) P)`, where `P` is an individual of type
`proposition`. Use `means`, the predicate both sit under, only where the form may be either.
State two readings of one form in two contexts that no context sees together.

**Example.** `reflection.txt`:

```clojure
(genl denotes means)
(genl expresses means)
(arg expresses 2 proposition)
(set/monotonic (functional means))
(set/monotonic (separating logical relation proposition))
```

A composed pair states that an English sentence and a sentence named by a constant express
one proposition:

```clojure composed
(proposition TmpMuffetIsADog)
(wff_sentence TmpMuffetEstUnChien)
(expresses (Quote (dog Muffet)) TmpMuffetIsADog)
(expresses TmpMuffetEstUnChien TmpMuffetIsADog)
```

**What the engine concludes.** The session states the composed pair, reads which
sentences express the proposition, and states the two readings of `bank` in two contexts.
The one change adds a context that sees both.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWords CxWell) 'CxUniverse)
(v/assert kb '(proposition MuffetIsADog) 'CxWords)
(v/assert kb '(wff_sentence MuffetEstUnChien) 'CxWords)
(v/assert kb '(expresses (Quote (dog Muffet1)) MuffetIsADog) 'CxWords)
(v/assert kb '(expresses MuffetEstUnChien MuffetIsADog) 'CxWords)
(set (v/ask kb '(expresses ?s MuffetIsADog) 'CxWords))
;=> #{{?s MuffetEstUnChien} {?s (Quote (dog Muffet1))}}
(v/ask kb '(means (Quote (dog Muffet1)) ?p) 'CxWords)    ;=> ({?p MuffetIsADog})
(v/ask? kb '(dog Muffet1) 'CxWords)                      ;=> false

(v/assert kb '(genlCx CxRiverTalk CxWords) 'CxUniverse)
(v/assert kb '(genlCx CxMoneyTalk CxWords) 'CxUniverse)
(v/assert kb '(denotes (Quote bank) RiverBank1) 'CxRiverTalk)
(v/assert kb '(denotes (Quote bank) MoneyBank1) 'CxMoneyTalk)
[(v/ask kb '(denotes (Quote bank) ?x) 'CxRiverTalk)
 (v/ask kb '(denotes (Quote bank) ?x) 'CxMoneyTalk)]     ;=> [({?x RiverBank1}) ({?x MoneyBank1})]
(v/contradictions kb)                                    ;=> []

;; the change: one context sees both readings
(v/assert kb '(genlCx CxBankTalk CxRiverTalk) 'CxUniverse)
(v/assert kb '(genlCx CxBankTalk CxMoneyTalk) 'CxUniverse)
(set (v/ask kb '(denotes (Quote bank) ?x) 'CxBankTalk))  ;=> #{{?x RiverBank1} {?x MoneyBank1}}
(map (juxt :kind :sentence) (v/contradictions kb))
;=> ([:functional
;     (contradicts (denotes (Quote bank) MoneyBank1) (denotes (Quote bank) RiverBank1))])
```

**Why.**

- *Logical.* A proposition is what a sentence says, apart from the language it is said in.
  Two sentences can express one proposition, and two true sentences can express different
  ones, so a proposition is not a sentence and not a truth value. The separation keeps it
  apart from relations and contexts.
- *Engine.* `functional` on `means` is read up the predicate hierarchy, so it judges
  `denotes` and `expresses` tuples too. Two `:default` facts for one form are a dilemma
  wherever a context sees both: `CxBankTalk` answers both readings, and `contradictions`
  reports the pair ([A dilemma left standing](belief-and-defeat.md#a-dilemma-left-standing)).
  Two `:monotonic` facts for one form derive `(equals X Y)` instead. An ambiguous word
  stated with both meanings in one context therefore merges the meanings or clashes.
- *Engine.* No engine path reads `denotes` or `expresses` to interpret a sentence, so the
  quoted `(dog Muffet1)` expresses a proposition and `(dog Muffet1)` stays unbelieved. The
  two predicates state facts for rules to reason over, such as a lexicon's.

**Why not the other ways.** Both meanings stated `:monotonic` in one context merge the
meanings, and `why` names the two facts and the `functional` mark the merge rests on.
`assert` refuses `(equals (Quote S1) (Quote S2))`, since `equals` relates
symbols, and two sentences that say the same thing are two forms in any case. A quoted
sentence in the proposition position names a sentence and not what the sentence says.
The `arg` declaration reads no compound argument, so the KB stores and believes such a
fact, and `violations` reports nothing:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWords CxWell) 'CxUniverse)
(v/assert kb '(denotes (Quote shore) RiverShore1) 'CxWords {:strength :monotonic})
(v/assert kb '(denotes (Quote shore) Coast1) 'CxWords {:strength :monotonic})
(v/ask? kb '(equals RiverShore1 Coast1) 'CxWords)        ;=> true
(let [g (v/why kb (v/handle-of kb '(equals Coast1 RiverShore1) 'CxWords) {:content? true})]
  (:because (first (get-in g [:nodes (:root g) :support]))))
;=> [(ist CxWords (denotes (Quote shore) Coast1)) (ist CxWords (denotes (Quote shore) RiverShore1))
;    (ist CxUniverse (functional means)) (ist CxUniverse (genl denotes means))]

(try (v/assert kb '(equals (Quote (dog Muffet1)) (Quote (canine Muffet1))) 'CxWords)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))  ;=> :not-well-formed

(v/assert kb '(expresses (Quote (cat Tom1)) (Quote (cat Tom1))) 'CxWords)
[(v/ask? kb '(expresses (Quote (cat Tom1)) (Quote (cat Tom1))) 'CxWords)
 (v/ask? kb '(proposition (Quote (cat Tom1))) 'CxWords)
 (v/violations kb)]                                      ;=> [true false []]
```

**Audit.** For each `denotes` or `expresses` fact, name the context it holds in and confirm
no context in the change sees a second meaning of the same form. Read any `equals` the
change derives between two meanings with `why`, which names the two facts and the
`functional` mark.

## About the sentence or about the world

**Practice.** To say that something is the case, assert the sentence in the context it
holds in. To say that an agent holds it, write the sentence unquoted under a modal
predicate ([Agents and hypotheses](agents-and-hypotheses.md)). Quote a sentence only when the claim is
about the sentence: an example of a term's use, a review record, an attribution of
wording. Quote a closed sentence.

**Example.** `organism.txt` and `CxTra.txt` annotate types with quoted examples, and
`abstract.txt` records a reviewed rule clash by quoting the two rules:

```clojure
(positiveExample folk_species (Quote (folk_species cat)))
(negativeExample ip_address (Quote (ip_address "example.org")))
(acknowledgedFinding :rule-clash
  (RulePairFn
   (Quote (implies (properPartOf ?part ?whole) (not (partOf ?whole ?part))))
   (Quote (implies (and (tangiblePartOf ?x ?y) (not (tangiblePartOf ?y ?x)))
                    (properTangiblePartOf ?x ?y))))
  "Left unexcepted on purpose. A proper reading's definition concludes a proper tangible part, so a part, and the root rule denies one. Both fire for one tuple only where the facts already contradict the root rule: a part whose whole is stated a proper part of it. Both rules are strict definitions, so that clash is the one the facts owe, and an exception would hide it.")
```

**What the engine concludes.** The session states a rule over dogs and a positive example
of `dog` that quotes a sentence about `Muffet1`, and reads the sentence and the rule's
conclusions. The one change asserts the sentence the example quotes, and a retraction of
it follows.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWords CxWell) 'CxUniverse)
(v/assert kb '(set/forwardRule (implies (dog ?x) (barker ?x))) 'CxWords)
(v/assert kb '(positiveExample dog (Quote (dog Muffet1))) 'CxWords)
(defn read-muffet []
  [(v/provable? kb '(dog Muffet1) 'CxWords) (v/ask kb '(barker ?x) 'CxWords)])
(read-muffet)                                            ;=> [false ()]

;; the change: the sentence the example quotes is asserted
(v/assert kb '(dog Muffet1) 'CxWords)
(read-muffet)                                            ;=> [true ({?x Muffet1})]
(v/retract! kb (v/handle-of kb '(dog Muffet1) 'CxWords))
[(read-muffet) (v/ask? kb '(positiveExample dog (Quote (dog Muffet1))) 'CxWords)]
;=> [[false ()] true]
```

**Why.**

- *Logical.* A quoted sentence is a term, so quoting a sentence asserts nothing about the
  world. The example does not state that `Muffet1` is a dog; the separate fact does, and
  the example records that the fact holds.
- *Engine.* `curation_test` asks a positive example's quoted sentence in the example's
  context and requires a proof, and requires a negative example's sentence not to be
  provable. An open quoted sentence is reported, since any one binding would answer it.
  The retraction leaves the example stored and the sentence unprovable, which turns the
  test red.
- *Engine.* `kb-integrity` moves a `:rule-clash` finding an `acknowledgedFinding` names to
  its review-only category. The quoted rules are syntax, so the record asserts neither.
- *Engine.* No rule matches inside a quotation. `ist` and a modal predicate are not
  quotations: `(ist Ctx S)` asserts `S` in `Ctx`, and a modal proposition is proved in the
  agent's context.

**Why not the other ways.** A sentence quoted to say it is true, under a predicate of the
author's own, is never believed and fires no rule. The same sentence under `ist` is
asserted in the context `ist` names:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWords CxWell) 'CxUniverse)
(v/assert kb '(set/forwardRule (implies (cat ?x) (mouser ?x))) 'CxWords)
(v/assert kb '(true_sentence (Quote (cat Tom1))) 'CxWords)
[(v/ask? kb '(cat Tom1) 'CxWords) (v/ask kb '(mouser ?x) 'CxWords)]  ;=> [false ()]

;; the change: the sentence stated under ist
(v/assert kb '(ist CxWords (cat Tom1)) 'CxUniverse)
[(v/ask? kb '(cat Tom1) 'CxWords) (v/ask kb '(mouser ?x) 'CxWords)]  ;=> [true ({?x Tom1})]
```

A state that holds at some times and not
others is a fluent, a term built by a function ([Change over time](change-over-time.md)), not a
quoted sentence. An example kept in the comment prose is read by no test.

**Audit.** For each quoted sentence in the change, say whether the claim is about the
sentence or about the world; the second is asserted or projected instead. Each quoted
example passes `curation_test`'s `the-shipped-examples-hold-as-stated` once the change
lands.

## content, not handle
*Name a stored sentex by its content, not its handle, except in code that holds the handle*

**Practice.** To say something about one stored sentex, write its sentence at a reference
position: the sentence itself names the sentex in the context the meta-sentence is
written in, and `(ist Cx S)` names `S` in `Cx`. The assert entry point replaces the
reference with that sentex's `(sentexHandle H)`. Write `(sentexHandle H)` directly only
from code that already holds the handle, through `sentex-handle`. To say something about
the wording, write `(Quote S)`. Declare a predicate whose sentences name a stored sentex
`target_following_predicate` when each sentence must go with its target.

**Example.** `core.txt` makes the argument of `except` a reference position, and
`kb/koinii/CxSpeechActs.txt` makes the target of a reply one and declares the reply
target-following. The starter does not load `kb/koinii/`: koinii, the application those
files belong to, loads them itself.

```clojure
(quotedArg except 1 sentex_handle_term)
(quotedArg answers 3 sentex_handle_term)
(target_following_predicate answers)
```

A composed call excepts one stored sentex by its sentence and lists the sentences naming
it:

```clojure composed
(def h (v/assert kb '(dog TmpRex) 'CxWell))
(v/assert kb '(except (dog TmpRex)) 'CxWell)
(v/sentexes-naming kb h)
```

The same `except` written in another context's file is `(except (ist CxWell (dog
TmpRex)))`.

**What the engine concludes.** This chapter introduces two reads: `sentexes-naming`, which
returns the stored sentexes whose sentence nests `(sentexHandle H)` for a handle `H`, and
`sentex-handle`, which builds that term from a handle. The session states a dog, a review
of it under a target-following predicate, and an `except` of it from a sequel context. The
one change retracts the dog and states it again.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWords CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxWordsSequel CxWords) 'CxUniverse)
(v/assert kb '(arg reviewOf 1 sentence) 'CxWords)
(v/assert kb '(target_following_predicate reviewOf) 'CxWords)
(def h (v/assert kb '(dog Rex1) 'CxWords))
(v/assert kb '(reviewOf (dog Rex1) Ann1) 'CxWords)
(v/assert kb '(except (ist CxWords (dog Rex1))) 'CxWordsSequel)
[(v/ask? kb '(dog Rex1) 'CxWords) (v/ask? kb '(dog Rex1) 'CxWordsSequel)]  ;=> [true false]
(sort (map (comp first :sentence) (v/sentexes-naming kb h)))   ;=> (except reviewOf)
(= #{(v/sentex-handle h)} (set (map (comp second :sentence) (v/sentexes-naming kb h))))
;=> true
[(v/ask kb '(reviewOf (dog Rex1) ?r) 'CxWords)
 (v/ask kb (list 'reviewOf (v/sentex-handle h) '?r) 'CxWords)]  ;=> [() ({?r Ann1})]

;; the change: the dog is retracted and stated again
(v/retract! kb h)
(sort (map (comp first :sentence) (v/sentexes-naming kb h)))   ;=> (except)
(v/assert kb '(dog Rex1) 'CxWords)
(v/ask? kb '(dog Rex1) 'CxWordsSequel)                         ;=> true
```

**Why.**

- *Engine.* A position that a `quotedArg` declaration types `sentex_handle_term` holds a
  reference, and so does a position of a `target_following_predicate` that an `(arg P n
  sentence)` declaration types. The assert entry point looks the reference up with the
  dedup lookup `assert` makes, so either spelling of a symmetric sentence finds the one
  stored sentex, and no reference creates one
  (`target_following_meta_test/a-reference-stores-the-handle-of-the-sentex-either-spelling-names`).
  A reference that no stored sentex answers is refused `:unresolved-reference`. A goal
  does not look a reference up: it names the sentex by its `(sentexHandle H)` term, and the
  goal holding the sentence answers nothing.
- *Engine.* A handle is one store's integer, allocated in assertion order, so the same
  integer names another sentex, or none, in another KB. `export-text!` writes a handle at
  a reference position as `(ist Cx S)`, and `load-text!` resolves it to the handle the
  reloading KB stores `S` at
  (`text_export_test/a-premise-naming-a-handle-is-written-as-its-reference-and-reloads-at-the-new-handle`).
  A sentence naming a handle at a position no declaration makes a reference has no text,
  and the export counts it in `:skipped`.
- *Engine.* Retracting a target retracts every sentence of a `target_following_predicate`
  that names it. `except` and `exceptWhen` do not carry the mark, so an `except` outlives
  its target and names nothing once the target is retracted. The dog stated again is a new
  sentex, and the old `except` does not hide it.
- *Logical.* `(Quote S)` names the sentence, which holds in any number of contexts. A
  reference names one sentex, one sentence in one context. A claim about wording takes
  the first, and a claim about one record takes the second.

**Why not the other ways.** A handle written into a KB file names a record of the store
it was copied from. A quoted sentence where a record is meant names the wording and no
stored sentex. A bare sentence at a reference position in a context that does not store
it is refused, since the sentence names the sentex in the writing context; `(ist Cx S)`
names the context that stores it:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxWords CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxWordsSequel CxWords) 'CxUniverse)
(def h (v/assert kb '(dog Rex1) 'CxWords))
(try (v/assert kb '(except (dog Rex1)) 'CxWordsSequel)
     (catch clojure.lang.ExceptionInfo e (:type (ex-data e))))  ;=> :unresolved-reference
(map :type (v/check kb '(except (dog Rex1)) 'CxWordsSequel))   ;=> (:unresolved-reference)
(v/assert kb '(saidBy (Quote (dog Rex1)) Cy1) 'CxWordsSequel)
[(v/ask? kb '(dog Rex1) 'CxWordsSequel) (v/sentexes-naming kb h)]  ;=> [true ()]

;; the change: the reference names the context that stores the dog
(v/assert kb '(except (ist CxWords (dog Rex1))) 'CxWordsSequel)
[(v/ask? kb '(dog Rex1) 'CxWordsSequel) (count (v/sentexes-naming kb h))]  ;=> [false 1]
```

**Audit.** `git grep sentexHandle` over the change's KB files and confirm each hit is in a
comment or documentation string. Run `check` on each sentence that holds a reference; an
`:unresolved-reference` names a reference no stored sentex answers. For each code path
that writes a meta-sentence, run `sentexes-naming` on a target before retracting the
target, and confirm the predicate is `target_following_predicate` exactly when the metas
must go with the target.
