# KEPUTUSAN-DALOPS-V2: Dalops versi 2 (`/bnpb/dalops-v2`)

Dokumen ini menang atas semua dokumen lain di folder ini. Keputusan pemilik dicatat apa adanya. Hal yang belum diputuskan ada di bagian Q dan tidak dijawab dengan karangan; bawaan sementaranya ditandai **[BAWAAN SEMENTARA]**.

## Arah yang berlaku (11 Des 2026 sore, K4-K7)

Dalops v2 = halaman Pantau Dalops yang SAMA PERSIS dengan `/bnpb/dalops` (berkas `dalops.html` dan semua modulnya, tanpa satu baris pun diubah), dengan panel kiri Pusdalops yang diringkas lewat ECRS. Analisis ECRS di bawah judul "Arsip" adalah tafsir pertama yang salah sasaran (layar Dalops dirombak jadi satu peta); pemilik menolaknya (K4). Berkas layar peta tunggal itu tidak dipakai lagi dan disimpan sampai pemilik menjawab Q8.

| No | Keputusan pemilik (11 Des 2026) |
| --- | --- |
| K4 | "Tampilan2 peta malahan saya suka yang lama karena itu beneran dipolish. Pokoknya yang pantau dalops gausah diubah2 lagi." Halaman Pantau Dalops dan modulnya tidak diubah. |
| K5 | "Coba ini loh kayak kebanyakan jadinya user pusing banget" (tangkapan layar panel kiri Pusdalops). "Aslinya ga sebanyak itu, tapi waktu itu ada perintah yang unconsciously diacc yang akhirnya nambah banyak bgt dan ga efektif. ECRS yang saya maksud tuh untuk itu." |
| K6 | "Maksudnya ini tuh perubahannya jadi dalops v2. Kenapa malah dihapus." Menu ringkas adalah Dalops v2; v2 tidak dihapus. |
| K7 | "Biarin yang lama tetep ada dulu" (K1, diulang). `/bnpb/dalops` dengan menu lengkap tetap jalan berdampingan. |

### Asal masalah menu

Sampai 24 Nov 2026 panel Pusdalops berisi 12 butir dalam 6 grup (Pantau: Pantau kejadian, Meja Pantau, Laporan warga; Logbook; Laporan: Bahan laporan, Laporan Bencana; Operasi: Operasi, Operasi lapangan, Sortie OMC; Perencanaan: Perencanaan, Siaga; Kontak). Paket `peta-situs` (25 Nov 2026, K1 "tidak ada halaman yang hanya bisa dibuka dengan mengetik alamatnya") dikerjakan dengan memasukkan SEMUA halaman staf ke panel kiri (PS-04). Per 11 Des 2026 panel admin berisi 77 butir dalam 8 grup: Pantau 8, Kejadian 5, Operasi 9, Laporan 10, Risiko dan perencanaan 10, Pimpinan 5, Jejaring 15, Pengaturan 15.

### ECRS untuk panel kiri

| Langkah | Yang dilakukan |
| --- | --- |
| Eliminate | Grup Pimpinan, Jejaring, Pengaturan, dan isi Risiko selain Perencanaan dan Siaga keluar dari tampilan utama. Halamannya tetap terdaftar dan tetap bisa diklik (K1 peta-situs). |
| Combine | Halaman anak dibuka dari induknya, tidak dari panel: Siklus bencana lewat Buku besar kejadian, Ruang laporan lewat Bahan laporan dan Laporan bencana, Peta operasi lapangan lewat Operasi lapangan. Semua sisa halaman digabung ke satu lipatan "Halaman lain". |
| Rearrange | Urutan ikut kerja piket: Pantau, Kejadian, Operasi, Laporan, Perencanaan; "Halaman lain" terlipat di bawah, lalu "Kembali ke menu lama". |
| Simplify | Nama pendek seperti menu awal ("Logbook", bukan "Logbook Pusdalops"; "Laporan warga", bukan "Meja laporan"; "Operasi", bukan "Operasi Pusdalops"). Grup satu butir tampil sebagai butirnya saja, tanpa kepala grup. |

| Ukuran | Menu lama (admin) | Dalops v2 (admin) |
| --- | --- | --- |
| Butir di tampilan utama panel | 77 | 12 |
| Grup | 8, semua terbuka | 4 kepala grup + 1 butir lepas, "Halaman lain" terlipat |
| Halaman yang bisa diklik | 77 | 77 (12 + 64 di "Halaman lain" + Pantau Dalops v1 lewat "Kembali ke menu lama") |

### Rancangan yang berlaku (agent, bisa dibatalkan pemilik)

| No | Keputusan | Alasan |
| --- | --- | --- |
| D12 | `/bnpb/dalops-v2` menyajikan `public/bnpb/dalops.html` apa adanya (route `src/dalops.js`, opsi sama dengan v1: `pribadi`, `bingkai`). Tidak ada salinan HTML. | K4: halaman tidak berubah; tanpa salinan yang bisa basi. |
| D13 | Daftar menu ringkas ada di registri: `RINGKAS` di `src/peta_situs.js` (rute -> nama pendek), paling banyak 12 butir. API `/api/peta-situs` meneruskan `ringkas` per butir. Panel tidak punya daftar tulisan tangan. | AGENTS 2.49: menu dari satu sumber. Batas 12 = ukuran menu awal (K5). |
| D14 | Mode v2 per peramban (`localStorage` `mp-versi`): membuka `/bnpb/dalops-v2` menyalakannya, membuka `/bnpb/dalops` mematikannya. Halaman Pusdalops lain mengikuti pilihan terakhir, jadi panel tetap ringkas saat pindah halaman. | K6 dan K7: v2 dan v1 berdampingan tanpa akun atau peran baru. |
| D15 | "Halaman lain (n)" terlipat berisi semua butir menu sesi itu yang tidak ringkas, per grup registri, plus "Kembali ke menu lama". Terbuka sendiri bila halaman yang sedang dibuka ada di dalamnya. | K1 peta-situs tetap terpenuhi; menu bukan penjaga hak (hak tetap disaring Worker). |
| D16 | Hak tidak berubah: menu ringkas hanya menyaring jawaban `menuUntuk` per sesi. Peran yang tidak boleh membuka satu halaman tidak melihatnya di ringkas maupun di "Halaman lain". | Satu penyaring hak. |
| D17 | Bila API belum mengirim `ringkas` (Worker lama), mode v2 menampilkan menu lengkap. | Tidak ada panel kosong selama Worker belum terbit. |
| D18 | Server tinjau lokal menempelkan `ringkas` dan halaman kembar (`HALAMAN_KEMBAR` di `src/peta_situs.js`) dari registri lokal ke jawaban `/api/peta-situs` produksi, tanpa menambah butir lain. | Pemilik meninjau di localhost sebelum terbit (AGENTS 3.8). |

## Arsip: rancangan layar peta tunggal (ditolak pemilik K4, 11 Des 2026)

Bagian di bawah ini (Masalah, K1-K3, ECRS layar, D1-D11) adalah tafsir pertama dan TIDAK berlaku. Disimpan supaya jejak keputusan utuh.

## Masalah

Pantau Dalops (`/bnpb/dalops`) tumbuh dari satu layar banjir (3 Nov 2026) menjadi 14 tab dalam lima minggu. Tiap permintaan baru menambah tab, seksi, saringan, atau peta, tanpa ada yang dibuang. Hasilnya, per 11 Des 2026:

| Ukuran | Dalops sekarang |
| --- | --- |
| Tab | 14 (Data Bencana, Karhutla, Banjir, Longsor, Gunung Api, Gempa & Tsunami, Cuaca Ekstrem, Kekeringan, Gelombang & Abrasi, Kebakaran Permukiman, Kualitas Udara, Dampak peringatan, Laporan Masuk, Laporan) |
| Halaman pembuka | Data Bencana: riwayat DIBI 365 hari dan statistik sejak 2008, bukan kejadian yang sedang berlangsung |
| Peta MapLibre | satu per tab jenis, ditambah peta prakiraan per jenis; semua tab jenis dirakit di latar 1,5 detik sesudah halaman terbuka |
| Tempat kontrol | pemilih jenis di pojok peta, pemilih Tampilan dan tab seksi di kepala kartu pertama, periode di bilah peta; letaknya berubah menurut tab |
| Tabel kejadian per jenis | 13 kolom, 4 tingkat (provinsi, kab/kota, kecamatan, desa), subtotal per provinsi, baris jumlah |
| Tampilan "siapa harus ditanya" | 4 (Kelengkapan data karhutla, Kabar luar dan Kelengkapan per jenis, Perlu ditagih di Laporan Masuk, Rekonsiliasi tiga sumber), semuanya berujung tombol WA |
| Tempat prakiraan | 4 (segitiga di peta, Peringatan dini, Prakiraan dan kejadian, tab Dampak peringatan) |
| Kode layar | `dalops.js` 1.398 baris + 10 modul `dalops_*` (JS 3.133 baris) dan `dalops.css` 965 baris, ditambah `data_bencana.js` 636 dan `dibi_tren.js` 947 di tab pembuka |

Untuk menjawab "apa yang sedang terjadi di Indonesia sekarang", piket harus membuka 10 tab satu per satu. Pemilik menilai layar ini "sangat berantakan dan ga efektif" (11 Des 2026). Pemilik pernah menyebut gejala yang sama: "terlalu dinamis, jadinya bingung sendiri" (25 Nov 2026) dan "awalnya saya suka karena tampilan langsung ke peta" (25 Nov 2026).

## Keputusan pemilik (11 Des 2026)

| No | Keputusan |
| --- | --- |
| K1 | "Buat halaman Dalops versi baru di dalops v2. Yang sekarang sangat berantakan dan ga efektif." |
| K2 | "Coba analisis pakai ECRS: Eliminate, Combine, Rearrange, Simplify." |
| K3 | Paket dokumen dulu, baru kode (AGENTS.md 3.7). |

## Analisis ECRS

Ukuran pembanding untuk tiap butir: pekerjaan piket Pusdalops dalam satu giliran. Piket membuka layar, melihat kejadian yang masih berlangsung di seluruh Indonesia, menanyai BPBD yang kabarnya basi atau angkanya bolong, lalu melihat kab/kota yang diprakirakan Siaga atau Awas tiga hari ke depan.

### Eliminate (buang dari Dalops)

| No | Unsur Dalops sekarang | Alasan dibuang | Ganti di v2 |
| --- | --- | --- | --- |
| E1 | Tab Data Bencana sebagai pembuka (DIBI 365 hari, statistik sejak 2008, rekonsiliasi tiga sumber) | Riwayat, bukan operasi harian; halaman yang sama sudah ada di `/bnpb/data-bencana` | tautan "Data Bencana" di bilah atas |
| E2 | Tab Laporan (tiga kartu tautan dan arsip) | Sudah ada di menu Pusdalops grup Laporan | tidak ada |
| E3 | Tren logbook per jenis | Riwayat, bukan tindak lanjut; tren DIBI ada di Data Bencana | tidak ada |
| E4 | Pemilih sembunyikan ubin (disimpan per peramban) | Tiap orang melihat angka berbeda; ubin tetap lebih mudah dibaca bersama di ruang Pusdalops | enam ubin tetap |
| E5 | Pemilih Tampilan dan tab seksi yang masuk ke kepala kartu | Kontrol berpindah tempat menurut tab (sumber "bingung sendiri") | tidak ada; tiga tab panel tetap |
| E6 | Saringan peta yang sama dengan saringan tabel | Satu pilihan ditulis dua kali | satu bilah saring untuk peta dan daftar |
| E7 | Subtotal per provinsi, baris Jumlah, kalimat jumlah di judul | Angka yang sama muncul tiga kali | bilah ubin |
| E8 | Ekspor empat format per seksi | Satu kebutuhan nyata: daftar untuk dikirim atau diolah | satu tombol Unduh Excel daftar yang tampil |
| E9 | Lifeline dan Lapor Bencana sebagai lipatan per jenis | Data milik Siklus dan Meja Laporan | tautan keluar di rincian kab |
| E10 | Merakit semua tab jenis beserta petanya di latar | Belasan konteks WebGL untuk layar yang tidak dilihat | data semua jenis dimuat paralel, peta satu |

### Combine (gabung)

| No | Unsur Dalops sekarang | Gabungan di v2 |
| --- | --- | --- |
| C1 | 10 tab jenis (banjir, longsor, gempa, cuaca, kekeringan, gelombang, permukiman, udara, karhutla, gunung api) | satu daftar Berlangsung lintas jenis; jenis jadi chip saring dan ikon baris |
| C2 | Satu peta per tab ditambah peta prakiraan | satu peta: kab/kota diwarnai warna jenis, gunung api sebagai penanda |
| C3 | Kelengkapan data karhutla, Kelengkapan data per jenis, Kabar luar, Perlu ditagih | satu antrean Perlu ditanya: satu baris per kab/kota per jenis, alasan sebagai chip, satu tombol WA per baris dan satu pesan gabungan |
| C4 | Peringatan dini, Prakiraan dan kejadian, segitiga peta, tab Dampak peringatan | satu tab Prakiraan: kab/kota Siaga dan Awas tiga hari ke depan, ditandai bila sudah ada kejadian |
| C5 | Penanganan dan bantuan, histori harian, kontak Pusdalops BPBD, tombol WA, rincian kecamatan dan desa | satu rincian kab di panel yang sama |
| C6 | Ubin di dalam peta, legenda, baris jumlah | satu bilah ringkasan di atas daftar dan satu legenda di peta |

### Rearrange (susun ulang)

| No | Sekarang | v2 |
| --- | --- | --- |
| R1 | Urutan menurut jenis data (riwayat dulu, lalu per jenis) | urutan kerja piket: Berlangsung, Perlu ditanya, Prakiraan, lalu Rincian |
| R2 | Baris urut kode provinsi lalu abjad | baris urut kegentingan: korban jiwa, status darurat, pengungsi, terdampak, lama (ALGORITMA 2) |
| R3 | Kontrol pindah tempat menurut tab | satu bilah kontrol tetap di atas peta: Periode, Jenis, Provinsi, Cari |
| R4 | Kecamatan, desa, histori di baris tabel bertingkat | di rincian kab, dibuka hanya bila kab dipilih |

### Simplify (sederhanakan)

| No | Sekarang | v2 |
| --- | --- | --- |
| S1 | Tabel 13 kolom 4 tingkat | daftar 6 kolom datar; nama provinsi di bawah nama kab |
| S2 | Pop-up hover yang tertutup sendiri saat kursor keluar | klik wilayah atau baris membuka rincian di panel; hover hanya nama |
| S3 | Pemilih periode lima pilihan tersembunyi di bilah peta | segmen periode tetap di bilah atas |
| S4 | Kata status berbeda per tab | satu kolom status dengan kata jenisnya (surut, tertangani, padam) |
| S5 | Pesan WA dibuat di banyak tempat | satu mesin pesan yang sudah ada (`DalopsHitung.pesanWA`, `pesanSiaga`, `pesanKurang`, `DalopsKarhutla.pesanWA`) |

### Hasil yang diukur

| Ukuran | Sekarang | v2 |
| --- | --- | --- |
| Klik untuk melihat semua kejadian berlangsung nasional | 10 tab | 0, terlihat saat halaman terbuka |
| Tab | 14 | 3 di panel |
| Peta | satu per jenis, dirakit di latar | 1 |
| Letak kontrol | berubah menurut tab | satu bilah tetap |
| Tampilan "perlu ditanya" | 4 | 1 |
| Tempat prakiraan | 4 | 1 |

## Keputusan rancangan (agent, bisa dibatalkan pemilik)

| No | Keputusan | Alasan |
| --- | --- | --- |
| D1 | v2 tinggal di `/bnpb/dalops-v2`; `/bnpb/dalops` tidak diubah dan tetap jalan, kecuali satu ekspor tambahan `pesanWA` di `window.DalopsKarhutla` (perilaku lama tetap). | Pemilik meninjau dulu; staf tidak kehilangan alat kerja selama v2 diuji. |
| D2 | Satu layar berpeta penuh. Panel kiri mengambang di atas peta dan bisa ditarik lebarnya (pola peta utama dan `/bnpb/operasi-lapangan`). | "Tampilan langsung ke peta" (pemilik 25 Nov 2026); semua panel peta wajib bisa ditarik (pemilik 3 Nov 2026). |
| D3 | Panel berisi bilah ubin dan tiga tab tetap: Berlangsung, Perlu ditanya, Prakiraan. Rincian kab menggantikan isi panel dengan tombol Kembali. | Tiga pertanyaan piket, satu tempat. |
| D4 | Bilah kontrol tetap di atas peta: Periode (Hari ini, 3 hari, Sepekan, 30 hari, Pilih tanggal), Jenis (chip banyak pilihan), Provinsi, Cari kab/kota. Berlaku untuk peta, ubin, dan ketiga tab. | Satu saringan, tidak pindah tempat. Rentang tanggal tetap ada (pemilik 13 Nov 2026). |
| D5 | Hitungan memakai mesin yang ada: `DalopsHitung` (kelompok, perluDitanya, pesanWA, pesanSiaga, pesanKurang, statusDariPrediksi, statusKab, siaga, xlsx), `DalopsKarhutla` (rakit, perluDitanya, pesanWA), `DalopsPrakiraan.prediksi`, `Besok.levelSel`. Fungsi baru khusus v2 (gabung lintas jenis, urut kegentingan, jumlah ubin) ada di `dalops_v2_hitung.js`, murni dan diuji di node. | Satu mesin per aturan; v1 dan v2 tidak bisa berbeda angka. |
| D6 | Tanpa rute API baru, tanpa tabel D1, tanpa tulisan. v2 hanya memanggil GET yang sudah dipakai v1. | Risiko nol untuk data produksi. |
| D7 | Hanya staf Dalops (`PERAN_DALOPS`), sama dengan v1. Tanpa mode BPBD di tahap ini (Q4). | Mode BPBD punya paket sendiri (`cakupan-wilayah`). |
| D8 | Ubin dari logbook Pusdalops dijumlah lintas jenis (satu sumber). Karhutla dari satelit punya ubin sendiri dan tidak dijumlah dengan logbook. Angka kosong ditulis "belum dilaporkan", tidak pernah 0. | Angka antarsumber tidak dijumlah; kosong bukan nol. |
| D9 | Prakiraan berlabel "Prakiraan Centurisk97" dan terpisah dari pernyataan BMKG. Tidak pernah menulis "aman". | AGENTS 2.7 dan 2.32. |
| D10 | Label kabar luar hanya alasan di antrean Perlu ditanya; tidak pernah menutup kejadian. | AGENTS 2.11. |
| D11 | Gunung api dari `/banjir/data/gunungapi_status.json` tampil di daftar Berlangsung bila level Waspada ke atas, dengan kata status PVMBG apa adanya. | Status gunung api hanya dari PVMBG. |

## Pertanyaan terbuka untuk pemilik (Q)

| Q | Pertanyaan | Bawaan sementara | Menahan |
| --- | --- | --- | --- |
| Q1 | Kapan menu ringkas v2 menjadi bawaan semua staf (menu lengkap pensiun)? | **[BAWAAN SEMENTARA]** berdampingan; menu lama memuat "Pantau Dalops v2", menu ringkas memuat "Kembali ke menu lama". | DV-10 |
| Q2 | (arsip layar peta tunggal) Rekap WA Koordalops 07.00 (Laporan Masuk) ikut antrean Perlu ditanya? | **[BAWAAN SEMENTARA]** belum; rincian kab menautkan ke `/bnpb/dalops#laporan_masuk`. | DV-08 |
| Q3 | (arsip layar peta tunggal) Usulan langkah dan log tindak lanjutnya ikut di rincian kab? | **[BAWAAN SEMENTARA]** belum; tautan ke Dalops lama. | DV-09 |
| Q4 | v2 dibuka juga untuk akun BPBD (`/instansi/dalops`)? | **[BAWAAN SEMENTARA]** tidak; v2 staf saja. | tidak menahan |
| Q5 | Penduduk dan fasilitas per desa di area peringatan (paket `dampak-peringatan`) masuk v2? | **[BAWAAN SEMENTARA]** belum; tautan ke `/bnpb/dalops#dampak`. | tidak menahan |
| Q6 | Prakiraan Waspada ikut daftar Prakiraan? | **[BAWAAN SEMENTARA]** bawaan Siaga dan Awas; Waspada lewat satu tombol "Tampilkan Waspada". | tidak menahan |
| Q7 | Data Bencana (DIBI) benar-benar dikeluarkan dari Dalops? | **[BAWAAN SEMENTARA]** ya untuk v2 (E1); tetap ada di `/bnpb/data-bencana` dan di Dalops lama. | tidak menahan |
| Q8 | Berkas layar peta tunggal yang ditolak (`dalops-v2.html`, `dalops_v2.js`, `dalops_v2_hitung.js`, `dalops_v2.css`, `tests/bnpb/dalops_v2.test.mjs`) dihapus? | **[BAWAAN SEMENTARA]** disimpan, tidak disajikan dan tidak dimuat halaman mana pun. | tidak menahan |
| Q9 | "Kontak" (menu awal, `/daftar-kontak`) masuk menu ringkas? | **[BAWAAN SEMENTARA]** tidak; halaman itu milik pintu Publik dan tidak ada di menu staf. | tidak menahan |
| Q10 | Isi 12 butir menu ringkas sudah pas? | **[BAWAAN SEMENTARA]** 12 butir menu awal, Kontak diganti Buku besar kejadian; Operasi lapangan menunjuk `/bnpb/operasi-lapangan`. | tidak menahan |
