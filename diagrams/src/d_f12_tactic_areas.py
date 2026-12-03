"""F12 — Where the tactics are: the steps of vp-vnp's Lean source by library, directory, file and statement.

Reads src/lean-tactics.json (vp.read_tactics), the same count as F11: the words that open tactic steps in the text of
every `.lean` file of vp-vnp at FM_COMMIT, sorted into families. Laid out as the libraries with each one's mix of
families, the directories of Nc and Ov, the files with the most steps, how many steps a declaration's tactic block
has, the declarations with the most, the steps under each numbered statement (the declarations under it are those of
src/lean-uses.json, as on F3), and the count's declarations against the ones F10 lists. Nothing was elaborated. The
build fails if the steps of a library or a directory, the spread, the longest declarations, the steps under a
statement, or the declarations the two rules name differently differ from what is recorded here, in either
direction."""
import collections

import vp
from vp import anchor_of, code, compare, linked
from lib import Canvas
from tactics import FAMILY_ACCENT, MAIN, OTHER, bars, fmt, pct, stacked, swatches

ID, SLUG = "F12", "tactic-areas"

W = 3080
G = 48
S = 13.5

ORDER = ["Statement", "Challenge", "Solution", "Paper", "Nc", "NS1", "Ov"]
ACCENT = {"Statement": "violet", "Challenge": "grey", "Solution": "blue", "Paper": "teal", "Nc": "brown",
          "NS1": "amber", "Ov": "pink"}
# library, or directory as F10 groups the files (vp.dir_of; Nc-top for the files at the top of Nc) -> (files,
# declarations with a tactic block, steps)
GROUPS = {
    "Challenge": (1, 5, 5), "NS1": (29, 275, 4295), "Nc": (236, 2079, 27519), "Nc-top": (15, 109, 1405),
    "Nc.Acc": (8, 81, 1013), "Nc.CaseI": (6, 41, 453), "Nc.Cat": (7, 68, 611), "Nc.Cross": (9, 44, 380),
    "Nc.Cut": (12, 56, 894), "Nc.Dl": (22, 189, 3249), "Nc.End": (4, 16, 187), "Nc.Final": (1, 12, 141),
    "Nc.Flag": (16, 148, 1489), "Nc.G": (7, 71, 970), "Nc.Grp": (28, 250, 3582), "Nc.Hc": (3, 40, 605),
    "Nc.Plus": (2, 1, 2), "Nc.Price": (10, 62, 556), "Nc.Rate": (4, 18, 227), "Nc.Sort": (4, 45, 492),
    "Nc.Tape": (8, 60, 720), "Nc.Tow": (37, 346, 5385), "Nc.Tower": (11, 169, 1467), "Nc.Uni": (20, 247, 3582),
    "Nc.Vp": (2, 6, 109), "Ov": (11, 88, 700), "Ov.Core": (7, 68, 537), "Ov.Duality": (4, 20, 163),
    "Paper": (44, 509, 13118), "Solution": (1, 2, 10), "Statement": (1, 0, 0),
}
# The declarations with a tactic block by their steps: 1, 2 to 3, 4 to 7, and so on, the last 256 and more.
HISTOGRAM = [273, 551, 686, 633, 436, 270, 79, 27, 3]
# The five declarations with the most steps.
LONGEST = ["Paper.thm_onecut", "NS1.interp", "Paper.thm_cut_iterate", "Paper.thm_laws_over_field",
           "Paper.prop_pieces"]
# statement -> (steps of its own Lean theorems, declarations under them, of those with a tactic block, their steps)
STEPS_UNDER = {
    "Definition A.1": (8, 15, 4, 14), "Lemma A.2": (27, 99, 57, 525), "Lemma A.3": (58, 49, 23, 222),
    "Definition A.4": (7, 47, 20, 89), "Proposition A.5": (6, 74, 37, 434), "Theorem A.6": (49, 96, 52, 410),
    "Proposition A.7": (16, 104, 49, 402), "Proposition A.8": (37, 91, 50, 514), "Lemma B.1": (67, 24, 17, 288),
    "Proposition B.2": (27, 78, 49, 656), "Proposition B.3": (15, 121, 67, 758), "Theorem C.1": (26, 180, 106, 1229),
    "Lemma C.2": (14, 126, 71, 777), "Proposition C.3": (15, 59, 27, 329), "Lemma C.4": (77, 34, 27, 369),
    "Definition D.1": (4, 19, 1, 4), "Theorem D.2": (5, 191, 130, 1214), "Proposition E.1": (42, 33, 24, 374),
    "Corollary E.2": (4, 13, 7, 89), "Lemma E.3": (4, 28, 13, 181), "Lemma E.4": (26, 25, 16, 228),
    "Proposition E.5": (95, 148, 75, 770), "Theorem E.6": (65, 19, 1, 65), "Lemma E.7": (2, 78, 42, 419),
    "Lemma E.8": (11, 123, 71, 688), "Proposition E.9": (48, 90, 46, 445), "Proposition E.10": (11, 153, 79, 812),
    "Theorem E.11": (2, 17, 3, 125), "Lemma F.1": (58, 44, 32, 266), "Lemma F.2": (94, 44, 25, 435),
    "Lemma F.3": (18, 95, 58, 784), "Display (F.1)": (44, 79, 40, 386), "Lemma F.4": (162, 84, 48, 604),
    "Lemma F.5": (17, 67, 35, 502), "Theorem F.6": (30, 137, 79, 1260), "Definition G.1": (0, 2, 0, 0),
    "Theorem G.2": (19, 194, 96, 1135), "Proposition H.1": (19, 256, 165, 1480), "Theorem H.2": (48, 947, 593, 8589),
    "Proposition I.1": (34, 561, 349, 4743), "Lemma I.2": (8, 110, 65, 1054), "Definition J.1": (22, 33, 7, 67),
    "Proposition J.2": (251, 261, 121, 1707), "Theorem J.3": (367, 1076, 599, 8953),
    "Theorem J.4": (125, 160, 73, 1188), "Definition K.1": (5, 29, 3, 13), "Lemma K.2": (19, 222, 123, 1561),
    "Lemma K.3": (32, 199, 103, 1731), "Lemma K.4": (13, 152, 65, 1148), "Proposition K.5": (186, 184, 59, 994),
    "Theorem K.6": (46, 186, 70, 1061), "Theorem K.7": (2, 50, 14, 236), "Theorem L.1": (42, 22, 3, 72),
    "Theorem L.2": (36, 22, 3, 87), "Corollary L.3": (13, 30, 14, 204), "Lemma M.1": (13, 7, 5, 81),
    "Proposition M.2": (34, 63, 32, 543), "Theorem M.3": (26, 87, 38, 643), "Corollary M.4": (7, 49, 24, 316),
    "Definition N.1": (10, 4, 1, 10), "Lemma N.2": (30, 21, 17, 221), "Lemma N.3": (25, 79, 43, 448),
    "Proposition N.4": (93, 388, 201, 3429), "Theorem N.5": (30, 476, 268, 3694),
}
# The declarations with a tactic block that F10 does not list: instances with no name, as (file, line).
UNNAMED = [
    ("Nc/CaseI/Hub.lean", 38), ("Nc/Cut/Play.lean", 29), ("Nc/Cut/Play.lean", 40), ("Nc/Grp/SumSeg.lean", 54),
    ("Nc/Hc/Grid.lean", 70), ("Nc/Hc/Grid.lean", 72), ("Nc/Plus/Interface.lean", 18), ("Nc/Tape/Run.lean", 31),
    ("Nc/Tow/Flow.lean", 32), ("Nc/Tow/Flow.lean", 42), ("Nc/Tow/Net.lean", 229), ("Nc/Tower/Ring.lean", 22),
    ("Nc/Uni/Rules.lean", 24), ("Ov/Duality/Minimal.lean", 49),
]
# The declarations the count names by their line, their names opening with a Greek letter: (file, line, F10's name).
NOT_NAMED = [("Nc/Tow/Net.lean", 121, "Nc.Tow.π_ne"), ("Paper/Fan.lean", 283, "Paper.IsFan.γ_le")]
# The `.lean` files the count read that vp.load leaves out, and so F10.
OUTSIDE = ["scripts/PrintAxioms.lean"]
BUCKETS = [1, 2, 4, 8, 16, 32, 64, 128, 256]
FILES_N = 24
LONG_N = 24


def build():
    src = vp.load()
    tc = vp.read_tactics(src)
    t, mods, st = tc.totals, src.modules, src.statements
    reread = "src/lean-tactics.json (tools/lean-tactics/README.md) and the Lean files of vp-vnp at FM_COMMIT"
    steps, ntac = t["steps"], t["declarations_with_by"]
    mod_of = {d["file"]: m for m, d in mods.items()}
    compare("F12: the files the count read that F10 does not list", OUTSIDE,
            sorted(f for f in tc.files if f not in mod_of), reread)
    if any(tc.files[f] for f in OUTSIDE):
        raise ValueError(f"F12: {OUTSIDE} hold tactic steps; the poster says they hold none")

    def group_of(m):
        dd = vp.dir_of(m)
        return f"{dd}-top" if dd in ("Nc", "Ov") else dd

    tally = collections.defaultdict(lambda: {"files": 0, "blocks": 0, "steps": 0, "fams": collections.Counter()})
    for m, d in mods.items():
        for k in {d["library"], group_of(m)}:
            tally[k]["files"] += 1
    for d in tc.decls:
        m = mod_of[d["file"]]
        for k in {mods[m]["library"], group_of(m)}:
            tally[k]["blocks"] += 1
            tally[k]["steps"] += d["steps"]
            tally[k]["fams"].update(d["families"])
    compare("F12: files, declarations with a tactic block and steps per library and directory", GROUPS,
            {k: (v["files"], v["blocks"], v["steps"]) for k, v in sorted(tally.items())}, reread)
    hist = collections.Counter(max(b for b in BUCKETS if b <= d["steps"]) for d in tc.decls)
    compare("F12: the declarations with a tactic block, by their steps", HISTOGRAM, [hist[b] for b in BUCKETS], reread)

    def name_of(d):
        return d["decl"]["name"] if d["decl"] else d["name"]

    longest = sorted(tc.decls, key=lambda d: (-d["steps"], d["file"], d["line"]))
    compare("F12: the declarations with the most steps", LONGEST, [name_of(d) for d in longest[:len(LONGEST)]], reread)
    compare("F12: the declarations with a tactic block that F10 does not list", UNNAMED,
            [(d["file"], d["line"]) for d in tc.decls if d["decl"] is None], reread)
    if any(d["kind"] != "instance" or "@" not in d["name"] for d in tc.decls if d["decl"] is None):
        raise ValueError("F12: a declaration F10 does not list is not an instance with no name")
    compare("F12: the declarations the count names by their line", NOT_NAMED,
            [(d["file"], d["line"], d["decl"]["name"]) for d in tc.decls
             if d["decl"] and d["decl"]["name"] != d["name"]], reread)
    at = {(d["file"], d["line"]): d for d in tc.decls}

    def counted(name):
        d = src.decls[name]
        return at.get((d["file"], d["line"]))

    under = {}
    for k in sorted(st, key=vp.order_key):
        if not st[k]["decls"]:
            continue
        xs = [x for x in map(counted, sorted(src.lean_under[k])) if x]
        fams = collections.Counter()
        for x in xs:
            fams.update(x["families"])
        under[k] = {"own": sum(x["steps"] for x in map(counted, st[k]["decls"]) if x), "decls": len(src.lean_under[k]),
                    "blocks": len(xs), "steps": sum(x["steps"] for x in xs), "fams": fams}
    compare("F12: the steps under each statement's Lean", STEPS_UNDER,
            {k: (v["own"], v["decls"], v["blocks"], v["steps"]) for k, v in under.items()},
            reread + ", and src/lean-uses.json (under)")
    compare("F12: the families and their colours", sorted(set(MAIN + OTHER) - {"unclassified"}), sorted(tc.table),
            "src/tactic-families.toml")
    reached = set().union(*(src.lean_under[k] for k in under))
    reached_steps = sum(x["steps"] for x in map(counted, sorted(reached)) if x)
    whole = collections.Counter()
    for d in tc.decls:
        whole.update(d["families"])
    lead = max(ORDER, key=lambda k: tally[k]["steps"])
    ndecl = collections.Counter(d["module"].split(".")[0]
                                for d in list(src.decls.values()) + list(src.challenge.values()))

    def src_at(d):
        return linked(vp.lean_url(src.full, d["file"], d["line"]), code(name_of(d), 44))

    def tops(fams, n=3):
        total = sum(fams.values())
        return ", ".join(f"{f} {pct(v, total)}" for f, v in sorted(fams.items(), key=lambda kv: (-kv[1], kv[0]))[:n])

    c = Canvas(ID, "Where the tactics are: the steps of vp-vnp's Lean source by library, directory, file and "
               "statement, and how long its proofs run",
               f"{vp.poster('F11')} counts the tactic steps of vp-vnp's Lean source at formal-math {src.commit}, "
               f"{fmt(steps)} of them, by family and by word. This poster asks where they are: in which of the seven "
               f"libraries ({vp.poster('F2')}), which directories ({vp.poster('F5')}), which files "
               f"({vp.poster('F10')}), and under which numbered statements of the paper ({vp.poster('F1')}). "
               f"`{lead}` holds {pct(tally[lead]['steps'], steps)} of the steps. A **step** is a word that opens a "
               f"tactic, counted from the text; a **family** is the count's grouping ({vp.poster('F11')} has both in "
               "full).", W,
               sources=f"anthropics/formal-math {src.commit}, vp-vnp/**/*.lean; src/lean-tactics.json, counted from "
               f"them by rule {tc.about['rule']} of count-tactics.py in the proof-posters plugin at "
               f"{tc.meta['plugin_commit'][:10]}, and sorted by its families.toml (sha256 "
               f"{tc.about['families_sha256'][:12]}…); src/lean-uses.json (the declarations under each statement); "
               "paper.pdf (Table 3). Every count is of words in the text, and every family is the count's own.",
               state=f"Drawn from formal-math {src.commit}")
    x0, x1, y = c.x0, c.x1, c.y
    ww = x1 - x0
    c.para(x0, y, ww, "**Nothing was elaborated and no Lean was built**: a long tactic block is a long text, not a "
           "hard proof. Which declarations lie under a statement is the one thing here not read from the text: it is "
           f"read from the export of the built Lean, as on {vp.poster('F3')}. " + vp.NOT_BUILT_LEAN, S + 0.5, "muted")
    y += 64

    # ---- band 1: reading the poster
    y += c.heading(x0, y, "1 · Reading the poster")
    key = [
        "**A file's steps** are counted under the library and the directory its path is in, which is where the text "
        "is and not which theorem uses it. Only band 6 reads a dependency.",
        "**A mix** is the steps of a library, a directory or a statement by family, drawn as one bar cut in ten: "
        "nine families in their colours, and the rest together in grey (" + ", ".join(OTHER) + "). Two bars of the "
        "same length compare shares, not amounts; the figure after a bar gives the amount.",
        "**Steps per declaration** counts the steps of one declaration's tactic blocks, nested ones included. A "
        "declaration with no `by` is not in the spread of band 4.",
        "**Every name opens what it names**: a library its card on " + vp.poster("F2") + ", a directory or a file its "
        "row on " + vp.poster("F10") + ", a statement its row on " + vp.poster("F1") + ", a declaration its line in "
        "formal-math at the pin.",
    ]
    half = next(b * 2 for i, b in enumerate(BUCKETS) if sum(HISTOGRAM[:i + 1]) * 2 >= ntac)
    nums = [
        f"**{fmt(steps)} steps** in {fmt(ntac)} declarations with a tactic block, in {fmt(t['files'])} files.",
        f"**{len(ORDER)} libraries**; {sum(1 for k in GROUPS if '.' in k or k.endswith('-top'))} directories of Nc "
        "and Ov, the files at the top of Nc among them (band 2).",
        f"**Half of the declarations** with a tactic block have fewer than {half} steps; the longest has "
        f"{fmt(longest[0]['steps'])} (bands 4 and 5).",
        f"**{fmt(len(reached))} declarations** lie under at least one numbered statement, of the "
        f"{fmt(len(src.decls))} outside `Challenge.lean`; they hold {fmt(reached_steps)} of the steps "
        f"({pct(reached_steps, steps)}) (band 6).",
    ]
    lw = ww * 0.58
    hk = max(c.card(0, 0, lw, "How to read the poster", key, draw=False, size=S),
             c.card(0, 0, ww - lw - G, "The folder in numbers", nums, draw=False, size=S))
    c.card(x0, y, lw, "How to read the poster", key, "grey", h=hk, size=S, tint=False)
    c.card(x0 + lw + G, y, ww - lw - G, "The folder in numbers", nums, "teal", h=hk, size=S, tint=False)
    y += hk + 50

    # ---- band 2: the libraries and the directories
    y += c.heading(x0, y, "2 · The libraries, and the directories of Nc and Ov")
    y += c.para(x0, y, ww, "Top: each library's files, declarations and steps, with the share of its steps in each "
                "of nine families. Bottom left: the directories, by steps, to scale. Bottom right: each one's mix of "
                "families, with the libraries' and the whole folder's for comparison.", S + 0.5, "muted") + 10
    fixed = 200 + 100 + 190 + 190 + 130 + 170 + 190
    fw = (ww - fixed) / len(MAIN)
    cols = [("Library", 200), ("Files", 100), ("Declarations, as F10 counts", 190), ("With a tactic block", 190),
            ("Steps", 130), ("Share of all steps", 170), ("Steps per declaration with a block", 190)]
    cols += [(f, fw) for f in MAIN]

    def lrow(name, v, decls):
        return [name, fmt(v["files"]), fmt(decls), fmt(v["blocks"]), fmt(v["steps"]), pct(v["steps"], steps),
                fmt(v["steps"] // v["blocks"]) if v["blocks"] else "none"] + \
               [pct(v["fams"].get(f, 0), v["steps"]) if v["steps"] else "" for f in MAIN]

    all_v = {"files": len(mods), "blocks": ntac, "steps": steps, "fams": whole}
    y += c.table(x0, y, cols, [lrow(vp.library(k, f"**{k}**"), tally[k], ndecl[k]) for k in ORDER]
                 + [lrow("**the seven libraries**", all_v, sum(ndecl.values()))], size=S) + 30
    dirs = sorted((k for k in GROUPS if "." in k or k.endswith("-top")), key=lambda k: (-tally[k]["steps"], k))

    def dlabel(k):
        dd = k.removesuffix("-top")
        return vp.to(vp.files_id(dd), code(dd) + (", the top" if k.endswith("-top") else ""))

    hw = (ww - G) / 2
    y += swatches(c, x0 + hw + G, y) + 12
    bars(c, x0, y, hw, [(dlabel(k), tally[k]["steps"], ACCENT[k.split(".")[0].removesuffix("-top")],
                         f"{fmt(tally[k]['steps'])} steps · {pct(tally[k]['steps'], steps)} · "
                         f"{fmt(tally[k]['files'])} files") for k in dirs], labelw=170, textw=330)
    mixes = [(dlabel(k), dict(tally[k]["fams"]), tops(tally[k]["fams"], 2)) for k in dirs]
    extra = [(vp.library(k, f"**{k}**"), dict(tally[k]["fams"]), tops(tally[k]["fams"], 2)) for k in ORDER
             if tally[k]["steps"]] + [("**the seven libraries**", dict(whole), tops(whole, 2))]
    stacked(c, x0 + hw + G, y, hw, mixes, labelw=190, textw=290)
    y += len(dirs) * 30 + 14
    y += stacked(c, x0 + hw + G, y, hw, extra, labelw=190, textw=290) + 50

    # ---- band 3: the files
    ranked = sorted(tc.files, key=lambda f: (-tc.files[f], f))
    y += c.heading(x0, y, f"3 · The {FILES_N} files with the most steps")
    y += c.para(x0, y, ww, f"They hold {pct(sum(tc.files[f] for f in ranked[:FILES_N]), steps)} of all steps. Of the "
                f"{len(mods)} files, {sum(1 for f in mod_of if not tc.files[f])} hold no step. The bar is the "
                "file's steps, to scale, in its library's colour (" + ", ".join(
                    f"{k} {ACCENT[k]}" for k in ORDER if tally[k]["steps"] and k != "Challenge") + "), both columns "
                "to the scale of the first file.", S + 0.5, "muted") + 10
    per = FILES_N // 2
    blocks_in = collections.Counter(d["file"] for d in tc.decls)
    for i in range(2):
        bars(c, x0 + i * (hw + G), y, hw,
             [(vp.to(f"mod-{mod_of[f]}", code(mod_of[f], 40)), tc.files[f], ACCENT[mods[mod_of[f]]["library"]],
               f"{fmt(tc.files[f])} steps · {fmt(blocks_in[f])} declarations with a block · "
               f"{fmt(mods[mod_of[f]]['lines'])} lines") for f in ranked[i * per:(i + 1) * per]],
             labelw=250, top=tc.files[ranked[0]], textw=480)
    y += per * 30 + 50

    # ---- band 4: the spread
    y += c.heading(x0, y, "4 · How many steps a tactic block runs to")
    y += c.para(x0, y, ww, f"The {fmt(ntac)} declarations with a tactic block, by their steps. Each bar is a range "
                "twice as wide as the one before.", S + 0.5, "muted") + 10
    hrows = []
    for i, b in enumerate(BUCKETS):
        label = f"{b} and more" if i == len(BUCKETS) - 1 else (str(b) if b == 1 else f"{b} to {b * 2 - 1}")
        hrows.append((f"**{label}{' step' if b == 1 else ' steps'}**", hist[b], "teal",
                      f"{fmt(hist[b])} declarations · {pct(hist[b], ntac)}"))
    y += bars(c, x0, y, ww * 0.62, hrows, labelw=190) + 50

    # ---- band 5: the longest
    y += c.heading(x0, y, f"5 · The {LONG_N} declarations with the most steps")
    y += c.para(x0, y, ww, "Each name opens the declaration in formal-math at the pin. The fourth column gives its "
                "three largest families; the last, the numbered statement Table 3 gives it to, where it gives it to "
                "one.", S + 0.5, "muted") + 10
    lrows = []
    for d in longest[:LONG_N]:
        keys = src.lean_of.get(name_of(d), [])
        lrows.append([src_at(d), vp.to(f"mod-{mod_of[d['file']]}", code(mod_of[d["file"]], 40)), fmt(d["steps"]),
                      tops(d["families"]), ", ".join(f"`{anchor_of(k)}` {k.split(' ')[0].lower()}" for k in keys)])
    lcols = [("Declaration", 760), ("File", 420), ("Steps", 110), ("Largest families", 760),
             ("The statement it is the Lean of", ww - 760 - 420 - 110 - 760)]
    y += c.table(x0, y, lcols, lrows, size=S) + 50

    # ---- band 6: the statements
    y += c.heading(x0, y, f"6 · The steps under each of the {len(under)} statements with a Lean theorem")
    y += c.para(x0, y, ww, "For each numbered statement: the steps of its own Lean theorems, the declarations of "
                "vp-vnp under them (the statement's own among them), how many of those have a tactic block, and "
                "their steps. The declarations under a statement are read from the export of the built Lean "
                f"(`src/lean-uses.json`), as on {vp.poster('F3')}; their steps are counted from the text. A "
                "declaration under two statements is counted under both, so the column does not add up to the "
                "folder's steps.", S + 0.5, "muted") + 10
    scols = [("Statement", 230), ("Its Lean theorems", 700), ("Their own steps", 170), ("Declarations under it", 210),
             ("With a tactic block", 190), ("Steps under it", 170), ("Of all steps", 150),
             ("Largest families under it", ww - 1820)]
    srows = []
    for k, v in under.items():
        leans = ", ".join(linked(vp.lean_url(src.full, src.decls[n]["file"], src.decls[n]["line"]),
                                 code(n.removeprefix("Paper."), 44)) for n in st[k]["decls"])
        srows.append([f"`{anchor_of(k)}` {k.split(' ')[0].lower()}", leans, fmt(v["own"]), fmt(v["decls"]),
                      fmt(v["blocks"]), fmt(v["steps"]), pct(v["steps"], steps), tops(v["fams"], 4) or "none"])
    y += c.table(x0, y, scols, srows, size=S) + 50

    # ---- band 7: the two rules
    y += c.heading(x0, y, "7 · The count's declarations against the ones F10 lists")
    y += c.para(x0, y, ww, "Two rules read the same text. " + vp.poster("F10") + " lists a declaration where a "
                "`theorem`, `def`, `structure` or the like begins a line and a name follows; the count names a "
                "declaration by the `namespace`s open around it. They are joined here by file and line.",
                S + 0.5, "muted") + 10
    joined = sum(1 for d in tc.decls if d["decl"])
    said = [
        f"**{fmt(t['declarations'])} declarations in {fmt(t['files'])} files** by the count's rule; "
        f"**{fmt(len(src.decls) + len(src.challenge))} in {len(mods)}** on {vp.poster('F10')}. The file only the "
        "count reads is " + ", ".join(f"`{f}`" for f in OUTSIDE) + ", which holds no declaration with a tactic block.",
        f"**{fmt(joined)} of the {fmt(ntac)} declarations with a tactic block** stand at the file and line of a "
        f"declaration {vp.poster('F10')} lists. The other {len(UNNAMED)} are instances with no name, which "
        f"{vp.poster('F10')} does not list; they hold "
        f"{fmt(sum(d['steps'] for d in tc.decls if d['decl'] is None))} steps.",
        f"**{len(NOT_NAMED)} declarations are named by their line** in the count, as `theorem@121`: their names open "
        "with a Greek letter, which the count's rule does not read as a name. Bands 5 and 6 give them the name "
        f"{vp.poster('F10')} gives.",
    ]
    sw = ww * 0.42
    sh = c.card(x0, y, sw, "What the join found", said, "grey", size=S, tint=False)
    rx = x0 + sw + G
    urows = [[linked(vp.lean_url(src.full, f, ln), f"`{f}` line {ln}"), "an instance with no name",
              fmt(at[(f, ln)]["steps"])] for f, ln in UNNAMED]
    urows += [[linked(vp.lean_url(src.full, f, ln), f"`{f}` line {ln}"), f"`{n}`, named `{at[(f, ln)]['name']}` by "
               "the count", fmt(at[(f, ln)]["steps"])] for f, ln, n in NOT_NAMED]
    uh = c.table(rx, y, [("Where", 520), ("What stands there", x1 - rx - 520 - 110), ("Steps", 110)], urows, size=S)
    y += max(sh, uh) + 40

    c.para(x0, y, ww, "**Not checked here.** What a tactic did, or that it ran: the count reads text. That a step "
           "under a statement is needed for it: a declaration is under a statement when the statement's Lean reaches "
           f"it, whatever part of its proof is used. The families and the rule's misreadings are as on "
           f"{vp.poster('F11')}: {fmt(t['unclassified'])} steps are under words no family holds, and band 2's "
           "shares leave them in “other”.", S + 1.5, "muted")
    return c

