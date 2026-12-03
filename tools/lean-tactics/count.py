#!/usr/bin/env python3
"""Write diagrams/src/lean-tactics.json: the tactic steps written in vp-vnp's Lean source, counted from its text.

    uv run python tools/lean-tactics/count.py PLUGIN            # write the three files
    uv run python tools/lean-tactics/count.py PLUGIN --check    # write nothing; exit 1 unless they are these bytes

PLUGIN is the folder plugins/proof-posters of a git checkout of scottcochran/riemann-diagrams at the commit
.github/workflows/posters.yml names as PROOF_POSTERS_COMMIT. The count is that plugin's: its
skills/reading-tactics/scripts/count-tactics.py reads every `.lean` file of the vp-vnp folder (VP_VNP, or ../vp-np)
at FM_COMMIT, and its docstring states the lexical rule and where the rule is wrong. No Lean is built and nothing is
elaborated: a count is of the words that open tactic steps in the text.

Three files are written, and the build reads all three (vp.read_tactics):

- diagrams/src/lean-tactics.json, the script's output byte for byte, pinned as LEAN_TACTICS_SHA256 in
  diagrams/src/vp.py: per file its hash and, for every declaration with a tactic block, the words that open its steps;
- diagrams/src/tactic-families.toml, a copy of the plugin's skills/reading-tactics/references/families.toml, the
  grouping the script sorted the words by, whose hash the output records;
- tools/lean-tactics/meta.json: the formal-math commit, the plugin's commit, the rule's number, and the hashes of the
  script, the families file and the output.

It stops unless the vp-vnp checkout is at FM_COMMIT with no `.lean` file changed or untracked, and the plugin's
checkout is at PROOF_POSTERS_COMMIT. Standard library only, Python 3.12+.
"""
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "diagrams" / "src"))
import vp  # noqa: E402

SCRIPT = "skills/reading-tactics/scripts/count-tactics.py"
FAMILIES = "skills/reading-tactics/references/families.toml"
OUT = ROOT / "diagrams" / "src" / "lean-tactics.json"
COPY = ROOT / "diagrams" / "src" / "tactic-families.toml"
META = ROOT / "tools" / "lean-tactics" / "meta.json"
ABOUT = ("The tactic steps written in vp-vnp's Lean source: the words that open them, counted from the text of every "
         ".lean file of the folder by the lexical rule of the proof-posters plugin's count-tactics.py and sorted by "
         "its families.toml. Written by tools/lean-tactics/count.py; the README beside it says how to rebuild it. No "
         "Lean was built and nothing was elaborated: a count is of words as written, not of what a tactic did.")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def stop(msg):
    sys.exit(f"ERROR count.py: {msg}")


def main(argv):
    check = "--check" in argv
    args = [a for a in argv if a != "--check"]
    if len(args) != 1:
        stop("usage: count.py PLUGIN [--check], PLUGIN the folder plugins/proof-posters of a riemann-diagrams checkout")
    plugin = pathlib.Path(args[0]).resolve()
    script, families = plugin / SCRIPT, plugin / FAMILIES
    if not script.is_file() or not families.is_file():
        stop(f"{plugin} holds no {SCRIPT} and {FAMILIES}: the plugin is older than 0.5.0, or this is not its folder")
    pin = re.search(r"PROOF_POSTERS_COMMIT: ([0-9a-f]{40})",
                    (ROOT / ".github" / "workflows" / "posters.yml").read_text(encoding="utf-8")).group(1)
    at = subprocess.run(["git", "-C", str(plugin), "rev-parse", "HEAD"], capture_output=True, text=True)
    if at.returncode or at.stdout.strip() != pin:
        stop(f"{plugin} is not a git checkout at PROOF_POSTERS_COMMIT = {pin} "
             f"(it is at {at.stdout.strip()[:12] or 'no commit'})")
    full = vp.git_rev(vp.VP, vp.FM_COMMIT, "formal-math")

    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "lean-tactics.json"
        run = subprocess.run([sys.executable, str(script), "--root", str(vp.VP.resolve()), "--out", str(out)],
                             capture_output=True, text=True)
        if run.returncode:
            stop(f"count-tactics.py failed: {(run.stdout + run.stderr).strip()}")
        data = out.read_bytes()
    about = json.loads(data)["about"]
    if about["commit"] != full or about["lean_files_differ_from_commit"]:
        stop(f"the count is of {about['commit']}, with a .lean file changed or untracked: "
             f"{about['lean_files_differ_from_commit']}; FM_COMMIT is {full}")
    fam = families.read_bytes()
    if about["families_sha256"] != sha(fam):
        stop("the count's families file is not the plugin's")
    meta = {"about": ABOUT, "fm_commit": full, "plugin": "scottcochran/riemann-diagrams", "plugin_commit": pin,
            "script": f"plugins/proof-posters/{SCRIPT}", "script_sha256": sha(script.read_bytes()),
            "rule": about["rule"], "families": f"plugins/proof-posters/{FAMILIES}",
            "families_sha256": about["families_sha256"], "families_copy": COPY.relative_to(ROOT).as_posix(),
            "output": OUT.relative_to(ROOT).as_posix(), "output_sha256": sha(data)}
    files = {OUT: data, COPY: fam, META: (json.dumps(meta, indent=1, ensure_ascii=False) + "\n").encode()}
    if check:
        bad = [p.relative_to(ROOT).as_posix() for p, b in files.items() if not p.is_file() or p.read_bytes() != b]
        if bad:
            stop(f"not the bytes the plugin gives at {pin[:10]} for formal-math {full[:10]}: {', '.join(bad)}")
        if sha(data) != vp.LEAN_TACTICS_SHA256:
            stop(f"LEAN_TACTICS_SHA256 is {vp.LEAN_TACTICS_SHA256}, the count hashes to {sha(data)}")
        print(f"count.py: {', '.join(p.relative_to(ROOT).as_posix() for p in files)} are the plugin's count at "
              f"{pin[:10]} of formal-math {full[:10]}; {run.stdout.strip()}")
        return
    for p, b in files.items():
        p.write_bytes(b)
    print(run.stdout.strip())
    print(f"count.py: wrote {OUT.relative_to(ROOT)} (sha256 {sha(data)}); set LEAN_TACTICS_SHA256 in "
          "diagrams/src/vp.py to it, regenerate, and fix what the posters' checks report")


if __name__ == "__main__":
    main(sys.argv[1:])
