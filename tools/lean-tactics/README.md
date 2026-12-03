# The tactic steps of the source, counted from its text

`diagrams/src/lean-tactics.json` holds, for every `.lean` file of vp-vnp at `FM_COMMIT`, the file's hash and, for
every declaration with a tactic block, the words that open its tactic steps. F11 and F12 draw it. It is counted by
the proof-posters plugin's `count-tactics.py` (the skill reading-tactics, from plugin 0.5.0), not by this repository:
`count.py` here runs that script, checks what it read, and writes the pins.

No Lean is built and nothing is elaborated. A step is a word in the text, found by a lexical rule that the script's
docstring states, with the cases it misreads. The rule has a number, 2, recorded in the output and in `meta.json`.

## Rebuilding it

When `FM_COMMIT` moves, or `PROOF_POSTERS_COMMIT` moves to a plugin whose script, rule or families file changed:

```sh
git -C ../riemann-diagrams checkout <PROOF_POSTERS_COMMIT>      # the commit .github/workflows/posters.yml names
uv run python tools/lean-tactics/count.py ../riemann-diagrams/plugins/proof-posters
```

It takes under a second for the 324 files. It stops unless the vp-vnp checkout (`VP_VNP`, or `../vp-np`) is at
`FM_COMMIT` with no `.lean` file changed or untracked, and the plugin's folder is a git checkout at
`PROOF_POSTERS_COMMIT`. The plugin as Claude Code installs it is not a git checkout; the marketplace's clone
(`~/.claude/plugins/marketplaces/riemann-diagrams/plugins/proof-posters`) is, when it is at that commit.

It writes three files:

| File | What it is |
|---|---|
| `diagrams/src/lean-tactics.json` | the script's output, byte for byte; pinned as `LEAN_TACTICS_SHA256` in `diagrams/src/vp.py` |
| `diagrams/src/tactic-families.toml` | a copy of the plugin's `families.toml`, the grouping the words were sorted by; the output records its hash |
| `tools/lean-tactics/meta.json` | the formal-math commit, the plugin's commit, the rule's number, and the hashes of the script, the families file and the output |

Then set `LEAN_TACTICS_SHA256` to the hash it prints, regenerate, and fix what F11 and F12 report by recording what
the count now says. Read the words no family holds again (F11's `LACKING` and `MISREAD`): each was sorted by opening
a line of the source, and a new word has to be opened too.

## What checks it

- **The build** (`vp.read_tactics`): the output's hash is the pin; its commit is `FM_COMMIT`; its rule and families
  hash are `meta.json`'s; `tactic-families.toml` has that hash; every `.lean` file of the folder is a file the count
  read, with the hash the count recorded, and no other; the steps by family are the sums of the words; the
  declarations sum to the totals.
- **CI** (`posters.yml`): `count.py --check` runs the plugin's script again, at `PROOF_POSTERS_COMMIT`, on the source
  at `FM_COMMIT`, and fails unless the three files are the bytes it gives. So the committed count is not taken on
  trust, as the files read from a build of the Lean are (`tools/lean-uses/README.md`).

## What was read by hand, on 2026-12-03

- The 79 words no family holds: a line of the source was opened for each. 10 are tactics the families file lacks
  (`push`, `entries`, `done`, `skip`, `beta_reduce`, `ext1`, `ac_rfl`, `choose!`, `congr!`, `replace`; 103 steps),
  and 69 are names of fields, hypotheses, functions and terms that the rule reads as steps (140 steps). `entries` is
  vp-vnp's own, a `local macro` at `Paper/Identity.lean` line 246. The families file is used as the plugin ships
  it, so that these posters and riemann-diagrams' are sorted by one grouping; the 10 stay unclassified.
- Four declarations were counted by eye and found as the output has them: `Solution.mainTheorem` (5 steps),
  `Nc.Price.le_coeff` (14), `Nc.Price.isCompact_quarter` (12), and the instance at `Ov/Duality/Minimal.lean` line 49
  (11 counted, of which 3 are the fields `one_mul`, `mul_one` and `mul_comm`, misread as the docstring says).

Not checked: a count by eye of any declaration with more than 14 steps, the longest (`Paper.thm_onecut`, 367)
among them; where each tactic comes from, but for `entries`; the 5 `sorry` steps of `Challenge.lean` against the
axioms of the built Lean, which formal-math's CI checks with Comparator and these posters do not.
