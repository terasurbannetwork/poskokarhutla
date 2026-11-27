"""Laporan Khusus Gempa M5,5 Teluk Tomini (56 km timur laut Pulau Puah), 25 Nov 2026 19.08 WIB.

Gaya baku Nias 191126; mesin ../gempa_khusus.py. KONFIG disusun generator/gempa_bot.py dari BMKG (gempaterkini,
gempadirasakan, diakses 25 Nov 2026): MMI III di Luwuk (Banggai), Gorontalo, Bone Bolango, Boalemo, Gorontalo Utara, Pohuwato.
Laporan BPBD belum diterima saat laporan dibuat.

    python buat.py          # PPTX + PDF
    python buat.py --isi    # hanya slide isi
"""
import datetime as dt, os, sys

SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(SINI, '..'))
sys.path.insert(0, os.path.join(SINI, '..', '..', 'generator'))
isi = '--isi' in sys.argv
import gempa_bot   # noqa: E402

NAMA = 'Laporan Khusus Gempa M5,5 Teluk Tomini 251126'
c = gempa_bot.susun('puah', dt.date(2026, 11, 25), SINI, NAMA)
c['sini'] = os.path.join(SINI, 'Revisi 4')   # revisi 1: satu halaman; revisi 2: judul, tabel 3 baris, kesimpulan 30 hari; revisi 3: tanpa kotak Skala lengkap; revisi 4: deret MMI dihaluskan (pemilik 25-26 Nov 2026)
os.makedirs(c['sini'], exist_ok=True)
c['keluar'] = c['sini']
c['judul_dokumen'] = 'Laporan Khusus Gempa Bumi M5,5 Teluk Tomini'
# pemilik 25 Nov 2026: "jadiin satu halaman aja", lalu "MMI model beda, pisahin aja, jadi totalnya ada 3 baris" dan "di kolom
# kab/kota langsung aja tulis namanya". Baris digabung per kelas MMI model (semua dirasakan MMI III menurut BMKG, belum ada laporan
# BPBD); peta tetap memberi pil merah untuk tiap kab/kota.
RASA = 'Dirasakan menurut BMKG; belum ada laporan BPBD.'   # skala BMKG sudah di kolom MMI BMKG
c['lapor'] = [('Banggai', 'Banggai', 'III', 'Dirasakan di Luwuk menurut BMKG.'),
              ('Bone Bolango', 'Bone Bolango, Gorontalo', 'III', RASA, '92-105 km'),
              ('Boalemo', 'Boalemo, Gorontalo Utara, Pohuwato', 'III', RASA, '122-154 km')]
c['tabel_gabung'] = {'Bone Bolango', 'Gorontalo', 'Boalemo', 'Gorontalo Utara', 'Pohuwato'}
c['tinggi_baris'] = 25
c['dampak'] = {k: 'Belum dilaporkan' for k in ('Banggai', 'Bone Bolango', 'Boalemo')}   # satu baris teks: baris Banggai cukup satu baris
# pemilik 25 Nov 2026: "kenapa banggai doang?"; BMKG mencatat dirasakan juga di lima kab/kota Provinsi Gorontalo
c['judul'] = ('Gempa [M5,5] di Teluk Tomini mengguncang Banggai dan Gorontalo;', c['judul'][1])
# pemilik 25 Nov 2026: "jangan ada yg saling menyilang". Label urut kiri ke kanan sesuai titiknya; pil pusat gempa ke kiri supaya
# titik Banggai tidak tertutup.
c['pil_pusat'] = 'kiri'
c['kesimpulan_hari'] = 30   # pemilik 25 Nov 2026: "bagian ini tampilin 30 hari" (model diuji hanya sampai 7 hari)
c['pos'] = {'Pohuwato': (55, 145), 'Gorontalo Utara': (160, 128), 'Gorontalo': (290, 150), 'Boalemo': (150, 205),
            'Bone Bolango': (300, 200), 'Banggai': (95, 282), 'Tojo Una Una': (60, 340), 'Banggai Kepulauan': (270, 321)}

if __name__ == '__main__':
    if isi:
        sys.argv.append('--isi')
    import gempa_khusus
    gempa_khusus.bangun(c)
