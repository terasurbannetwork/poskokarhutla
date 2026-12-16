"""Bangun gambar.html untuk deck Roadmap Kerja Sama BNPB, JMRSL, dan PT HGS (12 Desember 2026).

Permintaan (chat 12 Des 2026): roadmap berisi timeline, risiko, dan apa saja yang bisa BNPB realisasikan, dengan laporan tiap tiga bulan.
Fakta: deck PT HGS 1 Des 2026 (46 slide), situs JMRSL, halaman aktivasi Sentinel Asia, PEOR v1.3, PP 11/2018, UU 11/2019, Permenhan 3/2024.
CSS dasar dan ikon dari proyek-alur-data-111226 dan proyek-hidromet-basah-301126. Jalankan: python bangun_gambar.py 12|6 lalu node gambar.mjs
Varian (pemilik 12 Des 2026: "bikin 2 file"): 12 = timeline dua belas bulan, empat laporan; 6 = enam bulan, dua laporan.
"""
import sys
from pathlib import Path

V = int(sys.argv[1]) if len(sys.argv) > 1 else 12
CEPAT = V == 6
DI = Path(__file__).resolve().parent
ASET = DI.parents[1]
AD = ASET / 'proyek-alur-data-111226/gambar/gambar.html'
HB = ASET / 'proyek-hidromet-basah-301126/gambar/gambar.html'


def ik(n):
    return f'<svg class="ik"><use href="#i-{n}"/></svg>'


def kepala(ikon, teks):
    return f'<div class="hb">{ik(ikon)}<b>{teks}</b></div>'


F = {}


def fig(nama, isi):
    F[nama] = f'<div class="fig" id="{nama}" style="width:1500px;height:610px">{isi}</div>'


# ================================================================ ringkasan
# Bentuk tiap bagian sengaja berbeda: kartu gambar, ikon, tangga waktu, meter risiko (pemilik 12 Des 2026: "bagusin lagi, jangan monoton").
TK = {'T': ('t', 'Tinggi', 3), 'S': ('s', 'Sedang', 2), 'R': ('r', 'Rendah', 1)}
# Pil hijau = bulan mulai, tulisan kecil di foto = keterangan foto; penjelasan program berupa kalimat (pemilik 12 Des 2026: "bingung apa maksudnya").
PJ = [('aceh-genangan.jpg', 'Contoh hasil: banjir Aceh 2025', 'Peta tanggap darurat', 'JMRSL memetakan wilayah terdampak dari citra radar satelit', 'Januari'),
      ('pelatihan-buku.jpg', 'Buku pendamping pelatihan', 'Pelatihan analis BNPB', 'Enam analis belajar membuat peta dengan perangkat lunak JMRSLPro', 'Februari'),
      ('gerak-tanah.jpg', 'Contoh hasil: gempa Kumamoto 2026', 'Pemantauan gerak tanah', f'Radar satelit mengukur pergeseran tanah di {"satu" if CEPAT else "dua"} lokasi uji', 'Februari' if CEPAT else 'April')]
PL = [('u', 'Tahap Lanjutan' if CEPAT else 'Uji Terbatas', [('ai', 'AI Disaster'), ('angin', 'Indeks turbulensi'), ('pesawat', 'Radar pesawat udara')]),
      ('p', 'Pemantauan', [('awan', 'Penyemaian awan'), ('balon', 'Radar balon'), ('satelit', 'Mikrosatelit')])]
TG = ([('Des 2026', 'BNPB menunjuk satu penanggung jawab kerja sama', ''),
       ('Jan–Mar 2027', 'BNPB menguji peta Flores dan Aceh serta menandatangani perjanjian', 'Laporan 1'),
       ('Apr–Jun 2027', 'Enam analis mengikuti pelatihan; BNPB menggunakan peta yang lolos uji; pimpinan menetapkan kelanjutan', 'Laporan 2')] if CEPAT else
      [('Des 2026', 'Penunjukan penanggung jawab', ''), ('Jan–Mar', 'Uji peta dan perjanjian', 'Laporan 1'), ('Apr–Jun', 'Pelatihan analis dan penayangan peta', 'Laporan 2'),
       ('Jul–Sep', 'Peta dengan pendampingan; uji terbatas bila disetujui', 'Laporan 3'), ('Okt–Des', 'Peta mandiri dan keputusan kelanjutan', 'Laporan 4')])
RS = [('kunci', 'Penguasaan data wilayah Indonesia oleh pihak luar', 'T'), ('satelit', 'Pelanggaran ketentuan data Sentinel Asia', 'T'),
      ('sasaran', 'Kesalahan peta dalam penyaluran bantuan', 'T'), ('jam', 'Keterlambatan peta tanggap darurat', 'S')]
_hd = lambda i, t, r: f'<div class="h2">{ik(i)}<b>{t}</b><em>{r}</em></div>'
_p = ''.join(f'<div class="pj"><img src="{{IMG:{g}}}"><i class="cp1">{c}</i><div class="jd"><b>{t}</b><span>{d}</span><i class="ml">Mulai {m}</i></div></div>' for g, c, t, d, m in PJ)
_o = ''.join(f'<div class="gl {k}"><b>{t}</b><div>' + ''.join(f'<span><i>{ik(i)}</i>{n}</span>' for i, n in x) + '</div></div>' for k, t, x in PL)
_n = len(TG)
_ti = ['', 'radar', 'centang'] if CEPAT else ['', 'radar', 'tim', 'cari', 'centang']
_t = ''.join(f'<div class="st">{f"<em>{ik('bendera')}{l}</em>" if l else ""}<div class="bk w{k if k < _n - 1 else 9}" style="height:{round(126 + (238 - 126) * k / (_n - 1))}px"><b>{w}</b><span>{d}</span>{ik(_ti[k]) if _ti[k] else ""}</div></div>' for k, (w, d, l) in enumerate(TG))
_r = ''.join(f'<div class="ro {TK[l][0]}"><i>{ik(i)}</i><span>{t}</span><div class="mt">' + ''.join(f'<u class="{"on" if q < TK[l][2] else ""}"></u>' for q in range(3)) + f'</div><b>{TK[l][1]}</b></div>' for i, t, l in RS)
fig('g-ringkas', f'''<div class="rz{" sk" if CEPAT else ""}">
<div class="b1"><div>{_hd('centang', 'Pelaksanaan Januari–Juni 2027' if CEPAT else 'Pelaksanaan 2027', 'Rincian di slide 4')}<div class="pjs">{_p}</div></div>
<div class="pn">{_hd('cari', 'Program lainnya', '')}{_o}</div></div>
<div class="b2"><div class="tg">{_hd('bendera', 'Timeline', 'Rincian di slide 5 dan 6')}<div class="sts">{_t}</div></div>
<div class="pn">{_hd('perisai', 'Risiko utama', 'Rincian di slide 7 dan 8')}<div class="ros">{_r}</div></div></div>
<div class="kp">{ik('sasaran')}<b>Keputusan pimpinan sampai Januari 2027</b>
<span><i>1</i>Penunjukan penanggung jawab</span><span><i>2</i>Uji peta Flores dan Aceh</span><span><i>3</i>Telaah hukum bersama BRIN</span></div></div>''')

# ================================================================ yang bisa direalisasikan
GR = [('j', 'Pelaksanaan 2027', 'Alat dan metode sudah tersedia', [
        ('radar', 'Peta tanggap darurat berbasis radar satelit', 'JMRSL telah membuat peta banjir <span class="nb">Aceh–Sumatra</span> 2025 dan gempa Flores 2026',
         'Data lapangan untuk uji akurasi serta perjanjian sebelum penggunaan pada bencana baru', 'Januari'),
        ('tim', 'Pelatihan analis dengan JMRSLPro', 'Perangkat lunak telah mencapai versi 31 dan memiliki buku pendamping',
         'Enam analis, komputer kerja, dan kepastian harga lisensi', 'Februari'),
        ('grafik', 'Pemantauan gerak tanah jangka panjang', 'JMRSLPro memuat metode PSInSAR; bahan mitra belum memuat contoh hasil di Indonesia',
         'Dua lokasi uji, yaitu satu kota pesisir dan satu gunung api', 'April')]),
      ('u', 'Uji Terbatas', 'Teknologi masih berupa prototipe', [
        ('ai', 'AI Disaster untuk zona bahaya dan rute evakuasi', 'Penerapan baru mencakup Chiba; model prediksi banjir belum tersedia',
         'Satu BPBD mitra dan data banjir Indonesia untuk pelatihan model', 'April'),
        ('angin', 'Indeks turbulensi untuk penerbangan bantuan', 'Angka akurasi belum tersedia; kinerja pada helikopter belum terbukti',
         'Satu latihan bersama BMKG dan AirNav di luar keputusan penerbangan', 'April'),
        ('pesawat', 'Radar CP-SAR pada pesawat udara', 'Uji terbang terakhir dalam bahan mitra berlangsung pada Maret 2018 di Sulawesi Selatan',
         'Kajian izin, pesawat, dan biaya tanpa penerbangan pada 2027', 'Juli')]),
      ('p', 'Pemantauan', 'Teknologi belum siap digunakan', [
        ('awan', 'Penyemaian awan dari darat', 'Rancangan masih tahap awal; jangkauan 300 sampai 500 meter berasal dari simulasi',
         'Hasil uji lapangan mitra dan penilaian BMKG', 'Menunggu'),
        ('balon', 'Radar pada balon stratosfer', 'Angka kinerja masih berupa target; mitra merencanakan uji lapangan di Jepang',
         'Laporan perkembangan dari mitra', 'Menunggu'),
        ('satelit', 'Mikrosatelit radar', 'Bahan mitra belum memuat jadwal peluncuran',
         'Laporan perkembangan dari mitra', 'Menunggu')])]
if CEPAT:
    GR[0] = ('j', 'Pelaksanaan<br>Jan–Jun 2027', GR[0][2], GR[0][3])
    GR[0][3][2] = GR[0][3][2][:3] + ('Satu lokasi uji di kota pesisir atau gunung api', 'Februari')
    GR[1] = ('u', 'Tahap Lanjutan', 'Menunggu keputusan dalam Laporan 2', [b[:4] + ('Menunggu',) for b in GR[1][3]])
    GR[1][3][2] = GR[1][3][2][:3] + ('Kajian izin, pesawat, dan biaya tanpa penerbangan', 'Menunggu')
_g, _no = '', 0
IU = {'j': 'centang', 'u': 'tunggu' if CEPAT else 'uji', 'p': 'mata'}
for a, t, d, br in GR:   # usulan di kanan berikon, nomor di kiri (pemilik 12 Des 2026)
    _b = ''
    for i, x, y, z, w in br:
        _no += 1
        _b += f'<div class="b"><u>{_no}</u><div class="n">{ik(i)}<b>{x}</b></div><span>{y}</span><span>{z}</span><em>{w}</em></div>'
    _g += f'<div class="gr {a}"><div class="br">{_b}</div><div class="lb"><i>{ik(IU[a])}</i><b>{t}</b><span>{d}</span></div></div>'
fig('g-realisasi', f'''<div class="rl"><div class="hd"><div><span>No</span><span>Program</span><span>Kondisi Saat Ini</span><span>Kebutuhan BNPB</span><span>Mulai</span></div><span>Usulan</span></div>{_g}</div>''')

# ================================================================ timeline (satuan kolom: bulan; 0 = Des 2026, 1..12 = Jan..Des 2027)
# Tiap baris: ikon, kegiatan, batang, kondisi awal, isi tiap laporan. Slide laporan memakai baris yang sama supaya urut (pemilik 12 Des 2026).
if CEPAT:
    BARIS = [('dok', 'Dasar kerja sama', [(0, 1, 'n', 'Penunjukan PIC'), (1, 4, 'n', 'Telaah hukum, penawaran harga, perjanjian'), (4, 7, 'n', 'Perbandingan harga lisensi')],
              'Belum ada perjanjian', ['Perjanjian dan penawaran harga', 'Perbandingan harga lisensi dengan perangkat lunak gratis']),
             ('radar', 'Peta tanggap darurat', [(1, 4, 'o', 'Uji akurasi peta Flores 2026 dan Aceh 2025'), (4, 7, 'n', 'Penggunaan pada bencana besar setelah lolos uji')],
              'Akurasi belum terukur', ['Hasil uji peta Flores dan Aceh', 'Akurasi dan waktu pengiriman peta terhadap batas 24 jam']),
             ('tim', 'Pelatihan analis BNPB', [(2, 4, 'n', 'Seleksi enam analis'), (4, 7, 'n', 'Pelatihan JMRSLPro dan penyusunan peta')],
              'Kemampuan belum terukur', ['Enam analis terpilih', 'Enam analis lulus pelatihan dan satu peta hasil pendampingan']),
             ('grafik', 'Pemantauan gerak tanah', [(2, 4, 'n', 'Penetapan satu lokasi uji'), (4, 7, 'n', 'Pengolahan data gerak tanah')],
              'Belum ada lokasi uji', ['Satu lokasi uji', 'Peta gerak tanah pertama']),
             ('tunggu', 'Tahap lanjutan', [(4, 7, 'u', 'Penyusunan usulan AI Disaster, indeks turbulensi, dan radar pesawat udara')],   # pemilik 12 Des 2026: "ini di 6 bulan gaada?"
              'Belum ada usulan', ['<u>Mulai April 2027</u>', 'Usulan uji dan kajian untuk keputusan pimpinan'])]
    LP = [('Laporan 1', 'akhir Maret 2027', 'Penggunaan peta pada bencana berikutnya'), ('Laporan 2', 'akhir Juni 2027', 'Kelanjutan kerja sama dan tahap lanjutan')]
else:
    N4, N7 = '<u>Mulai April 2027</u>', '<u>Mulai Juli 2027</u>'
    BARIS = [('dok', 'Dasar kerja sama', [(0, 1, 'n', 'Penunjukan PIC'), (1, 4, 'n', 'Telaah hukum bersama BRIN, penawaran harga, perjanjian'),
                                          (4, 7, 'n', 'Perbandingan harga lisensi dan izin uji terbatas'), (7, 13, 'n', 'Penyusunan rencana dan anggaran 2028')],
              'Belum ada perjanjian', ['Perjanjian dan penawaran harga', 'Perbandingan harga lisensi dan status izin', 'Rancangan rencana 2028', 'Rencana dan anggaran 2028']),
             ('radar', 'Peta tanggap darurat', [(1, 4, 'o', 'Uji akurasi peta Flores 2026 dan Aceh 2025'),
                                                (4, 13, 'n', 'Penggunaan pada setiap bencana besar setelah lolos uji, dengan usulan batas waktu 24 jam')],
              'Akurasi belum terukur', ['Hasil uji peta Flores dan Aceh', 'Akurasi dan waktu pengiriman peta', 'Akurasi dan waktu pengiriman peta', 'Rekapitulasi akurasi dan waktu pengiriman']),
             ('db', 'Integrasi dengan sistem BNPB', [(2, 4, 'n', 'Kesepakatan format data'), (4, 7, 'n', 'Penayangan peta di layar Dalops'),
                                                     (7, 13, 'n', 'Pengiriman peta secara otomatis ke layar Dalops')],
              'Belum terhubung', ['Kesepakatan format data', 'Peta tampil di layar Dalops', 'Awal pengiriman otomatis', 'Keandalan pengiriman otomatis']),
             ('tim', 'Pelatihan analis BNPB', [(2, 4, 'n', 'Seleksi enam analis'), (4, 7, 'n', 'Pelatihan dasar JMRSLPro'),
                                               (7, 10, 'n', 'Penyusunan peta dengan pendampingan'), (10, 13, 'n', 'Penyusunan peta secara mandiri')],
              'Kemampuan belum terukur', ['Enam analis terpilih', 'Enam analis lulus pelatihan dasar', 'Dua peta dengan pendampingan', 'Satu peta mandiri']),
             ('grafik', 'Pemantauan gerak tanah', [(4, 7, 'n', 'Penetapan dua lokasi uji'), (7, 10, 'n', 'Pengolahan data gerak tanah'),
                                                   (10, 13, 'o', 'Verifikasi dengan alat di lapangan')],
              'Belum ada lokasi uji', [N4, 'Dua lokasi uji', 'Peta gerak tanah pertama', 'Hasil verifikasi dengan alat lapangan']),
             ('ai', 'AI Disaster dan indeks turbulensi', [(4, 7, 'n', 'Persiapan data dan kriteria uji'),
                                                          (7, 13, 'u', 'Uji AI Disaster di satu BPBD dan indeks turbulensi dalam satu latihan')],
              'Masih prototipe', [N4, 'Data dan kriteria uji', 'Hasil sementara uji terbatas', 'Hasil akhir uji terbatas']),
             ('pesawat', 'Radar pesawat udara', [(7, 13, 'u', 'Kajian izin, pesawat, dan biaya tanpa penerbangan')],
              'Belum ada kajian', [N7, N7, 'Kajian awal izin dan biaya', 'Hasil akhir kajian'])]
    LP = [('Laporan 1', 'akhir Maret 2027', 'Penggunaan peta pada bencana berikutnya'), ('Laporan 2', 'akhir Juni 2027', 'Pilihan perangkat lunak dan pelaksanaan uji terbatas'),
          ('Laporan 3', 'akhir September 2027', 'Kelanjutan uji terbatas'), ('Laporan 4', 'pertengahan Desember 2027', 'Kelanjutan kerja sama pada 2028')]
BLN = ['Des', 'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'][:V + 1]
NB = V + 1
_h = '<div class="q q0"><b>2026</b></div>' + ''.join(f'<div class="q"><b>Triwulan {r} 2027</b></div>' for r in ('I', 'II', 'III', 'IV')[:len(LP)])
_m = ''.join(f'<span>{b}</span>' for b in BLN)
_u = ''.join(f'<u style="left:{k / NB * 100}%"></u>' for k in range(1, NB, 3))
_b = ''
for i, t, bb, _, _ in BARIS:
    _b += f'<div class="bl"><div class="nm">{ik(i)}<b>{t}</b></div><div class="tr">{_u}' + ''.join(
        f'<div class="bar {c}" style="grid-column:{a + 1}/{z + 1}"><span>{x}</span></div>' for a, z, c, x in bb) + '</div></div>'
_l = ''.join(f'<div class="lp"><div class="tp">{ik("dok")}<b>{a}</b><em>{b if CEPAT else b.replace(" 2027", "").replace("Desember", "Des")}</em></div><span>{c}</span></div>' for a, b, c in LP)
_lg = f'<span><i class="u"></i>{"Bahan keputusan" if CEPAT else "Menunggu persetujuan"} dalam Laporan 2</span>'
fig('g-timeline', f'''<div class="tm2{" sk" if CEPAT else ""}"><div class="kep"><div class="nm0">Kegiatan</div><div class="qs">{_h}</div></div>
<div class="bln"><div></div><div class="ms">{_m}</div></div><div class="isi">{_b}</div>
<div class="lpr"><div class="nm">{ik('bendera')}<b>Keputusan pimpinan</b></div><div class="lps"><div></div>{_l}</div></div>
<div class="lgn"><span><i class="n"></i>Kegiatan utama</span><span><i class="o"></i>Uji dan verifikasi</span>{_lg}</div></div>''')

# ================================================================ laporan triwulanan (baris = baris timeline)
_lt = ''.join(f'<tr><td class="rs"><div>{ik(i)}<b>{a}</b></div></td><td class="aw">{k}</td>' + ''.join(f'<td>{x}</td>' for x in c) + '</tr>' for i, a, _, k, c in BARIS)
_w = (20, 14, 66 / len(LP)) if not CEPAT else (24, 18, 29)
_th = ''.join(f'<th style="width:{_w[2]}%">{a}<small>{b}</small></th>' for a, b, _ in LP)
fig('g-laporan', f'''<div class="ltx{" sk" if CEPAT else ""}"><table class="tb"><thead><tr><th style="width:{_w[0]}%">Kegiatan</th><th style="width:{_w[1]}%">Kondisi awal<small>Desember 2026</small></th>{_th}</tr></thead>
<tbody>{_lt}<tr class="kpt"><td class="rs" colspan="2"><div>{ik('bendera')}<b>Keputusan pimpinan</b></div></td>{"".join(f"<td><b>{c}</b></td>" for _, _, c in LP)}</tr></tbody></table>
<div class="ct">{ik('dok')}<span><b>Format laporan:</b> dua halaman. Halaman pertama memuat hasil kegiatan dan keputusan; halaman kedua memuat contoh peta, hasil uji, dan perubahan risiko.</span></div></div>''')

# ================================================================ kecepatan citra
KJ = [('Erupsi Lewotobi Laki-laki', '17 Juni 2025', 4, 'EOS-04, 21 Jun', 10, 'ALOS-2, 27 Jun'),
      ('Banjir dan longsor Aceh–Sumatra', '28 November 2025', 0, 'Sentinel-1, 28 Nov, Sumatra Utara', 4, 'ALOS-2, 2 Des, Aceh'),
      ('Gempa Flores M7,7', '15 Agustus 2026', 3, 'Sentinel-1, 18 Agu', 8, 'ALOS-4, 23 Agu')]
X0, XW = 16, 74


def px(h):
    return X0 + h / 10 * XW


_d = ''
for n, tg, a, la, b, lb in KJ:
    _d += (f'<div class="ev"><div class="nj"><b>{n}</b><span>{tg}</span></div><div class="gs">'
           f'<i class="ln" style="left:{px(a)}%;width:{px(b) - px(a)}%"></i>'
           f'<div class="dt a" style="left:{px(a)}%"><b>{a}</b><span>{la}</span></div>'
           f'<div class="dt b" style="left:{px(b)}%"><b>{b}</b><span>{lb}</span></div></div></div>')
_ax = ''.join(f'<span style="left:{px(h)}%">{h}{" hari" if h == 10 else ""}</span>' for h in range(0, 11, 2))
SY = [('bolt', 'Penggunaan citra radar tercepat', 'JMRSL mengolah citra <span class="nb">Sentinel-1</span> atau <span class="nb">EOS-04</span> tanpa menunggu ALOS.'),
      ('jam', 'Peta awal dalam 24 jam', 'Perhitungan waktu mulai saat citra tersedia. Bahan mitra belum memuat lama pengerjaan peta.'),
      ('db', 'Citra pembanding terbaru', 'Citra pembanding Aceh berasal dari April 2022, sedangkan Flores dari 2021 dan 2022.'),
      ('centang', 'Uji akurasi dengan data lapangan', 'BNPB telah memverifikasi 51.591 dari 102.384 rumah di Flores per 8 September 2026.')]
_s = ''.join(f'<div class="s"><div class="ic">{ik(i)}</div><div><b>{a}</b><span>{b}</span></div></div>' for i, a, b in SY)
fig('g-cepat', f'''<div class="cp"><div class="ki"><div class="kt gf">{kepala('jam', 'Ketersediaan citra radar setelah kejadian (hari)')}
<div class="lg3"><span><i class="a"></i>Citra radar pertama di Sentinel Asia</span><span><i class="b"></i>Citra ALOS untuk peta JMRSL</span></div>
<div class="plot">{_d}<div class="ax"><div></div><div class="gx">{_ax}</div></div></div></div>
<div class="kt ft"><div class="im3"><div class="im"><img src="{{IMG:aceh-sebelum.jpg}}"><span>Pembanding: 12 April 2022</span></div>
<div class="im"><img src="{{IMG:aceh-sesudah.jpg}}"><span>Sesudah: 2 Desember 2025</span></div>
<div class="im"><img src="{{IMG:aceh-genangan.jpg}}"><span>Genangan (biru), longsor (panah)</span></div></div>
<div class="tx"><b>Meureudu, Aceh.</b> JMRSL membandingkan dua citra dengan selang 3,6 tahun sehingga perubahan sebelum banjir dapat terhitung sebagai dampak.</div></div></div>
<div class="kt sy">{kepala('sasaran', 'Syarat teknis BNPB')}<div class="ls">{_s}</div></div></div>''')

# ================================================================ risiko
HUK = 'Biro Hukum, Organisasi, dan Kerja Sama'
RK = [('kunci', 'Penguasaan data wilayah Indonesia oleh pihak luar', 'JMRSL dan PT HGS mengolah data; situs JMRSL memuat laporannya secara terbuka', 'T',
       'Perjanjian menetapkan BNPB sebagai pemilik peta dan mewajibkan izin publikasi', HUK),
      ('satelit', 'Pelanggaran ketentuan data Sentinel Asia', 'Sentinel Asia membatasi data untuk kegiatan nonkomersial, sedangkan lisensi JMRSLPro berbayar', 'T',
       'Peta tanggap darurat tetap tanpa biaya; BNPB hanya membayar pelatihan atau perangkat lunak', HUK),
      ('sasaran', 'Kesalahan peta dalam penyaluran bantuan', 'Bahan mitra belum memuat perbandingan peta dengan data lapangan Indonesia', 'T',
       'Peta berstatus indikasi awal sampai uji Flores dan Aceh membuktikan akurasinya', 'Pusdatinkom'),
      ('jam', 'Keterlambatan peta tanggap darurat', 'Citra ALOS tersedia 4 sampai 10 hari setelah tiga bencana di Indonesia', 'S',
       'Perjanjian memuat batas waktu 24 jam; BNPB tetap menggunakan peta BRIN', 'Dit. KPOD'),
      ('rantai', 'Ketergantungan pada satu laboratorium dan satu perusahaan', 'JMRSL dan PT HGS memegang perangkat lunak, lisensi, dan tenaga ahli', 'S',
       'Analis BNPB menyusun peta secara mandiri; BNPB meminta citra langsung kepada Sentinel Asia', 'Pusdatinkom'),
      ('dok', 'Pelaksanaan kegiatan sebelum izin lengkap', 'Riset asing dan survei udara wajib berizin; pengadaan citra resolusi tinggi melalui BRIN di luar masa darurat', 'S',
       'BRIN terlibat sejak telaah hukum; penerbangan menunggu izin keamanan', HUK),
      ('uang', 'Ketidakpastian biaya dan pengadaan', 'Bahan mitra belum memuat harga; PT HGS mengusulkan sekaligus menjual lisensi', 'S',
       'BNPB meminta penawaran tertulis dan membandingkannya dengan perangkat lunak gratis', 'Biro SDM dan Umum'),
      ('ai', 'Tumpang tindih dengan sistem yang ada', 'Zona bahaya AI Disaster serupa dengan InaRISK; indeks turbulensi bersinggungan dengan layanan BMKG', 'R',
       'BMKG dan pengelola InaRISK menilai hasil uji sebelum penerapan', 'Pusdatinkom')]
if CEPAT:
    RK[4] = RK[4][:4] + ('Analis BNPB berlatih menyusun peta; BNPB meminta citra langsung kepada Sentinel Asia', RK[4][5])
_rk = ''.join(f'<tr><td class="rs"><div>{ik(i)}<b>{a}</b></div></td><td>{b}</td><td class="c"><em class="tk {TK[t][0]}">{TK[t][1]}</em></td><td>{m}</td><td class="pj">{p}</td></tr>'
              for i, a, b, t, m, p in RK)
fig('g-risiko', f'''<div class="rkx"><table class="tb"><thead><tr><th style="width:21%">Risiko</th><th style="width:29%">Penyebab</th><th style="width:7%">Tingkat</th>
<th style="width:29%">Mitigasi</th><th style="width:14%">Usulan PIC</th></tr></thead><tbody>{_rk}</tbody></table></div>''')

dasar = AD.read_text(encoding='utf-8').split('<style>', 1)[1].split('/* ringkasan */', 1)[0]
SIM = ('<symbol id="i-pesawat" viewBox="0 0 24 24"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></symbol>'
       '<symbol id="i-uji" viewBox="0 0 24 24"><path d="M10 2v7.5a2 2 0 0 1-.2.9L4.7 20.5a1 1 0 0 0 .9 1.5h12.8a1 1 0 0 0 .9-1.5l-5.1-10.1a2 2 0 0 1-.2-.9V2"/><path d="M8.5 2h7"/><path d="M7 16h10"/></symbol>'
       '<symbol id="i-mata" viewBox="0 0 24 24"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.500 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></symbol>'
       '<symbol id="i-tunggu" viewBox="0 0 24 24"><path d="M5 22h14"/><path d="M5 2h14"/><path d="M17 22v-4.200a2 2 0 0 0-.6-1.400L12 12l-4.400 4.400a2 2 0 0 0-.6 1.400V22"/><path d="M7 2v4.200a2 2 0 0 0 .6 1.400L12 12l4.400-4.400a2 2 0 0 0 .6-1.400V2"/></symbol>'
       '<symbol id="i-satelit" viewBox="0 0 24 24"><path d="M13 7 9 3 5 7l4 4"/><path d="m17 11 4 4-4 4-4-4"/><path d="m8 12 4 4 6-6-4-4Z"/><path d="m16 8 3-3"/><path d="M9 21a6 6 0 0 0-6-6"/></symbol>'
       '<symbol id="i-balon" viewBox="0 0 24 24"><ellipse cx="12" cy="9" rx="9.5" ry="5.5"/><path d="M2.8 9h18.4"/><path d="M9 14.3v3.2h6v-3.2"/></symbol>'
       '<symbol id="i-rantai" viewBox="0 0 24 24"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></symbol>')
sym = SIM + HB.read_text(encoding='utf-8').split('{IKON}', 1)[1].split('</svg>\n', 1)[0]
CSS = (DI / 'gaya.css').read_text(encoding='utf-8')
(DI / 'gambar.html').write_text('<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Diagram roadmap JMRSL</title>'
    f'<style>{dasar}{CSS}</style></head><body><svg width="0" height="0" style="position:absolute">{{IKON}}{sym}</svg>\n' + '\n'.join(F.values()) + '\n</body></html>', encoding='utf-8')
print('figur', len(F))
