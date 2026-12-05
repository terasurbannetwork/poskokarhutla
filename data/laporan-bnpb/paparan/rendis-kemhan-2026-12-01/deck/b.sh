# Bangun deck: data Excel -> gambar -> PPTX. Pakai: bash b.sh [Aceh "Sumatera Utara" ...]
set -e
SINI="$(cd "$(dirname "$0")" && pwd)"; SK=~/.claude/skills/ppt-konsultan/bnpb; REV="${REV:-Revisi 1}"
export PYTHONUTF8=1 PATH="$SK/.venv/Scripts:$PATH" SOFFICE="/c/Program Files/LibreOffice/program/soffice.exe"
py -3.14 "$SINI/bangun_deck.py" "$@"
node "$SINI/gambar/render.mjs"
mkdir -p "$SINI/$REV"
cd "$SK" && .venv/Scripts/python.exe scripts/deck.py "$SINI/spek/rendis.json" "$SINI/$REV/Distribusi Peralatan per Provinsi 011226.pptx" --pdf --akar "$SINI" 2>&1 | tail -30
