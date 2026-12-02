# A figure whose file the browser no longer draws

The file under the figure on line 14 holds an empty graph.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(genl dog canine) 'CxPets)
(v/assert kb '(dog Rex) 'CxPets)
(v/isa? kb 'Rex 'canine 'CxPets)    ;=> true
```

text between

<!-- figure {:term dog :ctx CxPets} -->
![A dog is a canine.](figures/stale.svg)
