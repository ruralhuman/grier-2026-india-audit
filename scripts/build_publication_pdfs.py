#!/usr/bin/env python3
"""Render publication-grade PDFs in the mutursprache institutional blue WeasyPrint house style."""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path

import markdown
import weasyprint

ROOT = Path(__file__).resolve().parent.parent
GITHUB_BLOB = "https://github.com/ruralhuman/grier-2026-india-audit/blob/main/"
GITHUB_REPO = "https://github.com/ruralhuman/grier-2026-india-audit"

LATEX_SYMBOLS = {
    r"\sum": "∑",
    r"\prod": "∏",
    r"\times": "×",
    r"\cdot": "·",
    r"\pm": "±",
    r"\neq": "≠",
    r"\ne": "≠",
    r"\le": "≤",
    r"\leq": "≤",
    r"\ge": "≥",
    r"\geq": "≥",
    r"\approx": "≈",
    r"\equiv": "≡",
    r"\in": "∈",
    r"\setminus": "∖",
    r"\to": "→",
    r"\rightarrow": "→",
    r"\leftarrow": "←",
    r"\infty": "∞",
    r"\alpha": "α",
    r"\beta": "β",
    r"\gamma": "γ",
    r"\delta": "δ",
    r"\Delta": "Δ",
    r"\epsilon": "ε",
    r"\varepsilon": "ε",
    r"\lambda": "λ",
    r"\mu": "μ",
    r"\omega": "ω",
    r"\Omega": "Ω",
    r"\sigma": "σ",
    r"\Sigma": "Σ",
    r"\tau": "τ",
    r"\arg\min": "arg min",
    r"\min": "min",
    r"\max": "max",
    r"\quad": "&emsp;",
    r"\qquad": "&emsp;&emsp;",
    r"\,": "&thinsp;",
    r"\;": " ",
    r"\|": "‖",
    r"\{": "{",
    r"\}": "}",
    r"\%": "%",
    r"\$": "$",
    r"\#": "#",
    r"\&": "&amp;",
}


def read_braced(s: str, idx: int) -> tuple[str, int]:
    depth = 0
    start = idx + 1
    i = idx
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            i += 2
            continue
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                return s[start:i], i + 1
        i += 1
    return s[start:], len(s)


def replace_fracs(s: str) -> str:
    while r"\frac{" in s:
        pos = s.find(r"\frac{")
        num, after_num = read_braced(s, pos + 5)
        if after_num < len(s) and s[after_num] == "{":
            den, after_den = read_braced(s, after_num)
            num_h = tex_to_html(num)
            den_h = tex_to_html(den)
            s = (
                s[:pos]
                + f'<span class="m-frac"><span class="m-num">{num_h}</span><span class="m-den">{den_h}</span></span>'
                + s[after_den:]
            )
        else:
            break
    return s


def repl_scripts(text: str) -> str:
    out: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in ("_", "^") and i + 1 < len(text):
            tag = "sub" if ch == "_" else "sup"
            if text[i + 1] == "{":
                inner, end = read_braced(text, i + 1)
                out.append(f"<{tag}>{repl_scripts(inner)}</{tag}>")
                i = end
                continue
            if re.match(r"[A-Za-z0-9*∗′']", text[i + 1]):
                val = "∗" if text[i + 1] == "*" else text[i + 1]
                out.append(f"<{tag}>{val}</{tag}>")
                i += 2
                continue
        out.append("∗" if ch == "*" else ch)
        i += 1
    return "".join(out)


def tex_to_html(expr: str) -> str:
    s = expr.strip()
    s = replace_fracs(s)

    def repl_accent(cmd: str, comb: str, text: str) -> str:
        pat = "\\" + cmd + "{"
        while pat in text:
            pos = text.find(pat)
            inner, end = read_braced(text, pos + len(pat) - 1)
            for k in sorted(LATEX_SYMBOLS, key=len, reverse=True):
                if k.startswith("\\") and inner.strip() == k:
                    inner = LATEX_SYMBOLS[k]
                    break
            text = text[:pos] + inner + comb + text[end:]
        return text

    s = repl_accent("hat", "\u0302", s)
    s = repl_accent("bar", "\u0304", s)
    s = repl_accent("tilde", "\u0303", s)

    bb_map = {"I": "𝕀", "R": "ℝ", "E": "𝔼", "N": "ℕ", "P": "ℙ"}
    s = re.sub(
        r"\\mathbb\{([A-Z])\}",
        lambda m: f'<span class="m-rm"><strong>{bb_map.get(m.group(1), m.group(1))}</strong></span>',
        s,
    )

    s = re.sub(r"\\text\{([^}]*)\}", r'<span class="m-rm">\1</span>', s)
    s = re.sub(r"\\mathrm\{([^}]*)\}", r'<span class="m-rm">\1</span>', s)
    s = re.sub(r"\\mathbf\{([^}]*)\}", r"<strong>\1</strong>", s)
    s = re.sub(r"\\operatorname\{([^}]*)\}", r'<span class="m-rm">\1</span>', s)

    s = re.sub(r"\\left([(\[|])", r"\1", s)
    s = re.sub(r"\\right([)\]|])", r"\1", s)

    for k in sorted(LATEX_SYMBOLS, key=len, reverse=True):
        s = s.replace(k, LATEX_SYMBOLS[k])

    s = repl_scripts(s)
    s = s.replace("_", "&#95;")
    return s


def fix_lists_captions_and_links(txt: str) -> str:
    lines = txt.splitlines()
    out: list[str] = []
    in_fence = False

    for line in lines:
        if line.strip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if in_fence:
            out.append(line)
            continue

        m_cap = re.match(r"^\*(Figure\s+\d+\s+[—–-].+)\*$", line.strip())
        if m_cap:
            cap_md = m_cap.group(1)
            cap_md = re.sub(
                r"\]\(\.\.?/(figures|scripts|outputs|docs|archive)/([^)]+)\)",
                rf"]({GITHUB_BLOB}\1/\2)",
                cap_md,
            )
            cap_html = markdown.markdown(cap_md, extensions=["smarty"]).strip()
            cap_html = re.sub(r"^<p>(.*)</p>$", r"\1", cap_html, flags=re.S)
            if out and out[-1].strip() != "":
                out.append("")
            out.append(f'<p class="fig-caption">{cap_html}</p>')
            out.append("")
            continue

        if not line.lstrip().startswith("!["):
            line = re.sub(
                r"(?<!!)\[([^\]]+)\]\(\.\.?/(figures|scripts|outputs|docs|archive)/([^)]+)\)",
                rf"[\1]({GITHUB_BLOB}\2/\3)",
                line,
            )

        is_list = bool(re.match(r"^\s*(?:[-*+]\s+|\d+\.\s+)", line))
        if is_list and out:
            prev = out[-1]
            prev_is_list = bool(re.match(r"^\s*(?:[-*+]\s+|\d+\.\s+)", prev))
            if prev.strip() != "" and not prev_is_list and not prev.lstrip().startswith(("#", "|", ">", "<")):
                out.append("")

        out.append(line)

    return "\n".join(out)


def preprocess_markdown(md_text: str, md_path: Path) -> str:
    if md_path.parent.name == "docs":
        md_text = md_text.replace("(./figures/", "(../figures/").replace("(./scripts/", "(../scripts/")

    txt = fix_lists_captions_and_links(md_text)

    # Protect fenced code blocks AND inline backtick spans before math parsing
    holds: list[str] = []

    def hold(m: re.Match) -> str:
        holds.append(m.group(0))
        return f"@@HOLD_{len(holds) - 1}@@"

    txt = re.sub(r"```.*?```", hold, txt, flags=re.S)
    txt = re.sub(r"`[^`\n]+`", hold, txt)

    # Display math $$...$$ as block-styled <span> so ordered lists never split
    def repl_display(m: re.Match) -> str:
        indent = m.group(1)
        return f'{indent}<span class="eq-box">{tex_to_html(m.group(2))}</span>'

    txt = re.sub(r"([ \t]*)\$\$(.+?)\$\$", repl_display, txt, flags=re.S)

    # Inline math $...$ (supports escaped \$ inside math while skipping prose currency pairs)
    def repl_inline(m: re.Match) -> str:
        inner = m.group(1)
        if inner.startswith(" ") or inner.endswith(" "):
            return m.group(0)
        if re.match(r"^\d", inner):
            stripped = re.sub(r"\\[A-Za-z]+(\{[^}]*\})?", "", inner)
            if re.search(r"(?<!\\)[A-Za-z]{3,}", stripped):
                return m.group(0)
        cleaned = re.sub(
            r"\\(?:text|mathrm|operatorname)\{[^}]*\}|\\(?:times|to|rightarrow|leftarrow|le|leq|ge|geq|approx|pm|cdot)",
            "",
            inner,
        )
        has_sym = bool(re.search(r"[A-Za-z]", cleaned))
        cls = "m-inline" if has_sym else "m-num-inline"
        return f'<span class="{cls}">{tex_to_html(inner)}</span>'

    txt = re.sub(r"(?<!\\)\$((?:\\\$|[^$\n]){1,180}?)(?<!\\)\$", repl_inline, txt)

    for i, block in enumerate(holds):
        txt = txt.replace(f"@@HOLD_{i}@@", block)
    return txt


def build_css(running_title: str, edition: str) -> str:
    safe_title = running_title.replace('"', '\\"')
    safe_ed = edition.replace('"', '\\"')
    return f"""
@page {{
  size: A4 portrait;
  margin: 18mm 16mm 20mm 16mm;
  @top-left {{
    content: "{safe_title}";
    font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
    font-size: 7.5pt;
    color: #64748B;
    border-bottom: 0.6pt solid #CBD5E1;
    padding-bottom: 4pt;
    margin-bottom: 6pt;
    width: 100%;
  }}
  @bottom-left {{
    content: "mutursprache.de (ISSN 3056-6541)  |  {safe_ed}";
    font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
    font-size: 7.5pt;
    color: #475569;
    border-top: 0.6pt solid #CBD5E1;
    padding-top: 4pt;
  }}
  @bottom-right {{
    content: "Page " counter(page) " of " counter(pages);
    font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
    font-size: 7.5pt;
    font-weight: 600;
    color: #002244;
    border-top: 0.6pt solid #CBD5E1;
    padding-top: 4pt;
  }}
}}

@page :first {{
  margin-top: 14mm;
  @top-left {{ content: none; border: none; }}
}}

body {{
  font-family: "Georgia", "DejaVu Serif", "Times New Roman", serif;
  font-size: 9.6pt;
  line-height: 1.48;
  color: #1E293B;
}}

.cover-banner {{
  background: linear-gradient(135deg, #002244 0%, #00539B 100%);
  color: #FFFFFF;
  padding: 18pt 20pt 16pt 20pt;
  border-radius: 5pt;
  border-left: 5pt solid #C83E37;
  margin-bottom: 14pt;
}}
.cover-kicker {{
  font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
  font-size: 7.6pt;
  letter-spacing: 1.1pt;
  text-transform: uppercase;
  color: #BAE6FD;
  font-weight: 700;
  margin-bottom: 6pt;
}}
.cover-title {{
  font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
  font-size: 16.5pt;
  line-height: 1.22;
  font-weight: 800;
  margin: 0 0 6pt 0;
  color: #FFFFFF;
}}
.cover-sub {{
  font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
  font-size: 9.2pt;
  line-height: 1.38;
  color: #E2E8F0;
  margin: 0 0 10pt 0;
}}
.cover-meta {{
  font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
  font-size: 7.8pt;
  color: #F1F5F9;
  border-top: 0.6pt solid rgba(255,255,255,0.28);
  padding-top: 7pt;
}}
.cover-meta a {{
  color: #BAE6FD;
  text-decoration: none;
}}

h1 {{
  font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
  font-size: 14.5pt;
  color: #002244;
  border-bottom: 1.5pt solid #00539B;
  padding-bottom: 4pt;
  margin-top: 16pt;
  margin-bottom: 8pt;
  page-break-after: avoid;
}}
h2 {{
  font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
  font-size: 12.2pt;
  color: #002244;
  border-bottom: 0.8pt solid #CBD5E1;
  padding-bottom: 3pt;
  margin-top: 15pt;
  margin-bottom: 7pt;
  page-break-after: avoid;
}}
h3 {{
  font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
  font-size: 10.4pt;
  color: #00539B;
  margin-top: 12pt;
  margin-bottom: 5pt;
  page-break-after: avoid;
}}
h4 {{
  font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
  font-size: 9.6pt;
  color: #1D6F8A;
  margin-top: 9pt;
  margin-bottom: 4pt;
  page-break-after: avoid;
}}

p {{
  margin: 0 0 7pt 0;
  text-align: justify;
  hyphens: auto;
}}
ul, ol {{
  margin: 4pt 0 8pt 0;
  padding-left: 16pt;
}}
li {{
  margin-bottom: 4.5pt;
  text-align: left;
}}

blockquote {{
  background: #F8FAFC;
  border-left: 3.2pt solid #00539B;
  border-top: 0.5pt solid #E2E8F0;
  border-right: 0.5pt solid #E2E8F0;
  border-bottom: 0.5pt solid #E2E8F0;
  padding: 7pt 10pt;
  margin: 9pt 0;
  border-radius: 0 3pt 3pt 0;
  font-size: 9.1pt;
  color: #0F172A;
  page-break-inside: avoid;
}}
blockquote p:last-child {{ margin-bottom: 0; }}

table {{
  width: 100%;
  border-collapse: collapse;
  margin: 9pt 0 11pt 0;
  font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
  font-size: 7.9pt;
  line-height: 1.32;
}}
thead {{
  display: table-header-group;
}}
tr {{
  page-break-inside: avoid;
}}
th {{
  background: #002244;
  color: #FFFFFF;
  font-weight: 700;
  text-align: left;
  padding: 5pt 5.5pt;
  border: 0.5pt solid #002244;
}}
td {{
  padding: 4.5pt 5.5pt;
  border-bottom: 0.5pt solid #CBD5E1;
  border-left: 0.4pt solid #E2E8F0;
  border-right: 0.4pt solid #E2E8F0;
  vertical-align: top;
}}
tbody tr:nth-child(even) {{
  background: #F8FAFC;
}}

img {{
  display: block;
  max-width: 100%;
  max-height: 88mm;
  width: auto;
  height: auto;
  margin: 7pt auto 3pt auto;
  border: 0.6pt solid #CBD5E1;
  border-radius: 3pt;
  page-break-inside: avoid;
}}
p:has(> img) {{
  text-align: center;
  page-break-inside: avoid;
  page-break-after: avoid;
  margin-bottom: 3pt;
}}
.fig-caption {{
  font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
  font-size: 7.8pt;
  font-style: italic;
  color: #475569;
  text-align: center;
  margin: 2pt 0 9pt 0;
  page-break-before: avoid;
}}

th code {{
  background: rgba(255,255,255,0.16);
  color: #FFFFFF;
}}
code {{
  font-family: "Menlo", "DejaVu Sans Mono", monospace;
  font-size: 8.1pt;
  background: #F1F5F9;
  color: #0F172A;
  padding: 1pt 3pt;
  border-radius: 2pt;
}}
pre {{
  background: #0F172A;
  color: #F8FAFC;
  padding: 8pt 10pt;
  border-radius: 3.5pt;
  overflow-x: hidden;
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 7.6pt;
  line-height: 1.38;
  margin: 8pt 0;
  page-break-inside: avoid;
}}
pre code {{
  background: transparent;
  color: #F8FAFC;
  padding: 0;
}}

.eq-box {{
  display: block;
  background: #F8FAFC;
  border-left: 2.5pt solid #1D6F8A;
  padding: 7pt 12pt;
  margin: 7pt 0;
  text-align: center;
  font-family: "Georgia", "DejaVu Serif", serif;
  font-style: italic;
  font-size: 9.8pt;
  color: #0F172A;
  page-break-inside: avoid;
}}
.m-inline {{
  font-family: "Georgia", "DejaVu Serif", serif;
  font-style: italic;
}}
.m-num-inline {{
  font-style: normal;
  font-variant-numeric: tabular-nums;
}}
.m-rm {{
  font-style: normal;
  font-family: "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
  font-size: 0.92em;
}}
.m-frac {{
  display: inline-block;
  vertical-align: middle;
  text-align: center;
  font-size: 0.9em;
  margin: 0 2pt;
}}
.m-num {{
  display: block;
  border-bottom: 0.6pt solid #0F172A;
  padding: 0 2pt;
}}
.m-den {{
  display: block;
  padding: 0 2pt;
}}

hr {{
  border: none;
  border-top: 0.8pt solid #CBD5E1;
  margin: 11pt 0;
}}
a {{
  color: #00539B;
  text-decoration: none;
}}
"""


def render_pdf(md_path: Path, out_pdf: Path, kicker: str, title: str, subtitle: str, edition: str) -> None:
    raw = md_path.read_text(encoding="utf-8")
    body_md = re.sub(r"^#\s+[^\n]+\n+", "", raw, count=1)
    processed = preprocess_markdown(body_md, md_path)

    body_html = markdown.markdown(
        processed,
        extensions=["tables", "fenced_code", "sane_lists", "smarty"],
    )

    # Sanity-check non-code HTML for zero leaked raw LaTeX tokens
    non_code = re.sub(r"<pre>.*?</pre>", "", body_html, flags=re.S)
    non_code = re.sub(r"<code>.*?</code>", "", non_code, flags=re.S)
    leaks = [
        tok
        for tok in (r"\text{", r"\%", r"\$", r"\frac{", r"\mathbb", r"\hat{", r"\tilde{", r"\setminus", "&lt;span")
        if tok in non_code
    ]
    assert not leaks, f"Raw LaTeX/HTML leak in {md_path.name}: {leaks}"

    banner = f"""
    <div class="cover-banner">
      <div class="cover-kicker">{html.escape(kicker)}</div>
      <div class="cover-title">{html.escape(title)}</div>
      <div class="cover-sub">{html.escape(subtitle)}</div>
      <div class="cover-meta">
        <strong>Author:</strong> Ajay Kumar (Independent Researcher, Münster, Germany) &nbsp;·&nbsp;
        <strong>Publication:</strong> mutursprache.de (ISSN 3056-6541) &nbsp;·&nbsp;
        <strong>Release:</strong> v1.2.1 (January 2, 2027) &nbsp;·&nbsp;
        <strong>License:</strong> CC BY-SA 4.0 &nbsp;·&nbsp;
        <strong>Archive:</strong> <a href="{GITHUB_REPO}">github.com/ruralhuman/grier-2026-india-audit</a>
      </div>
    </div>
    """

    full_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{html.escape(title)}</title>
  <style>{build_css(title, edition)}</style>
</head>
<body>
  {banner}
  {body_html}
</body>
</html>
"""
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    weasyprint.HTML(string=full_html, base_url=str(md_path.parent.resolve())).write_pdf(str(out_pdf))
    size_mb = out_pdf.stat().st_size / (1024 * 1024)
    print(f"[PDF READY] {out_pdf.relative_to(ROOT)} ({size_mb:.2f} MB) [0 LaTeX leaks]")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--counterpaper-md", type=Path, default=ROOT / "docs/GRIER_2026_FORENSIC_REAUDIT_COUNTERPAPER.md")
    ap.add_argument("--explainer-md", type=Path, default=ROOT / "docs/PLAIN_ENGLISH_EXPLAINER.md")
    ap.add_argument("--out-dir", type=Path, default=ROOT / "docs")
    args = ap.parse_args()

    if args.explainer_md.exists():
        render_pdf(
            args.explainer_md,
            args.out_dir / "Grier_2026_Plain_English_Explainer_mutursprache-v1.2.pdf",
            kicker="OPEN-SCIENCE ILLUSTRATED VISUAL GUIDE · RELEASE v1.2.1 · JANUARY 2027",
            title="Auditing Grier & Grier (2026): A Plain-English Illustrated Guide",
            subtitle="Seven forensic audit figures and seven editorial metaphors testing synthetic-control claims on India's growth and governance (1984–2025).",
            edition="Plain-English Illustrated Guide v1.2.1",
        )

    if args.counterpaper_md.exists():
        render_pdf(
            args.counterpaper_md,
            args.out_dir / "Grier_2026_Forensic_ReAudit_CounterPaper_mutursprache-v1.2.pdf",
            kicker="COMPARATIVE POLITICAL ECONOMY & ECONOMETRIC METHODS · OPEN-SCIENCE COUNTER-PAPER",
            title="Beyond Level-Anchored Synthetics and Uncalibrated Expert Silos",
            subtitle="A Forensic Methodological Re-Audit of Grier & Grier (2026) on India's Growth and Governance (1984–2025) — Including Non-Expert Illustrated Guide & Technical Appendix.",
            edition="Open-Science Counter-Paper v1.2.1",
        )


if __name__ == "__main__":
    main()
