# A session with a form that throws

The naming check refuses `lives_in` at arity 2, so the form on line 10 throws. The
runner reports the throw and evaluates nothing after it.

```clojure run
(def kb (v/open-kb {}))
(v/assert kb '(genl dog animal) 'CxUniverse)

(v/assert kb '(lives_in Ann Dover) 'CxUniverse)
(v/isa? kb 'Ann 'dog)       ;=> true
```
