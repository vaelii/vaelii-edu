# Preorders and closures

- **Covers:** `genl` and `genlCx` as relations whose reflexive-transitive closure is a
  preorder; ancestor sets; and strongly connected components with the partial order on
  them. It covers the depth potential that rejects a reachability question without a
  walk, and closures read per context and from belief. The unit also treats the strength of a subsumption
  path and the placement of a conclusion in the maximal common descendants of contexts.
- **Not here:** disjointness and covers, which constrain the taxonomy instead of
  closing it → [taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md#disjointness);
  how belief is computed →
  [nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#the-tms-vaeliiimpljtms).
- **Assumes:** [The parent](../../textbook/parent.md),
  [The predicate hierarchy](../../textbook/predicate-hierarchy.md),
  [Contexts](../../textbook/contexts.md), [Strength](../../textbook/strength.md).

The engine answers "is a dog an animal" and "does `CxZoo` see `CxBio`" from a closure of
stored edges, never from a rule. This unit defines the closure and proves what it
guarantees. The engine's closure differs from the closure of a fixed graph in four ways:
the engine reads it on demand, per context, from believed edges only, and with a
strength attached to each path.

## Definitions

**Definition 2.1 (graph, path).** A *directed graph* is a pair (V, E) with E ⊆ V × V. An
edge (x, y) is written x → y. A *path* of length n from x to y is a sequence
x = v0 → v1 → … → vn = y of edges. The path of length 0 runs from x to x.

**Definition 2.2 (preorder, partial order).** A relation ≤ on V is a *preorder* when it
is reflexive and transitive. A preorder that is also antisymmetric (x ≤ y and y ≤ x imply
x = y) is a *partial order*.

**Definition 2.3 (reflexive-transitive closure).** The *reflexive-transitive closure*
E* of E is the set of pairs (x, y) such that a path runs from x to y.

**Definition 2.4 (ancestor set, descendant set).** The *ancestor set* of x is
↑x = {y : (x, y) ∈ E*}, and its *descendant set* is ↓x = {y : (y, x) ∈ E*}. For `genl`
with edges `(genl Sub Super)`, ↑x is the set `v/genls` returns and ↓x the set `v/specs`
returns. For `genlCx`, ↑K is the set `v/context-up` returns: the contexts K sees.

**Definition 2.5 (component, condensation).** Write x ≡ y when (x, y) ∈ E* and
(y, x) ∈ E*. A class of ≡ is a *strongly connected component*. The *condensation* is the
graph whose nodes are the components, with an edge [x] → [y] whenever x → y is an edge
and [x] ≠ [y].

**Definition 2.6 (potential).** A *potential* is a map d : V → ℕ that is constant on
each component and satisfies d(x) > d(y) for every edge x → y with [x] ≠ [y].

**Definition 2.7 (scoped, believed edge set).** Each edge has a set of *supporters*:
stored sentexes asserting it, each in one context. For a context K, the edge set *K
reads* is E_K = {e : some believed supporter of e lies in a context of ↑K}. The closure
K reads is (E_K)*.

**Definition 2.8 (maximal common descendants).** For a finite set S of contexts, let
D(S) = ⋂_{c ∈ S} ↓c. The *maximal common descendants* of S are the members of D(S) that
no other member of D(S) lies strictly above.

**Definition 2.9 (bottleneck strength).** Fix a finite totally ordered set of classes;
the engine's are `:default` < `:monotonic`. Give each edge a rank: the class of its
strongest believed supporter. The *floor* of a path is the least rank along it. The
*strength* of the pair (x, y) is the greatest floor over all paths from x to y.

## Propositions

**Proposition 2.1.** E* is the least preorder containing E, and E* = ⋃_{n ≥ 0} Eⁿ, where
Eⁿ holds the pairs joined by a path of length n.

*Proof.* E* is reflexive through the paths of length 0. Two paths join end to end, so
E* is transitive. Let ≤ be any preorder containing E. By induction on n, every pair
joined by a path of length n lies in ≤: length 0 by reflexivity, and length n + 1 by
transitivity from length n and one edge. So E* ⊆ ≤. The union formula restates
Definition 2.3 one path length at a time. ∎

**Proposition 2.2.** ≡ is an equivalence. The relation [x] ≤ [y] ⟺ (x, y) ∈ E* is well
defined on components and is a partial order.

*Proof.* ≡ is reflexive and symmetric by definition, and transitive because E* is. If
x ≡ x' and y ≡ y', then (x, y) ∈ E* gives (x', y) and then (x', y') by transitivity, so
the order does not depend on the representatives. Reflexivity and transitivity pass
from E*. For antisymmetry, [x] ≤ [y] and [y] ≤ [x] give x ≡ y, so [x] = [y]. ∎

A preorder is a partial order exactly when every component holds one node, so a cycle
of `genl` edges states that its types are coextensive.

**Proposition 2.3 (size of the closure).** A chain v1 → v2 → … → vn has n − 1 edges and a
closure of n(n + 1)/2 pairs.

*Proof.* The pair (vi, vj) lies in the closure exactly when i ≤ j. For each i there are
n − i + 1 such j, and the sum over i is n + (n − 1) + … + 1 = n(n + 1)/2. ∎

A materialized closure of a 10,000-node chain therefore holds about 5 · 10⁷ pairs, while
the chain has 9,999 edges.

**Proposition 2.4 (a closure is not maintained under deletion from itself).** The closure
after deleting an edge is not a function of the closure before and the deleted edge.

*Proof.* Let E1 = {a → c, c → b, a → b} and E2 = {a → c, c → b}. Both have the closure
{(a, a), (b, b), (c, c), (a, c), (c, b), (a, b)}. Delete c → b. The remaining E1 still
holds a → b, so (a, b) stays in its closure. The remaining E2 holds only a → c, so (a, b)
leaves its closure. Equal closures and the same deletion give different results. ∎

So a structure that supports deletion must keep the edges, and the closure is a value
computed from them.

**Proposition 2.5 (potentials exist and prune).** Every finite graph has a potential.
For any potential d, if (x, y) ∈ E* and x ≢ y, then d(x) > d(y). Hence d(x) ≤ d(y) and
x ≢ y imply (x, y) ∉ E*.

*Proof.* The condensation is acyclic: a cycle through two components would merge them.
Let d(x) be the length of the longest path in the condensation from [x]. An edge
[x] → [y] extends every path from [y], so d(x) ≥ d(y) + 1. For the second claim, take a
path from x to y. Each edge stays inside a component, where d is constant, or crosses
between components, where d drops. The path leaves [x], so at least one edge crosses,
and d(x) > d(y). The third claim is the contrapositive. ∎

**Proposition 2.6 (monotonicity in the edge set).** If E ⊆ F then E* ⊆ F*. Hence, if
↑K ⊆ ↑K', every subsumption K reads, K' reads too. The closure over believed edges is
contained in the closure over stored edges.

*Proof.* A path in E is a path in F. If ↑K ⊆ ↑K', a believed supporter in a context of ↑K
lies in a context of ↑K', so E_K ⊆ E_K'. Believed edges are a subset of stored edges. ∎

A context below another therefore never loses a subsumption by being more specific. It
can gain one: a context below two contexts can read a path whose edges no single one of
them holds.

**Proposition 2.7 (bottleneck by thresholds).** The strength of (x, y) is the greatest
class t such that a path from x to y uses only edges of rank at least t. With the two
classes `:default` < `:monotonic`, the strength is `:monotonic` exactly when a path of
`:monotonic` edges joins x to y.

*Proof.* If a path has floor t, every edge on it has rank at least t, so the threshold
graph for t joins x to y. Conversely, a path in the threshold graph for t has floor at
least t. The greatest floor and the greatest admissible threshold are therefore equal.
With two classes, test `:monotonic` first and fall back to `:default`. ∎

The strength composes like a conjunction: it is the least class along the path, the same
fold that gives a justification the least class of its antecedents
([nmtms.md](https://github.com/vaelii/vaelii/blob/main/docs/nmtms.md#strengths-and-the-defeat-class-vaeliiimplstrength)). The number of weak edges
does not enter it.

**Proposition 2.8 (maximal common descendants).** D(S) is closed downward. Every member
of D(S) lies below some maximal common descendant. D(S) may be empty, and it may have
several maximal members.

*Proof.* If z ∈ D(S) and w lies below z, then w lies below each c ∈ S by transitivity, so
w ∈ D(S). In a finite partial order, an upward walk from a member of D(S) that moves
strictly up and stays in D(S) ends, and it ends at a maximal member. Two contexts with no
common descendant give D(S) = ∅. Two incomparable contexts that each see both members of S
are two maximal members. ∎

## What the engine computes

- **The closures are answered on demand.** The engine stores the direct adjacency of
  `genl` and of `genlCx`, computes `genls` and `specs` from it per read, and holds the
  result in a memo keyed by a generation counter that every edge change increments
  ([taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md#the-closure-is-not-materialized--it-is-answered-on-demand)).
  Propositions 2.3 and 2.4 are the reasons the page gives: a materialized closure is
  quadratic on a chain, and deletion needs the edges.
- **`genl?` and `sees?` prune with a potential.** The engine keeps a potential over the
  condensation, finds components with Tarjan's algorithm and heights with Kahn's, and
  rejects a pair with `depth[src] ≤ depth[tgt]` in different components without a walk
  (same page). Proposition 2.5 is the guarantee behind the rejection. A deletion inside
  one component re-runs Tarjan's algorithm on that component and ranks its pieces. Any
  other deletion leaves the potential as it stands, and Exercise 2.3 shows why that
  potential stays valid.
- **The `genlCx` relation is a partial order.** A `genlCx` edge that closes a cycle is
  refused at assert, and every context except CxUniverse sees CxUniverse with no stored
  edge ([contexts.md](https://github.com/vaelii/vaelii/blob/main/docs/contexts.md#genlcx-the-context-hierarchy),
  [CxUniverse is the implicit root](https://github.com/vaelii/vaelii/blob/main/docs/contexts.md#cxuniverse-is-the-implicit-root)).
- **The `genl` relation is a preorder per reader.** A `genl` edge whose reverse path the
  asserting context sees is refused. A cycle whose two halves only two different contexts
  see is stored, and a context below both reads the types as one component
  (`context_scoping_test/a-genl-edge-closing-a-cycle-only-a-sibling-sees-is-stored`).
- **Reads are scoped by the asking context**, as Definition 2.7 states: an edge counts
  when a believed supporter asserts it from the reader's ancestor set
  ([taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md#reads-are-scoped-by-the-asking-context)).
- **The closure is read from belief.** A defeated `genl` edge leaves the closure its
  context reads (`taxonomy_belief_test/a-defeated-genl-leaves-the-closure-its-context-reads`),
  and an edge asserted in two contexts survives the retraction of one
  (`taxonomy_belief_test/an-edge-asserted-in-two-contexts-survives-one-retraction`).
- **A firing that climbs the closure rests on the widest bottleneck.** The supporters of
  the path a match climbed join the conclusion's justification, and the engine picks the
  path of Proposition 2.7 by trying `:monotonic` first
  ([taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md#strength-of-a-subsumption-path);
  `subsumption_strength_test/a-conclusion-rests-on-the-strongest-route-not-the-shortest`).
  Among paths of one floor it takes the shortest, with ties broken by name, never by
  handle.
- **A forward conclusion is placed in the maximal common descendants** of the rule's
  context and its facts' contexts, and an empty D(S) makes no justification
  ([contexts.md](https://github.com/vaelii/vaelii/blob/main/docs/contexts.md#context-placement-of-justifications)).

The engine reads the closure from belief only after a settle. Inside a
`with-deferred-settle` batch, an edge is active from the moment it is stored, so a read
in the batch sees the stored edges, a superset of the believed ones
([taxonomy.md](https://github.com/vaelii/vaelii/blob/main/docs/taxonomy.md#the-closures-are-derived-state)).

## Worked example

The session needs no shipped vocabulary, so it opens a bare KB. `run!` writes a batch of
edges and returns `nil`, so no handle is printed.

```clojure run
(def kb (v/open-kb {}))
(run! #(v/assert kb % 'CxZoo {:strength :monotonic})
      '[(genl dog mammal) (genl mammal animal) (genl animal organism)])

;; The ancestor and descendant sets.
(v/genls kb 'dog 'CxZoo)
;=> #{animal dog mammal organism}
(v/specs kb 'animal 'CxZoo)
;=> #{animal dog mammal}

;; An edge in CxBio is outside what CxZoo reads until CxZoo sees CxBio.
(def top (v/assert kb '(genl organism thing) 'CxBio {:strength :monotonic}))
(v/genl? kb 'dog 'thing 'CxZoo)
;=> false
(def sees (v/assert kb '(genlCx CxZoo CxBio) 'CxUniverse {:strength :monotonic}))
(v/genl? kb 'dog 'thing 'CxZoo)
;=> true
(v/genl? kb 'dog 'thing 'CxBio)
;=> false
(v/context-up kb 'CxZoo)
;=> #{CxBio CxUniverse CxZoo}

;; A cycle the asserting context would read is refused, for genl and for genlCx.
(map :type (v/check kb '(genl organism dog) 'CxZoo {}))
;=> (:not-well-formed)
(map :type (v/check kb '(genlCx CxBio CxZoo) 'CxUniverse {}))
;=> (:not-well-formed)

;; A cycle only a context below two siblings reads: one component there.
(run! #(v/assert kb % 'CxUniverse {:strength :monotonic})
      '[(genlCx CxBoth CxShop) (genlCx CxBoth CxKitchen)])
(def cm (v/assert kb '(genl cup mug) 'CxShop {:strength :monotonic}))
(def mc (v/assert kb '(genl mug cup) 'CxKitchen {:strength :monotonic}))
[(v/genl? kb 'cup 'mug 'CxBoth) (v/genl? kb 'mug 'cup 'CxBoth)]
;=> [true true]
[(v/genl? kb 'cup 'mug 'CxShop) (v/genl? kb 'mug 'cup 'CxShop)]
;=> [true false]

;; A defeated edge leaves the closure.
(def pf (v/assert kb '(genl penguin flier) 'CxZoo {}))
(v/genl? kb 'penguin 'flier 'CxZoo)
;=> true
(def deny (v/assert kb '(not (genl penguin flier)) 'CxZoo {:strength :monotonic}))
(v/genl? kb 'penguin 'flier 'CxZoo)
;=> false
(:believed? (v/belief-status kb pf 'CxZoo))
;=> false

;; Two paths from ff to af: one :default edge, or two :monotonic edges.
(def weak (v/assert kb '(genl ff af) 'CxPath {:strength :default}))
(run! #(v/assert kb % 'CxPath {:strength :monotonic})
      '[(genl ff mid) (genl mid af)
        (set/forwardRule (implies (af ?x) (good ?x)))
        (ff Rex)])
(def good (v/handle-of kb '(good Rex) 'CxPath))
(let [node (get-in (v/why kb good {:content? true}) [:nodes '(ist CxPath (good Rex))])]
  [(:defeat-class node) (:because (first (:support node)))])
;=> [:monotonic [(ist CxPath (ff Rex)) (ist CxPath (genl ff mid)) (ist CxPath (genl mid af))]]
```

The last answer shows Proposition 2.7 at work. The firing's justification names the two
`:monotonic` edges and not the one-edge `:default` path, and the conclusion holds at
`:monotonic`.

## Exercises

### On paper

**2.1.** Prove that the intersection of two preorders on V is a preorder, and use it to
give a second proof that a least preorder containing E exists.

**2.2.** A `genl` graph has the edges a → b, b → c, c → a, c → d and e → d. Give its
components, its condensation and a potential. Which pairs does the potential reject
without a walk?

**2.3.** Show that inserting one edge can force a new potential value on n nodes. Show
that deleting an edge leaves a potential valid when the deletion splits no component, and
give a deletion that splits one and leaves the potential invalid.

**2.4.** Contexts K1 and K2 both see CxBase. K1 holds `(genl a b)`, K2 holds `(genl b c)`
and CxBase holds nothing. A context K3 sees K1 and K2. Which of `(genl a c)` do K1, K2
and K3 read? Which proposition says K3 reads at least what K1 reads?

**2.5.** Edges have ranks in {1, 2, 3}: a → b (3), b → d (1), a → c (2), c → d (2),
a → d (1). Give the strength of (a, d) and the path Proposition 2.7 names.

**2.6.** Give a set S of three contexts whose D(S) has two maximal members, and one whose
D(S) is empty. For each, say where the engine places the conclusion of a forward rule
in one member of S firing on facts in the other two. Check both answers at the REPL with
`v/contexts-of`.

### At the REPL

**2.7.** In a bare KB, state a five-edge `genl` chain in one context and read the
descendant set of its top. Retract the middle edge with `v/retract!` and read it again.

**2.8.** State the edge `(genl cat pet)` in two contexts that a third context sees.
Retract one supporter, and ask `v/genl?` from the third context.

**2.9.** Repeat the last block of the worked example with both paths at `:default`. What
defeat class does the conclusion hold, and which edges does its justification name?
