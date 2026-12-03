"""Re-check the result from scratch: rebuild the messy folder, replay MOVED.md, check nothing was lost, then run the audit tool on it."""
import hashlib, os, re, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); tmp = tempfile.mkdtemp()
subprocess.run([sys.executable, os.path.join(here, "make_mess.py"), os.path.join(tmp, "downloads")], check=True, capture_output=True)
dl = os.path.join(tmp, "downloads"); sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
before = {f: sha(os.path.join(dl, f)) for f in os.listdir(dl)}; assert len(before) == 22
moves = re.findall(r"^\| downloads/(.+?) \| downloads/(.+?) \|$", open(os.path.join(here, "MOVED.md")).read(), re.M)
assert len(moves) == 22, len(moves)
for a, b in moves:
    os.makedirs(os.path.dirname(os.path.join(dl, b)), exist_ok=True); os.rename(os.path.join(dl, a), os.path.join(dl, b))
after = {os.path.basename(os.path.join(r, f)): sha(os.path.join(r, f)) for r, _, fs in os.walk(dl) for f in fs}
assert after == before, "a file was lost or changed"
assert sorted(d for d in os.listdir(dl)) == ["Archives", "Audio", "Documents", "Images", "Misc", "Video"]
shutil.copytree(os.path.join(here, "tools"), os.path.join(tmp, "tools")); os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
r = subprocess.run([sys.executable, "-I", "tools/audit.py"], cwd=tmp, capture_output=True, text=True); assert r.returncode == 0, r.stderr
rep = open(os.path.join(tmp, "AUDIT-REPORT.md")).read()
assert "Files: 22" in rep and "Exact duplicate groups: 3" in rep and "(5.9 KB)" in rep.split("Not modified in over 365 days: ")[1][:20] or "Not modified in over 365 days: 6" in rep, rep[:600]
assert {f: sha(os.path.join(r_, f)) for r_, _, fs in os.walk(dl) for f in fs} == {f: h for f, h in after.items()}, "audit changed files"
claude = open(os.path.join(here, "CLAUDE.md")).read(); assert "_review" in claude and "plan" in claude.lower()
print("GET STARTED OK")
