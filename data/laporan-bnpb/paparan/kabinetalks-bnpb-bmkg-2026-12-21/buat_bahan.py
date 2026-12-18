"""Bahan data Kepala BNPB untuk KabineTalks Bakom RI bersama BMKG, rekaman Senin 21 Desember 2026.

Permintaan 17 Des 2026 (grup WA): "Persiapkan data yg diperlukan". Pemilik: "Fokusnya jangan yang BMKG ya om.
Kalo prediksi" gitu ikut data bmkg nya aja". Jadi dokumen ini memuat angka BNPB; prakiraan dan peringatan cuaca
hanya dikutip dari rilis BMKG, tanpa prakiraan buatan kita.

Sumber:
- sumber/dibi_agregat.json, sumber/dibi_musim.json: DIBI BNPB (Superset publik) ditarik 17 Des 2026 lewat
  sumber/tarik_dibi_tahunan.py dan sumber/tarik_dibi_musim.py (hanya baris is_bencana = TRUE).
- laporan harian Dit. Koordalops 16 Des 2026 dan laporan OMC Aceh (harian/2026-12/2026-12-16/wa-*.txt),
  laporan OMC 29 Nov sampai 10 Des 2026 (harian/2026-1x/*/wa-omc*.txt).
- naskah Paparan Kepala BNPB Rakor Operasi Lilin 141226 (logistik, posko, perkiraan beban Nataru).
- Paparan Kepala BNPB Raker Komisi VIII 031226 (anggaran dan DSP per 30 Nov, nilai huntap mandiri).

    py -3.14 data/laporan-bnpb/paparan/kabinetalks-bnpb-bmkg-2026-12-21/buat_bahan.py
"""
import importlib.util
import json
from collections import defaultdict
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm

SINI = Path(__file__).resolve().parent
KELUAR = SINI / 'Revisi 1' / 'Bahan Data Kepala BNPB KabineTalks BNPB dan BMKG 211226.docx'
_s = importlib.util.spec_from_file_location(
    'tpl', SINI.parents[1] / 'insidental/konflik-mimika-2026-12-05/format-pendataan/buat_template.py')
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
para, huruf, tabel_isi, sub, keterangan = T.para, T.huruf, T.tabel_isi, T.sub, T.keterangan
C, L = WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT


def i(v):
    try:
        return int(round(float(v or 0)))
    except (TypeError, ValueError):
        return 0


def f(n):
    return f'{n:,}'.replace(',', '.')


GRUP = {  # jenis DIBI -> kelompok baca awam
    'Banjir': ['Banjir', 'Banjir Genangan', 'Banjir Bandang', 'Banjir dan Tanah Longsor', 'Banjir Lahar (Lahar)'],
    'Cuaca ekstrem dan angin kencang': ['Cuaca Ekstrem', 'Angin Kencang', 'Angin Topan', 'Puting Beliung'],
    'Tanah longsor dan gerakan tanah': ['Tanah Longsor', 'Gerakan Tanah'],
    'Gelombang pasang, rob, dan abrasi': ['Banjir Rob', 'Abrasi Pantai', 'Gelombang Pasang / Abrasi', 'Gelombang Pasang'],
    'Kebakaran hutan dan lahan': ['Kebakaran Hutan dan Lahan', 'Kebakaran Lahan', 'Kebakaran Hutan', 'Kebakaran Lahan Gambut'],
    'Kekeringan': ['Kekeringan', 'Kekeringan Pertanian'],
    'Gempa bumi': ['Gempabumi', 'Gempabumi Reruntuhan'],
    'Erupsi gunung api': ['Erupsi Gunung Api'],
    'Kebakaran gedung dan permukiman': ['Kebakaran Gedung dan Permukiman'],
    'Konflik sosial dan bencana nonalam': ['Konflik Sosial', 'Gagal Teknologi', 'Kecelakaan Industri', 'Kegagalan Industri',
                                           'Epidemi dan Wabah Penyakit', 'Lainnya'],
}
BASAH = set(sum([GRUP[k] for k in list(GRUP)[:4]], []))
KOL = ['kejadian', 'meninggal', 'hilang', 'mengungsi', 'rumah_rusak', 'rumah_terendam']


def ringkas(baris):
    o = defaultdict(int)
    for r in baris:
        for k in ('kejadian', 'meninggal', 'hilang', 'mengungsi', 'menderita', 'rumah_terendam',
                  'rumah_rusak_berat', 'rumah_rusak_sedang', 'rumah_rusak_ringan'):
            o[k] += i(r.get(k))
    o['rumah_rusak'] = o['rumah_rusak_berat'] + o['rumah_rusak_sedang'] + o['rumah_rusak_ringan']
    return o


def baris_angka(nama, o):
    return (nama, *[f(o[k]) for k in KOL])


def main():
    ag = json.loads((SINI / 'sumber/dibi_agregat.json').read_text(encoding='utf-8'))
    mu = json.loads((SINI / 'sumber/dibi_musim.json').read_text(encoding='utf-8'))
    th = {y: [r for r in ag['tahun_jenis'] if r['tahun'] == y] for y in (2024, 2025, 2026)}
    t26 = ringkas(th[2026])
    grup26 = {g: ringkas([r for r in th[2026] if r['jenis_bencana'].strip() in js]) for g, js in GRUP.items()}
    lain = set(sum(GRUP.values(), []))
    assert not [r['jenis_bencana'] for r in th[2026] if r['jenis_bencana'].strip() not in lain], 'jenis DIBI baru belum dikelompokkan'
    basah26 = ringkas([r for r in th[2026] if r['jenis_bencana'].strip() in BASAH])
    musim = [r for r in mu['musim'] if r['jenis_bencana'].strip() in BASAH]
    tm = ringkas(musim)
    prov = defaultdict(list)
    for r in musim:
        prov[r['provinsi']].append(r)
    prov = sorted(((p, ringkas(rs)) for p, rs in prov.items()), key=lambda x: -x[1]['kejadian'])
    bulan = {(r['tahun'], i(r['bulan'])): i(r['kejadian']) for r in ag['bulan']}

    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(1.8); s.top_margin = Cm(1.5); s.bottom_margin = Cm(1.5)
    T.kepala_halaman(s)

    para(d, 'BAHAN DATA KEPALA BNPB', 12, True, rata=C, sebelum=6, sesudah=0)
    para(d, 'KABINETALKS BAKOM RI BERSAMA BMKG', 12, True, rata=C, sesudah=0)
    para(d, '"Siaga Bersama Menghadapi Puncak Musim Hujan"', T.PT_ISI, True, rata=C, sesudah=8)
    for lab, isi in (('Rekaman', 'Senin, 21 Desember 2026, pukul 10.00 WIB, Studio Bakom RI, Gedung Kwarnas, Jakarta'),
                     ('Narasumber', 'Kepala BNPB dan Kepala BMKG'),
                     ('Batas data', 'DIBI BNPB ditarik 17 Desember 2026; laporan harian BNPB 16 Desember 2026 pukul 07.00 WIB'),
                     ('Catatan', 'Prakiraan dan peringatan cuaca mengikuti rilis BMKG; BNPB tidak menyampaikan prakiraan sendiri')):
        p = para(d, sesudah=1)
        huruf(p.add_run(f'{lab}'), T.PT_ISI, True); huruf(p.add_run(f'\t: {isi}'), T.PT_ISI)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(2.6))
    para(d, sesudah=4)

    # A. RINGKASAN
    T.bagian(d, 'A', 'Angka kunci pembaruan TOR')
    para(d, 'TOR Bakom memakai data pantauan sampai 25 November 2026 dan meminta BNPB memperbarui angka sebelum rekaman. '
            'Tabel berikut memuat angka pengganti beserta sumber dan tanggalnya.', sesudah=4).alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    rr = t26['rumah_rusak']
    kunci = [
        ('Kejadian bencana 2026', f'{f(t26["kejadian"])} kejadian (TOR: 2.397)', 'DIBI, 1 Jan s.d. 17 Des 2026'),
        ('Korban 2026', f'{f(t26["meninggal"])} meninggal, {f(t26["hilang"])} hilang', 'DIBI, 1 Jan s.d. 17 Des 2026'),
        ('Mengungsi 2026', f'{f(t26["mengungsi"])} jiwa', 'DIBI, 1 Jan s.d. 17 Des 2026'),
        ('Rumah rusak 2026', f'{f(rr)} unit', 'DIBI, 1 Jan s.d. 17 Des 2026'),
        ('Bencana hidrometeorologi basah 2026', f'{f(basah26["kejadian"])} kejadian', 'DIBI, 1 Jan s.d. 17 Des 2026'),
        ('Hidrometeorologi basah sejak 1 Nov', f'{f(tm["kejadian"])} kejadian, {f(tm["meninggal"])} meninggal, {f(tm["hilang"])} hilang',
         'DIBI, 1 Nov s.d. 17 Des 2026'),
        ('Rumah terendam sejak 1 Nov', f'{f(tm["rumah_terendam"])} unit', 'DIBI, 1 Nov s.d. 17 Des 2026'),
        ('Siaga darurat provinsi saat Nataru', 'Aceh, Riau, Jawa Barat, Jawa Timur', 'Laporan harian, 16 Des 2026'),
        ('OMC Aceh, Posko Bandara SIM', '72 sorti, 67.400 kg bahan semai, 172 jam 20 menit', 'Tim OMC Aceh, 18 Nov s.d. 15 Des'),
        ('Pengurangan hujan menurut tim OMC', '23,08 persen', 'Tim OMC Aceh, penakar ARG dan AWS'),
        ('Bantuan ke BPBD', '38 provinsi dan 504 kab/kota', 'Logistik BNPB, kirim 10 s.d. 16 Des'),
        ('Perkiraan beban Nataru', '8 s.d. 11 kejadian per hari', 'DIBI, Nataru 2024/2025 dan 2025/2026'),
        ('Posko siaga BNPB', '24 jam, 23 Des 2026 s.d. 3 Jan 2027', 'BNPB; Call Center 117'),
        ('Penyaluran DSP bencana alam', 'Rp5,34 triliun (61,13% pagu)', 'BNPB, per 30 Nov 2026'),
        ('Nilai huntap mandiri per unit', 'naik dari Rp60 juta menjadi Rp70 juta', 'BNPB, Raker Komisi VIII 3 Des'),
    ]
    tabel_isi(d, ['No', 'Pokok', 'Angka', 'Sumber dan tanggal'], [0.8, 5.0, 6.2, 5.4],
              [(str(n), *k) for n, k in enumerate(kunci, 1)], kiri=(1, 2, 3),
              ket='DIBI 2026 masih sementara; BNPB menetapkan angka final sekitar Februari 2027. Infografis BNPB 2 Desember '
                  'mencatat 2.544 kejadian bencana alam; selisihnya berasal dari kejadian sesudah 2 Desember dan bencana nonalam. '
                  'Angka korban dan rumah rusak 2026 sudah memuat gempa bumi dan konflik sosial (rinciannya di bagian B).')

    # B. KEJADIAN 2026
    T.bagian(d, 'B', 'Kejadian bencana 2026')
    sub(d, 'B.1  Kejadian dan dampak menurut jenis bencana, 1 Januari sampai 17 Desember 2026')
    gb = sorted(grup26.items(), key=lambda x: -x[1]['kejadian'])
    t = tabel_isi(d, ['Jenis bencana', 'Kejadian', 'Meninggal', 'Hilang', 'Mengungsi (jiwa)', 'Rumah rusak', 'Rumah terendam'],
                  [5.0, 1.9, 1.9, 1.6, 2.4, 2.2, 2.4], [baris_angka(g, o) for g, o in gb], jumlah=True, kiri=(0,),
                  ket='Rumah rusak = rusak berat, sedang, dan ringan. Mengungsi akibat gempa bumi termasuk gempa awal 2026. '
                      'Hanya kejadian yang memenuhi ambang bencana DIBI.')
    for j, k in enumerate(KOL, 1):
        T.isi_sel(t.rows[-1].cells[j], f(t26[k]), T.PT_TABEL, True)

    sub(d, 'B.2  Kejadian per bulan, tiga tahun terakhir')
    nm = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
    tabel_isi(d, ['Tahun'] + nm + ['Total'], [1.4] + [1.2] * 12 + [1.6],
              [(str(y), *[f(bulan.get((y, m), 0)) for m in range(1, 13)], f(sum(bulan.get((y, m), 0) for m in range(1, 13))))
               for y in (2024, 2025, 2026)], kiri=(),
              ket='Desember 2026 baru sampai 17 Desember. Bulan November dan Desember 2025 memuat banjir besar Sumatera '
                  '(Aceh, Sumatera Utara, Sumatera Barat).')

    # C. KONDISI TERKINI
    T.bagian(d, 'C', 'Kondisi terkini puncak musim hujan')
    sub(d, 'C.1  Bencana hidrometeorologi basah per provinsi, 1 November sampai 17 Desember 2026')
    atas = prov[:12]
    sisa = ringkas([r for p, _ in prov[12:] for r in musim if r['provinsi'] == p])
    t = tabel_isi(d, ['Provinsi', 'Kejadian', 'Meninggal', 'Hilang', 'Mengungsi (jiwa)', 'Rumah rusak', 'Rumah terendam'],
                  [5.0, 1.9, 1.9, 1.6, 2.4, 2.2, 2.4],
                  [baris_angka(p, o) for p, o in atas] + [baris_angka(f'{len(prov) - 12} provinsi lain', sisa)],
                  jumlah=True, kiri=(0,),
                  ket='Hidrometeorologi basah = banjir, banjir bandang, cuaca ekstrem, angin kencang, tanah longsor, gerakan tanah, '
                      'rob, gelombang pasang, dan abrasi.')
    for j, k in enumerate(KOL, 1):
        T.isi_sel(t.rows[-1].cells[j], f(tm[k]), T.PT_TABEL, True)

    sub(d, 'C.2  Kejadian yang masih ditangani, laporan harian BNPB 16 Desember 2026 pukul 07.00 WIB')
    lap = [
        ('Aceh', 'Aceh Singkil', 'Banjir', '5.063 KK / 19.537 jiwa', '2 jiwa', '12 desa di Kec. Singkil berangsur surut'),
        ('Aceh', 'Aceh Utara', 'Banjir', '1.045 KK / 4.160 jiwa', 'Nihil', 'Surut; warga kembali ke rumah'),
        ('Aceh', 'Aceh Barat', 'Banjir', 'Pendataan', 'Pendataan', 'Gp. Mugo Cut masih tergenang'),
        ('Sumatera Utara', 'Labuhanbatu Selatan', 'Banjir', '2.229 KK', '9 KK', 'Kec. Kampung Rakyat belum surut'),
        ('Sumatera Utara', 'Tapanuli Tengah', 'Banjir', '14 KK / 35 jiwa', '35 jiwa di huntara', 'Surut; tanggul darurat jebol'),
        ('Sumatera Barat', 'Pasaman Barat', 'Banjir', 'Pendataan', 'Nihil', 'Surut'),
        ('Riau', 'Rokan Hilir', 'Banjir', '9.113 KK / 36.241 jiwa', '176 jiwa', 'Pemantauan BPBD'),
        ('Riau', 'Pelalawan', 'Banjir', '3.364 KK / 11.257 jiwa', '48 jiwa', 'Stabil'),
        ('Riau', 'Siak', 'Banjir', '1.200 KK / 4.453 jiwa', '329 jiwa', 'Surut di 3 kecamatan'),
        ('Jawa Barat', 'Kab. Bogor', 'Banjir, longsor', '50 KK / 220 jiwa', 'Nihil', '1 meninggal; saluran tersumbat'),
        ('Jawa Barat', 'Kota Bandung', 'Banjir', '300 KK', 'Nihil', 'Masih ditangani'),
        ('DKI Jakarta', 'DKI Jakarta', 'Banjir', '7 KK / 21 jiwa', '21 jiwa', 'Genangan 20 s.d. 140 cm'),
        ('Bali', 'Bangli', 'Banjir', '4 meninggal', 'Nihil', 'Korban ditemukan'),
        ('Kalimantan Barat', 'Sintang', 'Banjir', '90 KK / 200 jiwa terisolir', 'Nihil', 'Jembatan putus; warga pakai rakit'),
        ('Nusa Tenggara Barat', 'Kota Bima', 'Banjir', '1.669 KK / 6.484 jiwa', 'Nihil', 'Berangsur surut'),
        ('Nusa Tenggara Barat', 'Dompu', 'Banjir', '836 KK', 'Nihil', 'Pendataan lanjutan'),
    ]
    tabel_isi(d, ['Provinsi', 'Kab/kota', 'Jenis', 'Terdampak', 'Mengungsi', 'Kondisi'], [2.7, 2.9, 2.1, 3.3, 2.2, 4.2], lap,
              kiri=(0, 1, 3, 4, 5),
              ket='Laporan 15 Des pukul 07.00 s.d. 16 Des pukul 07.00 WIB mencatat 32 kejadian, termasuk konflik sosial di '
                  'Papua. Angka masih dalam pendataan daerah. Kab. Bogor menggabungkan dua laporan banjir dan longsor.')

    T.bagian(d, 'D', 'Status keadaan darurat yang berlaku')
    st = [
        ('Aceh', 'Siaga darurat provinsi', '11 Nov 2026', '31 Jan 2027'),
        ('Riau', 'Siaga darurat provinsi', '26 Nov 2026', '31 Jan 2027'),
        ('Jawa Barat', 'Siaga darurat provinsi', '1 Nov 2026', '30 Apr 2027'),
        ('Jawa Timur', 'Siaga darurat provinsi', '2 Des 2026', '1 Mei 2027'),
        ('Sumatera Barat (Pasaman Barat)', 'Siaga darurat', '19 Nov 2026', '17 Jan 2027'),
        ('Sumatera Utara', 'Transisi darurat ke pemulihan', '1 Okt 2026', '31 Des 2026'),
        ('Kalimantan Barat', 'Siaga darurat (menurut TOR)', 'perlu dicek', '31 Jan 2027'),
    ]
    tabel_isi(d, ['Wilayah', 'Status', 'Mulai', 'Berakhir'], [6.0, 5.4, 3.0, 3.0], st, kiri=(0, 1),
              ket='Diambil dari kolom penetapan status laporan harian 16 Desember 2026. Status Kalimantan Barat tidak muncul '
                  'di laporan itu; BNPB perlu memastikannya ke BPBD Kalimantan Barat sebelum rekaman.')

    # E. OMC
    T.bagian(d, 'E', 'Operasi Modifikasi Cuaca')
    omc = [
        ('Aceh, Bandara Sultan Iskandar Muda', '18 Nov s.d. 15 Des', '72', '35.200', '32.200', '172 jam 20 menit', 'Cessna Caravan PK-SNK'),
        ('Aceh, Lanud Soewondo Medan', '21 Nov s.d. 9 Des', '25', '17.600', '2.400', '53 jam 15 menit', 'CASA 212 TNI AU'),
        ('Sumatera Utara, Silangit', '28 Nov s.d. 2 Des', '12', '7.800', '4.000', '27 jam 11 menit', 'Cessna Caravan PK-SNM'),
    ]
    tabel_isi(d, ['Posko', 'Periode', 'Sorti', 'NaCl (kg)', 'CaO (kg)', 'Jam terbang', 'Pesawat'],
              [4.2, 2.6, 1.3, 1.7, 1.7, 2.4, 3.5], omc, kiri=(0, 6),
              ket='Angka Lanud Soewondo per laporan 10 Desember (kumulatif sampai 9 Desember). OMC Sumatera Utara dihentikan '
                  '2 Desember sesuai rekomendasi BMKG. NaCl = garam; CaO = kapur tohor.')
    sub(d, 'Hasil yang dilaporkan tim OMC')
    for t_ in ('Tim OMC Aceh mencatat pengurangan intensitas hujan 23,08 persen sampai 14 Desember, dari penakar ARG dan AWS di Aceh '
               '(laporan 16 Desember). Laporan sebelumnya mencatat 14,05 persen (7 Desember) dan 15,43 persen (10 Desember).',
               'Untuk 18 sampai 26 November, tim mencatat pengurangan hujan harian 26,97 persen dan penurunan kejadian bencana di Aceh '
               'dari 55 menjadi 27 kejadian.',
               'Angka ini membandingkan hujan dan kejadian sebelum dan selama operasi. Angka ini belum membuktikan bahwa OMC menjadi '
               'penyebabnya, karena hujan alami juga berubah. Kepala BNPB sebaiknya menyebutnya "pengurangan intensitas yang tercatat".',
               'Dasar operasi Aceh: SK Gubernur Aceh Nomor 300.2/875/2026 (siaga darurat, 11 Nov 2026), permohonan Bupati Aceh Tamiang '
               '(5 Okt 2026), dan surat Ketua Satgas Percepatan Rehabilitasi dan Rekonstruksi Aceh, Sumut, Sumbar (9 Nov 2026).'):
        para(d, '-  ' + t_, sesudah=3).alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # F. KESIAPAN NATARU
    T.bagian(d, 'F', 'Kesiapan menghadapi Nataru')
    kes = [
        ('Bantuan peralatan ke BPBD', '66 mobil rescue, 100 truk tangki air, 34 mobil dapur umum, 73 perahu dan mesin'),
        ('Bantuan logistik ke BPBD', 'lebih dari 50 ribu paket makanan siap saji; 38 provinsi dan 504 kab/kota; kirim 10 s.d. 16 Des'),
        ('Stok cadangan gudang Jatiasih', '53 ribu matras, lebih dari 34 ribu selimut, 202 tenda pengungsi'),
        ('Stok cadangan lain', 'gudang Sumatera Barat'),
        ('Posko siaga BNPB', '24 jam, 23 Des 2026 s.d. 3 Jan 2027, terhubung ke Posko Operasi Lilin Polri'),
        ('Pemantauan', 'Pusdalops BNPB 24 jam; Tim Reaksi Cepat mendampingi daerah sesudah kejadian'),
        ('Perkiraan beban', '8 s.d. 11 kejadian per hari, terbanyak di Jawa Barat, Jawa Tengah, Jawa Timur'),
        ('Riwayat Nataru 2024/2025', '100 kejadian hidrometeorologi basah di 72 kab/kota'),
        ('Riwayat Nataru 2025/2026', '131 kejadian di 83 kab/kota; 7.165 jiwa mengungsi; puncak 20 kejadian (27 Des 2025)'),
        ('Logistik nasional', '8 regional hub dan 38 UPT layanan provinsi bertahap (Perpres 41/2026)'),
        ('Edaran kesiapsiagaan', 'SE Kepala BNPB Nomor 4 Tahun 2026 untuk seluruh daerah'),
    ]
    tabel_isi(d, ['Pokok', 'Isi'], [5.2, 12.2], kes, kiri=(0, 1),
              ket='Sumber: naskah paparan Kepala BNPB pada Rakor Lintas Sektoral Operasi Lilin-2026, 14 Desember 2026; stok cadangan '
                  'per 29 November 2026. Riwayat Nataru dihitung untuk 23 Desember sampai 3 Januari.')

    # G. PEMULIHAN DAN TATA KELOLA
    T.bagian(d, 'G', 'Pemulihan dan tata kelola Dana Siap Pakai')
    ang = [
        ('Pagu DIPA BNPB 2026', 'Rp9,56 triliun', 'naik dari Rp490,96 miliar karena tambahan penanganan darurat dan rehabilitasi'),
        ('Pagu DSP bencana alam', 'Rp8,74 triliun', ''),
        ('DSP tersalur', 'Rp5,34 triliun', '61,13 persen pagu DSP'),
        ('Realisasi BNPB (penyaluran)', 'Rp5,78 triliun', '60,50 persen pagu efektif'),
        ('Realisasi tercatat di SAKTI', 'Rp4,25 triliun', '44,48 persen; selisih Rp1,53 triliun belum di-SPJ-kan'),
        ('Nilai huntap mandiri per unit', 'Rp70 juta', 'naik dari Rp60 juta; rumah rusak berat di Aceh, Sumut, Sumbar'),
        ('Perbaikan rumah rusak ringan dan sedang', 'berjalan', 'Aceh, Sumatera Utara, Sumatera Barat'),
    ]
    tabel_isi(d, ['Pokok', 'Angka', 'Keterangan'], [5.4, 3.2, 8.8], ang, kiri=(0, 2),
              ket='Sumber: paparan Kepala BNPB pada Raker Komisi VIII DPR RI, 3 Desember 2026 (SAKTI dan data penyaluran DSP per '
                  '30 November 2026). SAKTI = aplikasi keuangan Kementerian Keuangan; SPJ = surat pertanggungjawaban.')
    para(d, 'Sesuai TOR, pembahasan DSP dibatasi pada komitmen mendukung proses hukum, jaminan penyaluran bagi korban, dan pembenahan '
            'ke depan. Substansi perkara dan nama orang tidak dibahas.', sesudah=4).alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # H. BMKG
    T.bagian(d, 'H', 'Prakiraan dan peringatan (mengikuti BMKG)')
    para(d, 'Bagian ini hanya mengutip BMKG. Kepala BNPB merujuk BMKG untuk prakiraan; BNPB menjelaskan tindakan sesudah peringatan '
            'terbit. Sebelum rekaman, angka ini perlu diganti dengan rilis BMKG terbaru (20 Desember).', sesudah=4).alignment = \
        WD_ALIGN_PARAGRAPH.JUSTIFY
    bm = [
        ('Peringatan dini bulanan Desember', '70 kab/kota berlevel Awas hujan; separuhnya di Pulau Jawa', 'BMKG, akhir Nov 2026'),
        ('Siaga hujan lebat 15 s.d. 17 Des', '19 provinsi: Aceh, Sumbar, Sumsel, Babel, Bengkulu, Lampung, Banten, Jabar, Jateng, '
                                             'DIY, Jatim, Bali, NTT, Kalbar, Kalteng, Sulsel, Papua Barat, Papua Tengah, Papua Pegunungan',
         'BMKG, 16 Des 2026'),
        ('Angin kencang 15 s.d. 17 Des', 'Sulawesi Utara', 'BMKG, 16 Des 2026'),
        ('Kanal resmi', 'bmkg.go.id, aplikasi InfoBMKG, media sosial @infobmkg', 'BMKG'),
    ]
    tabel_isi(d, ['Pokok', 'Isi', 'Sumber'], [4.6, 9.4, 3.4], bm, kiri=(0, 1, 2))

    # I. DATA BELUM ADA
    T.bagian(d, 'I', 'Data yang masih perlu diminta')
    para(d, 'Data berikut ditanyakan TOR atau pertanyaan publik, tetapi belum ada di data yang dipegang Pusdalops. '
            'Kolom unit adalah unit yang paling mungkin memegang datanya.', sesudah=4).alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    kurang = [
        ('Progres hunian tetap di Sumatera: unit selesai lawan target akhir 2026', 'Deputi Rehabilitasi dan Rekonstruksi', '4.3'),
        ('Jumlah warga yang masih mengungsi atau tinggal di huntara akibat banjir 2025', 'Deputi RR dan BPBD Aceh, Sumut, Sumbar', '4.3'),
        ('Progres R3P 2026 sampai 2028 bersama Bappenas', 'Deputi Rehabilitasi dan Rekonstruksi', '4.3'),
        ('OMC Sumatera Barat dan Bendungan Batutegi Lampung: jadwal dan hasil', 'Kedeputian Penanganan Darurat, tim OMC', '4.2'),
        ('Biaya OMC per operasi dan sumber dananya; kriteria dan alur permohonan daerah', 'Kedeputian Penanganan Darurat', '4.2'),
        ('Penyaluran DSP terbaru sesudah 30 November', 'Biro Keuangan BNPB', '4.4'),
        ('Pemasangan sirine peringatan dini di lima kabupaten Aceh: lokasi dan progres', 'Kedeputian Pencegahan', '4.1'),
        ('Normalisasi sungai Tapanuli Tengah dan pencegahan banjir berulang di Aceh', 'Kementerian PU (melalui Deputi RR)', '4.3'),
        ('Pembaruan banjir Sumatera Barat 9 s.d. 23 Nov (TOR: 2.189 jiwa)', 'BPBD Sumatera Barat', '4.3'),
    ]
    tabel_isi(d, ['No', 'Data', 'Unit pemegang data', 'Butir TOR'], [0.8, 9.0, 5.8, 1.8],
              [(str(n), *k) for n, k in enumerate(kurang, 1)], kiri=(1, 2))

    KELUAR.parent.mkdir(parents=True, exist_ok=True)
    d.save(KELUAR)
    print(KELUAR)


if __name__ == '__main__':
    main()
