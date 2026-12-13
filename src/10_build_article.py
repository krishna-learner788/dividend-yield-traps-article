"""
Step 10: assemble and compile the manuscript (Springer Nature sn-jnl class).
  article/main_src.tex + article/tables/*.tex  ->  article/build/manuscript.tex (single file, tables inlined)
  then pdflatex + bibtex + pdflatex x2.  Needs MiKTeX (or any TeX Live) on PATH.
  Finally refreshes article/Dividend_yield_traps_Springer_manuscript.pdf, article/submission/ (flat folder: one .tex,
  .bbl, .bib, class, style, figures) and article/Dividend_yield_traps_submission_source.zip, so none of them can go stale.
Run: python -I src/10_build_article.py
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "article"
BUILD = ART / "build"
import os
# pdflatex/bibtex are taken from PATH; on Windows the per-user MiKTeX folder is tried as a fallback.
_found = shutil.which("pdflatex")
TEXBIN = Path(_found).parent if _found else Path.home() / "AppData/Local/Programs/MiKTeX/miktex/bin/x64"
env = {**os.environ, "PATH": f"{TEXBIN}{os.pathsep}" + os.environ["PATH"]}
EXE = ".exe" if sys.platform == "win32" else ""

src = (ART / "main_src.tex").read_text(encoding="utf-8")
missing = []
def inline(m):
    f = ART / "tables" / f"{m.group(1)}.tex"
    if not f.exists():
        missing.append(m.group(1)); return m.group(0)
    return f.read_text(encoding="utf-8").rstrip()
out = re.sub(r"@@([A-Za-z0-9_]+)@@", inline, src)
if missing:
    sys.exit(f"missing tables: {missing}")
BUILD.mkdir(exist_ok=True)
(BUILD / "manuscript.tex").write_text(out, encoding="utf-8")
for f in (ART / "figures").glob("*.pdf"):
    shutil.copy(f, BUILD / f.name)
shutil.copy(ART / "references.bib", BUILD / "references.bib")
for f in (ART / "template").glob("sn-*"):          # Springer Nature class and bibliography style
    shutil.copy(f, BUILD / f.name)

def run(cmd):
    cmd = [str(TEXBIN / (cmd[0] + EXE))] + cmd[1:]
    r = subprocess.run(cmd, cwd=BUILD, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r

for step in (["pdflatex", "-interaction=nonstopmode", "manuscript.tex"], ["bibtex", "manuscript"],
             ["pdflatex", "-interaction=nonstopmode", "manuscript.tex"], ["pdflatex", "-interaction=nonstopmode", "manuscript.tex"]):
    r = run(step)
    print(step[0], "exit", r.returncode)
log = (BUILD / "manuscript.log").read_text(encoding="utf-8", errors="replace")
pages = re.findall(r"Output written on manuscript.pdf \((\d+) pages", log)
print("pages:", pages[-1] if pages else "NO PDF")
errs = re.findall(r"^! .*", log, flags=re.M)
print("errors:", errs[:10])
print("undefined refs/citations:", sorted(set(re.findall(r"(?:Citation|Reference) `([^']+)' .*undefined", log)))[:20])
print("overfull boxes:", len(re.findall(r"Overfull \\hbox", log)))

# ---- refresh the deliverables from this build
if pages and not errs:
    shutil.copy(BUILD / "manuscript.pdf", ART / "Dividend_yield_traps_Springer_manuscript.pdf")
    SUB = ART / "submission"
    shutil.rmtree(SUB, ignore_errors=True)
    SUB.mkdir()
    for name in ["manuscript.tex", "manuscript.bbl", "references.bib", "sn-jnl.cls", "sn-basic.bst"]:
        shutil.copy(BUILD / name, SUB / name)
    # figure files are renamed Fig1.pdf, Fig2.pdf, ... in order of appearance (Springer's naming), and the
    # \includegraphics calls in the submission copy are rewritten to match; the working files keep their names
    order = []
    for nm in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", out):
        if nm not in order:
            order.append(nm)
    sub_tex = (SUB / "manuscript.tex").read_text(encoding="utf-8")
    for i, nm in enumerate(order, 1):
        src_f = ART / "figures" / (nm if nm.endswith(".pdf") else nm + ".pdf")
        shutil.copy(src_f, SUB / f"Fig{i}.pdf")
        sub_tex = re.sub(r"(\\includegraphics(?:\[[^\]]*\])?\{)" + re.escape(nm) + r"\}", lambda m, i=i: m.group(1) + f"Fig{i}" + "}", sub_tex)
    (SUB / "manuscript.tex").write_text(sub_tex, encoding="utf-8")
    shutil.make_archive(str(ART / "Dividend_yield_traps_submission_source"), "zip", SUB)
    print("refreshed manuscript PDF, submission folder and zip")
