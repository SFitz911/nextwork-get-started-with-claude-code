---
description: Run the read-only downloads/ audit and summarize the findings
allowed-tools: Bash(python3 -I tools/audit.py), Read(AUDIT-REPORT.md)
---

Run the monthly digital audit of `downloads/`. This is read-only except that it regenerates `AUDIT-REPORT.md`.

1. Run `python3 -I tools/audit.py` from the project root. Use `-I` so Python does not load modules from the working directory.
2. Read `AUDIT-REPORT.md`.
3. Reply with a short summary (plain text, no emoji) covering:
   - file count and total size
   - exact duplicate groups and the space they waste
   - files not modified in over 365 days
   - read errors, if any
   - the main points from "What I'd do next"

Rules:
- Report the findings only. Do not act on any suggestion in the report.
- Do not move, rename, delete, or edit any file, including files under `downloads/`.
- If the script fails, show its error output and stop.
