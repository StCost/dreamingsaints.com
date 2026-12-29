"""Copy anchors.js (the section links) from this repo into the other studio repos, keeping each file's line endings.
   python tools/sync_anchors.py            copy the working copy
   python tools/sync_anchors.py <rev>      copy the file as of that commit
   Add --commit "message" to commit the change in each repo that changed (local only; push after the tests pass)."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
DEV = os.path.dirname(SITE)
COPIES = [r + "/anchors.js" for r in ("ball-aqua-site", "dishonored-together-site", "rising-bonevr-site", "total-overdose-together-site",
          "whomers-ate-my-lawn-site", "collapse-machine-site", "collapse-machine-2d-site", "most-wanted-together-site")] \
         + ["dreamingsaints-blog/theme/anchors.js"]

def main(argv):
    msg = None
    if "--commit" in argv:
        i = argv.index("--commit"); msg = argv[i + 1]; del argv[i:i + 2]
    if argv:
        src = subprocess.run(["git", "-C", SITE, "show", argv[0] + ":anchors.js"], capture_output=True, check=True).stdout.decode("utf-8")
    else:
        src = open(os.path.join(SITE, "anchors.js"), encoding="utf-8", newline="").read()
    src = src.replace("\r\n", "\n")
    for rel in COPIES:
        path = os.path.join(DEV, rel)
        if not os.path.exists(path):
            print("missing", rel); continue
        old = open(path, encoding="utf-8", newline="").read()
        eol = "\r\n" if "\r\n" in old else "\n"
        new = src.replace("\n", eol)
        if new == old:
            continue
        open(path, "w", encoding="utf-8", newline="").write(new)
        repo = os.path.join(DEV, rel.split("/")[0])
        print("updated", rel)
        if msg:
            path_in_repo = rel.split("/", 1)[1]
            subprocess.run(["git", "-C", repo, "add", "--", path_in_repo], check=True)
            subprocess.run(["git", "-C", repo, "commit", "-q", "-m", msg, "--", path_in_repo], check=True)   # only this file, never other staged work

if __name__ == "__main__":
    main(sys.argv[1:])
