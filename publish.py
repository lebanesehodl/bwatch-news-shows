#!/usr/bin/env python3
"""Put the newest BW1 News show in this repository, as one commit that replaces the last.
  python3 publish.py FOLDER
FOLDER is where the studio ran: it holds editions.json and the new show in editions/.
Only editions listed in editions.json with both files here are kept. History never grows:
main always holds a single commit, and the push fails if someone else changed main meanwhile."""
import json, os, re, shutil, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
src = os.path.abspath(sys.argv[1])
git = lambda *a: subprocess.run(["git", "-C", here, *a], check=True, capture_output=True, text=True).stdout.strip()
KEEP = 21
os.makedirs(f"{here}/editions", exist_ok=True)

shows = json.load(open(f"{src}/editions.json", encoding="utf-8"))
kept, missing = [], []
for e in sorted(shows, key=lambda e: e["id"], reverse=True)[:KEEP]:
    assert re.fullmatch(r"\d{4}-\d\d-\d\d-\d{4}", e["id"]), e["id"]
    for x in ("json", "mp3"):
        f = f"editions/{e['id']}.{x}"
        if os.path.exists(f"{src}/{f}"):
            shutil.copyfile(f"{src}/{f}", f"{here}/{f}")
    ok = all(os.path.exists(f"{here}/editions/{e['id']}.{x}") for x in ("json", "mp3"))
    (kept if ok else missing).append(e)
assert kept and kept[0]["id"] == max(e["id"] for e in shows), "the newest show's files are missing"
names = {f"{e['id']}.{x}" for e in kept for x in ("json", "mp3")}
for f in os.listdir(f"{here}/editions"):
    if f not in names:
        os.remove(f"{here}/editions/{f}")
json.dump(kept, open(f"{here}/editions.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

old = git("ls-remote", "origin", "refs/heads/main").split("\t")[0]
if old:
    assert old == git("rev-parse", "HEAD"), "main changed since this clone: clone again and rerun"
git("add", "-A")
new = git("commit-tree", git("write-tree"), "-m", f"BW1 News through {kept[0]['id']}")
git("push", f"--force-with-lease=refs/heads/main:{old}", "origin", f"{new}:refs/heads/main")
git("reset", "--soft", new)
assert git("ls-remote", "origin", "refs/heads/main").split("\t")[0] == new
print("published", kept[0]["id"], "|", len(kept), "editions | commit", new[:7], "| skipped (no files here):", [e["id"] for e in missing])
