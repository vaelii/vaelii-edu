# A figure under a session

The figures on lines 14 and 17 draw `dog` in `CxPets` over the KB the first session leaves: its concept graph, and every supertype of it. The figure on line 27 draws the proof of `(flies Tweety)` over the second session. The figures on lines 37 and 40 draw the third session's interval network and its timeline, the figure on line 51 draws `(dog Rex)` as `CxStory` and `CxDream` read it after the fourth, and the figure on line 63 draws the fifth session's sign network.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(genl dog canine) 'CxPets)
(v/assert kb '(genl canine mammal) 'CxPets)
(v/assert kb '(disjoint dog cat) 'CxPets)
(v/assert kb '(dog Rex) 'CxPets)
(v/isa? kb 'Rex 'mammal 'CxPets)    ;=> true
```

<!-- figure {:term dog :ctx CxPets} -->
![A dog is a canine, and dog and cat are disjoint.](figures/pets.svg)

<!-- figure {:page :closure :term dog :ctx CxPets} -->
![The closure draws every supertype of dog in CxPets.](figures/pets-closure.svg)

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(set/forwardRule (implies (bird ?x) (flies ?x))) 'CxPets)
(v/assert kb '(bird Tweety) 'CxPets)
(v/ask? kb '(flies Tweety) 'CxPets)    ;=> true
```

<!-- figure {:page :why :sentence (flies Tweety) :ctx CxPets} -->
![The proof of flies Tweety is the bird rule over the stated bird Tweety.](figures/pets-why.svg)

```clojure run
(def kb (v/add-reasoner (v/open-kb {}) :allen))
(v/assert kb '(during Morning1 Day1) 'CxDays)
(v/assert kb '(before Day1 Night1) 'CxDays)
(v/ask? kb '(before Morning1 Night1) 'CxDays)    ;=> true
```

<!-- figure {:page :network :calc allen :ctx CxDays} -->
![The interval network relates Morning1, Day1 and Night1.](figures/days-network.svg)

<!-- figure {:page :network :calc allen :ctx CxDays :draw timeline} -->
![The timeline puts Morning1 inside Day1 and both before Night1.](figures/days-timeline.svg)

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(genlCx CxDream CxStory) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxStory)
(v/assert kb '(except (ist CxStory (dog Rex))) 'CxDream)
(v/ask? kb '(dog Rex) 'CxDream)    ;=> false
```

<!-- figure {:page :vantage :q (dog Rex) :ctx CxStory} -->
![CxStory believes the dog Rex it states, and the except in CxDream hides it there.](figures/story-vantage.svg)

```clojure run
(def kb (v/add-reasoner (v/open-kb {}) :sign))
(doseq [s '[(signOf Inflow1 SignPositive) (signOf Outflow1 SignNegative)
            (qualitativeSum Inflow1 Outflow1 NetFlow1)
            (greaterInMagnitudeThan Inflow1 Outflow1)]]
  (v/assert kb s 'CxBath))
(v/ask kb '(signOf NetFlow1 ?s) 'CxBath)    ;=> ({?s SignPositive})
```

<!-- figure {:page :signs :ctx CxBath} -->
![The sum of the positive Inflow1 and the negative Outflow1 is the positive NetFlow1.](figures/bath-signs.svg)
