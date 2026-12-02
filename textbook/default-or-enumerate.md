# Default or enumerate

- **Covers:** choosing between a default rule with stated exceptions and a list of the
  known cases; the three questions that decide; where the default lives and which readers
  it reaches.
- **Not here:** the forms an exception takes (`exceptWhen`, a nearer claim, `except`) →
  [Exceptions](exceptions.md); the strength of a separation → [Strength](strength.md);
  writing a rule → [Rules](rules.md).
- **Assumes:** [Claims about kinds](claims-about-kinds.md), [Contexts](contexts.md),
  [Strength](strength.md).

A generalization over a type can be stated two ways. A default rule concludes the property
for every member and names the exceptions. A list states the property for each known case
and says nothing about any other. The two agree on every listed case and differ on every
member nobody listed.

## default or enumerate
*Choose between a default with exceptions and an enumeration of the members*

**Practice.** Before choosing, ask three questions about a member that is not listed:

- If something new were discovered, would you expect the rule to apply to it?
- If you hypothesized something, would you want the rule to apply to it?
- In a fictional or counterfactual context, would you expect the rule to apply?

The more of the answers are yes, the better a default with stated exceptions fits. Where
the rule should not reach new, hypothesized or fictional members, list the known cases and
conclude nothing about the others. The questions are considerations and not a required
check.

**Example.** `CxNormalPhysicalConditions.txt` uses both forms in one file. It lists three
kinds of stuff as solid and mercury as liquid, one default rule each, and states metal as
solid by default with mercury the exception:

```clojure
(set/defaultRule (set/forwardRule (implies (and (stone ?x)) (solid ?x))))
(set/defaultRule (set/forwardRule (implies (and (wood ?x)) (solid ?x))))
(set/defaultRule (set/forwardRule (implies (and (glass_stuff ?x)) (solid ?x))))
(set/defaultRule (set/forwardRule (implies (and (mercury ?x)) (liquid ?x))))
(exceptWhen (mercury ?x)
  (set/defaultRule (set/forwardRule (implies (and (metal_stuff ?x)) (solid ?x)))))
```

The note above the metal rule reads "A default rule with its exception rather than a genl
edge per known metal: a metal newly found, hypothesized or made up comes out solid unless
the KB says otherwise." Each listed case is a rule and not a `genl` edge as well. The
file's note gives the reason: "A phase is a state a portion of stuff is in, not a kind it
is: ice melts and the water goes on existing." `abstract.txt` classifies the phases the
same way, with `(set/monotonic (genl stuff_type_by_state_of_matter time_varying_relation))`.

A one-antecedent rule from one type to another matches the `genl` row of the rule-macro
table, so `kb-integrity` reports it as a `:rule-macro` finding that suggests the edge. The
file records each suggestion declined beside its rule ([The vocabulary change](vocab-pr.md#acknowledged-findings)):

```clojure
(declined_rule_macro (Quote (genl stone solid)))
```

**What the engine concludes.** A foundry reads the theory at room temperature. It holds
a portion of bronze, a metal type of the session's own that no rule names, beside a stone,
a drop of mercury and a portion of clay. The one change adds a portion of molten bronze,
stated liquid known-true.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxFoundry CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxFoundry CxNormalPhysicalConditions) 'CxUniverse)
(v/assert kb '(genl bronze_stuff metal_stuff) 'CxFoundry {:strength :monotonic})
(v/assert kb '(genl clay_stuff substance) 'CxFoundry {:strength :monotonic})
(v/assert kb '(bronze_stuff Bell) 'CxFoundry)
(v/assert kb '(stone Anvil) 'CxFoundry)
(v/assert kb '(mercury Drop) 'CxFoundry)
(v/assert kb '(clay_stuff Mould) 'CxFoundry)

;; the unlisted metal and the listed stone are solid; mercury and clay are not
(map #(v/ask? kb (list 'solid %) 'CxFoundry) '[Bell Anvil Drop Mould])
;=> (true true false false)
(v/ask? kb '(liquid Drop) 'CxFoundry)                   ;=> true
(select-keys (v/why-not kb '(solid Drop) 'CxFoundry) [:reason :exception])
;=> {:reason :excepted, :exception (mercury Drop)}
(:reason (v/why-not kb '(solid Mould) 'CxFoundry))      ;=> :not-stored
[(v/contradictions kb) (v/conflicts kb)]                ;=> [[] []]

;; one change: molten bronze, stated liquid known-true
(v/assert kb '(bronze_stuff Melt) 'CxFoundry)
(v/assert kb '(liquid Melt) 'CxFoundry {:strength :monotonic})
(v/ask? kb '(solid Melt) 'CxFoundry)                    ;=> false
(:reason (v/why-not kb '(solid Melt) 'CxFoundry))       ;=> :defeated
[(v/contradictions kb) (v/conflicts kb)]                ;=> [[] []]
```

<!-- figure {:page :why :sentence (solid Melt) :ctx CxFoundry} -->
![The known-true `(liquid Melt)` defeats the metal rule's conclusion `(solid Melt)`.](figures/default-or-enumerate-1.svg)

**Why.**

- *Logical.* The default says every metal is solid unless the KB says otherwise. The list
  says stone, wood and glass are solid and says nothing about a substance it does not
  name, so the KB answers nothing about the clay's state.
- *Engine.* Matching reads the rule's `metal_stuff` antecedent over the type's `genl` spec
  closure, so a type placed below `metal_stuff` later is covered with no new sentence. The bell is
  solid although no sentence names bronze in the theory.
- *Engine.* The `exceptWhen` blocks the rule for a portion of mercury before it concludes,
  and `why-not` names the blocking fact. `abstract.txt` separates `solid` from `liquid`
  through the `:monotonic` `(disjoint_metatype stuff_type_by_state_of_matter)`, so a solid
  conclusion beside the drop's liquid membership would be a nogood. With the exception,
  the note says, "the portion's liquid membership meets no solid one and nothing clashes."
- *Engine.* The rule is a `set/defaultRule`, so each conclusion is `:default`. The
  known-true liquid membership of the molten portion defeats the solid conclusion and
  meets no hard clash ([Belief and defeat](belief-and-defeat.md#three-verdicts)).
- *Maintenance.* The default is one rule and one exception per known outlier. A list grows
  by one rule for each case, and a case nobody added gets no conclusion.

**Why not the other ways.** A rule for each known metal concludes nothing about a metal
the KB has not been told of, so a newly found or hypothesized metal has no state. The same
metal rule with no `exceptWhen` concludes solid for a portion of mercury beside the
mercury rule's liquid conclusion. Both conclusions are `:default`, so the pair is a
dilemma. The session states each alternative in a context of its own that does not see
the shipped theory:

```clojure run
(def kb (starter/load-into (v/open-kb {})))

;; the metal rule with no exceptWhen, beside the mercury rule
(v/assert kb '(genlCx CxLab CxWell) 'CxUniverse)
(v/assert kb '(set/defaultRule (set/forwardRule (implies (and (metal_stuff ?x)) (solid ?x))))
          'CxLab)
(v/assert kb '(set/defaultRule (set/forwardRule (implies (and (mercury ?x)) (liquid ?x))))
          'CxLab)
(v/assert kb '(mercury Drop) 'CxLab)
(map :sentence (v/contradictions kb))
;=> ((contradicts (liquid Drop) (solid Drop)))

;; a list of the known metals: iron is listed, bronze is not
(v/assert kb '(genlCx CxList CxWell) 'CxUniverse)
(v/assert kb '(genl iron_stuff metal_stuff) 'CxList {:strength :monotonic})
(v/assert kb '(genl bronze_stuff metal_stuff) 'CxList {:strength :monotonic})
(v/assert kb '(set/defaultRule (set/forwardRule (implies (and (iron_stuff ?x)) (solid ?x))))
          'CxList)
(v/assert kb '(iron_stuff Nail) 'CxList)
(v/assert kb '(bronze_stuff Bell) 'CxList)
[(v/ask? kb '(solid Nail) 'CxList) (v/ask? kb '(solid Bell) 'CxList)]
;=> [true false]
```

A `genl` edge in place of a listed case's rule states the phase as a kind the stuff is,
where the file's note says a phase is a state it is in.

**Audit.** For each generalization a change states, answer the three questions in a `;;`
note above it. Confirm the form matches the answers: a default with its exceptions named
when the answers are yes, a list when they are no.

## A default and the readers it reaches

**Practice.** After choosing a default, place it in the context whose readers the three
questions were about. A default reaches the contexts that see the context it is stated in,
and no others.

**Example.** `CxBiology.txt` states the flight default in a theory `CxWell` sees, so every
context below `CxWell`, a fiction included, reads it:

```clojure
(exceptWhen (penguin ?x)
  (set/defaultRule (set/forwardRule (implies (and (bird ?x)) (able ?x flying)))))
```

The metal default sits in `CxNormalPhysicalConditions`, which sees `CxRealWorld` and which
`CxWell` does not see. Its header says it "excludes every fiction" and that the contexts
below `CxWell` "assume no temperature and serve a story set on Mars as well as one set in
a kitchen."

**What the engine concludes.** A story below `CxWell` and a kitchen below
`CxNormalPhysicalConditions` each hold a bird and a lump of metal. The one change restates
the metal default in a theory `CxWell` sees.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxStory CxWell) 'CxUniverse)
(v/assert kb '(genlCx CxKitchen CxNormalPhysicalConditions) 'CxUniverse)
(doseq [cx '[CxStory CxKitchen]]
  (v/assert kb '(bird Tweety) cx)
  (v/assert kb '(metal_stuff Lump) cx))
(map #(v/ask? kb '(able Tweety flying) %) '[CxStory CxKitchen])  ;=> (true true)
(map #(v/ask? kb '(solid Lump) %) '[CxStory CxKitchen])          ;=> (false true)

;; one change: the metal default restated in a theory CxWell sees
(v/assert kb '(genlCx CxWell CxMetals) 'CxUniverse)
(v/assert kb '(exceptWhen (mercury ?x)
                (set/defaultRule (set/forwardRule (implies (and (metal_stuff ?x)) (solid ?x)))))
          'CxMetals)
(v/ask? kb '(solid Lump) 'CxStory)                               ;=> true
```

**Why.**

- *Engine.* A default concludes for a context's facts only at a context that sees both
  the rule and the facts ([Contexts](contexts.md#the-shipped-topology)). Both contexts see
  `CxBiology` through `CxWell`, so the flight default reaches both birds. Only the kitchen
  sees `CxNormalPhysicalConditions`, so the metal default reaches only the kitchen's lump.
- *Engine.* The kitchen sits below `CxRealWorld`, which the theory sees, so the kitchen is
  no fiction ([Contexts](contexts.md#the-real-world-and-fiction)). The story is one, and
  the theory's header excludes it.
- *Engine.* Restated in a theory `CxWell` sees, the default reaches the story and every
  other context below `CxWell`, a fiction included.
- *Logical.* A state of matter depends on temperature and pressure, so the metal default
  is a claim about ordinary conditions. Stating it where the conditions are fixed keeps it
  from concluding a state for a setting whose conditions differ.
- *Maintenance.* The context choice answers the third question for a whole theory at once,
  and a reader finds the answer in the file's header.

**Why not the other ways.** A default stated in a context every fiction sees reaches
fictions the author meant to exclude. A default stated below `CxRealWorld` does not reach
a fiction, even where the author's answer to the third question was yes. The `metal_stuff`
rule is in that case, so a fiction under `CxWell` gets no state for a metal from it, as
the lump in the story shows before the change. The change shows the first case: the
restated rule reaches the story.

**Audit.** For each default, name the context it is stated in and the contexts that see
it, and confirm the set matches the answer given to the third question.
