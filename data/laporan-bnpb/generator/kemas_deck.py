"""Kemas runtime deck.py (skill ppt-konsultan, folder bnpb) secukupnya untuk GitHub Actions, lalu unggah ke R2 privat.

Skill ppt-konsultan 2,9 GB dan tidak di git; Laporan Khusus Gempa otomatis (laporan-gempa.yml) tetap wajib lewat deck.py
(pemilik 31 Okt 2026), jadi Actions mengambil paket kecil ini dari R2 poskokarhutla-foto/mesin/deck-bnpb.tar.gz.
Isi paket ditentukan dari jejak berkas yang dibuka saat gempa_bot.py membangun satu laporan (1 Des 2026): seluruh scripts/
(tanpa *.bak*, __pycache__, .exe), font, templat, bank kalimat, dan berkas proyek-bnpb yang dibaca. Tanpa foto, peta, geo, proyek lain.

    python kemas_deck.py --keluar DIR            # bangun DIR/deck-bnpb.tar.gz saja
    python kemas_deck.py --keluar DIR --unggah   # lalu wrangler r2 object put (perlu login wrangler di mesin ini)

Ulangi --unggah tiap kali deck.py atau aset di atas berubah; workflow mencetak tanggal paket di log.
"""
import argparse, datetime as dt, json, os, subprocess, sys, tarfile

SKILL = os.environ.get('DECK_BNPB', os.path.expanduser('~/.claude/skills/ppt-konsultan/bnpb'))
KUNCI_R2 = 'poskokarhutla-foto/mesin/deck-bnpb.tar.gz'
BERKAS = ['assets/templat-bnpb.pptx', 'references/bank-kalimat.jsonl',
          'assets/proyek-bnpb/tema.json', 'assets/proyek-bnpb/pustaka.json', 'assets/proyek-bnpb/kredit.json',
          'assets/proyek-bnpb/data/angka.json', 'assets/proyek-bnpb/data/glosarium.json']
FOLDER = ['scripts', 'assets/fonts', 'assets/proyek-bnpb/logo', 'assets/proyek-bnpb/naskah']
BUANG = ('.bak', '__pycache__', '.exe', '.pyc', '.orig', '.cmd', '.cs')


def buang(nama):
    return any(b in nama for b in BUANG)


def daftar():
    isi = []
    for b in BERKAS:
        p = os.path.join(SKILL, b)
        if not os.path.isfile(p):
            sys.exit(f'berkas wajib hilang: {p}')
        isi.append(b)
    for f in FOLDER:
        akar = os.path.join(SKILL, f)
        if not os.path.isdir(akar):
            sys.exit(f'folder wajib hilang: {akar}')
        for d, sub, nama in os.walk(akar):
            sub[:] = [s for s in sub if not buang(s)]
            for n in nama:
                if not buang(n):
                    isi.append(os.path.relpath(os.path.join(d, n), SKILL).replace(os.sep, '/'))
    return sorted(set(isi))


def main():
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('--keluar', required=True)
    a.add_argument('--unggah', action='store_true')
    x = a.parse_args()
    os.makedirs(x.keluar, exist_ok=True)
    isi = daftar()
    tgz = os.path.join(x.keluar, 'deck-bnpb.tar.gz')
    with tarfile.open(tgz, 'w:gz') as t:
        for r in isi:
            t.add(os.path.join(SKILL, r), arcname='bnpb/' + r, recursive=False)
        info = json.dumps({'dikemas': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), 'berkas': len(isi)}).encode()
        ti = tarfile.TarInfo('bnpb/PAKET.json'); ti.size = len(info)
        import io
        t.addfile(ti, io.BytesIO(info))
    print(f'{len(isi)} berkas, {os.path.getsize(tgz) / 1e6:.1f} MB -> {tgz}')
    if x.unggah:
        w = 'npx.cmd' if os.name == 'nt' else 'npx'
        subprocess.run([w, '--yes', 'wrangler@4.42.0', 'r2', 'object', 'put', KUNCI_R2, '--file', tgz, '--remote',
                        '--content-type', 'application/gzip'], check=True)
        print('terunggah ke', KUNCI_R2)


if __name__ == '__main__':
    main()
