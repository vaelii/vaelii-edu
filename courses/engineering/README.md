# Knowledge engineering with inference

This course takes a reader through the textbook in reading order and has the reader build
one theory of one domain across all its units: a lending library. Each unit assigns
chapters, adds to the theory the sentences those chapters decide, and shows in sessions
what the engine concludes from the theory so far. The chapters teach each practice and
each read. A unit applies them to the library and links back to the chapter for the
reasons.

## Aims

A reader who finishes the course can:

- take a domain and author a theory of it as a text file in a context of its own, which
  loads into the engine beside the shipped KB;
- show with sessions what the engine concludes from the theory, and pick the read that
  answers each question;
- run the audit sequence on the theory, and either fix each finding or record it with an
  acknowledgment and a reason;
- revise the theory as one previewed change whose consequences the change names.

## Prerequisites

A Clojure REPL with the engine on its classpath, and the textbook. The course assumes no
logic beyond what Part I of the textbook teaches. The companion course,
[The mathematics of the engine's reasoning](../reasoning/README.md), states the
mathematics behind the answers.

## The domain

The library lends copies of books from a branch in the town of Dover. Its members borrow,
its staff work there, a loan runs from a checkout to a return, and a loan returned late
costs a fine. Each part of the textbook poses one decision in the domain:

| Part | The library's decision |
|---|---|
| I | which library facts belong in a KB at all, and the read that answers each question |
| II | the shipped KB holds no `book`; "book" names a work and a copy, so it takes two senses |
| III | a work and a copy of it are two kinds of thing, each under its tightest parent |
| IV | which kinds a copy is separated from, the statuses as a cover, and a copy that is also a container |
| V | the collection a copy is in, a loan as an event, and the kind of loan of one copy as a function |
| VI | the theory's context and the branch's context, and the strength of each sentence |
| VIII | a default right to borrow with its exceptions; a suspended member who is also staff; the work every copy carries; a copy on loan as a fluent; a suspension from a count |
| IX | a second title for one work, a fine with its unit, a call number per year, and a loan's length |
| VII | the theory as one file, audited, described as a vocabulary change, then revised for a second call-number form |

The course reads Part VII last, after Part IX, because its audit and its revision need
the whole theory.

Two contexts hold the work. `CxLibrary` holds the theory: the library's types, relations,
functions and rules. Units 1 to 5 place it below CxWell and CxTra, and unit 6 keeps the
edge to CxTra alone. `CxDover` holds the branch's individuals and the facts about them. It
sits below CxLibrary, and from unit 6 below CxRealWorld as well. Each session restates
the sentences it needs, and every read is asked from the context the question is about.

## Units

1. [A KB and its answers](a-kb-and-its-answers.md): the first facts about the branch,
   which of them belong in the KB, and each read Asking the KB introduces.
2. [Minting terms](minting-terms.md): the search for `book`, the two senses it leads to,
   and the definitional block of each.
3. [Placing types](placing-types.md): the walk down to each sense's tightest parent, the
   siblings of a copy, and the copy statuses as anti-rigid types.
4. [Belief, separations and overlaps](belief-separations-and-overlaps.md): the edge that
   makes a miscatalogued e-book a clash, the separations of a copy, the statuses as a
   cover, and the book safe.
5. [Relations, events and functions](relations-events-functions.md): the collection a
   copy is in, the loan and its participants, and the permission to borrow one copy.
6. [Contexts and strength](contexts-and-strength.md): the theory's one edge, the branch
   below the real world, the signature restated known-true, the separation a film breaks,
   and a default for an unmarked copy.
7. [Rules, exceptions and dilemmas](rules-exceptions-dilemmas.md): the right to borrow and
   its exception, the permission per copy, a suspended staff member, the call number, and
   the branch's catalogue as a closed extent.
8. [Existence, change and counts](existence-change-and-counts.md): the work every copy
   carries, the generator the theory does not need, a copy on loan as a fluent, and a
   suspension from a count of copies kept past their due dates.
9. [Names, quantities and time](names-quantities-and-time.md): a second title for one
   work, a balance owed in a currency and a suspension from it, a call number in each
   year's slice, and a loan's length.
10. [The theory as one file](the-theory-as-one-file.md): the file and its load, the two
    integrity runs and each finding fixed or kept, the theory as a vocabulary change, and
    a second call-number form landed as one batch.

The whole theory is [library/CxLibrary.txt](library/CxLibrary.txt), in the format of the
shipped middle files.

Each unit's slides are under [slides/](slides/), in a deck with the unit's file name.

## How to work a unit

Each unit has five parts, read in order.

1. **Readings.** Read the chapters the unit names before the rest of it. The unit cites
   their principles by handle and does not restate their reasons.
2. **The project step.** Each sentence the unit adds to the theory comes with the
   practice or the handle that decides its form. Write the sentences into your own copy
   of the theory, in a `composed` block's form.
3. **The sessions.** Paste each session into a REPL with `vaelii.core` aliased `v` and
   `vaelii.starter` aliased `starter`, and compare each value with its `;=>` comment. The
   first load of the shipped KB takes a minute or more.
4. **Exercises.** A paper exercise asks for a modelling decision and its defence. A REPL
   exercise asks for a session.
5. **Answers.** The course publishes no answers to its exercises.

A session opens the shipped KB, writes the theory's sentences into CxLibrary and the
branch's facts into CxDover, and states each answer as the exact value its form returns.
A session never prints a handle: handles are allocated in assertion order, and the
answers name sentences by content. A session calls only the reads introduced by the
chapters its unit and the earlier units assign, as the reads index of the
[textbook's README](../../textbook/README.md#the-reads-by-chapter) lists them.
