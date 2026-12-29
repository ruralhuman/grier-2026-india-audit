import re
from pathlib import Path

readme = Path("README.md").read_text(encoding="utf-8")
cff = Path("CITATION.cff").read_text(encoding="utf-8")

title_m = re.search(r"^title:\s*(.+)$", cff, flags=re.M)
assert title_m, "Missing title in CITATION.cff"
print("[OK] CITATION.cff title:", title_m.group(1).strip())
assert "ruralhuman/grier-2026-india-audit" in readme and "ruralhuman/grier-2026-india-audit" in cff

path_rx = re.compile(r"/Volumes/|/Users/|/home/|4tbSuperDrive|v-dem-workspace|r3dhuman|kaal-bhairav", re.I)
doc_files = [Path("README.md")] + sorted(Path("docs").glob("*.md"))
leaks = []
for p in doc_files:
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if path_rx.search(line):
            leaks.append((str(p), i, line.strip()))
assert not leaks, f"Found local paths in docs: {leaks}"
print(f"[OK] Zero stray local paths across {len(doc_files)} markdown files.")

broken = []
for p in doc_files:
    text = p.read_text(encoding="utf-8")
    for target in re.findall(r"\[[^\]]*\]\(([^)#]+)\)", text):
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        resolved = (p.parent / target).resolve()
        if not resolved.exists():
            broken.append((str(p), target))
assert not broken, f"Broken relative links: {broken}"
print("[OK] All relative markdown/image links resolve on disk.")
