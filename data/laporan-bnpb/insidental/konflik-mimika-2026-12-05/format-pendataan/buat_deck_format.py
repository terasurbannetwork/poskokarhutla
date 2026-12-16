"""Deck Format Pendataan Bencana Sosial Kabupaten Mimika, dua halaman: alur data dan 11 lembar dalam 4 kelompok, lalu isi tiap lembar.

Revisi 2 (pemilik 5 Des 2026: ribet dibaca, minta simpel tetapi tetap cantik): tanpa jumlah kolom, tanpa satu baris per, tanpa legenda.
Revisi 3 (pemilik 5 Des 2026: satu slide saja): empat kolom kelompok dibuang, tabel isi lembar naik ke slide ini.
Revisi 4 (pemilik 5 Des 2026): baris Pembanding dihapus dari deck.

Pasangan berkas Excel dari bangun_format.py (daftar lembar dicocokkan dengan sana, jadi deck dan Excel tidak bisa berbeda).
Alat gambar dipakai ulang dari buat_deck.py (laporan penanganan harian).

    py -3.14 data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/format-pendataan/buat_deck_format.py
"""
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Pt

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'laporan-penanganan'))   # alat gambar laporan penanganan
import bangun_format as BF
import buat_deck as BD
from buat_deck import BARU, BARIS, GARIS, K, KRIS, BNPB, MERAH, NAVY, ORANYE, PUTIH, SLATE, TEKS, TEKS3, ikon, judul_runs

KODE = '051226'
SUMBER = 'Sumber: Format pendataan Pusdalops BNPB, 5 Des 2026; laporan BPBD Kabupaten Mimika melalui Pusdalops BNPB, 4 Des 2026'
ABU_TUA = '4B5563'
# kelompok -> (warna, ikon, [(lembar Excel, frasa halaman 1, isi halaman 2)])
KELOMPOK = {
    'Kejadian': (SLATE, 'wilayah', [
        ('2 Kronologi', 'Waktu dan lokasi kejadian', 'Tanggal, jam WIT, lokasi, dan peristiwa'),
        ('3 Lokasi Terdampak', 'Distrik dan kelurahan', 'Distrik, kelurahan, koordinat, keamanan, dan akses jalan'),
        ('10 Status', 'Keputusan tanggap darurat', 'Jenis status, nomor keputusan, dan masa berlaku')]),
    'Dampak': (ORANYE, 'jiwa', [
        ('4 Korban Jiwa', 'Meninggal, luka, hilang', 'Meninggal, luka, dan hilang per kelurahan, tanpa nama'),
        ('5 Pengungsian', 'Titik dan kelompok rentan', 'Titik pengungsian, KK, jiwa, bayi, balita, ibu hamil, lansia, disabilitas'),
        ('6 Kerusakan', 'Rumah, ruko, kendaraan', 'Rumah, ruko, fasilitas umum, kendaraan, kondisi, dan jumlah')]),
    'Penanganan': (MERAH, 'tanggap-darurat', [
        ('7 Kebutuhan Logpal', 'Delapan kebutuhan prioritas', 'Kebutuhan, stok, diterima, dan kekurangan per butir'),
        ('8 Bantuan Tersalur', 'Asal, jumlah, tujuan', 'Asal bantuan, jumlah, tujuan, dan nomor serah terima'),
        ('9 Penanganan', 'Instansi dan kegiatan', 'Instansi, kegiatan, personel, dan armada')]),
    'Laporan': (NAVY, 'ringkasan', [
        ('1 Rekap Harian', 'Angka untuk laporan harian', 'Angka kumulatif per tanggal, sumber angka laporan')]),
}
TERBATAS = '11 Pembanding'   # Revisi 4 (pemilik 5 Des 2026): tidak tampil di deck, data pembanding hanya dipegang PIC
_ada = sorted(n for _, _, d in KELOMPOK.values() for n, *_ in d)
assert _ada == sorted(x[0] for x in BF.LEMBAR if x[0] != TERBATAS), 'lembar di bangun_format.py berubah; perbarui KELOMPOK'
N_LEMBAR = len(_ada)
nama = lambda n: n.split(' ', 1)[1]


def bingkai(prs, no, bagian, judul, sub):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    k = K(s)
    k.garis(43.2, 17, 916.8, 17, 'BFC5CC', 0.5)
    k.kotak(49, 16, 862, 2, ORANYE)
    k.teks(43.2, 2, 873.6, 14, [(f'{no:02d}', 8, ORANYE, True), (f'  {bagian}', 8, TEKS, True)], rata='c', bungkus=False)
    k.teks(43.2, 26, 720, 44, [(judul, 22, TEKS, True)], jangkar='b')
    k.teks(43.2, 71, 700, 20, judul_runs(sub, 12), bungkus=False)
    k.gambar(KRIS, 770.25, 33.5, 108.4, 25.2)
    k.gambar(BNPB, 889.4, 28.8, 27.4, 34.6)
    k.garis(43.2, 95, 916.8, 95, TEKS, 0.75)
    k.garis(43.2, 508, 916.8, 508, TEKS, 0.75)
    k.kotak(43.2, 513, 873.6, 23, NAVY)
    k.kotak(51, 519.5, 3, 10, '68A8E0')
    lab, isi = SUMBER.split(':', 1)
    k.teks(59, 513, 600, 23, [(lab + ':', 7.5, PUTIH, True), (isi, 7.5, PUTIH, False)], bungkus=False)
    k.teks(662, 513, 192, 23, [('© 2026 Badan Nasional Penanggulangan Bencana', 8, PUTIH)], rata='r', bungkus=False)
    k.teks(874, 513, 43, 23, [(str(no), 8, PUTIH, True)], rata='c', bungkus=False)
    k.bulat(43.2, 106.6, 873.6, 351.4, PUTIH, GARIS, radius=6)
    return s, k


def halaman1(prs):
    s, k = bingkai(prs, 1, 'Alur data', 'Format Pendataan Bencana Sosial Kabupaten Mimika',
                   f'Data utama dari [Pusdalops], diisi ke [{N_LEMBAR} lembar] dan dilaporkan harian')
    # ---- alur: empat simpul bersambung
    X0, W = 50, 860
    k.bulat(X0, 114, W, 40, BARIS, radius=6)
    alur = [('lembaga', 'BPBD Kabupaten dan Provinsi'), ('data', 'Pusdalops BNPB'), ('kalender', 'Rekap harian'),
            ('ringkasan', 'Laporan harian')]
    w = W / 4
    for j, (kon, t) in enumerate(alur):
        x = X0 + j * w + 16
        k.kotak(x, 121, 26, 26, ORANYE if j == 3 else NAVY, bentuk=MSO_SHAPE.OVAL)
        k.gambar(ikon(kon), x + 6.5, 127.5, 13, 13)
        k.teks(x + 34, 114, w - 70, 40, [(t, 10, TEKS, True)], bungkus=False)
        if j < 3:
            k.kotak(X0 + (j + 1) * w - 14, 130, 8, 8, TEKS3, bentuk=MSO_SHAPE.CHEVRON)
    # ---- tabel kelompok dan lembar (dulu halaman 2; pemilik 5 Des 2026: satu slide saja, kolom kelompok dibuang)
    tabel(k, 164, 452)
    # ---- aturan isian satu baris di bawah panel
    aturan = ['Kosong berarti belum ada data, bukan nol', 'Tiap baris wajib ada sumber', 'Tanpa nama, NIK, dan nomor HP',
              'Tanggal dd/mm/yyyy, jam WIT']
    lebar = [len(t) * 4.4 + 34 for t in aturan]
    x = 480 - sum(lebar) / 2
    for t, lw in zip(aturan, lebar):
        k.kotak(x, 470, 7, 7, ORANYE, bentuk=MSO_SHAPE.OVAL)
        k.teks(x + 12, 466, lw, 15, [(t, 8.5, TEKS)], bungkus=False)
        x += lw
    return s


def tabel(k, Y, bawah):
    X = 50
    kol = [('KELOMPOK', 130), ('LEMBAR', 190), ('YANG DICATAT', 540)]
    W = sum(w for _, w in kol)
    k.bulat(X, Y, W, 22, NAVY, radius=3)
    xx = X
    for t, w in kol:
        k.teks(xx, Y, w, 22, [(t, 8, PUTIH, True)], kiri=14, bungkus=False)
        xx += w
    n_baris = sum(len(d) for _, _, d in KELOMPOK.values())
    sela = 6
    h = (bawah - Y - 26 - sela * (len(KELOMPOK) - 1)) / n_baris
    y = Y + 26
    for kel, (warna, kon, daftar) in KELOMPOK.items():
        tinggi = h * len(daftar)
        k.bulat(X, y, 122, tinggi - 2, warna, radius=4)
        k.gambar(ikon(kon), X + 12, y + tinggi / 2 - 8.5, 15, 15)
        k.teks(X + 34, y, 86, tinggi - 2, [(kel, 10.5, PUTIH, True)], bungkus=False)
        for i, (n, _, isi) in enumerate(daftar):
            yy = y + i * h
            if i % 2 == 0:
                k.kotak(X + 130, yy, W - 130, h - 2, BARIS)
            k.teks(X + 144, yy, 180, h - 2, [(nama(n), 10.5, TEKS, True)], bungkus=False)
            k.teks(X + 334, yy, 520, h - 2, [(isi, 9.5, MERAH if n == TERBATAS else TEKS, n == TERBATAS)], bungkus=False)
        y += tinggi + sela


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Pt(960), Pt(540)
    halaman1(prs)
    keluar = Path(__file__).resolve().parent / 'Revisi 4'
    keluar.mkdir(exist_ok=True)
    p = keluar / f'Format Pendataan Bencana Sosial Kabupaten Mimika {KODE}.pptx'
    prs.core_properties.title = p.stem; prs.core_properties.author = 'BNPB'
    prs.save(p)
    print(p)


if __name__ == '__main__':
    main()
