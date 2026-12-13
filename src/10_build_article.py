"""
Step 10: assemble and compile the manuscript (Springer Nature sn-jnl class).
  article/main_src.tex + article/tables/*.tex  ->  article/build/manuscript.tex (single file, tables inlined)
  then pdflatex + bibtex + pdflatex x2.  Needs MiKTeX (or any TeX Live) on PATH.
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
