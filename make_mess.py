"""Make a messy fake Downloads folder (no real files): mixed types, exact duplicates, and some very old files."""
import os, random, time, sys
random.seed(7); root = sys.argv[1] if len(sys.argv) > 1 else "downloads"; os.makedirs(root, exist_ok=True)
now = time.time(); DAY = 86400
names = [("invoice_march.pdf", 40), ("invoice_april.pdf", 30), ("resume_v2.docx", 200), ("resume_v2 (1).docx", 200), ("holiday_001.jpg", 90),
         ("holiday_002.jpg", 90), ("screenshot 2026-01-04.png", 330), ("screenshot 2026-01-04 (copy).png", 330), ("lecture1.mp4", 400), ("setup_installer.zip", 520),
         ("notes.txt", 5), ("budget.xlsx", 12), ("budget_old.xlsx", 700), ("podcast_ep12.mp3", 160), ("cat.gif", 45), ("readme_draft.md", 3),
         ("tax_2024.pdf", 600), ("taxes_2024_final.pdf", 600), ("slides_intro.pptx", 250), ("random_data.csv", 15), ("backup_2023.zip", 900), ("misc_thing", 60)]
prev = b""
for n, age in names:
    body = (n.split(".")[0].replace(" ", "_") + "\n").encode() * random.randint(3, 400 if n.endswith(("mp4", "zip", "mp3")) else 40)
    if "(copy)" in n or "(1)" in n or n == "taxes_2024_final.pdf": body = prev   # exact duplicate of the file listed just before it
    prev = body; p = os.path.join(root, n); open(p, "wb").write(body); t = now - age * DAY; os.utime(p, (t, t))
print(len(os.listdir(root)), "files in", root)
