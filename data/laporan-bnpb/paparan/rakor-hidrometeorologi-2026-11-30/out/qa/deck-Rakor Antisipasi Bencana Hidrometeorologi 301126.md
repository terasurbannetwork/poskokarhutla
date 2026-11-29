# Laporan QA deck Rakor Antisipasi Bencana Hidrometeorologi 301126

Berkas `Rakor Antisipasi Bencana Hidrometeorologi 301126.pptx` dan `Rakor Antisipasi Bencana Hidrometeorologi 301126.pdf`, spek `rakor-hidromet-301126`, diperiksa 29-11-2026 20.59 WIB.
Vonis: **LOLOS**. Kosakata vonis LOLOS dan GAGAL mengikuti qa/periksa.py (Buku Pegangan S39); LULUS, GAGAL RINGAN, dan GAGAL BERAT hanya untuk pindaian anti-AI per bab naskah.

Pesan kunci: Puncak musim hujan menuntut penetapan status siaga darurat lebih dini, penyelarasan stok logpal dan OMC per provinsi, serta pengawalan 5 provinsi berstatus Awas.

| Kelompok | Pemeriksaan | Vonis | Rincian |
| --- | --- | --- | --- |
| Font | pdffonts PDF deck hanya Roboto | LOLOS | Roboto-Bold, Roboto-BoldItalic, Roboto-Italic, Roboto-Regular |
| Font | qa/periksa.py D-4 Font hanya Roboto | LOLOS | – |
| Font | qa/periksa.py D-5 Huruf terkecil | LOLOS | – |
| Font | qa/periksa.py D-23 Glif di luar Roboto nol | LOLOS | – |
| Ikon | Gambar raster hanya logo, foto Commons, peta dasar, dan ikon (S37) | LOLOS | – |
| Ikon | Ikon garis dari registri tema.json ikon dalam lingkaran (B5.14; konsep asing ditolak saat membangun) | LOLOS | 97 ikon; D-25 asal ikon per berkas masih antre di qa/cakupan.json |
| Tata letak | Gerbang mesin deck scripts/periksa.py (footer, nomor, garis bingkai, batas 6 pt, D-17 PDF, D-22, D-24, D-8) | LOLOS | 35 slide, huruf terkecil 6.5 pt, 1815 angka, judul PDF [2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2] baris |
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
| Tata letak | Dua slide isi berurutan tidak berjenis sama, kecuali seri dan lampiran (S35) | LOLOS | navigasi > peta > grafik > panel > tabel > matriks > grafik > tabel > grafik > tabel > grafik > panel > rekomendasi |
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
| 4 | navigasi; deskriptif | Puncak hujan akhir November mengaktifkan kesiapsiagaan lima kedeputian BNPB di seluruh provinsi | Ringkasan eksekutif kondisi hidrometeorologi dan kesiapsiagaan lima kedeputian BNPB. |
| 5 | peta; temuan | Sebanyak {{angka:hid.total}} kejadian hidrometeorologi basah tercatat pada 2026; tiga provinsi di Jawa menyumbang {{angka:hid.top3_pct/fmt=1}}% total kejadian | Sebaran kejadian hidrometeorologi basah 2026 per provinsi terpusat di Jawa dan Sumatera bagian utara. |
| 6 | grafik; temuan | Jawa Barat mencatat {{angka:hid.jabar}} kejadian dan Jawa Tengah {{angka:hid.jateng}}, sedangkan banjir mendominasi Sumatera Utara dan Aceh | Komposisi banjir, cuaca ekstrem, dan tanah longsor berbeda antarprovinsi. |
| 7 | panel; temuan | BMKG menetapkan {{angka:bmkg.siaga_prov}} provinsi Siaga hujan lebat hingga awal Desember 2026; curah hujan pengamatan menembus {{angka:bmkg.bali_mm/fmt=1}} mm di Bali | Pengamatan hujan ekstrem dan dinamika atmosfer BMKG menuntut kewaspadaan di 17 provinsi Siaga. |
| 8 | tabel; temuan | Prakiraan {{angka:prak.jam}} jam menandai {{angka:prak.awas_prov}} provinsi berstatus Awas dan {{angka:prak.siaga_prov}} provinsi Siaga dengan {{angka:prak.kej_aktif}} kejadian aktif | Prakiraan 72 jam menempatkan lima provinsi pada status Awas banjir. |
| 9 | pembatas-seksi | – | – |
| 10 | matriks; temuan | Deputi Sistem dan Strategi mencatat {{angka:dep1.ikd_rendah}} dari {{angka:dep1.kab_ikd}} kab/kota masih berkapasitas rendah di tengah {{angka:dep1.papar_bjr_jt/fmt=1}} juta jiwa terpapar banjir | Deputi 1 memetakan ketimpangan antara paparan penduduk dan Indeks Kapasitas Daerah per provinsi. |
| 11 | grafik; temuan | Deputi Pencegahan memetakan {{angka:dep2.kab_siaga}} kab/kota rawan puncak musim hujan dan {{angka:dep2.desa_isolir}} desa rawan terisolir dengan dukungan {{angka:dep2.bpbd}} kantor BPBD | Deputi 2 memetakan kabupaten rawan puncak musim dan desa terisolir yang memerlukan rute alternatif. |
| 12 | pembatas-seksi | – | – |
| 13 | tabel; temuan | Deputi Penanganan Darurat mencatat {{angka:dep3.sk_aktif}} SK status darurat hidrometeorologi aktif di {{angka:dep3.sk_prov}} provinsi per 30 November 2026 | Deputi 3 memantau 115 SK status darurat hidrometeorologi basah aktif per 30 November 2026. |
| 14 | grafik; temuan | BNPB dan BMKG melaksanakan {{angka:dep3.omc_ch}} operasi modifikasi cuaca pengurangan hujan serta {{angka:dep3.omc_bnpb}} dukungan OMC di {{angka:dep3.omc_prov}} provinsi | BNPB menggerakkan Operasi Modifikasi Cuaca untuk pengurangan curah hujan di provinsi rawan banjir. |
| 15 | tabel; temuan | Deputi Logistik dan Peralatan menyiagakan {{angka:dep4.perahu}} perahu dan {{angka:dep4.pompa}} pompa di {{angka:dep4.lg_prov}} provinsi serta memetakan kebutuhan di {{angka:dep4.pra_prov}} provinsi | Deputi 4 memetakan stok penyangga logistik dan peralatan serta kebutuhan pra-pemusim per provinsi. |
| 16 | grafik; temuan | Deputi Rehabilitasi dan Rekonstruksi menghadapi beban {{angka:dep5.rb}} rumah rusak berat, {{angka:dep5.rs}} rusak sedang, dan {{angka:dep5.rr}} rusak ringan sepanjang 2026 | Deputi 5 mengawal pemulihan kerusakan rumah akibat banjir dan longsor 2026 serta transisi darurat. |
| 17 | pembatas-seksi | – | – |
| 18 | panel; temuan | Kesiapsiagaan hidrometeorologi basah memadukan peran {{angka:nas.prov}} provinsi, K/L, dan {{angka:nas.deputi}} kedeputian BNPB | Pembagian peran yang jelas antara pemerintah pusat dan daerah mencegah tumpang tindih saat puncak hujan. |
| 19 | rekomendasi; temuan | Sebanyak {{angka:rek.jumlah}} langkah kesiapsiagaan disepakati Kemendagri bersama kementerian terkait serta seluruh gubernur dan bupati/walikota | Lima keputusan operasional yang diminta dari peserta Rapat Koordinasi. |
| 20 | penutup | – | – |
| 21 | lampiran; deskriptif | Lampiran data kejadian hidrometeorologi basah 2026 dan prakiraan {{angka:prak.jam}} jam seluruh {{angka:nas.prov}} provinsi | Lampiran kondisi hidrometeorologi dan prakiraan per provinsi (seluruh 38 provinsi). |
| 22 | lampiran; deskriptif | Lampiran data kejadian hidrometeorologi basah 2026 dan prakiraan {{angka:prak.jam}} jam seluruh {{angka:nas.prov}} provinsi (lanjutan 2/3) | Lampiran kondisi hidrometeorologi dan prakiraan per provinsi (seluruh 38 provinsi). |
| 23 | lampiran; deskriptif | Lampiran data kejadian hidrometeorologi basah 2026 dan prakiraan {{angka:prak.jam}} jam seluruh {{angka:nas.prov}} provinsi (lanjutan 3/3) | Lampiran kondisi hidrometeorologi dan prakiraan per provinsi (seluruh 38 provinsi). |
| 24 | lampiran; deskriptif | Lampiran data Deputi Sistem dan Strategi serta Deputi Pencegahan seluruh {{angka:nas.prov}} provinsi | Lampiran data kesiapsiagaan Deputi 1 dan Deputi 2 seluruh 38 provinsi. |
| 25 | lampiran; deskriptif | Lampiran data Deputi Sistem dan Strategi serta Deputi Pencegahan seluruh {{angka:nas.prov}} provinsi (lanjutan 2/3) | Lampiran data kesiapsiagaan Deputi 1 dan Deputi 2 seluruh 38 provinsi. |
| 26 | lampiran; deskriptif | Lampiran data Deputi Sistem dan Strategi serta Deputi Pencegahan seluruh {{angka:nas.prov}} provinsi (lanjutan 3/3) | Lampiran data kesiapsiagaan Deputi 1 dan Deputi 2 seluruh 38 provinsi. |
| 27 | lampiran; deskriptif | Lampiran data Deputi Penanganan Darurat seluruh {{angka:nas.prov}} provinsi akhir November 2026 | Lampiran data kesiapsiagaan Deputi 3 seluruh 38 provinsi. |
| 28 | lampiran; deskriptif | Lampiran data Deputi Penanganan Darurat seluruh {{angka:nas.prov}} provinsi akhir November 2026 (lanjutan 2/3) | Lampiran data kesiapsiagaan Deputi 3 seluruh 38 provinsi. |
| 29 | lampiran; deskriptif | Lampiran data Deputi Penanganan Darurat seluruh {{angka:nas.prov}} provinsi akhir November 2026 (lanjutan 3/3) | Lampiran data kesiapsiagaan Deputi 3 seluruh 38 provinsi. |
| 30 | lampiran; deskriptif | Lampiran data Deputi Logistik dan Peralatan seluruh {{angka:nas.prov}} provinsi | Lampiran data kesiapsiagaan Deputi 4 seluruh 38 provinsi. |
| 31 | lampiran; deskriptif | Lampiran data Deputi Logistik dan Peralatan seluruh {{angka:nas.prov}} provinsi (lanjutan 2/3) | Lampiran data kesiapsiagaan Deputi 4 seluruh 38 provinsi. |
| 32 | lampiran; deskriptif | Lampiran data Deputi Logistik dan Peralatan seluruh {{angka:nas.prov}} provinsi (lanjutan 3/3) | Lampiran data kesiapsiagaan Deputi 4 seluruh 38 provinsi. |
| 33 | lampiran; deskriptif | Lampiran data Deputi Rehabilitasi dan Rekonstruksi seluruh {{angka:nas.prov}} provinsi tahun 2026 | Lampiran beban pemulihan Deputi 5 seluruh 38 provinsi. |
| 34 | lampiran; deskriptif | Lampiran data Deputi Rehabilitasi dan Rekonstruksi seluruh {{angka:nas.prov}} provinsi tahun 2026 (lanjutan 2/3) | Lampiran beban pemulihan Deputi 5 seluruh 38 provinsi. |
| 35 | lampiran; deskriptif | Lampiran data Deputi Rehabilitasi dan Rekonstruksi seluruh {{angka:nas.prov}} provinsi tahun 2026 (lanjutan 3/3) | Lampiran beban pemulihan Deputi 5 seluruh 38 provinsi. |
