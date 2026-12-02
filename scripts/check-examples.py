#!/usr/bin/env python3
"""Checks every ```clojure block under textbook/ and courses/ against the engine.

The engine is read through `checkouts/vaelii`. A block's fence names its kind
(textbook/README.md, "How a chapter is laid out"):

  X1  A `v/name` or `starter/name` in the code of any block, `composed` and `run` blocks
      included, names no public var of `vaelii.core` or `vaelii.starter`. The vars are
      the top-level public defs of `src/vaelii/core.clj` and `src/vaelii/starter.clj`.
  X2  A block that is neither `composed` nor calls the API is a quote. Each of its
      top-level forms must be a sentence the engine's files hold as written: a top-level
      form of `resources/kb/**/*.txt`, or a quoted sentence of the test-world files
      `test/vaelii/world*.clj`. A sentence there is a list in a quoted vector, or the
      quoted list `v/assert` takes; the antecedents and consequent `v/assert-rule` takes
      are not sentences. Comments and whitespace aside, the form must match token for
      token, strings included. A form the files hold only inside a `set/…` wrapper,
      inside `(Quote …)`, nested in another form, or in a comment or a string fails,
      and the message names which.
  X3  A `v/name` or `starter/name` in a `run` block of a textbook chapter names a var
      that textbook/README.md's "The reads by chapter" table lists first for a chapter
      after this one in "## Contents", or lists for no chapter. The comparison is by var:
      a var counts as introduced at the first row naming it, whatever option or reasoner
      keyword the row adds. A row naming a chapter "## Contents" does not list is X3 too.
      Courses are not checked.

A block that does not read is left to check-docs.py's E13.

    python3 scripts/check-examples.py    # exit 0 clean, 1 on a finding, 2 with no engine
"""

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.path.join(ROOT, "checkouts", "vaelii")
TEXT_DIRS = ("textbook", "courses")
BOOK_INDEX = os.path.join("textbook", "README.md")
WORLD_FILES = ("world.clj", "world_fables.clj", "world_narrative.clj")
API_NAMESPACES = {"v": "vaelii/core.clj", "starter": "vaelii/starter.clj"}

FENCE_OPEN = re.compile(r"^\s*(```|~~~)\s*([A-Za-z0-9_+-]*)(.*)$")

# ── a reader for the s-expressions of the KB, the test-world and the blocks ──────
TOKEN = re.compile(r"""
   (?P<ws>[\s,]+)
 | (?P<comment>;[^\n]*)
 | (?P<str>"(?:\\.|[^"\\])*")
 | (?P<regex>\#"(?:\\.|[^"\\])*")
 | (?P<char>\\(?:newline|space|tab|return|backspace|formfeed|u[0-9a-fA-F]{4}|.))
 | (?P<open>\#\{|\#\(|\#\?@?\(|[(\[{])
 | (?P<close>[)\]}])
 | (?P<prefix>\#_|\#'|~@|['`~@^])
 | (?P<atom>[^\s,()\[\]{}"^;`~@']+(?:'[^\s,()\[\]{}"^;`~@]*)*)
""", re.X | re.S)
CLOSER = {"(": ")", "[": "]", "{": "}", "#{": "}", "#(": ")", "#?(": ")", "#?@(": ")"}


class Unreadable(Exception):
    pass


class Node:
    """One form: `kind` is `coll` (with `open` and `kids`), `prefix` (with `open` and one
    kid), or `atom`. `text` is the form's token text, comments dropped and whitespace
    collapsed, so two forms are equal as written exactly when their `text` is."""
    __slots__ = ("kind", "open", "kids", "atom", "start", "end", "text")

    def __init__(self, kind, start, open_=None, kids=None, atom=None):
        self.kind, self.start, self.open, self.kids, self.atom = kind, start, open_, kids, atom
        self.end, self.text = start, None

    def head(self):
        """The first atom of a list, as `v/assert` or `set/monotonic`; None otherwise."""
        if self.kind == "coll" and self.open == "(" and self.kids and self.kids[0].kind == "atom":
            return self.kids[0].atom
        return None


def read_forms(src):
    """Returns the top-level forms of `src`. Raises Unreadable on an unbalanced text."""
    top, stack = [], []

    def add(node):
        while True:
            if stack and stack[-1].kind == "prefix":
                pre = stack.pop()
                if pre.open == "#_":
                    return  # a discarded form
                pre.kids, pre.end = [node], node.end
                pre.text = (pre.open + node.text if pre.open != "^"
                            else "^" + node.text)
                if pre.open == "^":  # metadata takes the form after it as well
                    stack.append(Node("meta", pre.start, "^", [node]))
                    return
                node = pre
                continue
            if stack and stack[-1].kind == "meta":
                meta = stack.pop()
                node.text = "^" + meta.kids[0].text + " " + node.text
                node.start = meta.start
                continue
            break
        (stack[-1].kids if stack else top).append(node)

    for m in TOKEN.finditer(src):
        kind, tok = m.lastgroup, m.group(0)
        if kind in ("ws", "comment"):
            continue
        if kind == "open":
            stack.append(Node("coll", m.start(), tok, []))
        elif kind == "close":
            if not stack or stack[-1].kind != "coll" or CLOSER[stack[-1].open] != tok:
                raise Unreadable(m.start())
            node = stack.pop()
            node.end = m.end()
            node.text = node.open + " ".join(k.text for k in node.kids) + tok
            add(node)
        elif kind == "prefix":
            stack.append(Node("prefix", m.start(), tok))
        else:
            node = Node("atom", m.start(), atom=tok)
            node.end, node.text = m.end(), tok
            add(node)
    if stack:
        raise Unreadable(len(src))
    return top


def walk(node, parents=()):
    """Yields (node, parents) for `node` and every form inside it."""
    yield node, parents
    for kid in node.kids or ():
        yield from walk(kid, parents + (node,))


def collapse(text):
    return re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", re.sub(r"\s+", " ", text))).strip()


# ── what the engine's files hold ──────────────────────────────────────────────
class Corpus:
    """The sentences the KB and the test-world hold, and every other place a form
    appears in them, keyed by a form's `text`."""

    def __init__(self):
        self.sentences = {}   # text -> the file that holds it as a sentence
        self.elsewhere = {}   # text -> {how it is held: a file}
        self.raw = []         # each file's whitespace-collapsed text
        kb = sorted(glob.glob(os.path.join(ENGINE, "resources", "kb", "**", "*.txt"),
                              recursive=True))
        for path in kb:
            self.add(path, top_level=True)
        for n in WORLD_FILES:
            self.add(os.path.join(ENGINE, "test", "vaelii", n), top_level=False)

    def add(self, path, top_level):
        rel = os.path.relpath(path, ENGINE)
        src = open(path, errors="replace").read()
        self.raw.append(collapse(src))
        forms = read_forms(src)
        held = set()
        if top_level:
            held = {id(f) for f in forms if f.kind == "coll"}
        else:
            for form in forms:
                for node, parents in walk(form):
                    if node.kind != "prefix" or node.open != "'":
                        continue
                    quoted, call = node.kids[0], parents[-1].head() if parents else None
                    if call == "v/assert-rule" or quoted.kind != "coll":
                        continue
                    if quoted.open == "[":
                        held |= {id(k) for k in quoted.kids
                                 if k.kind == "coll" and k.open == "("}
                    elif quoted.open == "(" and call == "v/assert":
                        held.add(id(quoted))
        for form in forms:
            for node, parents in walk(form):
                if node.kind != "coll":
                    continue
                if id(node) in held:
                    self.sentences.setdefault(node.text, rel)
                    continue
                if not parents or (not top_level and not any(
                        p.kind == "prefix" and p.open == "'" for p in parents)):
                    continue  # a top-level form or code of a test-world file
                heads = [p.head() for p in parents]
                if "Quote" in heads:
                    how = "inside (Quote …)"
                elif (heads[-1] or "").startswith("set/"):
                    how = f"inside a ({heads[-1]} …) wrapper; quote the wrapper"
                else:
                    how = "nested inside another form"
                self.elsewhere.setdefault(node.text, {}).setdefault(how, rel)

    def why_not(self, form, raw):
        """None when `form` is a sentence the files hold, else what they hold instead."""
        if form.text in self.sentences:
            return None
        hows = self.elsewhere.get(form.text)
        if hows:
            return "; ".join(f"{rel} holds it only {how}" for how, rel in sorted(hows.items()))
        if any(collapse(raw) in t for t in self.raw):
            return "the engine's files hold it only in a comment or a string"
        return "neither resources/kb/ nor the test-world holds it"


def public_vars(rel):
    """The names of the top-level public defs of `src/<rel>` in the engine."""
    src = open(os.path.join(ENGINE, "src", rel), errors="replace").read()
    out = set()
    for m in re.finditer(r"^\((def\w*-?)\s+((?:\^\{[^}]*\}\s+|\^\S+\s+)*)([^\s\)]+)", src, re.M):
        kind, meta, name = m.groups()
        if kind != "defn-" and ":private" not in meta:
            out.add(name)
    return out


# ── the order the book introduces the reads in ─────────────────────────────────
CHAPTER_LINK = re.compile(r"\[[^\]]*\]\(([\w-]+\.md)\)")


def readme_section(lines, heading):
    """Returns the lines of textbook/README.md under `heading`, up to the next `## `."""
    out, inside = [], False
    for i, line in enumerate(lines, 1):
        if line.startswith("## "):
            inside = line.strip() == heading
        elif inside:
            out.append((i, line))
    return out


def reads_order():
    """Returns ({chapter file: position in "## Contents"}, {(alias, name): (position,
    chapter file) of the first reads-table row listing the var}, X3 findings for rows
    naming a chapter "## Contents" does not list)."""
    lines = open(os.path.join(ROOT, BOOK_INDEX), errors="replace").read().splitlines()
    order, first, findings = {}, {}, []
    for _, line in readme_section(lines, "## Contents"):
        m = re.match(r"\s*\d+\.\s+" + CHAPTER_LINK.pattern, line)
        if m:
            order.setdefault(m.group(1), len(order))
    for i, line in readme_section(lines, "## The reads by chapter"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        m = CHAPTER_LINK.match(cells[0]) if line.startswith("|") and len(cells) == 2 else None
        if not m:
            continue
        chapter = m.group(1)
        if chapter not in order:
            findings.append(("X3", f"{BOOK_INDEX}:{i}", f"the reads table lists {chapter}, "
                             "which \"## Contents\" does not"))
            continue
        for tok in re.findall(r"`([^`]+)`", cells[1]):
            alias, _, name = tok.rpartition("/")
            if not re.fullmatch(r"[A-Za-z][\w*+!?<>=-]*", name) or alias not in ("", "starter"):
                continue  # an option keyword, or a `do/` handler a sentence names
            key = (alias or "v", name)
            if key not in first or order[chapter] < first[key][0]:
                first[key] = (order[chapter], chapter)
    return order, first, findings


def reads_findings(rel, start, body, forms, order, first):
    """X3 findings for the `run` block of `rel` whose fence is on line `start`: one per
    var, at its first line in the block."""
    chapter = os.path.basename(rel)
    if os.path.dirname(rel) != "textbook" or chapter not in order:
        return []
    out, seen = [], set()
    for form in forms:
        for node, _ in walk(form):
            alias, _, name = (node.atom or "").partition("/")
            key = (alias, name)
            if node.kind != "atom" or not name or alias not in API_NAMESPACES or key in seen:
                continue
            seen.add(key)
            line = start + 1 + body.count("\n", 0, node.start)
            if key not in first:
                out.append(("X3", f"{rel}:{line}", f"`{node.atom}` is in no row of "
                            f"{BOOK_INDEX}'s reads table"))
            elif first[key][0] > order[chapter]:
                out.append(("X3", f"{rel}:{line}", f"`{node.atom}` is introduced in "
                            f"{first[key][1]}, after this chapter"))
    return out


# ── the blocks ────────────────────────────────────────────────────────────────
def clojure_blocks():
    """Yields (file, fence line, markers, body) per ```clojure block in the text."""
    for top in TEXT_DIRS:
        for dirpath, dirs, names in os.walk(os.path.join(ROOT, top)):
            dirs.sort()
            for n in sorted(names):
                if not n.endswith(".md"):
                    continue
                rel = os.path.relpath(os.path.join(dirpath, n), ROOT)
                lines = open(os.path.join(ROOT, rel), errors="replace").read().splitlines()
                marker = None
                for i, line in enumerate(lines, 1):
                    m = FENCE_OPEN.match(line)
                    if marker is None and m:
                        marker, lang, start, info, buf = (m.group(1), m.group(2).lower(), i,
                                                          m.group(3).split(), [])
                    elif marker and m and m.group(1) == marker and not m.group(2) + m.group(3).strip():
                        if lang == "clojure":
                            yield rel, start, set(info), "\n".join(buf)
                        marker = None
                    elif marker:
                        buf.append(line)


def main():
    if not os.path.isdir(os.path.join(ENGINE, "resources", "kb")):
        print("check-examples: checkouts/vaelii is missing; link an engine checkout there "
              "(README.md)")
        return 2
    corpus = Corpus()
    api = {alias: public_vars(rel) for alias, rel in API_NAMESPACES.items()}
    order, first, findings = reads_order()
    blocks, quotes = 0, 0
    for rel, start, markers, body in clojure_blocks():
        blocks += 1
        try:
            forms = read_forms(body)
        except Unreadable:
            continue  # check-docs.py's E13 reports it
        calls = False
        for form in forms:
            for node, _ in walk(form):
                alias, _, name = (node.atom or "").partition("/")
                if node.kind == "atom" and name and alias in api:
                    calls = True
                    if name not in api[alias]:
                        line = start + 1 + body.count("\n", 0, node.start)
                        findings.append(("X1", f"{rel}:{line}", f"`{node.atom}` is no public var "
                                         f"of src/{API_NAMESPACES[alias]}"))
        if "run" in markers:
            findings += reads_findings(rel, start, body, forms, order, first)
        if calls or "composed" in markers:
            continue
        quotes += 1
        for form in forms:
            why = corpus.why_not(form, body[form.start:form.end])
            if why:
                line = start + 1 + body.count("\n", 0, form.start)
                findings.append(("X2", f"{rel}:{line}", f"`{collapse(form.text)[:70]}`: {why}"))
    for code, where, msg in findings:
        print(f"{code} {where}: {msg}")
    counts = {}
    for code, _, _ in findings:
        counts[code] = counts.get(code, 0) + 1
    summary = ", ".join(f"{c} {counts[c]}" for c in sorted(counts)) or "no findings"
    print(f"check-examples: {blocks} clojure blocks, {quotes} of them quotes; {summary}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
