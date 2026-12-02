# Preorders and closures

These slides summarize [the unit](../preorders-and-closures.md).

## The question

- The engine answers "is a dog an animal" and "does `CxZoo` see `CxBio`" from a closure of stored edges.
- No rule takes part in computing the closure.
- The engine reads the closure on demand, per context, from believed edges only, with a strength per path.
- The unit defines the closure and proves what the closure guarantees.

## Preorders and ancestor sets (Definitions 2.1–2.4)

- A preorder on V is a reflexive and transitive relation.
- A partial order is a preorder that is also antisymmetric.
- The reflexive-transitive closure E* holds each pair (x, y) that a path joins.
- The ancestor set of x is ↑x = {y : (x, y) ∈ E*}, and ↓x is the descendant set.
- `v/genls` returns ↑x, `v/specs` returns ↓x, and `v/context-up` returns ↑K, the contexts K sees.

## Components, potentials and scoped edges (Definitions 2.5–2.7)

- The relation x ≡ y holds when (x, y) ∈ E* and (y, x) ∈ E*.
- A class of ≡ is a strongly connected component.
- The condensation has the components as nodes, with an edge [x] → [y] for each crossing edge x → y.
- A potential d : V → ℕ is constant on each component and drops strictly along each crossing edge.
- For a context K, E_K holds the edges with a believed supporter in a context of ↑K.

## The closure and its components (Propositions 2.1, 2.2)

- Proposition 2.1: E* is the least preorder containing E, and E* = ⋃_{n ≥ 0} Eⁿ.
- Proof idea: by induction on n, every preorder containing E holds each pair a path of length n joins.
- Proposition 2.2: [x] ≤ [y] ⟺ (x, y) ∈ E* is a well-defined partial order on the components.
- Proof idea: antisymmetry holds because [x] ≤ [y] and [y] ≤ [x] give x ≡ y.
- A cycle of `genl` edges therefore states that its types are coextensive.

## Why the closure is not stored (Propositions 2.3, 2.4)

- Proposition 2.3: a chain of n nodes has n − 1 edges and a closure of n(n + 1)/2 pairs.
- A 10,000-node chain therefore has 9,999 edges and about 5 · 10⁷ closure pairs.
- Proposition 2.4: the closure after an edge deletion is not a function of the old closure and the edge.
- Proof: adding a → b to the chain a → c → b leaves the chain's closure unchanged.
- Deleting c → b then keeps (a, b) with the edge a → b and drops (a, b) without it.

## Potentials prune a walk (Proposition 2.5)

- Proposition 2.5: every finite graph has a potential.
- For any potential d, (x, y) ∈ E* with x ≢ y implies d(x) > d(y).
- Hence a pair with d(x) ≤ d(y) and x ≢ y is rejected without a walk.
- Proof idea: the longest path from [x] in the acyclic condensation gives a potential d(x).
- The engine's `genl?` and `sees?` reject a pair with `depth[src] ≤ depth[tgt]` in different components.

## Monotonicity in the edge set (Proposition 2.6)

- Proposition 2.6: E ⊆ F implies E* ⊆ F*, because a path in E is a path in F.
- If ↑K ⊆ ↑K', every subsumption K reads, K' reads too.
- The closure over believed edges lies inside the closure over stored edges.
- A context below another never loses a subsumption by being more specific.
- A context below two contexts can read a path whose edges no single one of the two holds.

## The strength of a path (Definition 2.9, Proposition 2.7)

- An edge's rank is the class of its strongest believed supporter, with `:default` < `:monotonic`.
- The strength of (x, y) is the greatest floor, the least rank along a path, over all paths.
- Proposition 2.7: the strength is the greatest t whose threshold graph, edges of rank ≥ t, joins x to y.
- With two classes, the strength is `:monotonic` exactly when a path of `:monotonic` edges joins x to y.
- The number of weak edges does not enter the strength.

## Maximal common descendants (Definition 2.8, Proposition 2.8)

- D(S) = ⋂_{c ∈ S} ↓c is the set of common descendants of a finite set S of contexts.
- The maximal common descendants of S are the members of D(S) that no other member lies strictly above.
- Proposition 2.8: D(S) is closed downward, and every member lies below some maximal common descendant.
- D(S) may be empty, and D(S) may have several maximal members.
- The engine places a forward conclusion in the maximal common descendants of the rule's and facts' contexts.

## A closure read per context, in a session

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxZoo {:strength :monotonic})
      '[(genl dog mammal) (genl mammal animal) (genl animal organism)])
(v/genls kb 'dog 'CxZoo)
;=> #{animal dog mammal organism}
(def top (v/assert kb '(genl organism thing) 'CxBio {:strength :monotonic}))
(v/genl? kb 'dog 'thing 'CxZoo)
;=> false
(def sees (v/assert kb '(genlCx CxZoo CxBio) 'CxUniverse
                    {:strength :monotonic}))
(v/genl? kb 'dog 'thing 'CxZoo)
;=> true
```

- An edge in `CxBio` is outside what `CxZoo` reads until `CxZoo` sees `CxBio`.
- The engine stores the direct adjacency and computes `genls` from the adjacency per read.

## The widest bottleneck, in a session

```clojure run
(def kb (v/open-kb {}))
(def weak (v/assert kb '(genl ff af) 'CxPath {:strength :default}))
(run! #(v/assert kb % 'CxPath {:strength :monotonic})
      '[(genl ff mid) (genl mid af)
        (set/forwardRule (implies (af ?x) (good ?x))) (ff Rex)])
(def why (v/why kb (v/handle-of kb '(good Rex) 'CxPath) {:content? true}))
(def node (get-in why [:nodes '(ist CxPath (good Rex))]))
[(:defeat-class node) (:because (first (:support node)))]
;=> [:monotonic [(ist CxPath (ff Rex)) (ist CxPath (genl ff mid))
;                (ist CxPath (genl mid af))]]
```

- The firing's justification names the two `:monotonic` edges, not the one-edge `:default` path.
- The conclusion holds at `:monotonic`, the floor of the widest path, as Proposition 2.7 states.

## Exercises

- [Exercises 2.1–2.3](../preorders-and-closures.md#on-paper) ask for intersected preorders, a condensation with a potential, and potential updates.
- [Exercises 2.4–2.6](../preorders-and-closures.md#on-paper) ask what three contexts read, a bottleneck strength and two placements.
- [Exercises 2.7–2.9](../preorders-and-closures.md#at-the-repl) retract a chain edge, retract one of two supporters, and rerun the bottleneck at `:default`.
