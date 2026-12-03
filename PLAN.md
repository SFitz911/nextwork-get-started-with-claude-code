# Plan: tidy `downloads/` into type-based subfolders

Status: **planning only.** Nothing has been moved or deleted. This file lives beside `downloads/`, not inside it, so the folder being tidied does not gain a new file.

## 1. Inventory (22 files, excluding the nested `.git/`)

| Type (by extension) | Count | Files |
|---|---|---|
| Documents | 12 | budget.xlsx, budget_old.xlsx, invoice_april.pdf, invoice_march.pdf, notes.txt, random_data.csv, readme_draft.md, resume_v2.docx, resume_v2 (1).docx, slides_intro.pptx, tax_2024.pdf, taxes_2024_final.pdf |
| Images | 5 | cat.gif, holiday_001.jpg, holiday_002.jpg, screenshot 2026-01-04.png, screenshot 2026-01-04 (copy).png |
| Video | 1 | lecture1.mp4 |
| Audio | 1 | podcast_ep12.mp3 |
| Archives | 2 | backup_2023.zip, setup_installer.zip |
| Misc | 1 | misc_thing (no extension) |
| **Total** | **22** | |

## 2. Exact duplicates (verified with SHA-256)

| Checksum (first 16 hex) | Identical files |
|---|---|
| `368d55a534cc0768` | tax_2024.pdf = taxes_2024_final.pdf |
| `d7ea217c423a1631` | resume_v2.docx = resume_v2 (1).docx |
| `b285a0944ac77d81` | screenshot 2026-01-04.png = screenshot 2026-01-04 (copy).png |

Three pairs, six files. Removing one copy from each pair would leave 19 files.

Name similarity was not used as evidence. Some near-matching names are not duplicates: `budget.xlsx` and `budget_old.xlsx` differ in content, and `invoice_march.pdf` and `invoice_april.pdf` differ too.

## 3. Not modified in over a year

Cutoff: modification time before 2025-12-03 (today is 2026-12-03). This uses mtime, the last content change, not atime.

| Last modified | File |
|---|---|
| 2024-06-16 | backup_2023.zip |
| 2025-01-02 | budget_old.xlsx |
| 2025-04-12 | tax_2024.pdf |
| 2025-04-12 | taxes_2024_final.pdf |
| 2025-07-01 | setup_installer.zip |
| 2025-10-29 | lecture1.mp4 |

Six files. Two of them (tax_2024.pdf and taxes_2024_final.pdf) are also duplicates.

## 4. Subfolder counts

Target folders are created inside `downloads/`: Documents, Images, Video, Audio, Archives, Misc.

**Option A: move all 22 files as-is**

| Subfolder | Files |
|---|---|
| Documents | 12 |
| Images | 5 |
| Video | 1 |
| Audio | 1 |
| Archives | 2 |
| Misc | 1 |
| **Total** | **22** |

**Option B: after removing the duplicate copies (recommended)**

| Subfolder | Files |
|---|---|
| Documents | 10 |
| Images | 4 |
| Video | 1 |
| Audio | 1 |
| Archives | 2 |
| Misc | 1 |
| **Total** | **19** |

## 5. Steps (to be run only after you approve)

1. **Decide on duplicates.** For each pair in section 2, choose which copy to keep. The plan does not pick for you, though the unsuffixed name is a reasonable default (`resume_v2.docx`, `screenshot 2026-01-04.png`). For tax files, `taxes_2024_final.pdf` may be the one to keep.
2. **Delete the chosen redundant copies.** This is the only destructive step. It needs explicit confirmation of the exact filenames. Do not delete the `.git/` directory.
3. **Create the six subfolders** inside `downloads/`.
4. **Move each remaining file** into its subfolder per the mapping in section 1.
5. **Verify:** re-run the SHA-256 check, confirm file counts match Option B (19), and confirm nothing is left in the top level other than the six folders and `.git/`.

Optional, only if you ask: move the six stale files from section 3 into an `Archive-old/` folder rather than leaving them in their type folder. This is not part of the default plan.

## 6. Caveats

- **File contents do not match their extensions.** Every file, including the `.jpg`, `.gif`, `.pdf`, `.mp4`, `.mp3`, `.zip`, and `.docx` files, is plain text. `file --mime-type` reports `text/plain` for all 22. Most contain only a few bytes, such as the file's own name repeated. Sorting is therefore based on extension, and the extensions may be wrong. If the files are real, this plan still holds; if they are placeholders, consider whether they need to be kept at all.
- **`downloads/` contains its own `.git/` directory** (branch `master`). Moving or deleting files will show up as changes in that repository. Confirm whether that repo should be kept and whether changes should be committed afterward. Nothing has been committed here.
- Files that are not in the listed 22 (the `.git/` internals) were excluded from all counts.
