#!/usr/bin/env python3
"""Monthly digital audit of downloads/.

Read-only with respect to downloads/: this script only opens files for reading
and lists directories. It never moves, renames, deletes, or writes anything
under downloads/. Its only output is AUDIT-REPORT.md in the project root.

Standard library only. Run with:  python3 -I tools/audit.py
"""

import datetime
import hashlib
import os
import sys
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TARGET = PROJECT_ROOT / "downloads"
REPORT = PROJECT_ROOT / "AUDIT-REPORT.md"

TOP_N = 10
STALE_DAYS = 365
HASH_CHUNK = 1024 * 1024
SKIP_DIRS = {".git"}  # repo metadata inside downloads/, not user files


def human(n):
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(n)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{int(size)} B"
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{n} B"


def md_text(s):
    """Make a string safe inside a markdown table cell or code span."""
    return s.replace("|", "\\|").replace("`", "'").replace("\n", " ")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:  # read-only
        for chunk in iter(lambda: f.read(HASH_CHUNK), b""):
            h.update(chunk)
    return h.hexdigest()


def scan(target):
    """Walk target without following symlinks. Returns (files, skipped, errors).

    files: list of dicts with rel, top, ext, size, mtime, path
    """
    files, skipped, errors = [], [], []
    for dirpath, dirnames, filenames in os.walk(target, onerror=lambda e: errors.append(str(e))):
        kept = []
        for d in dirnames:
            full = Path(dirpath) / d
            if d in SKIP_DIRS:
                skipped.append(str(full.relative_to(target)) + "/")
            elif full.is_symlink():
                skipped.append(str(full.relative_to(target)) + " (symlink)")
            else:
                kept.append(d)
        dirnames[:] = kept  # do not descend into skipped or symlinked dirs

        for name in filenames:
            full = Path(dirpath) / name
            rel = full.relative_to(target)
            try:
                if full.is_symlink():
                    skipped.append(str(rel) + " (symlink)")
                    continue
                st = full.stat()
            except OSError as e:
                errors.append(f"{rel}: {e}")
                continue
            ext = full.suffix.lower() if full.suffix else "(no extension)"
            top = rel.parts[0] if len(rel.parts) > 1 else "(top level)"
            files.append({
                "rel": str(rel),
                "top": top,
                "ext": ext,
                "size": st.st_size,
                "mtime": st.st_mtime,
                "path": full,
            })
    return files, skipped, errors


def find_duplicates(files, errors):
    """Exact duplicates: same size first, then SHA-256 for candidates only."""
    by_size = defaultdict(list)
    for f in files:
        if f["size"] > 0:
            by_size[f["size"]].append(f)

    by_hash = defaultdict(list)
    for size, group in by_size.items():
        if len(group) < 2:
            continue
        for f in group:
            try:
                f["sha256"] = sha256_of(f["path"])
            except OSError as e:
                errors.append(f"{f['rel']}: hash failed: {e}")
                continue
            by_hash[(size, f["sha256"])].append(f)

    groups = []
    for (size, digest), members in by_hash.items():
        if len(members) > 1:
            members.sort(key=lambda m: m["rel"])
            groups.append({
                "size": size,
                "sha256": digest,
                "members": [m["rel"] for m in members],
                "wasted": size * (len(members) - 1),
            })
    groups.sort(key=lambda g: g["wasted"], reverse=True)
    return groups


def build_report(files, skipped, errors, groups, now):
    total = sum(f["size"] for f in files)
    cutoff = now.timestamp() - STALE_DAYS * 86400
    stale = sorted(
        (f for f in files if f["mtime"] < cutoff),
        key=lambda f: f["mtime"],
    )
    biggest = sorted(files, key=lambda f: f["size"], reverse=True)[:TOP_N]
    wasted_total = sum(g["wasted"] for g in groups)

    by_top = defaultdict(lambda: [0, 0])
    by_ext = defaultdict(lambda: [0, 0])
    for f in files:
        by_top[f["top"]][0] += 1
        by_top[f["top"]][1] += f["size"]
        by_ext[f["ext"]][0] += 1
        by_ext[f["ext"]][1] += f["size"]

    out = []
    out.append("# Digital Audit: downloads/")
    out.append("")
    out.append(f"Generated: {now.strftime('%Y-%m-%d %H:%M')} (local time)  ")
    out.append(f"Scanned: `downloads/` (read-only; nothing was moved, renamed, or deleted)")
    out.append("")
    out.append("## Summary")
    out.append("")
    out.append(f"- Files: {len(files)}")
    out.append(f"- Total size: {human(total)} ({total:,} bytes)")
    out.append(f"- Exact duplicate groups: {len(groups)}")
    out.append(f"- Space wasted by duplicates: {human(wasted_total)} ({wasted_total:,} bytes)")
    out.append(f"- Not modified in over {STALE_DAYS} days: {len(stale)}")
    out.append(f"- Read errors: {len(errors)}")
    out.append("")

    out.append("## Storage by folder")
    out.append("")
    out.append("| Folder | Files | Size | Share |")
    out.append("|---|---:|---:|---:|")
    for top, (count, size) in sorted(by_top.items(), key=lambda kv: kv[1][1], reverse=True):
        share = (size / total * 100) if total else 0
        out.append(f"| `{md_text(top)}` | {count} | {human(size)} | {share:.1f}% |")
    out.append("")

    out.append("## Storage by file type")
    out.append("")
    out.append("| Extension | Files | Size | Share |")
    out.append("|---|---:|---:|---:|")
    for ext, (count, size) in sorted(by_ext.items(), key=lambda kv: kv[1][1], reverse=True):
        share = (size / total * 100) if total else 0
        out.append(f"| `{md_text(ext)}` | {count} | {human(size)} | {share:.1f}% |")
    out.append("")

    out.append(f"## Top {TOP_N} biggest files")
    out.append("")
    if biggest:
        out.append("| # | File | Size |")
        out.append("|---:|---|---:|")
        for i, f in enumerate(biggest, 1):
            out.append(f"| {i} | `{md_text(f['rel'])}` | {human(f['size'])} |")
    else:
        out.append("No files found.")
    out.append("")

    out.append("## Exact duplicates (SHA-256)")
    out.append("")
    if groups:
        out.append(f"{len(groups)} group(s) of identical files, wasting {human(wasted_total)} in total. "
                   "The first file in each group is listed first; the rest are the extra copies.")
        out.append("")
        for g in groups:
            out.append(f"- Each copy: {human(g['size'])}, wasted: {human(g['wasted'])}, "
                       f"sha256 `{g['sha256'][:16]}...`")
            for m in g["members"]:
                out.append(f"  - `{md_text(m)}`")
    else:
        out.append("No exact duplicates found.")
    out.append("")

    out.append(f"## Not modified in over {STALE_DAYS} days")
    out.append("")
    if stale:
        out.append("| File | Last modified | Size |")
        out.append("|---|---|---:|")
        for f in stale:
            mdate = datetime.datetime.fromtimestamp(f["mtime"]).strftime("%Y-%m-%d")
            out.append(f"| `{md_text(f['rel'])}` | {mdate} | {human(f['size'])} |")
    else:
        out.append("No files are older than the cutoff.")
    out.append("")

    out.append("## Skipped and errors")
    out.append("")
    if skipped:
        out.append("Skipped (not counted in the totals above):")
        for s in sorted(skipped):
            out.append(f"- `{md_text(s)}`")
    else:
        out.append("Nothing skipped.")
    out.append("")
    if errors:
        out.append("Read errors:")
        for e in errors:
            out.append(f"- {md_text(e)}")
    else:
        out.append("No read errors.")
    out.append("")

    out.append("## What I'd do next")
    out.append("")
    out.append("These are suggestions only. Nothing has been changed.")
    out.append("")
    suggestions = []
    if groups:
        suggestions.append(
            f"Review the {len(groups)} duplicate group(s). Keep one copy of each and move the extras "
            f"into a `_review/` folder so you can check them before anything is removed "
            f"(about {human(wasted_total)} would be freed)."
        )
    if stale:
        suggestions.append(
            f"Look over the {len(stale)} file(s) not modified in over {STALE_DAYS} days. "
            "Archive anything you still need and move the rest to `_review/`."
        )
    big_total = sum(f["size"] for f in biggest)
    if biggest and total and big_total / total > 0.5:
        suggestions.append(
            f"The top {TOP_N} files make up {big_total / total * 100:.0f}% of the total size. "
            "Check whether the largest ones (videos, archives, installers) can be stored elsewhere."
        )
    if any(e.endswith(".zip") or e.endswith(".tar") or e.endswith(".gz") for e in
           (f["ext"] for f in files)):
        suggestions.append(
            "Archives are present. Open a few to confirm they are still needed, and note that "
            "extracted contents should go in their own folder."
        )
    if errors:
        suggestions.append(f"Fix or check the {len(errors)} read error(s) listed above and re-run the audit.")
    if not suggestions:
        suggestions.append("Nothing stands out this month. No action suggested.")
    for i, s in enumerate(suggestions, 1):
        out.append(f"{i}. {s}")
    out.append("")
    return "\n".join(out)


def main():
    if not TARGET.is_dir():
        print(f"error: {TARGET} is not a directory", file=sys.stderr)
        return 1

    now = datetime.datetime.now()
    files, skipped, errors = scan(TARGET)
    groups = find_duplicates(files, errors)
    report = build_report(files, skipped, errors, groups, now)

    with open(REPORT, "w", encoding="utf-8") as f:
        f.write(report)

    total = sum(f["size"] for f in files)
    wasted = sum(g["wasted"] for g in groups)
    print(f"Scanned {len(files)} files, {human(total)} total.")
    print(f"Duplicate groups: {len(groups)}, wasted: {human(wasted)}.")
    print(f"Report written to {REPORT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
