"""Laporan Khusus Gempa M5,3 Lombok dan Sumbawa, 8 Des 2026 08.03 WIB (31 km barat laut Pulau Panjang, kedalaman 10 km).

Gaya baku Nias 191126; mesin ../gempa_khusus.py. KONFIG disusun generator/gempa_bot.py dari BMKG (gempaterkini, gempadirasakan,
diakses 9 Des 2026): MMI III di Lombok Utara, Lombok Timur, Mataram, Lombok Barat, Sumbawa Barat, Sumbawa; II-III Lombok Tengah, Bima.
Laporan BPBD dari rekap Dalops 08/12/2026 entri 9 (masukan/laphar-081226-ntb.txt): dirasakan kuat 5-10 detik di Sumbawa, dampak
masih didata. Laphar 08/12 belum terurai di repo, jadi baris BPBD diisi di sini.

    python buat.py          # PPTX + PDF
    python buat.py --isi    # hanya slide isi
"""
import datetime as dt, os, sys

SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(SINI, '..'))
sys.path.insert(0, os.path.join(SINI, '..', '..', 'generator'))
isi = '--isi' in sys.argv
import gempa_bot   # noqa: E402

REVISI = 2   # revisi 2: peta MMI per kecamatan dengan batas kab/kota tebal, kolom MMI MAKS MODEL (pemilik 9 Des 2026)
NAMA = 'Laporan Khusus Gempa M5,3 Lombok dan Sumbawa 081226'
c = gempa_bot.susun('sumbawa', dt.date(2026, 12, 9), SINI, NAMA)
c['sini'] = os.path.join(SINI, '2026-12-09', f'Revisi {REVISI}')
os.makedirs(c['sini'], exist_ok=True)
c['keluar'] = c['sini']
c['judul_dokumen'] = 'Laporan Khusus Gempa Bumi M5,3 Lombok dan Sumbawa'
c['subjudul'] = 'Pulau Lombok dan Pulau Sumbawa, Provinsi Nusa Tenggara Barat'
# judul sebut semua wilayah yang dirasakan menurut BMKG (pemilik 25 Nov 2026: "kenapa banggai doang?")
c['judul'] = ('Gempa [M5,3] mengguncang Lombok dan Sumbawa;', c['judul'][1])
# laporan BPBD (rekap Dalops 08/12/2026 entri 9)
# Delapan wilayah dirasakan menurut BMKG tidak muat satu halaman: baris digabung per kelas MMI model (cara Teluk Tomini 251126);
# peta tetap memberi pil merah untuk tiap kab/kota. Bima (II-III BMKG, 'Bima' tanpa awalan kab/kota) tidak dimasukkan ke tabel.
G = gempa_bot.G
def jarak(kab):
    return min(G.jarak_km(c['gempa']['lat'], c['gempa']['lon'], la, lo) for k, (la, lo) in gempa_bot.pusat_kec().items()
               if k.split('|')[1] == kab)
GABUNG = ['Sumbawa Barat', 'Lombok Barat', 'Lombok Tengah', 'Kota Mataram']
jr = sorted(jarak(k) for k in GABUNG)
RASA = 'Dirasakan menurut BMKG; belum ada laporan BPBD.'
c['lapor'] = [('Lombok Timur', 'Lombok Timur', 'III', RASA),
              ('Lombok Utara', 'Lombok Utara', 'III', RASA),
              ('Sumbawa', 'Sumbawa', 'III', 'Dirasakan kuat selama 5-10 detik; BPBD masih mendata dampak.'),
              ('Sumbawa Barat', 'Sumbawa Barat, Lombok Barat, Lombok Tengah, Mataram', 'III', RASA, f'{jr[0]:.0f}-{jr[-1]:.0f} km')]
c['dilapor'] = set(c['dilapor']) | {'Kota Mataram'}
c['tabel_gabung'] = set(GABUNG)
c['tinggi_baris'] = 25
c['peta_kec'] = True
c['bpbd'] = {'Sumbawa'}
c['penanganan'] = [('BPBD Kab. Sumbawa', 'Mendata dampak gempa')]
c['dampak'] = {'Sumbawa': 'Masih didata BPBD', 'Lombok Timur': 'Belum dilaporkan', 'Lombok Utara': 'Belum dilaporkan',
               'Sumbawa Barat': 'Belum dilaporkan'}
c['judul2'] = 'BPBD Sumbawa [masih mendata] dampak'
# pemilik 25 Nov 2026: "jangan ada yg saling menyilang". Lombok Utara di atas Lombok Timur (titiknya lebih ke utara), Lombok Tengah
# di kiri Sumbawa Barat (titiknya lebih ke barat), Karangasem turun ke dekat titiknya di Bali.
c['pos'] = {'Karangasem': (40, 290), 'Lombok Utara': (60, 212), 'Lombok Timur': (95, 178), 'Lombok Tengah': (110, 312),
            'Sumbawa Barat': (225, 330), 'Sumbawa': (290, 300)}

if __name__ == '__main__':
    if isi:
        sys.argv.append('--isi')
    import gempa_khusus
    # rumus lebar pil terlalu sempit untuk 'Sumbawa' (huruf m dan w lebar): di render LibreOffice 'MMI IV' terlipat; spasi status
    # dijadikan spasi tak putus dan pil Sumbawa dilebarkan
    NBSP = ' '
    _lp = gempa_khusus.label_peta
    gempa_khusus.label_peta = lambda k, x, y, nama, status, *a: _lp(
        k, x, y, nama, status.replace(' ', NBSP) + (NBSP * 2 if nama == 'Sumbawa' else ''), *a)
    gempa_khusus.bangun(c)
