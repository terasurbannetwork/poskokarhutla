# Laporan QA deck Rakor Antisipasi Bencana Hidrometeorologi 301126

Berkas `Rakor Antisipasi Bencana Hidrometeorologi 301126.pptx` dan `Rakor Antisipasi Bencana Hidrometeorologi 301126.pdf`, spek `rakor-hidromet-301126`, diperiksa 29-11-2026 23.11 WIB.
Vonis: **LOLOS**. Kosakata vonis LOLOS dan GAGAL mengikuti qa/periksa.py (Buku Pegangan S39); LULUS, GAGAL RINGAN, dan GAGAL BERAT hanya untuk pindaian anti-AI per bab naskah.

Pesan kunci: Puncak musim hujan menuntut penetapan status Siaga Darurat dini sebagai jembatan dukungan pusat ke daerah, kesiapsiagaan 259 desa terisolir, serta pengawalan 4 provinsi status Awas.

| Kelompok | Pemeriksaan | Vonis | Rincian |
| --- | --- | --- | --- |
| Font | pdffonts PDF deck hanya Roboto | LOLOS | Roboto-Bold, Roboto-BoldItalic, Roboto-Italic, Roboto-Regular |
| Font | qa/periksa.py D-4 Font hanya Roboto | LOLOS | – |
| Font | qa/periksa.py D-5 Huruf terkecil | LOLOS | – |
| Font | qa/periksa.py D-23 Glif di luar Roboto nol | LOLOS | – |
| Ikon | Gambar raster hanya logo, foto Commons, peta dasar, dan ikon (S37) | LOLOS | – |
| Ikon | Ikon garis dari registri tema.json ikon dalam lingkaran (B5.14; konsep asing ditolak saat membangun) | LOLOS | 102 ikon; D-25 asal ikon per berkas masih antre di qa/cakupan.json |
| Tata letak | Gerbang mesin deck scripts/periksa.py (footer, nomor, garis bingkai, batas 6 pt, D-17 PDF, D-22, D-24, D-8) | LOLOS | 36 slide, huruf terkecil 6.5 pt, 1911 angka, judul PDF [2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 2, 2, 1, 2, 2, 1, 1, 1, 1, 2, 2, 1, 2, 2] baris |
| Tata letak | qa/periksa.py T-2 Jumlah halaman PDF = dokumen asal | LOLOS | – |
| Tata letak | qa/periksa.py D-17 Judul paling banyak 2 baris, tanpa teks terpotong | LOLOS | – |
| Tata letak | qa/periksa.py T-6 Kerangka slide (Buku Pegangan: garis y95 dan y507,6, nomor halaman, pil CUT OFF di slide data) | LOLOS | – |
| Tata letak | qa/periksa.py T-7 Teks slide tidak beririsan; isi >= 7 pt dari tepi bawah panel (Buku Pegangan Alur kerja 4) | LOLOS | – |
| Tata letak | qa/periksa.py D-14 Label keyakinan di tabel dan kartu | LOLOS | – |
| Tata letak | qa/periksa.py D-9 Hex di luar tema.json nol | LOLOS | – |
| Tata letak | qa/periksa.py D-16 Format angka id-ID | LOLOS | – |
| Tata letak | qa/periksa.py D-22 Angka ketikan nol | LOLOS | – |
| Tata letak | qa/periksa.py D-6 Angka silang | LOLOS | – |
| Tata letak | Garis besar: pesan_kunci, lalu pesan, jenis_slide S35, judul_bentuk S7 tiap slide isi (S34) | LOLOS | – |
| Tata letak | Tiap slide isi selain navigasi memuat grafik native, tabel native, atau peta (S36) | LOLOS | – |
| Tata letak | Dua slide isi berurutan tidak berjenis sama, kecuali seri dan lampiran (S35) | LOLOS | navigasi > peta > grafik > panel > tabel > matriks > grafik > tabel > grafik > tabel > grafik > tabel > panel > rekomendasi |
| Tata letak | Judul slide isi tidak kembar setelah angka dibuang (S6) | LOLOS | – |
| Tata letak | Paling banyak 6 butir per kotak teks (S38) | LOLOS | – |
| Anti-AI | qa/periksa.py D-1 Em dash nol | LOLOS | – |
| Anti-AI | qa/periksa.py D-2 Titik tengah nol | LOLOS | – |
| Anti-AI | qa/periksa.py D-3 Emoji nol | LOLOS | – |
| Anti-AI | qa/periksa.py D-10 Istilah terlarang nol | LOLOS | – |
| Anti-AI | qa/periksa.py T-4 Bebas AI slop (ANTI-SLOP.md, qa/slop.py ambang final) | LOLOS | – |
| Anti-AI | qa/periksa.py T-8 Ambang anti-AI per bab dan slide: vonis LULUS (Buku Pegangan Angka & copy; qa/slop.py AMBANG_KODE) | LOLOS | – |

## Garis besar (S6, S34)

Judul dibaca berurutan sebagai ringkasan sebelum dikirim.

| Slide | Jenis | Judul | Pesan |
| --- | --- | --- | --- |
| 1 | sampul | – | – |
| 2 | daftar-isi | – | – |
| 3 | pembatas-seksi | – | – |
| 4 | navigasi; deskriptif | Puncak hujan akhir November menuntut aksi dini kepala daerah dan penetapan status Siaga Darurat | Ringkasan kondisi hidrometeorologi s.d. 29 November 2026 serta kesiapsiagaan per provinsi. |
| 5 | peta; temuan | Sebanyak {{angka:bnpb28.total}} kejadian bencana tercatat hingga 28 November 2026 dengan dominasi {{angka:bnpb28.hidro_pct/fmt=2}}% hidrometeorologi | Hingga 28 November 2026 tercatat 2.498 kejadian bencana di seluruh Indonesia dengan dominasi hidrometeorologi. |
| 6 | grafik; temuan | Jawa Barat mencatat {{angka:hid.jabar}} kejadian dan Jawa Tengah {{angka:hid.jateng}} kejadian basah, disertai {{angka:koord29.kej}} kejadian hingga 29 November | Komposisi banjir, cuaca ekstrem, dan longsor berbeda antarprovinsi disertai 25 kejadian baru hingga 29 November. |
| 7 | panel; temuan | BMKG menetapkan {{angka:bmkg.siaga_prov}} provinsi Siaga sepekan dan {{angka:bmkg.das3_awas}} kabupaten Awas Dasarian III dengan hujan mencapai {{angka:bmkg.bali_mm/fmt=1}} mm | Pengamatan hujan ekstrem dan peringatan sepekan serta Dasarian III BMKG menuntut kewaspadaan pemda. |
| 8 | tabel; temuan | Prakiraan {{angka:prak.jam}} jam menandai {{angka:prak.awas_prov}} provinsi berstatus Awas dan {{angka:prak.siaga_prov}} provinsi Siaga dengan {{angka:prak.kej_aktif}} kejadian aktif | Prakiraan 72 jam menempatkan empat provinsi pada status Awas banjir. |
| 9 | pembatas-seksi | – | – |
| 10 | matriks; temuan | Sebanyak {{angka:dep1.ikd_rendah}} dari {{angka:dep1.kab_ikd}} kab/kota masih berkapasitas rendah di tengah {{angka:dep1.papar_bjr_jt/fmt=1}} juta jiwa terpapar banjir | Pemetaan InaRISK menunjukkan ketimpangan paparan penduduk terhadap Indeks Kapasitas Daerah per provinsi. |
| 11 | grafik; temuan | Sebanyak {{angka:dep2.kab_siaga}} kab/kota rawan dan {{angka:dep2.desa_isolir}} desa terisolir diperkuat {{angka:ews.sirene}} sirene EWS di {{angka:ews.prov}} provinsi serta Apel Kesiapsiagaan | Kabupaten rawan puncak musim dan 259 desa terisolir diperkuat dengan Apel Kesiapsiagaan dan 99 sirene EWS. |
| 12 | tabel; temuan | Sebanyak {{angka:dep3.sk_aktif}} SK keadaan darurat aktif di {{angka:dep3.sk_prov}} provinsi dengan penguatan sistem komando Pusdalops | Sebanyak 115 SK darurat aktif di 25 provinsi dan 5 provinsi/21 kab/kota terpetakan Siaga Darurat Pusdalops. |
| 13 | grafik; temuan | Operasi modifikasi cuaca Aceh mencatat {{angka:omc28.sorti}} sorti dan memangkas curah hujan {{angka:omc28.hujan_turun/fmt=2}}% serta kejadian {{angka:omc28.kej_turun/fmt=2}}% | Operasi Modifikasi Cuaca di Aceh menurunkan curah hujan 26,97% dan kejadian bencana 50,91% hingga 28 November. |
| 14 | tabel; temuan | Penyiagaan logistik dan peralatan mencapai {{angka:dep4.perahu}} perahu serta {{angka:dep4.pompa}} pompa di {{angka:dep4.lg_prov}} provinsi dengan {{angka:dep4.pra_prov}} profil pra-pemusim | Persediaan logistik dan peralatan BPBD/Poslog mencakup 65 perahu dan 266 pompa di 10 provinsi serta 27 provinsi pra-pemusim. |
| 15 | grafik; temuan | Kerusakan 2026 menembus {{angka:bnpb28.rtot}} unit rumah dan {{angka:bnpb28.fasum}} fasilitas umum dengan {{angka:dep5.trans_prov}} provinsi berstatus Transisi Pemulihan | Kerusakan rumah hingga 28 November mencapai 162.164 unit disertai 4.533 fasilitas umum dengan 8 provinsi berstatus Transisi. |
| 16 | pembatas-seksi | – | – |
| 17 | tabel; temuan | Status Siaga Darurat menjembatani kesiapsiagaan dan tanggap darurat dengan penetapan berjenjang dalam {{angka:dar.jam_rakor}} jam | Status Siaga Darurat menjembatani fase kesiapsiagaan dan tanggap darurat agar dukungan pusat masuk lebih awal. |
| 18 | panel; temuan | Dukungan pusat bagi {{angka:nas.prov}} provinsi dipadukan lintas kementerian dan lembaga saat Siaga hingga Tanggap Darurat | Bentuk dukungan pusat dan daerah dipadukan lintas K/L untuk daerah yang menetapkan status darurat. |
| 19 | pembatas-seksi | – | – |
| 20 | rekomendasi; temuan | Sebanyak {{angka:rek.jumlah}} arahan operasional Kepala BNPB kepada Gubernur serta Bupati dan Walikota menghadapi puncak musim hujan 2026/2027 | Lima penekanan arahan Kepala BNPB dan tindak lanjut konkret bagi seluruh Kepala Daerah. |
| 21 | penutup | – | – |
| 22 | lampiran; deskriptif | Lampiran bencana 2026 dan prakiraan {{angka:prak.jam}} jam ({{angka:nas.prov}} provinsi) | Lampiran kejadian 28 November 2026, rincian DIBI, dan prakiraan per 38 provinsi. |
| 23 | lampiran; deskriptif | Lampiran bencana 2026 dan prakiraan {{angka:prak.jam}} jam ({{angka:nas.prov}} provinsi) (lanjutan 2/3) | Lampiran kejadian 28 November 2026, rincian DIBI, dan prakiraan per 38 provinsi. |
| 24 | lampiran; deskriptif | Lampiran bencana 2026 dan prakiraan {{angka:prak.jam}} jam ({{angka:nas.prov}} provinsi) (lanjutan 3/3) | Lampiran kejadian 28 November 2026, rincian DIBI, dan prakiraan per 38 provinsi. |
| 25 | lampiran; deskriptif | Lampiran risiko dan kapasitas serta desa terisolir ({{angka:nas.prov}} provinsi) | Lampiran paparan risiko, IKD, desa terisolir, dan BPBD seluruh 38 provinsi. |
| 26 | lampiran; deskriptif | Lampiran risiko dan kapasitas serta desa terisolir ({{angka:nas.prov}} provinsi) (lanjutan 2/3) | Lampiran paparan risiko, IKD, desa terisolir, dan BPBD seluruh 38 provinsi. |
| 27 | lampiran; deskriptif | Lampiran risiko dan kapasitas serta desa terisolir ({{angka:nas.prov}} provinsi) (lanjutan 3/3) | Lampiran paparan risiko, IKD, desa terisolir, dan BPBD seluruh 38 provinsi. |
| 28 | lampiran; deskriptif | Lampiran status darurat aktif dan OMC ({{angka:nas.prov}} provinsi) | Lampiran SK status darurat aktif dan operasi modifikasi cuaca seluruh 38 provinsi. |
| 29 | lampiran; deskriptif | Lampiran status darurat aktif dan OMC ({{angka:nas.prov}} provinsi) (lanjutan 2/3) | Lampiran SK status darurat aktif dan operasi modifikasi cuaca seluruh 38 provinsi. |
| 30 | lampiran; deskriptif | Lampiran status darurat aktif dan OMC ({{angka:nas.prov}} provinsi) (lanjutan 3/3) | Lampiran SK status darurat aktif dan operasi modifikasi cuaca seluruh 38 provinsi. |
| 31 | lampiran; deskriptif | Lampiran stok logistik BPBD dan pra-pemusim ({{angka:nas.prov}} provinsi) | Lampiran stok logistik BPBD dan profil pra-pemusim seluruh 38 provinsi. |
| 32 | lampiran; deskriptif | Lampiran stok logistik BPBD dan pra-pemusim ({{angka:nas.prov}} provinsi) (lanjutan 2/3) | Lampiran stok logistik BPBD dan profil pra-pemusim seluruh 38 provinsi. |
| 33 | lampiran; deskriptif | Lampiran stok logistik BPBD dan pra-pemusim ({{angka:nas.prov}} provinsi) (lanjutan 3/3) | Lampiran stok logistik BPBD dan profil pra-pemusim seluruh 38 provinsi. |
| 34 | lampiran; deskriptif | Lampiran kerusakan rumah dan transisi pemulihan ({{angka:nas.prov}} provinsi) | Lampiran kerusakan rumah dan SK Transisi Darurat ke Pemulihan seluruh 38 provinsi. |
| 35 | lampiran; deskriptif | Lampiran kerusakan rumah dan transisi pemulihan ({{angka:nas.prov}} provinsi) (lanjutan 2/3) | Lampiran kerusakan rumah dan SK Transisi Darurat ke Pemulihan seluruh 38 provinsi. |
| 36 | lampiran; deskriptif | Lampiran kerusakan rumah dan transisi pemulihan ({{angka:nas.prov}} provinsi) (lanjutan 3/3) | Lampiran kerusakan rumah dan SK Transisi Darurat ke Pemulihan seluruh 38 provinsi. |
