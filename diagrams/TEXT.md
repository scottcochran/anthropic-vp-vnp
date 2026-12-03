# What on a poster is quoted, computed or its own

Every sentence on a poster is one of four kinds (proof-posters:recording-expectations, section 3), and F4 adds a
fifth, a transcription.

1. **Quoted.** Lean code in a panel, set in the code face, from the file the card's footer links to at the pinned
   commit. Words in italics on a card: the Lean files' own docstrings (R1), Table 1's "what is proved" (R2's
   cards). Words in quotation marks in a table: the paper's words as a docstring quotes them (F1), a file's module
   docstring (F2), Table 1's text (F1's section rows). The statement titles on F1 and R1 are the paper's own headers,
   read by `tools/paper-facts/extract.py`, with the paper's math italic letters made plain (𝑈𝑛 is written Un).
2. **Computed.** Counts, lists of statements, sections or files, and the uses: templates filled at build time from
   the sources. Each module records the same values as literals, and the build compares the two.
3. **Framing.** Titles, "How to read it", headings, legends, and the "Not checked here" notes. Among them, the one
   caveat every poster carries (`vp.NOT_BUILT`): nothing is built or elaborated, and a card says what a statement is,
   not that it is proved. F2's "Holds" lines are marked as the poster's own words. On F11 and F12 a family's name,
   and the sentence "The grouping says …" on each of F11's family cards, are not the posters' words and not Lean's:
   they are the proof-posters plugin's `families.toml`, copied as `src/tactic-families.toml`, and the cards say so.
4. **Interpretations**, in an amber card or in a key, worded from the data:
   - F2, "Paper is not only the top of the proof": computed from the imports and guarded by `UPWARD`.
   - R2's key, "Table 1": a section's statements may use another section's definitions only through Lean predicates
     (`Flat`, `Contracting`) or through declarations of the Nc library, and that use is not seen. This sentence says
     what the method cannot see. It is not a finding about any one cell, and the 8 cells it covers are guarded by
     `EXPECTED` and `BORNE`.
   - R3, "Appendix Q.3 against the walk": computed, and guarded by `OFF_ROUTE`, `Q3_OFF` and `ON_BY_SECOND`. Its
     last sentence, that a definition is off the route because the proofs use its Lean definition, says why the
     method finds no use of the theorem Table 3 gives a definition. It is not a reading of each proof.
   - R3's table, the column "Read as": this poster's reading of each quoted claim of Appendix Q as a check on the
     uses (`ROUTE_CLAIMS`). The build fails if a quoted phrase leaves the paper or a check stops holding.
   - F3, "the statements the paper leaves to the Lean are where the Lean is": computed from `WEIGHT`. Each note is
     placed by a recorded rule (`NOTES`): the statement whose header it follows, unless it stands in another
     section, when it is the first statement it names.

   - F5, "most directories belong to one section": computed from `MATRIX`, `REACHED` and `DIRS`. A directory's
     "home" is a computed label, the section that reaches most of its lines; it says where the code is used from,
     not what it is about.
   - F7, "the Lean writes its own word": computed from `IN_TEXT`. F8's "The most cited": computed from `CITED`.
   - F9's four cards: computed from `src/lean-uses.json`, `src/lean-modules.json` and the text reading, and guarded by
     `EXPORT_ONLY`, `OUTSIDE`, `TEXT_ONLY`, `KIND_DIFFERS`, `SECTIONS_ADDED`, `MODULES_COUNTS`, `READINGS_DIFFER`,
     `RULE_FALSE`, `RULE_MISSED` and `UNDER_DIFFERS`.
   - F11, band 6, "the 10 that are tactics" and "the 69 that are not": this repository's reading of each word no
     family holds, made by opening a line of the source for each on 2026-12-03 (`tools/lean-tactics/README.md`) and
     recorded as `LACKING` and `MISREAD`. The build checks that these are exactly the unclassified words with these
     steps, not that the sorting is right. The three kinds of misreading the card names are the kinds seen on the
     lines opened, not a classification of all 69. That `entries` is the project's own is read at build time
     (`QUOTED`).
   - F11, "Counted by eye": four declarations counted by hand on the same day. Nothing guards the sentence but the
     pin: a new count means counting again or dropping it.
   - F11, band 5, "Each restates a theorem that `Solution.lean` proves under the same name, and no file imports
     `Challenge`": computed, and guarded by `FINDINGS` and two comparisons beside it. "The check that counts is not
     this one" says what the poster does not check: the axioms.
   - F12, band 6: the declarations under a statement are the elaborated Lean's (`src/lean-uses.json`), and their
     steps are the text's. The sentence that a step under a statement need not be needed for it is a caveat on the
     method, guarded by nothing. F12's "What the join found" is computed, and guarded by `UNNAMED`, `NOT_NAMED` and
     `OUTSIDE`.
5. **A transcription.** F4's boxes and arrows (`BOXES`, `ARROWS`) are this repository's reading of Figure 1 as
   rendered (p. 5), since the PDF's text has the figure's words but not its arrows. The words in its boxes are this
   poster's short wording. What the build checks: that the transcription uses exactly the Lean names the figure
   prints, and that the PDF is the one it was read from (`PAPER_SHA256`). F4's interpretation card is computed
   from `VERDICTS`. The traces' "How to read it" sentences stand behind assertions in T1 and T2.

**The spacing of the quotations.** pypdf loses the spaces of a few lines of the PDF, so each quoted passage is
respaced from PyMuPDF's reading of the page, where a space stands wherever two characters are further apart than a
fifth of the font size (tools/paper-facts/README.md). The characters, spaces aside, must match pypdf's exactly, or
the passage is kept as pypdf reads it. In a formula the spacing is PyMuPDF's, not the printed one.

**Inferred relations.** Every use between statements a poster draws, and so every use between sections marked
"Lean", and the Lean under a statement on F3 and F5, is read from the elaborated Lean (`src/lean-uses.json`); only F9
draws the text reading, to compare. F1 and R2 record every use.

**Tactic steps.** F11 and F12 count words, not acts. A step is the word that opens it in the source text, found by
rule 2 of the plugin's `count-tactics.py`, whose docstring states the rule and where it is wrong; a tactic run
inside another, a macro's expansion and a proof written as a term are not counted. No number on either poster says
what a tactic did, how hard a proof is, or that it is correct.
