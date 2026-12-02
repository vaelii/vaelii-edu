# Courses

Two courses are built over the [textbook](../textbook/README.md). Each one links to the
chapters for the practices and the reads, and adds sessions and exercises of its own.

[Knowledge engineering with inference](engineering/README.md) takes a reader through the
textbook in reading order while the reader builds one theory of a lending library in a
context of its own. Each unit applies the chapters it assigns to the library, adds the
sentences they decide to the theory, and shows in sessions what the engine concludes. It
is for an author who will write and review vocabulary for a Vaelii KB, and it assumes a
Clojure REPL and no logic beyond the textbook's Part I.

[The mathematics of the engine's reasoning](reasoning/README.md) takes each kind of
answer the engine gives and names the structure it is computed over: an equivalence, a
preorder, a justification graph, a constraint network, a program's stable models. Each
unit proves what the structure guarantees and checks the engine's claims in sessions. It
is for a reader who wants the guarantees behind the answers, and it assumes discrete
mathematics and the textbook chapters each unit lists.
