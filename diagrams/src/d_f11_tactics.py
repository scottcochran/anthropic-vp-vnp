"""F11 — How the proof is written: the tactic steps of vp-vnp's Lean source, by family and by word.

Reads src/lean-tactics.json (vp.read_tactics), written by tools/lean-tactics/count.py from the text of every `.lean`
file of vp-vnp at FM_COMMIT with the proof-posters plugin's count-tactics.py: the words that open tactic steps, sorted
into the families of the plugin's families.toml (src/tactic-families.toml). Nothing was elaborated, so a count is of
words as written. Laid out as the families, each family's words, the words used most, the steps that close a goal
without a checked proof or ask the editor for one, and the words no family holds. The build fails if the totals, the
steps by family, the words used most, those findings, the words no family holds, or the sentences quoted from
vp-vnp's README differ from what is recorded here, in either direction."""
import collections

import vp
from vp import code, compare, linked
from lib import Canvas
from tactics import FAMILY_ACCENT, bars, fmt, pct

ID, SLUG = "F11", "tactics"

W = 3080
G = 48
S = 13.5
# The count's totals, as src/lean-tactics.json gives them.
TOTALS = {"files": 324, "declarations": 4656, "declarations_with_by": 2958, "steps": 45647, "classified": 45404,
          "unclassified": 243, "sorry_tokens": 5}
# The steps of each family, in the order drawn.
COUNTS = {"structure": 23679, "rewriting": 8713, "simp": 4921, "order": 3750, "algebra": 1356, "logic": 1123,
          "search": 810, "combinators": 630, "casts": 380, "analysis": 37, "trust": 5, "left-in": 0}
# The twelve words with the most steps, in order.
TOP = ["have", "rw", "simp", "exact", "refine", "omega", "obtain", "intro", "ring", "rfl", "by_cases", "rcases"]
# Every step of the families trust and left-in: (file, declaration, word).
FINDINGS = [
    ("Challenge.lean", "Solution.mainTheorem", "sorry"),
    ("Challenge.lean", "Solution.mainTheoremApprox", "sorry"),
    ("Challenge.lean", "Solution.separation", "sorry"),
    ("Challenge.lean", "Solution.separationClosure", "sorry"),
    ("Challenge.lean", "Solution.permanent_over_real", "sorry"),
]
# The words no family holds, read one by one in the source (TEXT.md). LACKING: tactics the grouping lacks, with
# their steps. MISREAD: names of fields, hypotheses, functions and terms that the rule reads as steps.
LACKING = {"push": 45, "entries": 16, "done": 11, "skip": 11, "beta_reduce": 7, "ext1": 5, "ac_rfl": 3, "choose!": 3,
           "congr!": 1, "replace": 1}
MISREAD = {
    "T": 24, "nR": 10, "mul'": 6, "right_inv": 6, "le_sum": 5, "fdWt": 4, "inv'": 3, "map_mul'": 3, "mul": 3,
    "none": 3, "C": 2, "G": 2, "S1": 2, "a": 2, "c": 2, "f": 2, "iso'": 2, "ix": 2, "oo": 2, "partyW": 2,
    "posVal": 2, "tabUpTo": 2, "y": 2, "z": 2, "Bt": 1, "E": 1, "Fin": 1, "L1": 1, "P": 1, "True": 1, "add": 1,
    "alvN": 1, "b": 1, "cap": 1, "card": 1, "causal'": 1, "causal''": 1, "cd": 1, "conn": 1, "d": 1, "digit": 1,
    "disj": 1, "eq_rpow_of_mul_mono": 1, "gen": 1, "hold": 1, "inferInstanceAs": 1, "j": 1, "lab": 1, "lab_inj": 1,
    "law": 1, "ldL": 1, "left_inv": 1, "len": 1, "load": 1, "min": 1, "mu": 1, "mul_comm": 1, "mul_le": 1,
    "mul_one": 1, "num": 1, "o": 1, "one_mul": 1, "q": 1, "sub": 1, "t": 1, "tab": 1, "transversal_zero": 1,
    "trieOf": 1, "w": 1,
}
# vp-vnp/README.md on Challenge.lean and the axioms, and the line of Paper/Identity.lean that makes `entries` a tactic.
QUOTED = {
    "README.md": "The build prints sorry warnings from Challenge.lean only, which states the theorems without proofs "
                 "for the fuller check. The last command should name no axiom other than propext, Classical.choice "
                 "and Quot.sound.",
    "Paper/Identity.lean": 'local macro "entries" : tactic =>',
}
TOP_N = 30


def build():
    src = vp.load()
    tc = vp.read_tactics(src)
    t = tc.totals
    reread = "src/lean-tactics.json (tools/lean-tactics/README.md) and the Lean files of vp-vnp at FM_COMMIT"
    compare("F11: the count's totals", TOTALS, t, reread)
    fams = {f: {w: tc.words[w] for w in e["tactics"] if w in tc.words} for f, e in tc.table.items()}
    counts = {f: sum(ws.values()) for f, ws in fams.items()}
    order = sorted(counts, key=lambda f: (-counts[f], f))
    compare("F11: the steps of each family", COUNTS, counts, reread)
    compare("F11: the families in the order drawn", list(COUNTS), order, reread)
    compare("F11: the families and their colours", sorted(set(FAMILY_ACCENT) - {"unclassified"}), sorted(tc.table),
            "src/tactic-families.toml")
    words = sorted(((w, f, n) for f, ws in fams.items() for w, n in ws.items()), key=lambda x: (-x[2], x[0]))
    compare("F11: the words with the most steps", TOP, [w for w, _, _ in words[:len(TOP)]], reread)
    found = [d for d in tc.decls for w in sorted(d["words"]) if tc.family.get(w) in ("trust", "left-in")]
    compare("F11: the trust and left-in steps", FINDINGS,
            [(d["file"], d["name"], w) for d in found for w in sorted(d["words"])
             if tc.family.get(w) in ("trust", "left-in")], reread)
    compare("F11: the words no family holds", dict(LACKING, **MISREAD), tc.unclassified, reread)
    readme = " ".join((vp.VP / "README.md").read_text(encoding="utf-8").split())
    compare("F11: vp-vnp/README.md on Challenge.lean and the axioms", True, QUOTED["README.md"] in readme,
            "README.md at FM_COMMIT")
    ident = (vp.VP / "Paper" / "Identity.lean").read_text(encoding="utf-8").split("\n")
    macro_at = [i + 1 for i, ln in enumerate(ident) if ln.startswith(QUOTED["Paper/Identity.lean"])]
    compare("F11: the lines of Paper/Identity.lean that make `entries` a tactic", 1, len(macro_at),
            "Paper/Identity.lean at FM_COMMIT")
    compare("F11: the files with an `entries` step", ["Paper/Identity.lean"],
            sorted({d["file"] for d in tc.decls if "entries" in d["words"]}), reread)
    # band 5 says each `sorry` restates a theorem Solution.lean proves, in a file nothing imports
    restated = sorted(n for n in src.challenge if n in src.decls and src.decls[n]["module"] == "Solution")
    compare("F11: Challenge.lean's theorems, each also proved in Solution.lean", sorted(d["name"] for d in found),
            restated, "Challenge.lean and Solution.lean at FM_COMMIT")
    compare("F11: the files that import Challenge", [],
            sorted(m for m, d in src.modules.items() if "Challenge" in d["imports"]), "the imports of vp-vnp")
    compare("F11: the token `sorry` and the `sorry` steps", t["sorry_tokens"], len(found), reread)
    steps, ntac = t["steps"], t["declarations_with_by"]
    decls_with = collections.Counter(w for d in tc.decls for w in d["words"])      # word -> declarations using it
    fam_decls = collections.Counter(f for d in tc.decls for f in d["families"])    # family -> declarations
    first = {}                                                                    # word -> the first declaration
    for d in tc.decls:
        for w in d["words"]:
            first.setdefault(w, d)

    def at(d):
        return linked(vp.lean_url(src.full, d["file"], d["line"]), code(d["decl"]["name"] if d["decl"] else d["name"]))

    c = Canvas(ID, "How the proof is written: the tactic steps of vp-vnp's Lean source, by family and by word",
               "A Lean proof is written as tactics and checked as a term. The term is what the kernel sees, and what "
               f"{vp.poster('F9')} reads the uses between statements from; the tactics are only in the source. This "
               f"poster reads them there: the {fmt(t['files'])} `.lean` files of vp-vnp at formal-math {src.commit} "
               f"hold {fmt(t['declarations'])} declarations by the count's rule, {fmt(ntac)} of them with a tactic "
               f"block, and {fmt(steps)} tactic steps. A **step** is the word that opens it, as written: `simp`, "
               "`rw`, `exact`. Each word is sorted into one of twelve **families**, which are the count's grouping "
               "and not Lean's.", W,
               sources=f"anthropics/formal-math {src.commit}, vp-vnp/**/*.lean and README.md; "
               f"src/lean-tactics.json, counted from them by rule {tc.about['rule']} of count-tactics.py in the "
               f"proof-posters plugin at {tc.meta['plugin_commit'][:10]}, and sorted by its families.toml (sha256 "
               f"{tc.about['families_sha256'][:12]}…). Every count is of words in the text, and every family is the "
               "count's own.", state=f"Drawn from formal-math {src.commit}")
    x0, x1, y = c.x0, c.x1, c.y
    ww = x1 - x0
    c.para(x0, y, ww, "**Nothing was elaborated and no Lean was built.** A count is of words in the text, by a "
           "lexical rule, and says how the proof is written, not what a tactic did or how hard a step is. The whole "
           "folder is counted, whether or not the five theorems use a declaration. " + vp.NOT_BUILT, S + 0.5, "muted")
    y += 64

    # ---- band 1: reading the poster
    y += c.heading(x0, y, "1 · Reading the poster")
    key = [
        "**A step** is counted where the text starts one: after `by`, on a new line at the column of its block, "
        "after `;`, `<;>` or a bullet, and after a combinator such as `try`. A line indented further continues the "
        "step above. So `nlinarith [h1, h2]` is one step whatever it searches, and `simp` is one step whether it "
        "closes one goal or forty.",
        "**Not counted**: a proof written as a term, with no `by`; a tactic run inside another (the `simp` that "
        "`field_simp` calls); what a macro expands to. **Miscounted**: a structure field written with arguments "
        "after a tactic block is read as a step, and so is a term continued at the column of its step; band 6 "
        "lists every such word. The docstring of `count-tactics.py` states the rule and each such case.",
        "**A family** groups words by the kind of move: `ring` and `field_simp` normalise an identity, `linarith` "
        "and `positivity` prove an inequality. The sentence under each family in band 3 is the grouping's own "
        "(`src/tactic-families.toml`, the plugin's file). Where a tactic comes from (Lean, Mathlib or this "
        "project) is not shown: the count does not read it.",
    ]
    by_eye = ["Solution.mainTheorem", "Nc.Price.le_coeff", "Nc.Price.isCompact_quarter"]
    nums = [
        f"**{fmt(t['declarations'])} declarations** in {fmt(t['files'])} files, by the count's rule; "
        f"**{fmt(ntac)}** ({pct(ntac, t['declarations'])}) have a tactic block. The others are definitions, "
        f"structures, and proofs written as terms. {vp.poster('F10')} lists {fmt(len(src.decls) + len(src.challenge))} "
        f"declarations in {len(src.modules)} files by another rule; {vp.poster('F12')} sets the two side by side.",
        f"**{fmt(steps)} steps**, {fmt(t['classified'])} in a family ({pct(t['classified'], steps)}); "
        f"{fmt(t['unclassified'])} under {len(tc.unclassified)} words that no family holds (band 6).",
        f"**{fmt(steps // ntac)} steps** to a declaration with a tactic block, on average, rounded down. "
        f"{vp.poster('F12')} gives the spread, and where in the folder the steps are.",
        "**Counted by eye**, when this poster was written, and found as the file has them: "
        + ", ".join(code(n) for n in by_eye) + ", and the instance at `Ov/Duality/Minimal.lean` line 49, where 3 of "
        "the 11 steps counted are fields. No declaration with more than 14 steps was counted by eye.",
    ]
    lw = ww * 0.58
    hk = max(c.card(0, 0, lw, "How to read the poster", key, draw=False, size=S),
             c.card(0, 0, ww - lw - G, "The source in numbers", nums, draw=False, size=S))
    c.card(x0, y, lw, "How to read the poster", key, "grey", h=hk, size=S, tint=False)
    c.card(x0 + lw + G, y, ww - lw - G, "The source in numbers", nums, "teal", h=hk, size=S, tint=False)
    y += hk + 50

    # ---- band 2: the families
    y += c.heading(x0, y, "2 · The twelve families")
    y += c.para(x0, y, ww, "Each family's steps, to scale, with its share of all steps and the share of the "
                f"declarations with a tactic block that hold at least one of its steps. The first three, {order[0]}, "
                f"{order[1]} and {order[2]}, hold {pct(sum(counts[f] for f in order[:3]), steps)} of the steps.",
                S + 0.5, "muted") + 10
    y += bars(c, x0, y, ww, [(f"**{f}**", counts[f], FAMILY_ACCENT[f],
                              f"{fmt(counts[f])} steps · {pct(counts[f], steps)} · in "
                              f"{pct(fam_decls[f], ntac)} of declarations") for f in order],
              labelw=190, rowh=32, textw=430) + 50

    # ---- band 3: each family's words
    y += c.heading(x0, y, "3 · Each family's words")
    y += c.para(x0, y, ww, "Every word of the family that the source uses, with its steps, and the family's words it "
                "never uses. The first sentence of each card is the grouping's description of the family.",
                S + 0.5, "muted") + 10
    cw = (ww - 3 * G) / 4
    for r in range(0, len(order), 4):
        row = order[r:r + 4]
        bodies = []
        for f in row:
            used = sorted(fams[f].items(), key=lambda kv: (-kv[1], kv[0]))
            unseen = [w for w in tc.table[f]["tactics"] if w not in fams[f]]
            body = [f"**The grouping says** it {tc.table[f]['say']}."]
            if used:
                body.append(" · ".join(f"`{w}` {fmt(n)}" for w, n in used))
            body.append(("**Never used:** " + ", ".join(f"`{w}`" for w in unseen)) if unseen
                        else "**Every word of the family is used.**")
            bodies.append(body)
        h = max(c.card(0, 0, cw, f"{f} · {fmt(counts[f])} steps", b, draw=False, size=S) for f, b in zip(row, bodies))
        for i, (f, b) in enumerate(zip(row, bodies)):
            acc = FAMILY_ACCENT[f] if FAMILY_ACCENT[f] != "faint" else "grey"
            c.card(x0 + i * (cw + G), y, cw, f"{f} · {fmt(counts[f])} steps", b, acc, h=h, size=S, tint=False)
        y += h + 28
    y += 22

    # ---- band 4: the words used most
    y += c.heading(x0, y, f"4 · The {TOP_N} words used most")
    y += c.para(x0, y, ww, f"They hold {pct(sum(n for _, _, n in words[:TOP_N]), steps)} of all steps; the source "
                f"uses {len(words)} of the grouping's {len(tc.family)} words. The bar is the word's steps, in its "
                "family's colour, both columns to the scale of the first word; the last figure is the share of "
                "declarations with a tactic block that use the word at least once.", S + 0.5, "muted") + 10
    half = TOP_N // 2
    hw = (ww - G) / 2
    for i in range(2):
        bars(c, x0 + i * (hw + G), y, hw,
             [(f"`{w}`", n, FAMILY_ACCENT[f], f"{fmt(n)} · {pct(n, steps)} · {f} · in {pct(decls_with[w], ntac)}")
              for w, f, n in words[i * half:(i + 1) * half]], labelw=150, top=words[0][2], textw=350)
    y += half * 30 + 50

    # ---- band 5: trust and left-in
    y += c.heading(x0, y, "5 · Steps that close a goal unchecked, and searches left in")
    y += c.para(x0, y, ww, "Two families are findings and not styles. **trust**: `sorry`, `admit` and `native_decide` "
                "close a goal without a proof the kernel checks. **left-in**: `exact?`, `simp?` and the like ask the "
                "editor for a proof, and are normally replaced by its answer.", S + 0.5, "muted") + 10
    trust = [d for d in found if any(tc.family.get(w) == "trust" for w in d["words"])]
    left = [d for d in found if any(tc.family.get(w) == "left-in" for w in d["words"])]
    tw = ww * 0.5
    frows = [{"cells": [", ".join(w for w in sorted(d["words"]) if tc.family.get(w) in ("trust", "left-in")), at(d),
                        linked(vp.lean_url(src.full, d["file"]), code(d["file"])), str(d["line"]),
                        linked(vp.lean_url(src.full, src.decls[d["name"]]["file"], src.decls[d["name"]]["line"]),
                               f"`Solution.lean` line {src.decls[d['name']]['line']}")], "accent": "amber"}
             for d in trust + left]
    fh = c.table(x0, y, [("Word", 100, {"mono": True}), ("Declaration", tw - 100 - 240 - 80 - 300), ("File", 240),
                         ("Line", 80), ("Proved at", 300)], frows, size=S)
    rx = x0 + tw + G
    said = [
        f"**{len(trust)} trust steps in one file**, `Challenge.lean`, every one a `sorry`. Each restates a theorem "
        "that `Solution.lean` proves under the same name, and no file imports `Challenge` (" + vp.poster("F2")
        + f"). The token `sorry` occurs {t['sorry_tokens']} times in the source: these steps.",
        "**vp-vnp's README says** “" + QUOTED["README.md"] + "”",
        ("**No left-in step.** Never used: " + ", ".join(f"`{w}`" for w in tc.table["left-in"]["tactics"]) + ". Nor "
         "`admit` or `native_decide`.") if not left else f"**{len(left)} left-in steps**, listed on the left.",
        "**The check that counts** is not this one. A word in the text is a hint; the axioms a theorem's term rests "
        "on are the fact. " + vp.poster("R1") + " gives the axioms `comparator.json` permits. That the five theorems "
        "rest on no other is the claim of formal-math's CI, which runs Comparator; it is not checked here, and the "
        "export " + vp.poster("F9") + " reads was not read for its axioms.",
    ]
    sh = c.card(rx, y, x1 - rx, "What was found", said, "amber", size=S, tint=False)
    y += max(fh, sh) + 50

    # ---- band 6: what no family holds, and the attributes
    y += c.heading(x0, y, "6 · What no family holds, and the attributes")
    y += c.para(x0, y, ww, f"The {len(tc.unclassified)} words that no family holds, with {fmt(t['unclassified'])} "
                "steps, each read in the source when this poster was written and sorted in two (this poster's "
                f"reading). Left: the {len(LACKING)} that are tactics the grouping lacks, {fmt(sum(LACKING.values()))} "
                f"steps. Middle: the {len(MISREAD)} that are not tactics, {fmt(sum(MISREAD.values()))} steps: names "
                "the rule reads as steps. Right: the attributes, counted where the text writes `@[…]` or "
                "`attribute […]`.", S + 0.5, "muted") + 10
    aw = 620
    mw = 1010
    kw = ww - aw - mw - 2 * G
    krows = []
    for w, n in LACKING.items():
        d = first[w]
        krows.append([w, fmt(n), fmt(decls_with[w]), at(d) + " in " + linked(vp.lean_url(src.full, d["file"]),
                                                                              code(d["file"]))])
    kh = c.table(x0, y, [("Tactic", 150, {"mono": True}), ("Steps", 90), ("Declarations", 130),
                         ("The first declaration with it", kw - 370)], krows, size=S)
    kh += 16
    kh += c.card(x0, y + kh, kw, "Read with care",
                 ["**One is this project's own tactic**, `entries`: `Paper/Identity.lean` line "
                  f"{macro_at[0]} defines it, by `{QUOTED['Paper/Identity.lean']}`, and that file alone uses it. "
                  "Where the other nine come from was not read.",
                  "**The names in the middle are of three kinds**, by the lines opened: a structure's field written "
                  "with arguments (`mul' g h z := by`), a term continued at the column of its step (`nR R ch …`), "
                  "and a term after a `match` arm's `=>` (`| none => Fin r`). They are left as the count gives them: "
                  f"{fmt(sum(MISREAD.values()))} of {fmt(steps)} steps, {pct(sum(MISREAD.values()), steps)}."],
                 "grey", size=S, tint=False)
    mx = x0 + kw + G
    names = list(MISREAD.items())
    per = (len(names) + 2) // 3
    cw3 = (mw - 2 * 16) / 3
    mh = 0
    for i in range(3):
        mh = max(mh, c.table(mx + i * (cw3 + 16), y, [("Word", cw3 - 90, {"mono": True}), ("Steps", 90)],
                             [[w, fmt(n)] for w, n in names[i * per:(i + 1) * per]], size=S))
    ax = mx + mw + G
    ah = c.table(ax, y, [("Attribute", aw - 200, {"mono": True}), ("Times written", 200)],
                 [[a, fmt(n)] for a, n in sorted(tc.attributes.items(), key=lambda kv: (-kv[1], kv[0]))], size=S)
    y += max(kh, mh, ah) + 40

    c.para(x0, y, ww, "**Not checked here.** What a tactic did, or that it ran: the count reads text. The families: "
           "they are the plugin's grouping, shown as given. Where a tactic comes from, but for `entries`. The "
           "`sorry` steps against the axioms of the built Lean. A count by eye of any declaration with more than 14 "
           "steps.", S + 1.5, "muted")
    return c
