#!/usr/bin/env python3
# SPDX-License-Identifier: CC-BY-NC-SA-4.0
# Copyright © 2026 Vaelii LLC and the Vaelii contributors.
"""Builds the textbook and the course slide decks as PDFs under target/pdf/.

    python3 scripts/build-pdf.py book
    python3 scripts/build-pdf.py slides engineering
    python3 scripts/build-pdf.py slides reasoning
    python3 scripts/build-pdf.py all

Each PDF is printed in a light and a dark theme, named for it: vaelii-textbook-light.pdf
and vaelii-textbook-dark.pdf, vaelii-course-<course>-slides-light.pdf and
vaelii-course-<course>-slides-dark.pdf. `--theme light` or `--theme dark` prints one.
The theme is the `data-theme` attribute of the HTML's root, and the stylesheet holds both
palettes.

The markdown is the source: pandoc turns each page into HTML, this script sets the code
blocks (each term coloured by its naming role and each paren by its depth, as the KB
browser colours them) and the figures (SVG files `lein figures` drew, under a page's
`figures/`), and headless Chromium prints the result with pdf/book.css or pdf/slides.css.
The book's front matter carries a legend page that keys those colours.

The book is printed until its page numbers settle. A print gives the page of every link
target (`pdfinfo -dests`); the next print fills the contents, the chapter openers'
section lists and each cross-chapter reference with those pages, and inserts an empty
page before any chapter opener or part page that fell on a left-hand page. The second
theme starts from the first theme's page numbers, and settles in one print when its pages
fall where the first theme's did.

A slide deck is laid out once to find each slide whose body does not fit its page, then
printed. The script exits 1 when a slide does not fit, after writing the PDF.

Needs pandoc 3, poppler's pdfinfo, qpdf and a Chromium: the `EDU_CHROME` path, else a
chrome-headless-shell or Chrome that puppeteer or playwright installed, else one on
PATH. `--keep-html` leaves the HTML beside the PDF.

`book --changes-since REV` prints a marked copy in each theme,
target/pdf/vaelii-textbook-marked-<theme>.pdf: each page is rendered from the working tree
and from REV, the words added since REV are highlighted, the words removed are struck
through, and a bar at the left edge marks each changed block. A page after the copyright
page lists every chapter and section with a change, by page; `--changes-note FILE` puts
that markdown above the list.
"""

import argparse
import datetime
import difflib
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF_DIR = ROOT / "pdf"
OUT = ROOT / "target" / "pdf"
COURSES = ("engineering", "reasoning")
THEMES = ("light", "dark")

# ---- tools ------------------------------------------------------------------


def find_chrome():
    env = os.environ.get("EDU_CHROME")
    if env:
        return env
    home = Path.home()
    globs = [
        ".cache/puppeteer/chrome-headless-shell/*/chrome-headless-shell-*/chrome-headless-shell",
        "Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell",
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell",
        ".cache/puppeteer/chrome/*/chrome-*/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
    ]
    for g in globs:
        found = sorted(home.glob(g), reverse=True)
        if found:
            return str(found[0])
    for app in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                "/Applications/Chromium.app/Contents/MacOS/Chromium"):
        if Path(app).exists():
            return app
    for name in ("chrome-headless-shell", "chromium", "chromium-browser", "google-chrome"):
        found = shutil.which(name)
        if found:
            return found
    sys.exit("build-pdf: no Chromium found; set EDU_CHROME to a Chrome, Chromium or "
             "chrome-headless-shell binary")


def need(tool):
    if not shutil.which(tool):
        sys.exit(f"build-pdf: `{tool}` is not on PATH")


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def chrome(args, out_html):
    """Runs Chromium headless on `out_html` with `args`; returns its stdout."""
    # GitHub's Ubuntu runner restricts unprivileged user namespaces, so Chromium's
    # sandbox aborts (SIGABRT) mid-render, and its /dev/shm is small. Both flags are
    # harmless for the trusted local HTML this renders.
    isolation = (["--no-sandbox", "--disable-dev-shm-usage"]
                 if sys.platform.startswith("linux") else [])
    with tempfile.TemporaryDirectory(prefix="edu-chrome-") as profile:
        cmd = [CHROME, "--headless", "--disable-gpu", "--no-first-run",
               "--no-default-browser-check", f"--user-data-dir={profile}",
               "--allow-file-access-from-files", "--run-all-compositor-stages-before-draw",
               "--virtual-time-budget=60000", *isolation, *args, out_html.as_uri()]
        return run(cmd, timeout=1800).stdout


def print_pdf(out_html, out_pdf):
    chrome(["--no-pdf-header-footer", "--generate-pdf-document-outline",
            f"--print-to-pdf={out_pdf}"], out_html)


def compress_pdf(path):
    """Rewrites the PDF at `path` with its objects in compressed object streams. Chromium
    writes every entry of the tag tree as an uncompressed object, about 112,000 of them for
    the book, most of them one per differently coloured run of code text."""
    tmp = path.with_suffix(".qpdf.pdf")
    run(["qpdf", "--warning-exit-0", "--object-streams=generate", "--compress-streams=y",
         str(path), str(tmp)])
    tmp.replace(path)


def pdf_dests(pdf):
    """The page of every named destination in `pdf`, by name."""
    out = run(["pdfinfo", "-dests", str(pdf)]).stdout
    dests = {}
    for line in out.splitlines():
        m = re.match(r'^\s*(\d+)\s+\[.*\]\s+"(.*)"\s*$', line)
        if m:
            dests[m.group(2)] = int(m.group(1))
    return dests


def pdf_pages(pdf):
    out = run(["pdfinfo", str(pdf)]).stdout
    return int(re.search(r"^Pages:\s+(\d+)", out, re.M).group(1))


# ---- the repository ---------------------------------------------------------


def git(*args):
    return run(["git", "-C", str(ROOT), *args]).stdout.strip()


def repo_url():
    """Return the repository's public home, the `:url` in project.clj.

    The origin is the private development remote, so the links a reader follows are
    built from the public URL, not from wherever the release was built."""
    m = re.search(r':url\s+"(https://github\.com/[^"]+)"', (ROOT / "project.clj").read_text())
    if not m:
        raise SystemExit("build-pdf: project.clj has no GitHub :url")
    return m.group(1).rstrip("/")


def source_ref():
    """Return the tag HEAD sits on, else HEAD's commit: the revision a link names."""
    try:
        return git("describe", "--tags", "--exact-match", "HEAD")
    except subprocess.CalledProcessError:
        return git("rev-parse", "HEAD")


def edition():
    version = re.search(r'defproject\s+\S+\s+"([^"]+)"',
                        (ROOT / "project.clj").read_text()).group(1)
    try:
        tag = git("describe", "--tags", "--exact-match", "HEAD")
    except subprocess.CalledProcessError:
        tag = None
    commit = git("rev-parse", "--short=9", "HEAD")
    dirty = bool(git("status", "--porcelain", "--untracked-files=no"))
    date = git("log", "-1", "--format=%cs")
    engine = (ROOT / "ENGINE_REV").read_text().strip()
    return {"version": tag or version, "commit": commit + ("-dirty" if dirty else ""),
            "date": date, "engine": engine}


# ---- code blocks ------------------------------------------------------------

TOKEN = re.compile(r'''
  (?P<ws>[\s,]+)
| (?P<res>;=>)
| (?P<com>;[^\n]*)
| (?P<str>"(?:\\.|[^"\\])*"?)
| (?P<open>\#\{|\#\(|[(\[{])
| (?P<close>[)\]}])
| (?P<quote>\#'|'|`|~@|~|@|\^)
| (?P<kw>::?[^\s,()\[\]{}"';`~@^]+)
| (?P<num>[-+]?\d[^\s,()\[\]{}"';]*)
| (?P<sym>[^\s,()\[\]{}"';`~@^]+)
| (?P<other>.)
''', re.X | re.S)

CONNECTIVES = {"and", "or", "not", "implies"}
LITERALS = {"true", "false", "nil"}
CLOJURE_HEADS = {"def", "defn", "let", "doseq", "for", "fn", "do", "when", "if", "->",
                 "->>", "println", "prn", "map", "filter", "count", "set", "into", "sort"}


def term_role(sym, head_args):
    """The browser's colour class for KB symbol `sym`. `head_args` is the number of
    arguments when `sym` heads a list, else None."""
    if sym.startswith("?"):
        return "t-var"
    if sym in LITERALS:
        return "t-num"
    if sym in CONNECTIVES:
        return "t-conn"
    if sym == "in":
        return "cx-in"
    if re.match(r"^Cx[A-Z]", sym) or sym.startswith("cx/"):
        return "t-context"
    if "/" in sym:
        return ""
    if sym[:1].isupper():
        return "t-ind"
    if head_args is not None:
        return "t-type" if head_args == 1 else ("t-pred-n" if head_args >= 3 else "t-pred")
    if re.match(r"^[a-z][A-Za-z0-9]*[A-Z]", sym):
        return "t-pred"
    return "t-type"


# the browser's paren colours (`web/paren`). Depth counts from 0 at a top-level form's
# outermost delimiter along the nine-step spectrum and wraps. A matching pair is one
# colour, and no pair is the colour of the one immediately inside it.
RB_DEPTHS = 9


def struct_nat(head, span):
    """Whether a list headed by symbol `head` (None for another head) and spanning tokens
    `span` is a ground compound term headed by a function or a context name, which the
    browser draws in `.struct-paren` (`web/term-compound?`)."""
    return (head is not None and (head[:1].isupper() or head.startswith("cx/")) and
            not any(kind == "sym" and text.startswith("?") for kind, text in span))


def clojure_head(sym):
    return sym in CLOJURE_HEADS or re.match(r"^(v|starter|str|clojure\.[\w.]+)/", sym or "")


def highlight(code, mode):
    """`code` as (class, text) pieces. `mode` is "kb" (every form is KB content),
    "composed" (a top-level form is KB content unless it calls Clojure) or "clojure"
    (only a quoted form, and a `;=>` value, is KB content)."""
    toks = []
    pos = 0
    while pos < len(code):
        m = TOKEN.match(code, pos)
        kind = m.lastgroup
        toks.append([kind, m.group()])
        pos = m.end()
        if kind == "res":
            eol = code.find("\n", pos)
            eol = len(code) if eol < 0 else eol
            toks.append(["result", code[pos:eol]])
            pos = eol

    # the structure: each list's element starts, and which elements a quote marks
    children, quoted = {}, set()
    stack = [[]]
    opens = []
    pending_quote = False
    for i, (kind, text) in enumerate(toks):
        if kind in ("ws", "com", "res", "result"):
            continue
        if kind == "quote":
            pending_quote = text in ("'", "`")
            continue
        if pending_quote:
            quoted.add(i)
            pending_quote = False
        if kind == "open":
            stack[-1].append(i)
            stack.append([])
            opens.append(i)
        elif kind == "close":
            if opens:
                children[opens.pop()] = stack.pop()
        else:
            stack[-1].append(i)
    while opens:
        children[opens.pop()] = stack.pop()

    # the token span of each list, so a structural NAT's test reads only its own tokens
    close_of, opened = {}, []
    for i, (kind, _) in enumerate(toks):
        if kind == "open":
            opened.append(i)
        elif kind == "close" and opened:
            close_of[opened.pop()] = i

    pieces = []
    frames = []   # (open index, kb mode, paren class)
    for i, (kind, text) in enumerate(toks):
        top_kb = mode == "kb"
        kb = (frames[-1][1] if frames else top_kb) or i in quoted
        if kind == "open":
            if not frames and mode == "composed":
                kids = children.get(i, [])
                head = toks[kids[0]][1] if kids and toks[kids[0]][0] == "sym" else None
                kb = kb or not clojure_head(head)
            kids = children.get(i, [])
            head = toks[kids[0]][1] if kids and toks[kids[0]][0] == "sym" else None
            nat = kb and text == "(" and struct_nat(head, toks[i:close_of.get(i, len(toks)) + 1])
            cls = "struct-paren" if nat else f"rb{len(frames) % RB_DEPTHS + 1}"
            frames.append((i, kb, cls))
            pieces.append((cls, text))
        elif kind == "close":
            cls = frames.pop()[2] if frames else "rb1"
            pieces.append((cls, text))
        elif kind == "sym":
            if kb:
                kids = children.get(frames[-1][0], []) if frames else []
                head_args = len(kids) - 1 if kids and kids[0] == i else None
                pieces.append((term_role(text, head_args), text))
            else:
                pieces.append(("", text))
        elif kind == "kw":
            pieces.append(("t-kw", text))
        elif kind == "num":
            pieces.append(("t-num", text))
        elif kind == "str":
            pieces.append(("t-str", text))
        elif kind == "com":
            pieces.append(("c-com", text))
        elif kind == "res":
            pieces.append(("c-res", text))
        elif kind == "result":
            pieces.extend(highlight(text, "kb"))
        elif kind == "quote":
            pieces.append(("", text))
        else:
            pieces.append(("", text))
    return pieces


# ---- the light theme's bands ------------------------------------------------
#
# The style guide's "Light mode, picked 2026-11-25": a run of filled terms sits on a
# band of its role's dark-spectrum colour, and the formula's text and parens take the
# title ink. The dark theme reads none of these classes or vars.

FILL_SRC = {
    "t-type": "var(--dk-rb3)",
    "t-ind": "var(--dk-rb8)",
    "t-pred": "color-mix(in srgb,var(--dk-rb2) 55%,var(--dk-rb3))",
    "t-pred-n": "color-mix(in srgb,var(--dk-rb1) 50%,color-mix(in srgb,var(--dk-rb2) 55%,var(--dk-rb3)))",
    "t-conn": "var(--dk-rb4)",
    "t-context": "var(--dk-rb7)",
    "t-var": "oklch(0.80 0 0)",
}
# the order the stylesheet declares the role classes; the last one on an element wins,
# so a `t-pred t-pred-n` term fills as `t-pred-n`
FILL_ORDER = ("t-type", "t-ind", "t-pred", "t-pred-n", "t-conn", "t-context", "t-var")


def fill_src(cls):
    """The light theme's fill source for a piece's class string, or None when the piece
    is not a filled term."""
    src = None
    for c in cls.split():
        if c in FILL_SRC and (src is None or FILL_ORDER.index(c) > FILL_ORDER.index(src)):
            src = c
    return FILL_SRC[src] if src else None


def end_kind(pieces, i, step):
    """The band's end at `pieces[i]` toward `step`: `pill` at a paren's concave side,
    `rev` at its convex side across one space, `free` at a line end or an unfilled word."""
    j = i + step
    if 0 <= j < len(pieces) and pieces[j][1] in ("(", ")"):
        return "pill"
    if 0 <= j < len(pieces) and pieces[j][1] == " ":
        k = j + step
        if 0 <= k < len(pieces) and pieces[k][1] in ("(", ")"):
            return "rev" if (pieces[k][1] == "(") == (step == 1) else "pill"
    return "free"


def formula_pieces(pieces):
    """`pieces` with each run of filled terms marked for the light theme's band: the
    `sx-term` class, one `L-*` and one `R-*` end class, and the neighbour's fill source
    on an internal join. A run is filled terms separated by single spaces; a paren or an
    unfilled word breaks it. The dark theme ignores the classes and vars."""
    ps = [[p[0], p[1], p[2] if len(p) > 2 else None] for p in pieces]
    runs, cur = [], []
    for i, (_, text, _) in enumerate(ps):
        if fill_src(ps[i][0]):
            cur.append(i)
        elif text == " " and cur:
            continue
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    for run in runs:
        for k, i in enumerate(run):
            left = "int" if k else end_kind(ps, i, -1)
            right = "int" if k + 1 < len(run) else end_kind(ps, i, 1)
            style = []
            if left == "int":
                style.append("--fp-src:" + fill_src(ps[run[k - 1]][0]))
            if right == "int":
                style.append("--fn-src:" + fill_src(ps[run[k + 1]][0]))
            ps[i][0] = f"{ps[i][0]} sx-term L-{left} R-{right}"
            ps[i][2] = ";".join(style) or None
    return [tuple(p) for p in ps]


def piece_span(cls, text, style=None):
    """One HTML span for a piece, with its class and optional inline style."""
    attrs = f' class="{cls}"' if cls else ""
    if style:
        attrs += f' style="{style}"'
    return f"<span{attrs}>{html.escape(text, quote=False)}</span>"


def pieces_html(pieces):
    """The pieces as one `<span class="ln">` per source line. Adjacent pieces of one class
    and style share a span: Chromium tags every span in the PDF's structure tree, and a
    span per bracket made the book's tags most of its 18.6 MB."""
    merged = []
    for cls, text, style in formula_pieces(pieces):
        if merged and merged[-1][0] == cls and merged[-1][2] == style:
            merged[-1] = (cls, merged[-1][1] + text, style)
        else:
            merged.append((cls, text, style))
    lines, cur = [], []
    for cls, text, style in merged:
        parts = text.split("\n")
        for k, part in enumerate(parts):
            if k:
                lines.append(cur)
                cur = []
            if part:
                cur.append(piece_span(cls, part, style) if cls
                           else html.escape(part, quote=False))
    lines.append(cur)
    # one line of HTML: the spans are blocks, and a newline between them inside the
    # pre-wrap <pre> would print as an empty line
    return "".join(f'<span class="ln">{"".join(line)}</span>' for line in lines)


def pieces_inline(pieces):
    """The pieces as inline HTML, one span per classed piece."""
    return "".join(piece_span(c, t, s) if c else html.escape(t, quote=False)
                   for c, t, s in formula_pieces(pieces))


def code_block(lines, info):
    words = info.split()
    lang = words[0] if words else ""
    marks = set(words[1:])
    code = "\n".join(lines)
    if lang == "clojure":
        if "run" in marks:
            kind, title, mode = "run", "session", "clojure"
        elif "composed" in marks:
            kind, title, mode = "composed", "composed", "composed"
        else:
            kind, title, mode = "quote", "quoted", "kb"
        body = pieces_html(highlight(code, mode))
    else:
        kind, title = "text", lang
        body = pieces_html([("", code)])
    long = " long" if len(lines) > 28 else ""
    return (f'<div class="code-hold"><pre class="code k-{kind}{long}" '
            f'data-title="{html.escape(title)}">{body}</pre></div>')


# ---- the legend --------------------------------------------------------------

def inline_sample(code, mode="kb"):
    """`code` as an inline `<code>`, coloured as a code block colours it."""
    return "<code>" + pieces_inline(highlight(code, mode)) + "</code>"


# (sample, mode or the role class, what the colour means)
LEGEND_TERMS = [
    ("dog", "t-type", "a type: a one-place predicate"),
    ("parentOf", "t-pred", "a predicate of two places"),
    ("(arg eats 2 food)", "kb", "a predicate of three or more places, here <code>arg</code>"),
    ("implies", "t-conn", "a connective: <code>and</code>, <code>or</code>, <code>not</code>, "
                          "<code>implies</code>"),
    ("CxUniverse", "t-context", "a context"),
    ("Muffet", "t-ind", "an individual, or a function such as <code>GeneticKinFn</code>"),
    ('1970 "a string"', "kb", "a literal: a number or a string"),
    ("?x", "t-var", "a variable"),
]

# the session the legend shows. No check replays it, since it lives outside textbook/.
LEGEND_SESSION = """(def kb (v/open-kb {}))
;; a dog is an animal in CxPets, and Fido is a dog
(v/assert kb '(genl dog animal) 'CxPets {:strength :monotonic})
(v/assert kb '(dog Fido) 'CxPets)
(v/ask? kb '(animal Fido) 'CxPets)   ;=> true"""

LEGEND_GRAPH = """<svg class="legend-graph" viewBox="-190 -92 380 132" xmlns="http://www.w3.org/2000/svg">
<defs><marker id="lg-arrow-sub" markerHeight="5" markerWidth="5" orient="auto-start-reverse" refX="9" refY="5" viewBox="0 0 10 10"><path class="g-arrowhead g-sub" d="M 0 0 L 10 5 L 0 10 z"></path></marker><marker id="lg-arrow-disjoint" markerHeight="5" markerWidth="5" orient="auto-start-reverse" refX="9" refY="5" viewBox="0 0 10 10"><path class="g-arrowhead g-disjoint" d="M 0 0 L 10 5 L 0 10 z"></path></marker><marker id="lg-arrow" markerHeight="5" markerWidth="5" orient="auto-start-reverse" refX="9" refY="5" viewBox="0 0 10 10"><path class="g-arrowhead" d="M 0 0 L 10 5 L 0 10 z"></path></marker></defs>
<g class="g-edge g-genl"><line marker-end="url(#lg-arrow-sub)" x1="0" x2="0" y1="-14" y2="-62"></line></g>
<g class="g-edge g-rel g-rel-disjoint"><line marker-end="url(#lg-arrow-disjoint)" x1="30" x2="118" y1="0" y2="0"></line><text class="g-edge-label" text-anchor="middle" x="74" y="-5">disjoint</text></g>
<g class="g-edge g-rel"><line marker-end="url(#lg-arrow)" x1="-30" x2="-110" y1="0" y2="0"></line><text class="g-edge-label" text-anchor="middle" x="-70" y="-5">orthogonal</text></g>
<g class="g-node t-type g-centre"><rect class="g-box" height="28" rx="3" width="60" x="-30" y="-14"></rect><text class="g-label" text-anchor="middle" x="0" y="4">dog</text></g>
<g class="g-node t-type"><rect class="g-box" height="28" rx="3" width="76" x="-38" y="-90"></rect><text class="g-label" text-anchor="middle" x="0" y="-72">animal</text></g>
<g class="g-node t-type"><rect class="g-box" height="28" rx="3" width="66" x="120" y="-14"></rect><text class="g-label" text-anchor="middle" x="153" y="4">plant</text></g>
<g class="g-node t-type"><rect class="g-box" height="28" rx="3" width="66" x="-186" y="-14"></rect><text class="g-label" text-anchor="middle" x="-153" y="4">pet</text></g>
</svg>"""


def legend_html():
    """The front-matter page that keys the colours of the code and the figures. Every
    sample goes through `highlight` and the stylesheet the pages use."""
    rows = []
    for sample, how, meaning in LEGEND_TERMS:
        code = (inline_sample(sample, how) if how == "kb"
                else f"<code>{pieces_inline([(how, sample)])}</code>")
        rows.append(f"<tr><td>{code}</td><td>{meaning}</td></tr>")
    ladder = inline_sample("(1 (2 (3 (4 (5 (6 (7 (8 (9 (1))))))))))")
    rule = inline_sample("(implies (and (parentOf ?x ?y) (male ?x)) (fatherOf ?x ?y))")
    nat = inline_sample("(binary_predicate (GeneticKinFn parentOf))")
    return f"""<section class="legend" id="legend">
<h1 class="front-title">Reading the code and figures</h1>
<p>The book colours what the KB stores as the KB browser colours it in its
<span class="only-light">light</span><span class="only-dark">dark</span> theme, and sets it in
Vaelii Mono.</p>
<h2>Terms</h2>
<p>A term takes the colour of its naming role: its text in the dark theme, its band in the
light theme. The book reads the role from the term's spelling, and for a term heading a
form, from its number of arguments. The browser reads the role from stored content.</p>
<table class="legend-key"><tbody>{"".join(rows)}</tbody></table>
<h2>Parens</h2>
<p><span class="only-dark">A paren takes the colour of its depth, counted from the
outermost paren of a form. The nine colours run red, orange, amber, green, teal, cyan,
blue, violet and pink, and then repeat:</span><span class="only-light">A paren takes the
title ink, and a formula's terms sit on bands of their role colours. The ladder shows the
nine depths of a form:</span></p>
<p class="legend-sample">{ladder}</p>
<p><span class="only-dark">A matching pair is one colour, and no pair has the colour of
the pair directly inside it:</span><span class="only-light">A rule's terms sit on bands,
and its parens take the title ink:</span></p>
<p class="legend-sample">{rule}</p>
<p>The parens of a ground compound term headed by a function or a context name stay in the
text colour, outside the count:</p>
<p class="legend-sample">{nat}</p>
<h2>Code blocks</h2>
<p>A code block names its kind in its top border: <strong>quoted</strong> from the shipped
KB or the test world, <strong>composed</strong> by the chapter, or a
<strong>session</strong> that runs in a KB of its own. <a href="#readme--the-examples-and-the-sessions">The
examples and the sessions</a><span class="pref" data-ref="readme--the-examples-and-the-sessions">000</span>
states what each kind is checked against. In a session, <code><span class="c-res">;=&gt;</span></code>
introduces the value the form before it returns, the grey text after <code><span class="c-com">;;</span></code>
is a comment, and a Clojure keyword such as <code><span class="t-kw">:strength</span></code> is teal:</p>
{code_block(LEGEND_SESSION.split(chr(10)), "clojure run")}
<h2>Figures</h2>
<p>A figure is a concept graph the KB browser draws, or a constraint network drawn from
<code>qualitative-network</code>. A box holds a term in its role's colour. In a concept
graph, the tinted box with the heavier border is the term the figure is about. A
constraint network labels each edge with the relations still possible, and its timeline
draws an interval as a bar and an instant as a tick.</p>
<div class="legend-graph-box">{LEGEND_GRAPH}</div>
<p>A blue arrow points from a type to a type it is under (<code>genl</code>). A dashed blue
arrow points from a context to a context whose content it sees (<code>genlCx</code>). An
amber line joins a <code>disjoint</code> pair, and a grey line carries the name of any
other relation. A grey frame around several types holds the parts one declaration names,
and its label names the declaration and the relations it states.</p>
</section>"""


# ---- figures ----------------------------------------------------------------

FIGURE = re.compile(r"^\s*<!--\s*figure\s+(\{.*\})\s*-->\s*$")
IMAGE = re.compile(r"^\s*!\[([^\]]*)\]\(([^)\s]+\.svg)\)\s*$")


def figure_html(page, caption, src):
    path = (page.parent / src).resolve()
    if not path.exists():
        sys.exit(f"build-pdf: {page.relative_to(ROOT)} names figure {src}, which does not "
                 "exist; `lein figures` draws it")
    svg = path.read_text()
    svg = re.sub(r"<\?xml[^>]*\?>", "", svg)
    svg = re.sub(r"<style\b.*?</style>", "", svg, flags=re.S)
    svg = re.sub(r"\n\s*", " ", svg).strip()
    return ('<figure class="kb-fig"><div class="kb-fig-box">' + svg +
            '</div><figcaption><span class="fignum"></span>' +
            inline_md(caption) + "</figcaption></figure>")


# ---- markdown ---------------------------------------------------------------


def inline_md(text):
    """A one-line markdown span as HTML: code spans and emphasis."""
    out = []
    for k, part in enumerate(re.split(r"(`[^`]*`)", text)):
        if k % 2:
            out.append(f"<code>{html.escape(part[1:-1], quote=False)}</code>")
        else:
            esc = html.escape(part, quote=False)
            esc = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc)
            esc = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", esc)
            out.append(esc)
    return "".join(out)


def preprocess(md, page):
    """`md` with each fenced code block and each figure turned into a raw HTML block."""
    lines = md.split("\n")
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^(\s*)```+\s*(.*)$", line)
        if m:
            indent, info = m.group(1), m.group(2).strip()
            j = i + 1
            body = []
            while j < len(lines) and not re.match(r"^\s*```+\s*$", lines[j]):
                body.append(lines[j][len(indent):] if lines[j].startswith(indent)
                            else lines[j].lstrip())
                j += 1
            block = code_block(body, info)
            out.append("")
            out.extend(indent + b for b in block.split("\n"))
            out.append("")
            i = j + 1
            continue
        fm = FIGURE.match(line)
        if fm:
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            im = IMAGE.match(lines[j]) if j < len(lines) else None
            if not im:
                sys.exit(f"build-pdf: {page.relative_to(ROOT)}:{i + 1}: a figure comment "
                         "is not followed by an SVG image line")
            out.extend(["", figure_html(page, im.group(1), im.group(2)), ""])
            i = j + 1
            continue
        out.append(line)
        i += 1
    return "\n".join(out)


INLINE_CODE = re.compile(r"<code>([^<]*)</code>")


def colour_inline(body):
    """Colours an inline `<code>` the browser would colour: a parenthesized form, read as
    a composed block reads it, and a context name. Other inline code stays one colour."""
    def one(m):
        code = html.unescape(m.group(1))
        if code.startswith("(") and code.endswith(")"):
            pieces = highlight(code, "composed")
        elif re.fullmatch(r"Cx[A-Z][A-Za-z0-9]*", code):
            pieces = [("t-context", code)]
        else:
            return m.group(0)
        return "<code>" + pieces_inline(pieces) + "</code>"
    return INLINE_CODE.sub(one, body)


def pandoc(md, page, id_prefix, shift=0):
    cmd = ["pandoc", "-f", "gfm", "-t", "html5", "--wrap=none",
           f"--id-prefix={id_prefix}", f"--shift-heading-level-by={shift}"]
    return colour_inline(run(cmd, input=preprocess(md, page)).stdout)


# ---- links ------------------------------------------------------------------

ANCHOR = re.compile(r'<a href="([^"]*)"([^>]*)>(.*?)</a>', re.S)


class Links:
    """Resolves a page's links: to an id inside the document being built, or to a URL."""

    def __init__(self, internal):
        # internal: path relative to ROOT -> the id prefix its headings carry in this
        # document, and the id of the page's own top
        self.internal = internal
        self.base = f"{repo_url()}/blob/{source_ref()}"

    def resolve(self, href, page):
        if re.match(r"^[a-z]+:", href) or href.startswith("#"):
            return href, None
        path, _, frag = href.partition("#")
        target = os.path.normpath(os.path.join(page.parent.relative_to(ROOT), path))
        if target in self.internal:
            prefix, top = self.internal[target]
            return ("#" + (prefix + frag if frag else top)), target
        return f"{self.base}/{target}" + (f"#{frag}" if frag else ""), None

    def rewrite(self, body, page, current, page_refs):
        """`body` with each link resolved. With `page_refs`, a link into a page other
        than `current` is followed by a page-number placeholder."""
        def sub(m):
            href, rest, text = m.groups()
            new, target = self.resolve(html.unescape(href), page)
            out = f'<a href="{html.escape(new)}"{rest}>{text}</a>'
            if page_refs and target and target != current:
                out += f'<span class="pref" data-ref="{html.escape(new[1:])}">000</span>'
            return out
        return ANCHOR.sub(sub, body)


# ---- a marked copy ----------------------------------------------------------

HTML_TOKEN = re.compile(r"<!--.*?-->|<[^>]*>|[^<\s]+|\s+", re.S)
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "source", "track", "wbr"}
# the blocks a bar marks: the innermost one around each added or removed word. A heading
# carries none: Chromium writes no PDF destination for a heading the bar rule styles, and a
# link to it then has no page.
MARKABLE = {"p", "li", "td", "th", "dt", "dd", "pre", "figcaption", "blockquote"}
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
# elements whose children are elements, where a removed word cannot be shown
STRUCTURAL = {"table", "thead", "tbody", "tfoot", "tr", "ul", "ol", "dl", "colgroup"}
INS, DEL = '<ins class="chg">', '<del class="chg">'


def tag_of(tok):
    """`(name, kind)` of a tag token, kind `open`, `close` or `void`; None for text."""
    m = re.match(r"<(/?)([A-Za-z][\w:-]*)", tok)
    if not m:
        return None
    name = m.group(2).lower()
    if m.group(1):
        return name, "close"
    return name, ("void" if tok.endswith("/>") or name in VOID else "open")


def top_blocks(text):
    """`text` cut after each of its top-level elements."""
    blocks, cur, depth = [], [], 0
    for tok in HTML_TOKEN.findall(text):
        cur.append(tok)
        t = tag_of(tok)
        if t and t[1] == "open":
            depth += 1
        elif t and t[1] == "close":
            depth = max(depth - 1, 0)
        if depth == 0 and (t or tok.startswith("<!--")):
            blocks.append("".join(cur))
            cur = []
    if cur:
        blocks.append("".join(cur))
    return blocks


def ws_key(s):
    """The comparison key of a token or block: runs of whitespace as one space, and each
    tag without its attributes other than `class`, so a changed link target or page
    reference, which the reader does not see, is no change."""
    if s.isspace():
        return " "
    s = re.sub(r'(<[A-Za-z][^>]*>)', lambda m: re.sub(r'\s(?!class=)[\w:-]+="[^"]*"', "", m.group(1)), s)
    return re.sub(r"\s+", " ", s).strip()


def words_of(toks):
    return [t for t in toks if not t.startswith("<") and not t.isspace()]


# a matching run of fewer words than this between two changes joins them, so a rewritten
# phrase reads as one deletion and one insertion and not word by word
MIN_KEPT_WORDS = 4
# a paragraph keeping less than this share of its words is shown as the old text struck
# and the new text whole
MIN_KEPT_SHARE = 0.4
PROSE = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote"}


def word_ops(ot, nt, prose):
    """The opcodes turning tokens `ot` into `nt`, with short matching runs joined to the
    changes around them, and a prose block that keeps few words made one replacement."""
    whole = [("replace", 0, len(ot), 0, len(nt))]
    if len(ot) * len(nt) > 30_000_000 or not ot or not nt:
        return whole
    ops = difflib.SequenceMatcher(None, [ws_key(t) for t in ot], [ws_key(t) for t in nt],
                                  autojunk=False).get_opcodes()
    joined = []
    for k, (op, i1, i2, j1, j2) in enumerate(ops):
        if op == "equal" and 0 < k < len(ops) - 1 and len(words_of(nt[j1:j2])) < MIN_KEPT_WORDS:
            op = "replace"
        if op != "equal" and joined and joined[-1][0] != "equal":
            joined[-1] = ("replace", joined[-1][1], i2, joined[-1][3], j2)
        else:
            joined.append((op, i1, i2, j1, j2))
    kept = sum(len(words_of(nt[j1:j2])) for op, _, _, j1, j2 in joined if op == "equal")
    if prose and kept < MIN_KEPT_SHARE * max(len(words_of(nt)), 1):
        return whole
    return joined


def page_ref_slots(toks):
    """The indices of `toks` that hold a page reference's placeholder number."""
    return {k for k in range(1, len(toks)) if toks[k - 1].startswith('<span class="pref"')}


def mark_words(old, new):
    """`new` with each word `old` lacks in `<ins>` and each word of `old` that `new` lacks
    in `<del>`, at the next place in `new` that holds text. Tags compare as single tokens
    and every tag of `new` is kept, so the result nests as `new` does."""
    ot, nt = HTML_TOKEN.findall(old), HTML_TOKEN.findall(new)
    # a page reference holds a placeholder the page pass fills, which is no word of the text
    o_ref, n_ref = page_ref_slots(ot), page_ref_slots(nt)
    first = next((tag_of(t) for t in nt if tag_of(t)), None)
    prose = bool(first) and first[0] in PROSE
    sm_ops = word_ops(ot, nt, prose)
    if prose and words_of(ot) and sm_ops == [("replace", 0, len(ot), 0, len(nt))]:
        gone = re.sub(r"\s+", " ", "".join(t for k, t in enumerate(ot)
                                            if k not in o_ref and not t.startswith("<"))).strip()
        return f"<p>{DEL}{gone}</del></p>" + mark_words("", new)
    seq = []
    for op, i1, i2, j1, j2 in sm_ops:
        if op in ("delete", "replace"):
            seq.extend(("del", t) for k, t in enumerate(ot[i1:i2], i1)
                       if not t.startswith("<") and k not in o_ref)
        seq.extend(("eq" if op == "equal" or k in n_ref else "ins", t)
                   for k, t in enumerate(nt[j1:j2], j1))
    out, stack, pending, run = [], [], [], []

    def flush_del(wrap=False):
        text = re.sub(r"\s+", " ", "".join(pending)).strip()
        pending.clear()
        if text:
            out.append(f"<p>{DEL}{text}</del></p>" if wrap else f"{DEL}{text}</del> ")

    def flush_ins():
        text = "".join(run)
        run.clear()
        core = text.strip()
        if core:
            lead, trail = text[:len(text) - len(text.lstrip())], text[len(text.rstrip()):]
            out.append(f"{lead}{INS}{core}</ins>{trail}")
        else:
            out.append(text)

    for kind, tok in seq:
        if kind == "del":
            pending.append(tok)
            continue
        t = tag_of(tok)
        if kind == "ins" and not t:
            if pending and not tok.isspace() and not (stack and stack[-1] in STRUCTURAL):
                flush_ins()
                flush_del()
            run.append(tok)
            continue
        flush_ins()
        if pending and not (stack and stack[-1] in STRUCTURAL) and (
                (not t and not tok.isspace()) or (t and t[1] == "close" and t[0] not in STRUCTURAL)):
            flush_del()
        out.append(tok)
        if t and t[1] == "open":
            stack.append(t[0])
        elif t and t[1] == "close" and t[0] in stack:
            del stack[len(stack) - 1 - stack[::-1].index(t[0]):]
    flush_ins()
    flush_del(wrap=True)
    return "".join(out)


def add_class(tok, cls):
    if re.search(r'(?<=\s)class="', tok):
        return re.sub(r'(?<=\s)class="', f'class="{cls} ', tok, count=1)
    return re.sub(r"\s*(/?>)$", rf' class="{cls}"\1', tok, count=1)


def flag_blocks(text):
    """`text` with the class `chg` on the innermost markable block around each mark."""
    toks = HTML_TOKEN.findall(text)
    stack, flagged = [], set()
    for k, tok in enumerate(toks):
        if tok in (INS, DEL):
            for name, at in reversed(stack):
                if name in HEADINGS:
                    break
                if name in MARKABLE:
                    flagged.add(at)
                    break
        t = tag_of(tok)
        if t and t[1] == "open":
            stack.append((t[0], k))
        elif t and t[1] == "close":
            for depth in range(len(stack) - 1, -1, -1):
                if stack[depth][0] == t[0]:
                    del stack[depth:]
                    break
    return "".join(add_class(tok, "chg") if k in flagged else tok for k, tok in enumerate(toks))


def pair_blocks(ob, nb):
    """The blocks of `ob` and `nb` in order as (old index or None, new index or None),
    pairing the most words in total between blocks that share at least 40% of theirs."""
    ow = [words_of(HTML_TOKEN.findall(b)) for b in ob]
    nw = [words_of(HTML_TOKEN.findall(b)) for b in nb]
    n, m = len(ob), len(nb)
    sim = [[difflib.SequenceMatcher(None, ow[i], nw[j], autojunk=False).ratio()
            for j in range(m)] for i in range(n)]
    best = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            pair = sim[i][j] + best[i + 1][j + 1] if sim[i][j] >= 0.4 else -1.0
            best[i][j] = max(best[i + 1][j], best[i][j + 1], pair)
    out, i, j = [], 0, 0
    while i < n or j < m:
        if i < n and j < m and sim[i][j] >= 0.4 and best[i][j] == sim[i][j] + best[i + 1][j + 1]:
            out.append((i, j))
            i, j = i + 1, j + 1
        elif i < n and (j == m or best[i][j] == best[i + 1][j]):
            out.append((i, None))
            i += 1
        else:
            out.append((None, j))
            j += 1
    return out


def mark_changes(old, new):
    """`new` HTML with what changed since `old` marked: equal top-level blocks pass whole,
    and in each run of differing blocks a block is compared word by word with the old
    block it replaced."""
    ob, nb = top_blocks(old), top_blocks(new)
    sm = difflib.SequenceMatcher(None, [ws_key(b) for b in ob], [ws_key(b) for b in nb],
                                 autojunk=False)
    out = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            out.append("".join(nb[j1:j2]))
            continue
        for i, j in pair_blocks(ob[i1:i2], nb[j1:j2]):
            out.append(mark_words(ob[i1 + i] if i is not None else "",
                                  nb[j1 + j] if j is not None else ""))
    return flag_blocks("".join(out))


def has_marks(text):
    return INS in text or DEL in text


def old_file(rev, rel):
    """The text of `rel` at `rev`, or None where `rev` has no such file. A revision
    before 2026-11-23 holds the chapters under `handbook/`, so a `textbook/` path
    falls back to that directory."""
    paths = [rel]
    if rel.startswith("textbook/"):
        paths.append("handbook/" + rel[len("textbook/"):])
    for path in paths:
        try:
            return run(["git", "-C", str(ROOT), "show", f"{rev}:{path}"]).stdout
        except subprocess.CalledProcessError:
            pass
    return None


# ---- the book ---------------------------------------------------------------


def roman(n):
    return ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"][n - 1]


def css_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def plain(text):
    return re.sub(r"[`*]", "", text)


def split_sections(md):
    """`md`'s title, the text before its first `## `, and its `## ` sections in order."""
    lines = md.split("\n")
    title = lines[0][2:].strip()
    intro, sections, cur = [], [], None
    for line in lines[1:]:
        if line.startswith("## "):
            cur = [line[3:].strip(), []]
            sections.append(cur)
        elif cur:
            cur[1].append(line)
        else:
            intro.append(line)
    return title, "\n".join(intro), [(h, "\n".join(b)) for h, b in sections]


def parse_contents(body):
    """The parts of the contents, each with its chapters and the markdown of the
    introduction written between the part's heading and its first chapter."""
    parts = []
    for line in body.split("\n"):
        m = re.match(r"^\*\*Part ([IVX]+): (.+)\*\*\s*$", line)
        if m:
            parts.append({"num": len(parts) + 1, "title": m.group(2), "chapters": [],
                          "intro": []})
            continue
        m = re.match(r"^(\d+)\. \[(.+)\]\(([\w-]+)\.md\)\s*$", line)
        if m:
            parts[-1]["chapters"].append({"num": int(m.group(1)), "title": m.group(2),
                                          "slug": m.group(3)})
        elif parts and not parts[-1]["chapters"]:
            parts[-1]["intro"].append(line)
    for part in parts:
        part["intro"] = "\n".join(part["intro"]).strip()
    return parts


def toc_entry(cls, num, title, ref):
    numspan = f'<span class="toc-num">{num}</span>' if num != "" else ""
    return (f'<div class="toc-entry {cls}">{numspan}<a href="#{ref}">{title}</a>'
            f'<span class="lead"></span><span class="toc-page" data-ref="{ref}">000</span>'
            "</div>")


def chapter_parts(slug, md=None):
    """A chapter's title, its Covers / Not here / Assumes bullets and the rest, from `md`
    or else from the working tree."""
    md = md if md is not None else (ROOT / "textbook" / f"{slug}.md").read_text()
    lines = md.split("\n")
    title = lines[0][2:].strip()
    i = 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    cna = []
    if i < len(lines) and lines[i].startswith("- **Covers"):
        while i < len(lines) and lines[i].strip():
            cna.append(lines[i])
            i += 1
    return title, "\n".join(cna), "\n".join(lines[i:])


def number_sections(body, chapter_num, slug):
    """`body` with each h3 numbered `chapter.k`, and the (id, number, text) of each."""
    sections = []

    def sub(m):
        attrs, text = m.groups()
        sections.append((re.search(r'id="([^"]+)"', attrs).group(1),
                         f"{chapter_num}.{len(sections) + 1}", text))
        return (f'<h3{attrs}><span class="secnum">{sections[-1][1]}</span>{text}</h3>')
    body = re.sub(r"<h3([^>]*)>(.*?)</h3>", sub, body, flags=re.S)
    body = re.sub(r"(</h3>\s*)<p><em>([^<]*(?:<code>[^<]*</code>[^<]*)*)</em></p>",
                  r'\1<p class="subtitle">\2</p>', body)
    # a paragraph that opens with a bold label ending in a period is one of a section's
    # six parts, and its label is set as a run-in head
    body = re.sub(r"<p><strong>([^<]{1,40}\.)</strong>", r'<p><strong class="runin">\1</strong>',
                  body)
    # a label alone in its paragraph introduces the block under it, and prints with it
    body = re.sub(r'<p>(<strong class="runin">[^<]*</strong>)</p>', r'<p class="lead-in">\1</p>', body)
    figs = iter(range(1, 1000))
    body = re.sub(r'<span class="fignum"></span>',
                  lambda m: f'<span class="fignum">Figure {chapter_num}.{next(figs)}</span>',
                  body)
    return body, sections


def page_css(parts):
    head = ('font-family: "Atkinson Hyperlegible Next"; font-size: 7.5pt; color: var(--muted); '
            "vertical-align: bottom; padding-bottom: .2in;")
    foot = ('font-family: "Atkinson Hyperlegible Next"; font-size: 7.5pt; color: var(--muted); '
            "vertical-align: top; padding-top: .22in;")
    sp = r'"\2003\2003"'
    rules = [
        f"@page opener {{ @bottom-center {{ content: counter(page); {foot} }} }}",
        f"@page front {{ @bottom-center {{ content: counter(page); {foot} }} }}",
    ]
    for name, label in (("about", "About this book"), ("back", "Indices")):
        rules.append(f"@page {name}:left {{ @top-left {{ content: counter(page) {sp} "
                     f"{css_str(label)}; {head} }} }}")
        rules.append(f"@page {name}:right {{ @top-right {{ content: {css_str(label)} {sp} "
                     f"counter(page); {head} }} }}")
    for part in parts:
        left = f"Part {roman(part['num'])}  ·  {plain(part['title'])}"
        for ch in part["chapters"]:
            right = f"{ch['num']}  ·  {plain(ch['title'])}"
            rules.append(f"@page ch{ch['num']}:left {{ @top-left {{ content: counter(page) "
                         f"{sp} {css_str(left)}; {head} }} }}")
            rules.append(f"@page ch{ch['num']}:right {{ @top-right {{ content: "
                         f"{css_str(right)} {sp} counter(page); {head} }} }}")
    return "\n".join(rules)


def logo():
    """The logo mark twice: the sprite's `logo-light` variant, which the light theme
    prints, and its `logo` variant, which the dark theme prints."""
    sprite = (PDF_DIR / "logo.svg").read_text()
    marks = []
    for variant, only in (("logo-light", "only-light"), ("logo", "only-dark")):
        m = re.search(rf'<symbol id="{variant}" viewBox="([^"]+)">(.*?)</symbol>', sprite, re.S)
        marks.append(f'<svg class="mark {only}" viewBox="{m.group(1)}" '
                     f'xmlns="http://www.w3.org/2000/svg">{m.group(2)}</svg>')
    return "".join(marks)


def contributors():
    text = (ROOT / "CONTRIBUTORS.md").read_text()
    sec = re.search(r"^## Contributors\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    names = re.findall(r"^- \*\*(.+?)\*\*", sec.group(1), re.M) if sec else []
    return names


def readme_pieces(text):
    """The README's title, the markdown of About this book, its parts and its indices."""
    title, intro, sections = split_sections(text)
    ci = [h for h, _ in sections].index("Contents")
    about_md = intro + "\n\n" + "\n\n".join(f"## {h}\n{b}" for h, b in sections[:ci])
    return title, intro, about_md, parse_contents(sections[ci][1]), sections[ci + 1:]


def build_book(keep_html, themes, since=None, note=None):
    readme_path = ROOT / "textbook" / "README.md"
    title, intro, about_md, parts, back = readme_pieces(readme_path.read_text())
    ed = edition()
    if since:
        since_short = git("rev-parse", "--short=7", since)
        since_date = git("log", "-1", "--format=%cs", since)

    internal = {"textbook/README.md": ("readme--", "about")}
    for part in parts:
        for ch in part["chapters"]:
            internal[f"textbook/{ch['slug']}.md"] = (f"{ch['slug']}--", ch["slug"])
    links = Links(internal)

    def md_html(md, page, current, prefix, shift):
        return links.rewrite(pandoc(md, page, prefix, shift), page, current, True)

    # a marked copy: each piece rendered at `since` too, and the changes it shows
    changed = []   # (cls, num, title, id) of each changed piece, in book order
    if since:
        old_readme = old_file(since, "textbook/README.md")
        _, _, old_about, old_parts, old_back = readme_pieces(old_readme)
        old_intros = {p["title"]: p["intro"] for p in old_parts}
        old_back = dict(old_back)

    def marked(old_md, render, new_html, entry):
        """`new_html` marked against `old_md` rendered by `render`; records `entry` in
        `changed` when the piece has a mark. A missing old piece marks all of it new."""
        if not since:
            return new_html
        try:
            old_html = render(old_md) if old_md else ""
        except SystemExit as e:   # a figure the old page names and the tree has not
            print(f"build-pdf: {entry[2]} at {since} does not render ({e}); not marked",
                  file=sys.stderr)
            return new_html
        out = mark_changes(old_html, new_html)
        if has_marks(out):
            changed.append(entry)
        return out

    blocks = []   # (id that must fall on a right-hand page, or None; html)

    # title page and copyright page
    front = re.match(r"\s*(.+?\.)\s*(.+?\.)\s", intro.replace("\n", " "))
    subtitle, edition_line = front.group(1), front.group(2).rstrip(".")
    blocks.append((None, f"""
<section class="title-page">
<div class="preload"><span>a</span><span>a</span><span>a</span></div>
<div class="book-title">{inline_md(title)}</div>
<div class="rule"></div>
<div class="book-sub">{inline_md(subtitle)}</div>
<div class="grow"></div>
{logo()}
<div class="publisher">Vaelii LLC</div>
<div class="edition">{html.escape(edition_line)}</div>
{f'<div class="edition marked">Marked: changes since commit {html.escape(since_short)} of {html.escape(since_date)}</div>' if since else ""}
</section>"""))
    who = ", ".join(contributors())
    blocks.append((None, f"""
<section class="copyright">
<p>Copyright © 2026 Vaelii LLC and the Vaelii contributors.{
    f" Contributors: {html.escape(who)}." if who else ""}</p>
<p>Licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0
International License (CC BY-NC-SA 4.0), https://creativecommons.org/licenses/by-nc-sa/4.0/.
The license's full text is the file LICENSE in the repository,
{html.escape(repo_url())}. Commercial use needs a separate license from Vaelii LLC:
write to support@vaelii.com.</p>
<p>Every session in this book is a program <code>lein test</code> runs against Vaelii at
revision {html.escape(ed["engine"][:9])}, and the test fails on a <code>;=&gt;</code> value
the engine does not return. Every figure is a graph drawn over the KB of the session above
it: the Vaelii browser draws a concept graph, proof or vantage, and
<code>qualitative-network</code> supplies a constraint network or timeline.</p>
<p>Version {html.escape(ed["version"])}, built from commit {html.escape(ed["commit"])} of
{html.escape(ed["date"])}.</p>
<p>Set in Atkinson Hyperlegible Next (Braille Institute of America), with the headings in
Atkinson Hyperlegible Soft (Namesake Collaborative, after Next), and Vaelii Mono (after Hasklig and Adobe's
Source Code Pro), all under the SIL Open Font License 1.1.</p>
</section>"""))

    # contents
    toc = [toc_entry("toc-front", "", "Reading the code and figures", "legend"),
           toc_entry("toc-front", "", "About this book", "about")]
    for part in parts:
        toc.append(toc_entry("toc-part", roman(part["num"]), inline_md(part["title"]),
                             f"part-{part['num']}"))
        for ch in part["chapters"]:
            toc.append(toc_entry("toc-chapter", ch["num"], inline_md(ch["title"]), ch["slug"]))
    back_ids = []
    for h, _ in back:
        ref = "readme--" + re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-")
        back_ids.append(ref)
        toc.append(toc_entry("toc-back", "", inline_md(h), ref))
    blocks.append((None, '<section class="contents" id="contents">'
                   '<h1 class="front-title">Contents</h1>' + "\n".join(toc) + "</section>"))

    blocks.append((None, legend_html()))

    # about this book: the README up to its contents
    def readme_html(md, shift=0):
        return md_html(md, readme_path, "textbook/README.md", "readme--", shift)
    about = marked(old_about if since else None, readme_html, readme_html(about_md),
                   ("toc-front", "", "About this book", "about"))
    blocks.append(("about", '<section class="about" id="about">'
                   '<h1 class="front-title">About this book</h1>' + about + "</section>"))

    # the parts and their chapters
    for part in parts:
        entries = "\n".join(toc_entry("", ch["num"], inline_md(ch["title"]), ch["slug"])
                            for ch in part["chapters"])
        part_intro = marked(old_intros.get(part["title"]) if since else None, readme_html,
                            readme_html(part["intro"]),
                            ("toc-part", roman(part["num"]), inline_md(part["title"]),
                             f"part-{part['num']}"))
        intro = f'<div class="part-intro">{part_intro}</div>' if part["intro"] else ""
        cls = "part with-intro" if part["intro"] else "part"
        blocks.append((f"part-{part['num']}",
                       f'<section class="{cls}" id="part-{part["num"]}"><h1>'
                       f'<span class="part-num">Part {roman(part["num"])} </span>'
                       f'{inline_md(part["title"])}</h1><div class="rule"></div>'
                       f"{intro}{entries}</section>"))
        for ch in part["chapters"]:
            slug, n = ch["slug"], ch["num"]
            page = ROOT / "textbook" / f"{slug}.md"
            ctitle, cna, rest = chapter_parts(slug)
            current = f"textbook/{slug}.md"

            def chapter_html(md, n=n, page=page, current=current, slug=slug):
                return number_sections(md_html(md, page, current, f"{slug}--", 1), n, slug)[0]
            body, secs = number_sections(md_html(rest, page, current, f"{slug}--", 1), n, slug)
            cna_html = md_html(cna, page, current, f"{slug}--", 1) if cna else ""
            if since:
                old_md = old_file(since, current)
                _, old_cna, old_rest = chapter_parts(slug, old_md) if old_md else (None, "", "")
                entry = ("toc-chapter", n, inline_md(ctitle), slug)
                cna_html = marked(old_cna, lambda md: md_html(md, page, current, f"{slug}--", 1),
                                  cna_html, entry)
                body = marked(old_rest, chapter_html, body, entry)
                # each numbered section holding a mark, after its chapter's entry
                starts = [(body.find(f'id="{sid}"'), sid, num, text) for sid, num, text in secs]
                for k, (at, sid, num, text) in enumerate(starts):
                    end = starts[k + 1][0] if k + 1 < len(starts) else len(body)
                    if has_marks(body[at:end]):
                        changed.append(("toc-sec", num, text, sid))
            mini = "\n".join(toc_entry("", num, text, sid) for sid, num, text in secs)
            blocks.append((slug, f"""
<section class="opener" id="{slug}">
<div class="part-label">Part {roman(part["num"])} · {inline_md(part["title"])}</div>
<h2><span class="cn">Chapter {n} </span>{inline_md(ctitle)}</h2>
<div class="rule"></div>
{f'<div class="frame cna" data-title="scope">{cna_html}</div>' if cna_html else ""}
{f'<div class="frame minitoc" data-title="sections">{mini}</div>' if mini else ""}
</section>
<section class="chapter-body" style="page: ch{n}">{body}</section>"""))

    # the indices: the README after its contents
    for k, (h, b) in enumerate(back):
        sec = readme_html(f"## {h}\n{b}", -1)
        old_b = old_back.get(h) if since else None
        sec = marked(f"## {h}\n{old_b}" if old_b is not None else None,
                     lambda md: readme_html(md, -1), sec,
                     ("toc-back", "", inline_md(h), back_ids[k]))
        blocks.append((back_ids[0] if k == 0 else None,
                       f'<section class="back">{sec}</section>'))

    if since:
        # a chapter's entry is recorded once per marked piece, its sections after it
        seen, rows = set(), []
        for entry in changed:
            if entry[0] != "toc-sec" and entry[3] in seen:
                continue
            seen.add(entry[3])
            rows.append(toc_entry(*entry))
        note_html = readme_html(Path(note).read_text()) if note else ""
        blocks.insert(2, (None, '<section class="changes" id="changes">'
                          f'<h1 class="front-title">Changes since {html.escape(since_short)}</h1>'
                          f'{note_html}<div class="changes-list">{"".join(rows)}</div></section>'))

    css = page_css(parts)
    OUT.mkdir(parents=True, exist_ok=True)
    stem = "vaelii-textbook-marked" if since else "vaelii-textbook"

    def assemble(theme, pages, blanks):
        doc = []
        for rid, block in blocks:
            if rid in blanks:
                doc.append('<div class="blank"></div>')
            doc.append(block)
        text = "\n".join(doc)

        def fill(m):
            return m.group(1) + str(pages.get(html.unescape(m.group(2)), "?")) + m.group(3)
        text = re.sub(r'(<span class="(?:pref|toc-page)" data-ref="([^"]+)">)[^<]*(</span>)',
                      fill, text)
        return (f'<!doctype html><html lang="en" data-theme="{theme}"><head><meta charset="utf-8">'
                f"<title>{html.escape(plain(title))}</title>"
                f'<link rel="stylesheet" href="{(PDF_DIR / "book.css").as_uri()}">'
                f"<style>{css}</style></head><body>{text}</body></html>")

    # Every right-hand-page block starts a page, so an empty page put before one moves
    # every later page by one and reflows nothing: one print decides all of them. A theme
    # changes colours only, so each later theme starts from the pages the one before it
    # settled on.
    recto = [rid for rid, _ in blocks if rid]
    pages, blanks = {}, set()
    for theme in themes:
        out_pdf = OUT / f"{stem}-{theme}.pdf"
        out_html = OUT / f"{stem}-{theme}.html"
        for attempt in range(1, 7):
            out_html.write_text(assemble(theme, pages, blanks))
            print_pdf(out_html, out_pdf)
            dests = pdf_dests(out_pdf)
            missing = [r for r in recto if r not in dests]
            if missing:
                sys.exit(f"build-pdf: the print has no destination for {missing[:5]}")
            shift, toggled = 0, False
            for rid in recto:
                if (dests[rid] + shift) % 2 == 0:
                    blanks ^= {rid}
                    shift += 1 if rid in blanks else -1
                    toggled = True
            settled = not toggled and pages == dests
            pages = dests
            print(f"build-pdf: book print {attempt} ({theme}): {pdf_pages(out_pdf)} pages",
                  file=sys.stderr)
            if settled:
                break
        else:
            sys.exit(f"build-pdf: the {theme} book's page numbers did not settle in six prints")
        unknown = sorted({m for m in re.findall(r'data-ref="([^"]+)">\?<', out_html.read_text())})
        if unknown:
            print(f"build-pdf: {len(unknown)} link targets have no page: {unknown[:8]}",
                  file=sys.stderr)
        compress_pdf(out_pdf)
        if not keep_html:
            out_html.unlink()
        print(out_pdf.relative_to(ROOT))


# ---- slides -----------------------------------------------------------------

OVERFLOW_SCRIPT = """
<script>
document.fonts.ready.then(() => {
  for (const s of document.querySelectorAll('section.slide')) {
    const b = s.querySelector('.slide-body');
    if (b && (b.scrollHeight > b.clientHeight + 1 || b.scrollWidth > b.clientWidth + 1))
      s.setAttribute('data-overflow', 'yes');
  }
  document.body.setAttribute('data-measured', 'yes');
});
</script>
"""


def build_slides(course, themes, keep_html):
    cdir = ROOT / "courses" / course
    readme = (cdir / "README.md").read_text()
    ctitle, intro, sections = split_sections(readme)
    units_md = dict(sections).get("Units", "")
    units = [(int(n), t, s) for n, t, s in
             re.findall(r"^(\d+)\. \[(.+?)\]\(([\w-]+)\.md\)", units_md, re.M)]
    links = Links({})
    ed = edition()
    sub = re.match(r"\s*(.+?\.)\s", intro.replace("\n", " ")).group(1)

    slides = []
    slides.append(("cover", None, f"""
<div class="slide-body" style="display:flex;flex-direction:column;justify-content:center">
{logo()}
<div class="course">{inline_md(ctitle)}</div>
<div class="sub">{inline_md(sub)}</div>
<div class="edition">vaelii-edu {html.escape(ed["version"])} · Vaelii LLC</div>
</div>""", ""))
    missing = []
    for n, utitle, slug in units:
        deck = cdir / "slides" / f"{slug}.md"
        if not deck.exists():
            missing.append(deck.relative_to(ROOT))
            continue
        foot = f"{plain(ctitle)} · Unit {n} · {plain(utitle)}"
        lead, content, cur = [], [], None
        for k, line in enumerate(deck.read_text().split("\n")):
            if k == 0 and line.startswith("# "):
                continue
            if line.startswith("## "):
                cur = {"title": line[3:].strip(), "md": [], "line": k + 1, "deck": deck}
                content.append(("slide", cur, None, foot))
            elif cur:
                cur["md"].append(line)
            else:
                lead.append(line)
        lead_html = links.rewrite(pandoc("\n".join(lead), deck, f"u{n}-lead--"), deck,
                                  None, False)
        title_slide = (f'<div class="slide-body" style="display:flex;flex-direction:column;'
                       f'justify-content:center"><div class="unit-num">Unit {n}</div>'
                       f"<h1>{inline_md(utitle)}</h1><div class=\"rule\"></div>"
                       f'<div class="lead">{lead_html}</div></div>')
        slides.append(("unit-title", {"line": 1, "deck": deck}, title_slide, foot))
        slides.extend(content)

    total = len(slides)
    out = []
    for i, (kind, meta, body, foot) in enumerate(slides, 1):
        src = ""
        if meta:
            src = f'{meta["deck"].relative_to(ROOT)}:{meta["line"]}'
        if kind == "slide":
            deck = meta["deck"]
            inner = links.rewrite(pandoc("\n".join(meta["md"]), deck, f"s{i}--"), deck,
                                  None, False)
            body = (f"<h2>{inline_md(meta['title'])}</h2>"
                    f'<div class="slide-body">{inner}</div>')
        cls = "slide" if kind == "slide" else f"slide {kind}"
        footer = (f'<div class="slide-foot"><span>{html.escape(foot)}</span>'
                  f"<span>{i} / {total}</span></div>") if foot else ""
        out.append(f'<section class="{cls}" data-src="{html.escape(src)}">'
                   f"{body}{footer}</section>")

    OUT.mkdir(parents=True, exist_ok=True)
    name = f"vaelii-course-{course}-slides"
    over = []
    for theme in themes:
        out_html = OUT / f"{name}-{theme}.html"
        out_pdf = OUT / f"{name}-{theme}.pdf"
        doc = (f'<!doctype html><html lang="en" data-theme="{theme}"><head><meta charset="utf-8">'
               f"<title>{html.escape(plain(ctitle))}: slides</title>"
               f'<link rel="stylesheet" href="{(PDF_DIR / "slides.css").as_uri()}">'
               f'</head><body>{"".join(out)}{OVERFLOW_SCRIPT}</body></html>')
        out_html.write_text(doc)
        dom = chrome(["--dump-dom"], out_html)
        if 'data-measured="yes"' not in dom:
            sys.exit("build-pdf: the slide layout was not measured; raise the virtual time budget")
        for src in re.findall(r'<section class="[^"]*" data-src="([^"]*)" data-overflow="yes"', dom):
            if src not in over:
                over.append(src)
        print_pdf(out_html, out_pdf)
        compress_pdf(out_pdf)
        if not keep_html:
            out_html.unlink()
        print(out_pdf.relative_to(ROOT))
    for deck in missing:
        print(f"build-pdf: {deck} does not exist; its unit has no slides", file=sys.stderr)
    for src in over:
        print(f"build-pdf: {src}: the slide does not fit its page", file=sys.stderr)
    return not over


# ---- main -------------------------------------------------------------------


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["book", "slides", "all"])
    ap.add_argument("course", nargs="?", choices=COURSES)
    ap.add_argument("--theme", choices=[*THEMES, "both"], default="both",
                    help="print the light theme, the dark theme or both (the default)")
    ap.add_argument("--keep-html", action="store_true",
                    help="leave the HTML the PDF was printed from beside it")
    ap.add_argument("--changes-since", metavar="REV",
                    help="print the book as a marked copy of what changed since REV")
    ap.add_argument("--changes-note", metavar="FILE",
                    help="markdown printed above the marked copy's list of changes")
    args = ap.parse_args()
    if args.what == "slides" and not args.course:
        ap.error("slides needs a course: " + " or ".join(COURSES))
    if (args.changes_since or args.changes_note) and args.what != "book":
        ap.error("--changes-since and --changes-note mark the book only")
    if args.changes_note and not args.changes_since:
        ap.error("--changes-note needs --changes-since")
    need("pandoc")
    need("pdfinfo")
    need("qpdf")
    global CHROME
    CHROME = find_chrome()
    themes = THEMES if args.theme == "both" else (args.theme,)
    ok = True
    if args.what in ("book", "all"):
        build_book(args.keep_html, themes, args.changes_since, args.changes_note)
    if args.what == "slides":
        ok = build_slides(args.course, themes, args.keep_html)
    if args.what == "all":
        for c in COURSES:
            ok = build_slides(c, themes, args.keep_html) and ok
    sys.exit(0 if ok else 1)


CHROME = None

if __name__ == "__main__":
    main()
