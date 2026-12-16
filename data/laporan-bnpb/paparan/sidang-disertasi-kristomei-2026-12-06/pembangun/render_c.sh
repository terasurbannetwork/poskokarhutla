#!/bin/bash
# bangun -> pdf (LibreOffice berprofil Roboto) -> png per slide + lembar kontak
S="${SCRATCH:-$TEMP/claude/s/424744915949/scratchpad}"
cd "$S/bangun"
PYTHONUTF8=1 /c/Python314/python.exe -W ignore bangun_c.py "$S/bangun/hijau.pptx" || exit 1
rm -f hijau.pdf
"/c/Program Files/LibreOffice/program/soffice.exe" "-env:UserInstallation=file:///$(cygpath -m "$S")/lo" --headless --convert-to pdf --outdir "$S/bangun" "$S/bangun/hijau.pptx" >/dev/null 2>&1
PYTHONUTF8=1 /c/Python314/python.exe -W ignore - <<'EOF'
import fitz
import os, tempfile
S=os.path.join(os.environ.get("SCRATCH", os.path.join(tempfile.gettempdir(), "claude/s/424744915949/scratchpad")), "bangun")
d=fitz.open(S+"/hijau.pdf")
fonts=set()
for i,p in enumerate(d):
    p.get_pixmap(dpi=96).save(f"{S}/h{i+1}.png")
    for f in p.get_fonts(): fonts.add(f[3])
print(d.page_count, "halaman; font:", fonts)
EOF
