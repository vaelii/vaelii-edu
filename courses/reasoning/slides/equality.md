# Equality

These slides summarize [the unit](../equality.md).

## The question

- Two names can denote one thing.
- The engine keeps the names distinct until an equation says otherwise.
- After an equation, the engine answers every question about one name with the facts of both.
- The unit proves that rewriting to a representative decides ground congruence.
- The unit shows what a terminating rewrite system can and cannot decide about equations with variables.

## Closures, representatives, congruence (Definitions 7.1–7.4)

- The equivalence closure ≈_E is the least equivalence relation on V containing E.
- A representative function r maps each x to a member r(x) ≈ x and is constant on each class.
- A congruence is an equivalence where sᵢ ≡ tᵢ for every i implies f(s₁, …, s_n) ≡ f(t₁, …, t_n).
- Under the unique-name assumption, two names denote different things unless the closure puts them in one class.

## Rewrite systems (Definitions 7.5–7.8)

- A rewrite rule l → r replaces a subterm lσ by rσ.
- A system is terminating when no infinite rewrite sequence exists.
- A system is confluent when any two terms reachable from one term have a common reduct.
- A reduction order is a well-founded strict order closed under substitution and under context.
- A critical pair comes from unifying a rule's left side with a non-variable subterm of another rule's left side.

## The closure and its representative (Propositions 7.1, 7.2)

- Proposition 7.1: x ≈_E y exactly when x and y are connected in the undirected graph with edges E.
- Proof: connectivity is an equivalence containing E, and every such equivalence contains connectivity.
- Proposition 7.2: the least-member representative is a function of the partition and the order alone.
- A representative chosen as the first name seen would depend on arrival order.
- Union-find maintains the classes under added pairs, and a removed pair can split a class.

## Representatives decide ground congruence (Proposition 7.3)

- Proposition 7.3: for equations between constants, s ≡ t exactly when r̂(s) = r̂(t).
- The map r̂ replaces every constant in a term by its representative.
- Proof idea: r̂(s) = r̂(t) is a congruence containing E, so the relation contains ≡.
- Conversely, s ≡ r̂(s) for every s, by induction on terms.
- An equation such as f(a) = b falls outside Proposition 7.3.

## The unique-name assumption (Proposition 7.4)

- Proposition 7.4: E ⊆ E′ implies D_{E′} ⊆ D_E, where D_E holds the pairs the closure keeps apart.
- Proof: ≈_E ⊆ ≈_{E′} by Proposition 7.1, and D_E is the complement of ≈_E.
- `different` is negation as failure over the closure.
- An added equation can withdraw a conclusion drawn from `different`.

## Termination by a reduction order (Propositions 7.5, 7.6)

- Proposition 7.5: if a reduction order has l ≻ r for every rule, every rewrite sequence is finite.
- Proof: each rewrite step descends in ≻, and well-foundedness rules out an infinite descending chain.
- Proposition 7.6: no reduction order orients f(x, y) → f(y, x).
- Proof: the substitution exchanging x and y and transitivity give f(x, y) ≻ f(x, y).
- A rule with |r|ₓ > |l|ₓ for some x gains weight under some substitution.

## Confluence (Propositions 7.7, 7.8)

- Proposition 7.7: a terminating rewrite system is confluent exactly when every critical pair joins.
- In a terminating and confluent system, two terms are equal in the theory exactly when their normal forms match.
- Proof idea: the critical pair lemma gives local confluence, and Newman's lemma lifts local confluence under termination.
- Proposition 7.8: a fixed rule order is sound, and without confluence the order can miss an equation.
- The rules twice(twice(x)) → quad(x) and twice(twice(x)) → four(x) leave quad(a) and four(a) as two normal forms.

## A merge and its retraction, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxPol {:strength :monotonic})
      '[(bornIn Obama Honolulu) (sameAs Obama BarackObama)])
[(v/representative kb 'Obama 'CxPol) (v/equiv-class kb 'Obama 'CxPol)]
;=> [BarackObama #{Obama BarackObama}]
(map :sentence (v/sentexes-matching kb '(bornIn ?x Honolulu) 'CxPol))
;=> ((bornIn BarackObama Honolulu))
[(v/ask? kb '(bornIn Obama Honolulu) 'CxPol)
 (v/ask? kb '(bornIn BarackObama Honolulu) 'CxOther)]
;=> [true false]
(v/retract! kb (v/handle-of kb '(sameAs Obama BarackObama) 'CxPol))
;=> {:removed-sentexes 2, :removed-justifications 1}
```

- The representative is `BarackObama` because `BarackObama` sorts before `Obama`.
- A merge restates the fact under the representative, and the retraction sweeps the twin.

## The closure, `different` and `functional`, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxChain {:strength :monotonic})
      '[(sameAs Aa Bb) (sameAs Bb Cc)])
[(v/ask? kb '(sameAs Cc Aa) 'CxChain)
 (v/ask? kb '(different Aa Cc) 'CxChain)
 (v/ask? kb '(different Aa Dd) 'CxChain)]
;=> [true false true]
(run! #(v/assert kb % 'CxFam {:strength :monotonic})
      '[(functional birthMotherOf) (birthMotherOf Tom Mary)
        (birthMotherOf Tom MrsSmith)])
(v/same-class? kb 'Mary 'MrsSmith 'CxFam)
;=> true
```

- The closure of `(sameAs Aa Bb)` and `(sameAs Bb Cc)` is symmetric and transitive.
- `functional` with two `:monotonic` values merges the two values instead of standing as a clash.

## Schematic equations, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxEq {:strength :monotonic})
      '[(equals (grandfather_of ?x) (fatherOf (fatherOf ?x)))
        (parent_chain (fatherOf (fatherOf Tom)))])
(map :sentence (v/sentexes-matching kb '(parent_chain ?x) 'CxEq))
;=> ((parent_chain (grandfather_of Tom)))
(run! #(v/assert kb % 'CxConf {:strength :monotonic})
      '[(equals (twice (twice ?x)) (quad ?x))
        (equals (twice (twice ?x)) (four ?x))])
[(v/ask? kb '(equals (twice (twice Aa)) (four Aa)) 'CxConf)
 (v/ask? kb '(equals (twice (twice Aa)) (quad Aa)) 'CxConf)]
;=> [true false]
```

- The Knuth–Bendix order orients each schematic equation toward its lighter side.
- Content order tries the `four` rule before the `quad` rule (Proposition 7.8).

## Exercises

- [Exercises 7.1–7.3](../equality.md#on-paper) ask for a partition before and after a removal, and two congruence decisions.
- [Exercises 7.4–7.6](../equality.md#on-paper) orient four equations, compute critical pairs, and name the proposition behind a `different` re-check.
- [Exercises 7.7–7.9](../equality.md#at-the-repl) combine `rewriteOf` with `sameAs`, scope a merge, and show the rewrite steps of a nested `twice`.
