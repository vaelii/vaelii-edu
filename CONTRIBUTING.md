# Contributing to vaelii-edu

## Sign off your commits

Every commit is signed off under the [Developer Certificate of Origin](DCO) (DCO 1.1),
which certifies that you have the right to submit it:

```sh
git commit -s
```

The DCO GitHub App checks every commit of a pull request and blocks the merge when one
lacks a sign-off.

## Sign the Contributor License Agreement

Every contribution also requires a signed Contributor License Agreement, the engine's:

- individuals sign the [ICLA](https://github.com/vaelii/vaelii/blob/main/legal/ICLA.md);
- a corporation whose employee contributes work it owns signs the
  [CCLA](https://github.com/vaelii/vaelii/blob/main/legal/CCLA.md), through the form at
  <https://vaelii.com/cla>.

[cla-assistant](https://cla-assistant.io) prompts you to sign the ICLA on your first pull
request and records the signature against your GitHub account. The CLA grants Vaelii LLC,
the grantee both agreements name, the right to license your contribution on terms other
than the published license, so the text's license can change without collecting
permission again from every contributor. You keep your copyright, and your contribution
reaches readers under the published license, CC BY-NC-SA 4.0 ([LICENSE](LICENSE)). The
CLA applies to every contribution, however small.

## Authorship

Each commit's author is the person who signs it off. A `Signed-off-by:` or
`Co-authored-by:` trailer names a person who can make the DCO certification, never a
tool, bot or agent. `.github/AUTHORS.roster` lists the accounts a maintainer has admitted
to this repository, and the `authorship` check holds every author, committer and trailer
of a pull request to it. A first pull request waits on a maintainer adding its author's
line. [CONTRIBUTORS.md](CONTRIBUTORS.md) is credit and is separate from both records.

## How the text is written

The text follows the engine's prose rule: literal technical language, one claim per
sentence, the mechanism named instead of a metaphor for it, and no evaluative word without
a number behind it. The rule is the engine's `CONTRIBUTING.md` §3.10.

A chapter describes the engine as it is at `ENGINE_REV`. It names no earlier behaviour
and promises no later one.

## Checks

The checks read the engine through `checkouts/vaelii` (see the README). Run both before
every commit: `scripts/check.sh` for the text checks, and `lein test` for the sessions.
Each names a finding by `file:line`. A rewrite that removes long sentences fails the P7
budget until `python3 scripts/check-prose.py --update` lowers the file's count.

`EDU_SESSIONS=textbook/exceptions.md,courses/reasoning lein test` runs only the sessions of
the pages whose path contains one of the comma-separated strings. A commit still needs the
whole run.

## Slides

Each course has one deck per unit, `courses/<course>/slides/<unit-slug>.md`. The PDF build
sets a course's decks in its README's unit order, one slide per 16:9 page.

- A deck opens with `# ` and the unit's title, then one line linking the unit's page.
- Each `## ` heading starts a slide. A slide holds up to five bullets, or one code block of
  up to twelve lines and up to two bullets, or one table of up to five rows, or one figure
  (below) and up to two bullets.
- A bullet is one sentence of up to twenty words, and the prose rule holds on a slide as
  on a page.
- A code block on a slide is one of the three kinds the README names. A slide that shows a
  `;=>` value shows a whole `clojure run` session, so `lein test` runs it.
- The last slide names the unit's exercises and links them.
- The build fails a slide whose content does not fit its page.

## Figures

A figure is a graph the KB browser draws, or a constraint network drawn from
`qualitative-network`, over the KB the `clojure run` session above it builds. Under the
session, write an HTML comment holding an EDN map that names the page, then an image line
whose alt text is the caption, one sentence:

```markdown
<!-- figure {:term book :ctx CxLibrary} -->
![A book is a conceptual work, and a library copy is a made object.](figures/placing-types-1.svg)
```

| Map | The source | Draws |
|---|---|---|
| `{:term t :ctx Cx}` | `/term` | `t`'s concept graph: its supertypes and subtypes, its disjoint and covering types, or its relations |
| `{:page :closure :term t :dir genls :ctx Cx}` | `/closure` | every supertype of `t` (`:dir specs`, every subtype) |
| `{:page :why :sentence (p A B) :ctx Cx}` | `/why/<handle>` | the proof of the sentence stored in `Cx`: its justifications, their rules and premises, with what is not believed dashed |
| `{:page :network :calc allen :ctx Cx}` | `qualitative-network`, drawn with the browser's SVG primitives | the constraint network the calculus computes over `Cx`, each edge labelled with the relations still possible; `:calc` is `allen`, `point`, `rcc8`, `cardinal`, `relative` or `distance` |
| `{:page :network :calc allen :ctx Cx :draw timeline}` | `qualitative-network`, drawn with the browser's SVG primitives | the timeline of an `allen` or `point` network: a band per part that fixes every pair's relation, an interval a bar and an instant a tick |
| `{:page :vantage :q (p A) :ctx Cx}` | `/vantage` | the sentence (or term) `q` as `Cx`, the contexts it sees and the contexts that see it read it: a card per context, a row per stored match, dashed where that context does not believe it |
| `{:page :signs :ctx Cx}` | `/signs` | the sign network over `Cx` (a name, or a slice such as `(CxTimeFn CxBath Filling1)`): a node per quantity with its sign and trend, an operator node per sum, product or difference; stated violet, derived green, emptied dashed amber |

`:ctx` is the context the drawing reads from, and defaults to the browser's. A proof is
drawn from the sentence's belief, which no context qualifies, so `:ctx` names only where
the sentence is stored.

`lein figures` draws the file, and `lein figures <path substring>` draws only the figures
of the pages whose path contains it. `lein test` fails a figure whose file differs from
what its source draws. GitHub shows the file, and the PDF build sets the drawing in the
page.

## The PDFs

`python3 scripts/build-pdf.py book` prints the textbook to
`target/pdf/vaelii-textbook-light.pdf` and `target/pdf/vaelii-textbook-dark.pdf`.
`python3 scripts/build-pdf.py slides <course>` prints a course's decks to
`target/pdf/vaelii-course-<course>-slides-light.pdf` and `-dark.pdf`, and exits 1 when a
slide does not fit its page. `all` prints the book and both decks. The light theme prints
the KB browser's light palette on white, and the dark theme prints its dark palette on
vaelii.com's dark ground; `--theme light` or `--theme dark` prints one of them. The build
needs pandoc 3, poppler's `pdfinfo`, qpdf and a Chromium: `EDU_CHROME` names one, or the
script finds one that puppeteer or playwright installed. The script's docstring describes
the layout passes, and `pdf/` holds the stylesheets, the fonts and their licenses.

A release carries the six PDFs as assets. Once the release for tag `TAG` exists on
GitHub, `scripts/release-pdfs.sh TAG` prints them from a clean worktree at `TAG`, names
each for the tag, and uploads them to the release, replacing assets of the same name.
`-n` prints them under `target/release/TAG/` and uploads nothing. The script creates no
release.
