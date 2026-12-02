# A session whose results hold

The runner finds no failure in either block.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(genl dog animal) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxUniverse)
(v/isa? kb 'Rex 'animal)    ;=> true
(v/isa? kb 'Rex 'cat)       ;=> false
```

The second block opens a KB of its own, which holds none of the first block's writes:

```clojure run
(def kb (v/open-kb {}))
(v/isa? kb 'Rex 'animal)    ;=> false
```
