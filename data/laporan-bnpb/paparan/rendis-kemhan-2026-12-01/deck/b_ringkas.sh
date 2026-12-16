# Deck ringkas per pulau: data Excel -> gambar -> PPTX. Pakai: REV="Revisi N" bash b_ringkas.sh
set -e
SINI="$(cd "$(dirname "$0")" && pwd)"; SK=~/.claude/skills/ppt-konsultan/bnpb; REV="${REV:-Revisi 9}"
export PYTHONUTF8=1 PATH="$SK/.venv/Scripts:$PATH" SOFFICE="/c/Program Files/LibreOffice/program/soffice.exe"
py -3.14 "$SINI/bangun_ringkas.py"
node "$SINI/gambar/render.mjs" ringkas.html
mkdir -p "$SINI/$REV"
cd "$SK" && .venv/Scripts/python.exe scripts/deck.py "$SINI/spek/ringkas.json" "$SINI/$REV/Distribusi Peralatan per Pulau 011226.pptx" --pdf --akar "$SINI" 2>&1 | tail -6
