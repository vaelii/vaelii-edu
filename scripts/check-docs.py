#!/usr/bin/env python3
"""Checks the markdown under textbook/ and courses/ against itself and the engine.

The engine is read through `checkouts/vaelii`. The codes keep the engine's numbering
(its `scripts/check-doc-drift.py` and `scripts/check-doc-links.py`):

  E12  A page other than a README.md does not open with the three orientation bullets,
       **Covers**, **Not here** and **Assumes**, between its title and its first `## `.
  L1   A relative link resolves to no file, leaves the repository, or goes through
       `checkouts/`. A `#anchor` on it, or a bare `#anchor`, names no heading of the
       target. Anchors follow GitHub's rule (`slugify`).
  L2   A URL `https://github.com/vaelii/vaelii/blob/main/<path>#<anchor>` names a
       `<path>` that `checkouts/vaelii` does not hold, or an anchor that page lacks.
  E7   Archaeology: prose narrating the project's past ("was previously", "the old
       behaviour", "formerly"), review talk, an issue number told as an event, and
       `ruled`/`ruling` outside the logical sense. W7, the ambiguous "X used to Y",
       prints a warning and does not fail.
  E9   Futurology: prose naming work as forthcoming ("on the roadmap", "is the next
       step", "in development", a `## TODO`). An absence stated as a fact passes.
  E13  A ```clojure or ```edn block that is not a whole s-expression.
  W2   A backticked test name, `foo_test`, `foo_test/bar-baz` or a path to one, that no
       file or test definition under `checkouts/vaelii/test/` matches. W2 keeps the
       engine's code, and fails the check here: the README requires every cited test
       to exist at ENGINE_REV.

    python3 scripts/check-docs.py    # exit 0 clean, 1 on a finding, 2 with no engine
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.path.join(ROOT, "checkouts", "vaelii")
TEXT_DIRS = ("textbook", "courses")

FENCE_OPEN = re.compile(r"^\s*(```|~~~)\s*([A-Za-z0-9_+-]*)")
CODE_SPAN = re.compile(r"(`+)(.+?)\1")


def text_files():
    """Every .md under textbook/ and courses/, repo-relative and sorted."""
    out = []
    for top in TEXT_DIRS:
        for dirpath, dirs, names in os.walk(os.path.join(ROOT, top)):
            dirs.sort()
            out += [os.path.relpath(os.path.join(dirpath, n), ROOT)
                    for n in sorted(names) if n.endswith(".md")]
    return out


def read_lines(rel):
    return open(os.path.join(ROOT, rel), errors="replace").read().splitlines()


def split_fences(lines):
    """Returns (prose, blocks): prose as (line number, text) outside every fence, and
    blocks as (language, fence line, body). A fence closes only on its own marker."""
    prose, blocks, marker, lang, start, buf = [], [], None, None, None, []
    for i, line in enumerate(lines, 1):
        m = FENCE_OPEN.match(line)
        if marker is None:
            if m:
                marker, lang, start, buf = m.group(1), m.group(2).lower(), i, []
            else:
                prose.append((i, line))
        elif m and m.group(1) == marker and not line.strip()[len(marker):].strip():
            blocks.append((lang, start, "\n".join(buf)))
            marker = None
        else:
            buf.append(line)
    return prose, blocks


findings, warnings = [], []


def flag(code, rel, line, msg):
    (warnings if code.startswith("W") and code != "W2" else findings).append(
        (code, f"{rel}:{line}", msg))


# ── E12: the three orientation bullets ────────────────────────────────────────
ORIENTATION = ("- **Covers:**", "- **Not here:**", "- **Assumes:**")


def check_orientation(rel, lines):
    # a slide deck opens with its unit's title and a link to the unit (CONTRIBUTING.md)
    if os.path.basename(rel) == "README.md" or "/slides/" in rel.replace(os.sep, "/"):
        return
    head = []
    for line in lines[1:]:
        if line.startswith("## "):
            break
        head.append(line)
    # a bullet wraps across lines, so count the lines that start one
    opens = [ln for ln in head if ln.startswith("- **")][:3]
    missing = [want.strip("- *:") for want, got in zip(ORIENTATION, opens + ["", "", ""])
               if not got.startswith(want)]
    if missing:
        flag("E12", rel, 1, f"does not open with {', '.join(missing)} under its title")


# ── L1 and L2: links and anchors ──────────────────────────────────────────────
LINK = re.compile(r"\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
ENGINE_URL = re.compile(r"https://github\.com/vaelii/vaelii/(?:blob|tree)/main/"
                        r"([^\s)#>\]\"'`]+)(?:#([^\s)>\]\"'`]+))?")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
EXPLICIT_ANCHOR = re.compile(r"<a\s+(?:id|name)=\"([^\"]+)\"")
MD_LINK_TEXT = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
HTML_TAG = re.compile(r"<[^>]+>")


def slugify(heading):
    """GitHub's heading-to-anchor rule, applied to the rendered text of the heading.

    A link renders as its text and an HTML tag renders as nothing. The rule lowercases,
    drops each character that is not a word character, a space or a hyphen, and turns
    each space into one hyphen, so `A — B` gives `a--b`."""
    text = HTML_TAG.sub("", MD_LINK_TEXT.sub(r"\1", heading.strip()))
    return re.sub(r"[^\w\s-]", "", text).strip().lower().replace(" ", "-")


_anchors = {}


def anchors_of(path):
    """Every anchor the page at `path` offers: a slug per heading with GitHub's `-1`,
    `-2` suffixes on a repeat, plus each explicit `<a id>`. Fenced text is skipped."""
    if path not in _anchors:
        found, seen = set(), {}
        try:
            prose, _ = split_fences(open(path, errors="replace").read().splitlines())
        except OSError:
            prose = []
        for _, line in prose:
            found.update(EXPLICIT_ANCHOR.findall(line))
            m = HEADING.match(line)
            if m:
                slug = slugify(m.group(2))
                n = seen.get(slug, 0)
                seen[slug] = n + 1
                found.add(slug if n == 0 else f"{slug}-{n}")
        _anchors[path] = frozenset(found)
    return _anchors[path]


def check_engine_url(rel, ln, path, frag):
    target = os.path.join(ENGINE, path.rstrip("/"))
    if not os.path.exists(target):
        flag("L2", rel, ln, f"engine URL names `{path}`, which checkouts/vaelii does not hold")
    elif frag and path.endswith(".md") and frag not in anchors_of(target):
        flag("L2", rel, ln, f"engine URL `{path}#{frag}` names no heading in {path}")


def check_links(rel, prose):
    here = os.path.join(ROOT, rel)
    checkouts = os.path.join(ROOT, "checkouts") + os.sep
    for ln, line in prose:
        for m in ENGINE_URL.finditer(line):
            check_engine_url(rel, ln, m.group(1), m.group(2))
        bare = CODE_SPAN.sub(lambda m: " " * len(m.group(0)), line)
        for m in LINK.finditer(bare):
            target = m.group(1)
            if re.match(r"[a-z][a-z0-9+.-]*:", target):
                continue  # a URL; the engine's are read above
            frag = target.split("#", 1)[1] if "#" in target else ""
            path = target.split("#", 1)[0].split("?", 1)[0]
            if not path:
                if frag and frag not in anchors_of(here):
                    flag("L1", rel, ln, f"`#{frag}` names no heading in this page")
                continue
            resolved = os.path.normpath(os.path.join(os.path.dirname(here), path))
            if not resolved.startswith(ROOT + os.sep) or resolved.startswith(checkouts):
                flag("L1", rel, ln, f"`{path}` leaves the repository; link an engine page "
                     f"by its https://github.com/vaelii/vaelii/blob/main/ URL")
            elif not os.path.exists(resolved):
                flag("L1", rel, ln, f"`{path}` resolves to no file")
            elif frag and resolved.endswith(".md") and frag not in anchors_of(resolved):
                flag("L1", rel, ln, f"`{path}#{frag}` names no heading in {path}")


# ── E7 and W7: archaeology ────────────────────────────────────────────────────
# The patterns are the engine's. A banned name is assembled from halves, so this file
# does not hold the token it bans.
_BANNED_REPO = "vaelii-" + "shell"
ARCHAEOLOGY = re.compile(
    r"\b(there|it|which|that|this) used to\b"
    r"|\bwe used to\b"
    r"|\b(was|were) previously\b"
    r"|\bpreviously (wrong|broken|answerable|detected|named|called|stored|"
    r"written|done|built|required|the case)\b"
    r"|\bthe old (way|approach|code|version|behaviou?r|implementation|scheme"
    r"|form|rule|check|path|semantics)\b"
    r"|\bbefore (the|this|that) fix\b|\bprior to the fix\b"
    r"|\bthe point of the change\b"
    r"|\b(formerly|renamed from|was renamed|used to be called)\b"
    r"|\bhistorically\b|\bat one point\b"
    r"|\ban earlier (version|form|implementation|shape)\b"
    r"|\bthe earlier (code|version|form|rule|check|behaviou?r)\b"
    r"|\bsince (renamed|removed|deleted|dropped)\b"
    r"|\bno longer (a|an|the) (parameter|argument|var|function|namespace|field|key"
    r"|option)\b"
    r"|\b" + _BANNED_REPO + r"\b",
    re.I)
# Review talk: a reviewer named as the source of a constraint, a pointer into review
# notes, a pull request as the place a fact lives, and chat. Case-sensitive, so a
# capitalized word is a name.
REVIEW_TALK = re.compile(
    r"\b(?:" + "Ir" + "is" + r")\b"
    r"|\bdesign call\b"
    r"|\b[A-Z][a-z]+'s (?:request|specification|matrix|packet|example"
    r"|list|acceptance test)\b"
    r"|\bas [A-Z][a-z]+ (?:ruled|agreed|requested|asked|put it|specified)\b"
    r"|\bat [A-Z][a-z]+'s request\b"
    r"|\([A-Z][a-z]+, \d{4}-\d\d-\d\d\b"
    r"|\bdesign\.md\b|\[\d\d\] item \d"
    r"|\b(?:[Uu]n-?)?(?:punted|PUNTED)\b"
    r"|\b(?i:in the PR|the PR that|this PR|vocabulary-only PR)\b"
    r"|\bdo NOT delete\b"
    r"|\b(?:kinda|sorta|lol|tbh|fwiw|imho)\b")
# An issue or pull-request number told as an event.
ISSUE_EVENT = re.compile(
    r"(?i:#\d+ (?:then )?(?:closed|fixed|found|missed|landed|introduced|broke)\b"
    r"|\b(?:added|merged|landed|introduced|fixed|closed) (?:in |\()(?:vaelii/)?(?:vaelii)?#\d+"
    r"|\b(?:before|after|since|until) (?:vaelii/)?(?:vaelii)?#\d+\b)"
    r"|\bPR #\d+\b")
# `ruled` and `ruling` name who decided, except in the logical sense ("ruled out").
RULING = re.compile(r"(?i)\b(?:ruled|rulings?)\b(?!(?:\s+\w+)?\s+out\b)(?![-?])")
# "<word> used to <verb>" collides with "used to" meaning "employed to", so it warns.
AMBIGUOUS = re.compile(r"(?<!be )(?<!,)\b[a-z0-9`)\]*]+ used to [a-z]")


def check_archaeology(rel, lines):
    for i, line in enumerate(lines, 1):
        m = (ARCHAEOLOGY.search(line) or REVIEW_TALK.search(line)
             or ("#" in line and ISSUE_EVENT.search(line)))
        if not m:
            # the next line's first word joins, so a wrapped "ruled / out" reads whole
            nxt = lines[i].lstrip(" \t;#*\"/") if i < len(lines) else ""
            r = RULING.search(line.rstrip() + " " + nxt[:24])
            m = r if r and r.start() < len(line.rstrip()) else None
        if m:
            flag("E7", rel, i, f"`{m.group(0).strip()}`: archaeology; state what the "
                 f"engine does at ENGINE_REV")
        elif AMBIGUOUS.search(line):
            flag("W7", rel, i, f"`{AMBIGUOUS.search(line).group(0)}`: archaeology when "
                 f"`used to` means `did once`")


# ── E9: futurology ────────────────────────────────────────────────────────────
# The engine's patterns, plus "in development", which this repository's rule names.
FUTUROLOGY = re.compile(
    r"^#{2,}\s*TODO\b"
    r"|\bon the roadmap\b|\bthe roadmap (files|names|calls|has)\b|\broadmap\.md\b"
    r"|\bis the next step\b|\bthe natural next (step|variant)\b"
    r"|\bleft for a (future|someday|later)\b"
    r"|\ba future (pass|release|version|variant|revision)\b"
    r"|\bwe (plan|intend) to\b|\bis planned for\b"
    r"|\bcoming soon\b|\bfor now, until\b"
    r"|\bthe remaining (step|work|win)\b"
    r"|\bis a follow-on\b|\bseparate follow-ons?\b"
    r"|\bwould replace it (later|eventually)\b"
    r"|\bin development\b"
    r"|@todo\b",
    re.I)


def check_futurology(rel, lines):
    for i, line in enumerate(lines, 1):
        m = FUTUROLOGY.search(line)
        if m:
            flag("E9", rel, i, f"`{m.group(0).strip()}`: futurology; an absence is a "
                 f"fact and may be stated, a plan to remove it may not")


# ── E13: every s-expression block balances ────────────────────────────────────
def sexp_imbalance(src):
    """None when `src` balances, else a sentence saying how it does not. Comments,
    strings and `\\(` character literals carry brackets that close nothing."""
    close = {"(": ")", "[": "]", "{": "}"}
    stack, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c == "\\":
            i += 2
        elif c == ";":
            while i < n and src[i] != "\n":
                i += 1
        elif c == '"':
            i += 1
            while i < n:
                if src[i] == "\\":
                    i += 2
                    continue
                if src[i] == '"':
                    i += 1
                    break
                i += 1
        else:
            if c in close:
                stack.append(close[c])
            elif c in ")]}":
                if not stack:
                    return f"a stray `{c}` closes nothing"
                want = stack.pop()
                if want != c:
                    return f"a `{c}` closes what a `{want}` should"
            i += 1
    if stack:
        return f"{len(stack)} unclosed; the block needs `{''.join(reversed(stack))}`"
    return None


def check_blocks(rel, blocks):
    for lang, start, body in blocks:
        if lang in ("clojure", "edn") and body.strip():
            note = sexp_imbalance(body)
            if note:
                flag("E13", rel, start, f"the {lang} block does not read: {note}")


# ── W2: a cited test exists in the engine ─────────────────────────────────────
# A def form as the engine's check-doc-drift.py matches it, `tu/deftest-kb` included.
DEF_RE = (r"\((?:[a-z][\w.-]*/)?"
          r"def(?:n|n-|macro|multi|method|protocol|record|type|once|test-kb|test|routes)?"
          r'\s+(?:\^\{(?:[^{}"]|"(?:[^"\\]|\\.)*"|\{[^{}]*\})*\}\s+|\^\S+\s+)*')
TEST_CITE = re.compile(r"((?:test/[\w/]+/)?([a-z][a-z0-9_]*_test))(\.clj)?"
                       r"(?:/([\w*+!?<>=.'-]+))?")
_tests = None


def engine_tests():
    """Test file name -> the engine paths holding it, e.g. `curation_test` ->
    [`test/vaelii/curation_test.clj`]."""
    global _tests
    if _tests is None:
        _tests = {}
        for dirpath, _, names in os.walk(os.path.join(ENGINE, "test")):
            for n in names:
                if n.endswith(".clj"):
                    _tests.setdefault(n[:-4], []).append(
                        os.path.relpath(os.path.join(dirpath, n), ENGINE))
    return _tests


def check_test_names(rel, prose):
    for ln, line in prose:
        for span in CODE_SPAN.finditer(line):
            m = TEST_CITE.fullmatch(span.group(2).strip())
            if not m:
                continue
            path, name, _, var = m.groups()
            files = engine_tests().get(name, [])
            if "/" in path:
                files = [f for f in files if f == path + ".clj"]
            if not files:
                flag("W2", rel, ln, f"`{span.group(2)}`: checkouts/vaelii/test/ holds no "
                     f"{path}.clj")
                continue
            if var and not any(
                    re.search(DEF_RE + re.escape(var) + r"(?![\w*+!?<>=.'-])",
                              open(os.path.join(ENGINE, f), errors="replace").read())
                    for f in files):
                flag("W2", rel, ln, f"`{span.group(2)}`: {files[0]} defines no `{var}`")


def main():
    if not os.path.isdir(os.path.join(ENGINE, "docs")):
        print("check-docs: checkouts/vaelii is missing; link an engine checkout there "
              "(README.md)")
        return 2
    files = text_files()
    for rel in files:
        lines = read_lines(rel)
        prose, blocks = split_fences(lines)
        check_orientation(rel, lines)
        check_links(rel, prose)
        check_archaeology(rel, lines)
        check_futurology(rel, lines)
        check_blocks(rel, blocks)
        check_test_names(rel, prose)
    for code, where, msg in sorted(findings + warnings,
                                   key=lambda f: (f[1].split(":")[0], int(f[1].split(":")[1]))):
        print(f"{code} {where}: {msg}")
    counts = {}
    for code, _, _ in findings + warnings:
        counts[code] = counts.get(code, 0) + 1
    summary = ", ".join(f"{c} {counts[c]}" for c in sorted(counts)) or "no findings"
    print(f"check-docs: {len(files)} pages; {summary}"
          f"{' (W7 warns only)' if 'W7' in counts else ''}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
