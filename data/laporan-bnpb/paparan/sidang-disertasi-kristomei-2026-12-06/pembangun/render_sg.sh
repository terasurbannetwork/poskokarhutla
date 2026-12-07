#!/bin/bash
# bangun -> pdf (LibreOffice berprofil Roboto) -> png per slide + lembar kontak
S="C:/Users/USER/AppData/Local/Temp/claude/s/424744915949/scratchpad"
cd "$S/bangun"
PYTHONUTF8=1 /c/Python314/python.exe -W ignore sampul_gk.py "$S/bangun/sg.pptx" || exit 1
rm -f sg.pdf
"/c/Program Files/LibreOffice/program/soffice.exe" "-env:UserInstallation=file:///C:/Users/USER/AppData/Local/Temp/claude/s/424744915949/scratchpad/lo" --headless --convert-to pdf --outdir "$S/bangun" "$S/bangun/sg.pptx" >/dev/null 2>&1
PYTHONUTF8=1 /c/Python314/python.exe -W ignore - <<'EOF'
import fitz
S=r"C:/Users/USER/AppData/Local/Temp/claude/s/424744915949/scratchpad/bangun"
d=fitz.open(S+"/sg.pdf")
fonts=set()
for i,p in enumerate(d):
    p.get_pixmap(dpi=110).save(f"{S}/s{i+1}.png")
    for f in p.get_fonts(): fonts.add(f[3])
print(d.page_count, "halaman; font:", fonts)
EOF
