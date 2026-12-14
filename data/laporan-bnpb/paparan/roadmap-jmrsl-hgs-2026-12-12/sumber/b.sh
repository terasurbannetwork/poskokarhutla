#!/usr/bin/env bash
# Bangun ulang kedua file: 12 bulan (empat laporan) dan 6 bulan (dua laporan). Satu varian saja: bash b.sh 6
set -e
cd ~/.claude/skills/ppt-konsultan/bnpb; export PYTHONUTF8=1 PATH="$PWD/.venv/Scripts:$PATH" SOFFICE="/c/Program Files/LibreOffice/program/soffice.exe"
P=assets/proyek-jmrsl-121226
for V in ${1:-12 6}; do
  .venv/Scripts/python.exe $P/gambar/bangun_gambar.py $V && (cd $P/gambar && node gambar.mjs)
  .venv/Scripts/python.exe $P/spek/bangun_spek.py $V
  .venv/Scripts/python.exe scripts/deck.py $P/spek/jmrsl-121226.json "$P/keluaran/Roadmap Kerja Sama BNPB dengan JMRSL Universitas Chiba dan PT HGS ($V Bulan) 121226.pptx" --pdf --akar $P
done
