# A session with a wrong result

The `;=>` comment on line 11 states `false`, and the form returns `true`.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(genl dog animal) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxUniverse)
(v/isa? kb 'Rex 'dog)       ;=> true

(v/isa? kb 'Rex 'animal)    ;=> false
```
