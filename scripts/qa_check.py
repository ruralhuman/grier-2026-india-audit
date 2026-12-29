#!/usr/bin/env python3
"""Pre-submission QA: CITATION.cff metadata, path-leak scan, relative links, and vector SVG paths."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
m_title = re.search(r'^title:\s*"([^"]+)"', cff, flags=re.M)
m_ver = re.search(r'^version:\s*"([^"]+)"', cff, flags=re.M)
assert m_title and m_ver, "Missing title or version in CITATION.cff"
print(f'[OK] CITATION.cff v{m_ver.group(1)}: "{m_title.group(1)}"')

md_files = [
    ROOT / "README.md",
    ROOT / "REPLICATION.md",
    ROOT / "docs/PLAIN_ENGLISH_EXPLAINER.md",
    ROOT / "docs/AUDIT_SUMMARY_TABLES.md",
    ROOT / "docs/GRIER_2026_FORENSIC_REAUDIT_COUNTERPAPER.md",
    ROOT / "archive/SOURCES.md",
]

leaks = []
broken = []
for md in md_files:
    if not md.exists():
        broken.append((str(md.relative_to(ROOT)), "MISSING_MD"))
        continue
    txt = md.read_text(encoding="utf-8")
    for pat in ("/Volumes/", "/Users/", "/home/"):
        if pat in txt:
            leaks.append((str(md.relative_to(ROOT)), pat))
    for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', txt):
        t = target.strip().split()[0]
        if t.startswith(("http://", "https://", "mailto:", "#")):
            continue
        t_clean = t.split("#", 1)[0]
        if not t_clean:
            continue
        if not (md.parent / t_clean).resolve().exists():
            broken.append((str(md.relative_to(ROOT)), t))

assert not leaks, f"Local path leaks detected: {leaks}"
print(f"[OK] Zero stray local paths across {len(md_files)} markdown files.")
assert not broken, f"Broken relative links: {broken}"
print(f"[OK] All relative markdown/image links resolve on disk across {len(md_files)} markdown files.")

svgs = sorted((ROOT / "figures").glob("*.svg"))
assert len(svgs) >= 7, f"Expected >= 6 SVGs in figures/, found {len(svgs)}"
bad_svgs = [s.name for s in svgs if "<path" not in s.read_text(encoding="utf-8")]
assert not bad_svgs, f"SVGs missing vector <path> glyphs: {bad_svgs}"
print(f"[OK] All {len(svgs)} SVGs verified with vector <path> elements.")
