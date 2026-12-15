# vaelii-edu

Teaching material for [Vaelii](https://github.com/vaelii/vaelii), a contextualized
common-sense knowledge base with forward and backward inference under truth maintenance.

| Path | What it holds |
|---|---|
| [`textbook/`](textbook/README.md) | The textbook: ontological engineering and the inference it leads to, one decision at a time |
| [`courses/`](courses/README.md) | Two courses built over the textbook |
| `scripts/` | The checks that hold the text to the engine, and the PDF build |
| `pdf/` | The textbook's and the slides' stylesheets, and their fonts |
| `ENGINE_REV` | The engine commit the text was last checked against |

## The engine the text describes

Every example, predicate name and engine claim describes the engine at the commit in
`ENGINE_REV`. The checks read an engine source checkout through `checkouts/vaelii`, a link
each clone makes for itself:

```sh
mkdir -p checkouts && ln -s <path-to-a-vaelii-checkout> checkouts/vaelii
```

A path written in backticks in the text (`resources/kb/upper/core.txt`, `docs/nmtms.md`)
names a file in the engine repository.

## Checks

`scripts/check.sh` runs the three checks of the text. `check-prose.py` holds the prose
rule's mechanical part (P1–P7) to per-file budgets. `check-docs.py` checks the orientation
lines, links and anchors, engine URLs, archaeology, futurology, s-expression balance and
cited test names. `check-examples.py` checks the API calls and the quoted KB sentences of
every `clojure` block. `lein test` runs each `` ```clojure run `` session under `textbook/`
and `courses/` in KBs of its own, and checks its `;=>` results. Each script's docstring
lists its codes.

## The PDFs

`python3 scripts/build-pdf.py all` prints the textbook and both courses' slides to
`target/pdf/`, each in a light and a dark theme, and a release carries the six PDFs as
assets. The figures are concept graphs the Vaelii browser draws, or constraint networks
and timelines drawn from `qualitative-network` with the browser's SVG primitives.
`lein figures` redraws them. CONTRIBUTING.md has the details.

## License

Everything in this repository except the fonts is licensed under the [Creative Commons
Attribution-NonCommercial-ShareAlike 4.0 International License](LICENSE) (CC BY-NC-SA
4.0), <https://creativecommons.org/licenses/by-nc-sa/4.0/>: the textbook, the courses,
the scripts and the session runner.

Copyright © 2026 Vaelii LLC and the Vaelii contributors. [CONTRIBUTORS.md](CONTRIBUTORS.md)
lists the contributors.

The license lets anyone copy, adapt and teach the material for a noncommercial purpose. A
copy or an adaptation credits Vaelii LLC, links this license, and says whether it changed
the material. An adaptation carries the same license. Commercial use, such as paid training or selling
printed copies, needs a separate license from Vaelii LLC: write to support@vaelii.com.

The fonts in `pdf/font/` are under the SIL Open Font License 1.1, whose texts are in
`pdf/font/license/`.
