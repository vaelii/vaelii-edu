# Quantities and units

- **Covers:** stating an amount as a measure term, `QuantityFn` or `QuantityIntervalFn`,
  with its unit; typing a measured relation's value position `measure`; a point or a
  bounded figure; adding a unit to a shipped dimension with `dimensionOf` and
  `conversionFactor`; adding a dimension; comparing two measures in a query or a rule with
  the five quantity comparisons; numbers, measures and quantities as three different
  things.
- **Not here:** why a measure function is unreifiable → [Functions](functions.md); an
  interval's length and durations → [Durations](durations.md); an unmeasured quantity's
  sign and trend → [Signs and trends](signs-and-trends.md); the prover's arithmetic,
  tolerance and rounding → [quantity.md](https://github.com/vaelii/vaelii/blob/main/docs/quantity.md);
  sums and averages over measures → [aggregate.md](https://github.com/vaelii/vaelii/blob/main/docs/aggregate.md).
- **Assumes:** [Argument types](argument-types.md), [Relation properties](relation-properties.md)
  (`functional`, `transitive`), [Functions](functions.md), [Rules](rules.md).

A **measure** is a figure in a unit: `(QuantityFn 5 Kilogram)` is five kilograms, and
`(QuantityIntervalFn 1 2 Meter)` is somewhere between one and two metres. Both functions
are `unreifiable_function`, so an application stays a structural NAT with its magnitude
and its unit readable inside the sentence. `QuantityProver` compares two ground measures
by converting each to its dimension's base unit through the `dimensionOf` and
`conversionFactor` rows the asking context sees. The comparison is computed at the read
and stored nowhere.

The KB keeps three things apart. A **number** is a value with no unit, such as a year or a
count, and `lessThan` and `greaterThan` compare numbers. A **measure** is a number with a
unit, and the five quantity comparisons compare measures. A **quantity** is the magnitude a
measure would measure, such as a water level, and the sign vocabulary of
[Signs and trends](signs-and-trends.md) relates quantities with no figure at all.

## a figure carries its unit
*Make a figure carry its unit: write an amount as a measure term, and type its position `measure`*

**Practice.** When the value of a relation is an amount in a unit, write the value as a
`QuantityFn` application and declare the position `(arg P n measure)`. Write a plain number
only where the value has no unit. Name the relation for what it measures (`weightOf`), not
for the unit it was first recorded in.

**Example.** `measure.txt` declares the measure function, and its value type is `measure`:

```clojure
(unreifiable_function QuantityFn)
(binary_function QuantityFn)
(functionCorrespondingPredicate QuantityFn measureInUnit 3)
(result QuantityFn measure)
```

`measure.txt` declares `weightOf` with its value position typed `measure`:

```clojure
(set/monotonic (instance_relation_predicate weightOf))
(arg weightOf 1 tangible)
(arg weightOf 2 measure)
(set/monotonic (functional weightOf))
```

`life.txt` types a birth year `(arg birthYearOf 2 integer)`, since a year is counted and
carries no unit. `birthYearOf` states what a `birthDate` whose value is a `YearFn` term
states, `(birthDate X (YearFn 1990))`, and a rule concludes it from one; no rule
concludes the `birthDate` from it.

**What the engine concludes.** The session gives a dog a weight as a bare number, reads
why the fact is not believed, and tries a second bare number with `try-assert`. The one
change replaces the number with a measure term.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxQty CxWell) 'CxUniverse)
(v/assert kb '(dog Muffet) 'CxQty)

;; a bare number in the measure position is stored and held inert
(v/assert kb '(weightOf Muffet 20) 'CxQty)
(v/ask? kb '(weightOf Muffet 20) 'CxQty)                ;=> false
(-> (v/why-not kb '(weightOf Muffet 20) 'CxQty) :conviction :message)
;=> "arg constraint: 20 must be a measure (arg 2 of weightOf)"
(try (v/try-assert kb '(weightOf Muffet 21) 'CxQty)
     (catch clojure.lang.ExceptionInfo e (select-keys (ex-data e) [:type :violation])))
;=> {:type :definitional-clash, :violation :arg-type}

;; the figure in its unit is believed, and compares with a figure in grams
(v/retract! kb (v/handle-of kb '(weightOf Muffet 20) 'CxQty))
(v/assert kb '(weightOf Muffet (QuantityFn 20 Kilogram)) 'CxQty)
(v/ask kb '(weightOf Muffet ?w) 'CxQty)                 ;=> ({?w (QuantityFn 20 Kilogram)})
(v/ask? kb '(quantityGreaterThan (QuantityFn 20 Kilogram) (QuantityFn 4500 Gram)) 'CxQty)
;=> true

;; no prover answers the predicate corresponding to QuantityFn
(v/ask? kb '(measureInUnit 5 Kilogram (QuantityFn 5 Kilogram)) 'CxQty) ;=> false
```

**Why.**

- *Logical.* A magnitude without its unit does not say how much. `(weightOf Muffet 20)`
  is true of a twenty-kilogram dog and false of a twenty-gram one, and nothing in the
  sentence says which the author meant.
- *Engine.* The `measure` declaration convicts a bare number. The fact is stored and held
  inert with an `:arg-type` conviction, so it is never believed and fires no rule
  ([Argument types](argument-types.md#arg-and-genlarg)). `try-assert` refuses the write.
- *Engine.* The provers read the magnitude and the unit off the term itself. A weight in
  grams and a weight in kilograms compare with no rule and no restatement, because both
  normalize to kilograms.
- *Engine.* No prover answers `measureInUnit`, the predicate corresponding to
  `QuantityFn`. Write the `QuantityFn` term in the position; `measureInUnit` records the
  correspondence.

**Why not the other ways.** A relation named for its unit, such as a weight-in-kilograms
predicate over a plain number, puts the unit in the predicate's name. A second unit then
needs a second predicate and a rule converting between the two, and no quantity
comparison reads either one. A reifiable measure function mints each application to an
opaque constant, so the provers have no magnitude and no unit to read
([Functions](functions.md)). `sameAs` or `equals` between two measures is not a way to say
they agree, and `assert` refuses one
([Coreference](coreference.md#identity-not-likeness)).

**Audit.** For each new relation whose value is an amount, read its `arg` declarations
with `describe` and confirm the value position names `measure`. Run `violations` after
loading the facts; each `:inert-argument` entry with an `:arg-type` conviction against
`measure` is a value written without its unit.

## Point or interval

**Practice.** State `(QuantityFn N U)` when the figure is known. State
`(QuantityIntervalFn Lo Hi U)` when the figure is known only within bounds, and do not
replace a range with its midpoint. Under a `functional` relation, a figure and a range
that holds it may both be stated for one subject.

**Example.** The `comment` on `heightOf` in `measure.txt` names both forms: "A measure of
Length, exact as (QuantityFn 2 Meter) or bounded as (QuantityIntervalFn 1 2 Meter)."

**What the engine concludes.** The session compares ranges with figures and with each
other, then fills `weightOf`'s functional slot with one figure in two units and a range
that holds it. The one change adds a figure outside the range.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxQty CxWell) 'CxUniverse)

;; a comparison holds of a range only when it holds of every point in the range
(v/ask? kb '(quantityLessThan (QuantityIntervalFn 1 2 Meter) (QuantityFn 5 Meter)) 'CxQty)
;=> true
(v/ask? kb '(quantityLessThan (QuantityIntervalFn 1 4 Meter) (QuantityIntervalFn 3 6 Meter)) 'CxQty)
;=> false
(v/ask? kb '(quantityGreaterThanOrEqual (QuantityIntervalFn 1 4 Meter) (QuantityIntervalFn 3 6 Meter)) 'CxQty)
;=> false
(v/ask? kb '(quantityLessThan (QuantityFn 2.5 Meter) (QuantityFn 4.5 Meter)) 'CxQty)
;=> true

;; one figure in two units and a range that holds it fill one functional slot
(v/assert kb '(dog Muffet) 'CxQty)
(v/assert kb '(weightOf Muffet (QuantityFn 20 Kilogram)) 'CxQty)
(v/assert kb '(weightOf Muffet (QuantityFn 20000 Gram)) 'CxQty)
(v/assert kb '(weightOf Muffet (QuantityIntervalFn 18 22 Kilogram)) 'CxQty)
(v/contradictions kb)                                   ;=> []
(v/ask? kb '(sameQuantity (QuantityFn 20 Kilogram) (QuantityIntervalFn 18 22 Kilogram)) 'CxQty)
;=> false

;; a figure outside the range clashes with each of the three
(v/assert kb '(weightOf Muffet (QuantityFn 30 Kilogram)) 'CxQty)
(set (map (juxt :kind :sentence) (v/contradictions kb)))
;=> #{[:functional (contradicts (weightOf Muffet (QuantityFn 20 Kilogram))
;                               (weightOf Muffet (QuantityFn 30 Kilogram)))]
;     [:functional (contradicts (weightOf Muffet (QuantityFn 30 Kilogram))
;                               (weightOf Muffet (QuantityFn 20000 Gram)))]
;     [:functional (contradicts (weightOf Muffet (QuantityFn 30 Kilogram))
;                               (weightOf Muffet (QuantityIntervalFn 18 22 Kilogram)))]}
```

**Why.**

- *Engine.* A comparison holds of an interval only when it holds of every point in it.
  The ranges from 1 to 4 m and from 3 to 6 m overlap, so neither is less than the other,
  nor at least the other. The midpoints 2.5 and 4.5 compare where the ranges do not, and
  a midpoint written for each range would make the comparison hold where the knowledge
  does not support it.
- *Engine.* A sum or an average over interval measures comes back as an interval, and a
  minimum or a maximum over a genuine interval is refused, since bounds order measures
  only partially ([aggregate.md](https://github.com/vaelii/vaelii/blob/main/docs/aggregate.md)).
- *Engine.* A `functional` slot that holds measures holds one magnitude, not one term.
  Two measures agree when they normalize to one dimension and base unit and their bounds
  meet within the tolerance. An agreeing pair is no clash, and both facts stay believed
  (`quantity_test/a-functional-measure-slot-holds-one-magnitude-in-any-unit`).
- *Engine.* A figure that agrees with none of the stored measures clashes with each, and
  `contradictions` names each pair with `:kind :functional`. Agreement in a slot is not
  `sameQuantity`, which holds of a figure and a range only when every point of the range
  is that figure.

**Why not the other ways.** A midpoint says more than the source knows, and every
comparison downstream inherits the false precision. A figure outside a stated range for
the same subject under a functional relation means one of the two sources is wrong.

**Audit.** Run `contradictions` after loading measured facts. Each entry with `:kind
:functional` whose `:grounds` name a measured relation is two measures for one subject
that disagree in magnitude, dimension or base unit; retract the one the sources do not
support.

## Adding a unit

**Practice.** Give each new unit both rows in one context, each `set/monotonic`:
`(dimensionOf U D)` and `(conversionFactor U Base F)`, where `Base` is the base unit of
`D` and `F` is how many base units one `U` is. The quantity prover applies one factor and
has no transitive conversion chain
([quantity.md](https://github.com/vaelii/vaelii/blob/main/docs/quantity.md#out-of-scope)).
While that absence holds, state the factor against the base unit directly, never against a
neighbouring unit. Ship a unit only when its factor is a definition, as a gram is a
thousandth of a kilogram; a measurement of a particular thing goes with that thing's
facts.

**Example.** `measure.txt` states the gram against the kilogram, and the kilogram against
itself:

```clojure
(set/monotonic (dimensionOf Gram Mass))
(set/monotonic (conversionFactor Gram Kilogram 0.001))
(set/monotonic (dimensionOf Kilogram Mass))
(set/monotonic (conversionFactor Kilogram Kilogram 1))
```

**What the engine concludes.** The session adds the foot to the shipped `Length` table in
a context of its own, and a forward rule that reads a height in feet against a figure in
metres. The one change retracts the foot's factor.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxQty CxWell) 'CxUniverse)
(v/assert kb '(dimensionOf Foot Length) 'CxQty {:strength :monotonic})
(v/assert kb '(conversionFactor Foot Meter 0.3048) 'CxQty {:strength :monotonic})

;; the new unit compares with the base unit, in the context that sees its rows
(v/ask? kb '(quantityLessThan (QuantityFn 3 Foot) (QuantityFn 1 Meter)) 'CxQty)   ;=> true
(v/ask? kb '(sameQuantity (QuantityFn 1000 Foot) (QuantityFn 304.8 Meter)) 'CxQty) ;=> true
(v/ask? kb '(quantityLessThan (QuantityFn 3 Foot) (QuantityFn 1 Meter)) 'CxWell)  ;=> false

;; a forward firing over the comparison rests on the rows it converted through
(v/assert kb '(set/forwardRule
               (implies (and (heightOf ?x ?h) (quantityGreaterThan ?h (QuantityFn 2 Meter)))
                        (tall ?x)))
          'CxQty)
(v/assert kb '(heightOf Shed1 (QuantityFn 7 Foot)) 'CxQty)
(v/ask? kb '(tall Shed1) 'CxQty)                        ;=> true
(let [g (v/why kb (v/handle-of kb '(tall Shed1) 'CxQty) {:content? true})]
  (set (:because (first (get-in g [:nodes (:root g) :support])))))
;=> #{(ist CxQty (heightOf Shed1 (QuantityFn 7 Foot)))
;     (ist CxQty (dimensionOf Foot Length)) (ist CxQty (conversionFactor Foot Meter 0.3048))
;     (ist CxUniverse (dimensionOf Meter Length)) (ist CxUniverse (conversionFactor Meter Meter 1))}

;; retracting the factor leaves the foot its own base: no comparison, no conclusion
(v/retract! kb (v/handle-of kb '(conversionFactor Foot Meter 0.3048) 'CxQty))
[(v/ask? kb '(quantityLessThan (QuantityFn 3 Foot) (QuantityFn 1 Meter)) 'CxQty)
 (v/ask? kb '(quantityGreaterThan (QuantityFn 3 Foot) (QuantityFn 1 Meter)) 'CxQty)]
;=> [false false]
(v/ask? kb '(quantityLessThan (QuantityFn 1 Foot) (QuantityFn 2 Foot)) 'CxQty)    ;=> true
(v/ask? kb '(tall Shed1) 'CxQty)                        ;=> false
```

**Why.**

- *Engine.* The prover reads one `dimensionOf` row for the unit's dimension and one
  `conversionFactor` row for its base and factor, then multiplies the magnitude by the
  factor once. A unit with no `dimensionOf` is its own dimension, and a unit with no
  `conversionFactor` is its own base at factor 1, so a foot with no factor compares with
  feet and with no metre. CxWell does not see the session's rows, and the foot compares
  with nothing there.
- *Engine.* A conclusion drawn through a `set/monotonic` row keeps the strength of the
  facts and the rule it rests on. A factor is a definition, and a `:default` row would
  make each such conclusion `:default`.
- *Engine.* A unit with only one of the two rows compares only with itself and with the
  units converting to it, and a sum over a foot and a metre has no answer. A
  `conversionFactor` with no `dimensionOf` leaves the unit its own dimension.
- *Engine.* Conversion does not chain. A factor stated against a non-base unit is applied
  once and the result is in that unit: a `Length` unit stated as 40 rods compares only
  with units stated in rods, and with no metre.
- *Engine.* Two different factors, or two different dimensions, for one unit in the
  contexts a reader sees are declined, not adjudicated: the declined reading falls back to
  the unit itself, as an undeclared one does. Choosing one row would make the answer depend
  on which row was stored first. The same row restated in two contexts is one reading.
- *Maintenance.* A forward rule that fires on a comparison records the unit rows the
  comparison converted through among its antecedents, the base unit's own rows included,
  so `why` names all four rows and retracting one withdraws `(tall Shed1)`. The rows may
  arrive before or after the rule and the facts. A rule and a fact in a context that does
  not see the rows derive nothing, so put the rows in an ancestor of every context that
  holds the rules and the measured facts.

**Why not the other ways.** A unit table where each unit converts to its neighbour states
the same definitions. While conversion does not chain, the prover multiplies once and
reads each unit in its neighbour. A yard and a fathom stated against the foot compare with
each other and with no metre:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxQty CxWell) 'CxUniverse)
(v/assert kb '(dimensionOf Foot Length) 'CxQty {:strength :monotonic})
(v/assert kb '(conversionFactor Foot Meter 0.3048) 'CxQty {:strength :monotonic})
(v/assert kb '(dimensionOf Yard Length) 'CxQty {:strength :monotonic})
(v/assert kb '(conversionFactor Yard Foot 3) 'CxQty {:strength :monotonic})
(v/assert kb '(dimensionOf Fathom Length) 'CxQty {:strength :monotonic})
(v/assert kb '(conversionFactor Fathom Foot 6) 'CxQty {:strength :monotonic})
(v/ask? kb '(sameQuantity (QuantityFn 1 Fathom) (QuantityFn 2 Yard)) 'CxQty)  ;=> true
(v/ask? kb '(sameQuantity (QuantityFn 1 Yard) (QuantityFn 3 Foot)) 'CxQty)    ;=> false
[(v/ask? kb '(quantityLessThan (QuantityFn 1 Yard) (QuantityFn 1 Meter)) 'CxQty)
 (v/ask? kb '(quantityGreaterThan (QuantityFn 1 Yard) (QuantityFn 1 Meter)) 'CxQty)]
;=> [false false]
```

A second spelling of a unit the shipped table has, such as a KB's own gram, compares with
the shipped one only if its rows repeat the shipped definition.

**Audit.** For each new unit, `query` `(dimensionOf U ?d)` and
`(conversionFactor U ?base ?f)` from the context the facts are stated in, and confirm
exactly one answer each, with `?base` the dimension's base unit. Then `ask?` a
`sameQuantity` between one of the new unit and its stated value in the base unit.

## Adding a dimension

**Practice.** A new dimension is an individual. State one base unit for it with
`(conversionFactor Base Base 1)`, give every other unit of the dimension both rows against
that base, and name the base unit in the dimension's `comment`. The engine has no
derived-unit algebra and derives no unit from two others
([quantity.md](https://github.com/vaelii/vaelii/blob/main/docs/quantity.md#out-of-scope)).
While that absence holds, state a speed or a density as a dimension of its own with its
own units.

**Example.** `measure.txt` comments a shipped dimension with its base unit: "The dimension
of spatial extent. Its base unit is Meter." A composed table for volume:

```clojure composed
(comment Volume "The dimension of how much space a thing takes up. Its base unit is Liter.")
(set/monotonic (dimensionOf Liter Volume))
(set/monotonic (conversionFactor Liter Liter 1))
(set/monotonic (dimensionOf Milliliter Volume))
(set/monotonic (conversionFactor Milliliter Liter 0.001))
```

**What the engine concludes.** The session states the litre's two rows and reads the
memberships they derive, the bases the table holds, and a comparison across dimensions.
The one change adds the millilitre.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxQty CxWell) 'CxUniverse)
(v/assert kb '(comment Volume "The dimension of how much space a thing takes up. Its base unit is Liter.") 'CxQty)
(v/assert kb '(dimensionOf Liter Volume) 'CxQty {:strength :monotonic})
(v/assert kb '(conversionFactor Liter Liter 1) 'CxQty {:strength :monotonic})

;; the first row types the unit and the dimension
[(v/isa? kb 'Liter 'unit_of_measure 'CxQty) (v/isa? kb 'Volume 'physical_dimension 'CxQty)]
;=> [true true]

;; the base unit's own row lists the litre beside the shipped bases
(set (map '?u (v/ask kb '(conversionFactor ?u ?u 1) 'CxQty)))
;=> #{Kilogram Liter Meter Second}

;; a litre and a kilogram answer no comparison in any direction
[(v/ask? kb '(quantityGreaterThan (QuantityFn 1 Liter) (QuantityFn 1 Kilogram)) 'CxQty)
 (v/ask? kb '(quantityLessThan (QuantityFn 1 Liter) (QuantityFn 1 Kilogram)) 'CxQty)
 (v/ask? kb '(sameQuantity (QuantityFn 1 Liter) (QuantityFn 1 Kilogram)) 'CxQty)]
;=> [false false false]

;; a second unit of the dimension, stated against the base
(v/assert kb '(dimensionOf Milliliter Volume) 'CxQty {:strength :monotonic})
(v/assert kb '(conversionFactor Milliliter Liter 0.001) 'CxQty {:strength :monotonic})
(v/ask? kb '(sameQuantity (QuantityFn 1500 Milliliter) (QuantityFn 1.5 Liter)) 'CxQty) ;=> true
```

**Why.**

- *Engine.* `dimensionOf` declares its arguments `unit_of_measure` and
  `physical_dimension`, so the first row derives both memberships with no membership
  written.
- *Engine.* Two measures compare only within one dimension. Every comparison between a
  litre and a kilogram fails, and none throws. A mismatch answers "not comparable", which
  is different from false ([Asking the KB](asking.md#cut-not-false)).
- *Maintenance.* The base unit's own row, at factor 1, makes the base a stated fact. The
  query of `(conversionFactor ?u ?u 1)` lists every base in the table, and a reviewer can
  check that each other unit of the dimension names that base.

**Why not the other ways.** A volume stated under `Mass` through a density factor states a
measurement of water as a definition of the litre, and a litre of anything else then
compares as a kilogram:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxQty CxWell) 'CxUniverse)
(v/assert kb '(dimensionOf Liter Mass) 'CxQty {:strength :monotonic})
(v/assert kb '(conversionFactor Liter Kilogram 1) 'CxQty {:strength :monotonic})
(v/ask? kb '(quantityGreaterThan (QuantityFn 2 Liter) (QuantityFn 1500 Gram)) 'CxQty) ;=> true
```

A unit algebra (metres per second as Length over Duration) is not built, so a speed stated
in metres per second compares with nothing unless metres per second are units of a speed
dimension the table states.

**Audit.** `isa?` the new dimension against `physical_dimension` and each unit against
`unit_of_measure`. `ask?` a comparison between a unit of the new dimension and a unit of a
shipped one, and confirm it answers nothing in either direction.

## Comparing measures in a rule

**Practice.** Compare two measures with `sameQuantity`, `quantityLessThan`,
`quantityGreaterThan`, `quantityLessThanOrEqual` or `quantityGreaterThanOrEqual`, never
with `lessThan` or `greaterThan`, which take numbers. Derive an ordering between things as
a rule over their two measures, and declare the derived relation a strict order, so that a
chain of stated comparisons with no measure is answered beside the derived ones.

**Example.** `CxSize.txt` derives `heavierThan` from two weights:

```clojure
(set/backwardRule
  (implies (and (weightOf ?x ?wx) (weightOf ?y ?wy) (quantityGreaterThan ?wx ?wy))
           (heavierThan ?x ?y)))
```

`measure.txt` declares `heavierThan` transitive and asymmetric:

```clojure
(set/monotonic (transitive heavierThan))
(set/monotonic (asymmetric heavierThan))
```

**What the engine concludes.** The session weighs two dogs in two units and proves
`heavierThan` both ways, then states a chain of comparisons over three dogs nobody weighed.
A stated comparison joins a weighed dog to the chain. The one change corrects a weight.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxQty CxWell) 'CxUniverse)
(v/assert kb '(weightOf Muffet (QuantityFn 20 Kilogram)) 'CxQty)
(v/assert kb '(weightOf Rex (QuantityFn 4500 Gram)) 'CxQty)

;; the backward rule proves one direction and stores nothing
[(v/provable? kb '(heavierThan Muffet Rex) 'CxQty) (v/provable? kb '(heavierThan Rex Muffet) 'CxQty)]
;=> [true false]
(v/handle-of kb '(heavierThan Muffet Rex) 'CxQty)      ;=> nil

;; a comparison with an open measure answers nothing
(v/ask kb '(sameQuantity ?x (QuantityFn 1 Kilogram)) 'CxQty) ;=> ()

;; stated comparisons with no measure chain through the transitive mark
(v/assert kb '(heavierThan Bonzo Spot) 'CxQty)
(v/assert kb '(heavierThan Spot Fido) 'CxQty)
(v/ask? kb '(heavierThan Bonzo Fido) 'CxQty)            ;=> true

;; a derived comparison is no link of a chain
(v/assert kb '(heavierThan Bonzo Muffet) 'CxQty)
(v/provable? kb '(heavierThan Bonzo Rex) 'CxQty)        ;=> false

;; a corrected weight turns the derived comparison round
(v/retract! kb (v/handle-of kb '(weightOf Rex (QuantityFn 4500 Gram)) 'CxQty))
(v/assert kb '(weightOf Rex (QuantityFn 25 Kilogram)) 'CxQty)
[(v/provable? kb '(heavierThan Muffet Rex) 'CxQty) (v/provable? kb '(heavierThan Rex Muffet) 'CxQty)]
;=> [false true]
```

**Why.**

- *Engine.* The five comparisons are check-only. Each holds or fails over two ground
  measures, and a goal with a variable in either position is refused rather than
  enumerated. In a rule, the planner places each comparison after the literals that bind
  its measures, so the order the antecedents are written in does not decide whether the
  rule runs.
- *Engine.* The comparisons are in the forced-monotonic set and are never stored. A
  forward firing over a comparison rests on the facts that bound the measures and on the
  unit rows the comparison read ([above](#adding-a-unit)), and its conclusion goes when one
  of those goes.
- *Engine.* The rule is backward, so `provable?` answers the comparison and `handle-of`
  finds no stored one. A corrected weight changes the answer at the next read, with no
  stored comparison left behind.
- *Logical.* `heavierThan` is a strict order. The transitive mark answers a chain of
  stated comparisons with no measure anywhere, and the measured route agrees with the
  chain wherever both answer, since a chain of strict measure comparisons is a strict
  measure comparison.
- *Engine.* The transitive walk reads stored `heavierThan` facts and no backward rule. A
  stated `(heavierThan Bonzo Muffet)` and the measured Muffet over Rex therefore answer
  nothing about Bonzo and Rex.
- *Maintenance.* A forward rule would store one `heavierThan` fact per ordered pair of
  weighed things, which grows with the square of their number; `CxSize.txt` gives the same
  reason in its header.

**Why not the other ways.** `greaterThan` and `lessThan` declare both arguments
`number`, and a measure is not a number, so a `greaterThan` over two measures is held
inert. A rule that compares the two magnitudes as numbers ignores the units, so 4500 grams
outweighs 20 kilograms:

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxQty CxWell) 'CxUniverse)
(v/assert kb '(greaterThan (QuantityFn 4500 Gram) (QuantityFn 20 Kilogram)) 'CxQty)
(:reason (v/why-not kb '(greaterThan (QuantityFn 4500 Gram) (QuantityFn 20 Kilogram)) 'CxQty))
;=> :inert
(v/ask? kb '(greaterThan 4500 20) 'CxQty)               ;=> true
```

A stored `heavierThan` fact per pair restates what two weights already entail, and the
stored fact stays after one of the weights is corrected.

**Audit.** `prove` the derived relation for a pair whose measures are stated in two
different units, and for the reverse pair; the first proves and the second does not. For a
forward rule over a comparison, run `why` on a conclusion and confirm it names the
`conversionFactor` rows the comparison read.
