# Two sessions over the shipped KB

Each block opens the shipped KB. Each writes into a scratch context below `CxWell`,
which sees the shipped theories. The second block sees none of the first block's writes.

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxScratch CxWell) 'CxUniverse)
(v/assert kb '(dog Rex) 'CxScratch)
(v/isa? kb 'Rex 'animal)                ;=> true
(v/ask? kb '(animal Rex) 'CxScratch)    ;=> true
```

```clojure run
(def kb (starter/load-into (v/open-kb {})))
(v/assert kb '(genlCx CxScratch CxWell) 'CxUniverse)
(v/assert kb '(cat Tom) 'CxScratch)
(v/isa? kb 'Tom 'animal)                ;=> true
(v/isa? kb 'Rex 'animal)                ;=> false
```
