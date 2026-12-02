# KEPUTUSAN-PRABENCANA: Lapor Bencana untuk tahap sebelum bencana

Dokumen ini menang atas semua dokumen lain di folder ini. Keputusan pemilik dicatat apa adanya. Hal yang belum diputuskan ada di bagian Q dan tidak dijawab dengan karangan; bawaan sementaranya ditandai **[BAWAAN SEMENTARA]**.

Paket induk yang tetap berlaku:

- `data/kajian-bnpb/lapor-ai/` (K1 sampai K116, D1 sampai D140), terutama D7 (laporan warga tidak publik), D12 (tanpa nama korban, identitas pelapor hanya staf), K75 (foto web hanya dari kamera).
- `data/kajian-bnpb/pwa-peringatan/` (K1, K2, D1 sampai D16, Q1 sampai Q17 yang diterima 21 Nov 2026). Paket ini memperluas K1 di sana.
- `data/kajian-bnpb/potensi-hidromet/` (kelas bahaya desa BNPB; kosong berarti belum terukur).
- `data/kajian-bnpb/inarisk/` (IRBI tidak dihitung ulang; ambang kelas per bahaya di `public/bnpb/inarisk_hitung.js`).
- Peringatan dini tahap 1 (`docs/multi-bencana/PERINGATAN-DINI.md`, `src/peringatan.js`): aturan gempa dan tsunami yang sudah jalan.

## Masalah

Kajian perbandingan 1 Des 2026 (`data/laporan-bnpb/kajian/inarisk-lapor-2026-12-01/`) menemukan bahwa InaRISK Personal melayani tahap sebelum bencana, sedangkan Lapor Bencana melayani tahap saat dan sesudah kejadian. Warga yang memasang Lapor Bencana hanya punya alasan membukanya ketika ada kejadian. Lima kemampuan InaRISK Personal yang bernilai besar atau sedang belum ada di Lapor Bencana:

1. Risiko di titik lokasi pengguna beserta tindakan yang dianjurkan.
2. Notifikasi gempa bumi dan erupsi gunung api.
3. Laporan kegiatan atau kondisi yang menaikkan atau menurunkan risiko.
4. Info gempa terbaru dan perkiraan guncangan di lokasi pengguna.
5. Kabar resmi BNPB sebagai notifikasi.

## Keputusan pemilik

| No | Tanggal | Keputusan |
| --- | --- | --- |
| K1 | 2 Des 2026 | Pemilik: "Sekarang saya ingin develop gap yang ada." Cakupan yang dipilih: empat gap besar (notifikasi gempa dan erupsi, risiko di titik GPS, Lapor Kegiatan, info gempa terbaru dan perkiraan guncangan) ditambah notifikasi berita BNPB. Survei keluarga, SPAB, dan fitur kecil (game, video, layer mudik) tidak termasuk. |
| K2 | 2 Des 2026 | Satu paket pra-bencana untuk semua gap terpilih, tiketnya dipecah per fitur. |
| K3 | 2 Des 2026 | Paket dokumen dulu sebelum kode (AGENTS.md 3.7). |

Hanya K1 sampai K3 yang berasal dari pemilik. Semua yang lain adalah rancangan agent atau pertanyaan terbuka.

## Keputusan rancangan (agent, bisa dibatalkan pemilik)

### Umum

| No | Keputusan | Alasan |
| --- | --- | --- |
| D1 | Lima fitur diberi nama tetap: **F-A** Risiko di Lokasi Saya, **F-B** Notifikasi Gempa dan Erupsi, **F-C** Lapor Kegiatan, **F-D** Kartu Gempa Terbaru, **F-E** Kabar Resmi Harian. | Satu nama per fitur di semua dokumen dan tiket. |
| D2 | Satu mesin per kemampuan, tanpa salinan: pencari desa `src/lapor_wilayah.js` (`cari`, `pusat`); kelas desa `public/data/kelas_desa/<prov>.json`; kelas IRBI per bahaya `public/bnpb/inarisk_hitung.js` `kelas()`; aturan gempa dan tsunami `src/peringatan.js` (tabel D1 `peringatan`); radius gempa per lokasi `src/ews.js` `nilaiGempa`; kenaikan gunung api `src/gunungapi.js` (tabel `gunungapi_level`, `gunungapi_ubah`); model guncangan `public/gempa/guncangan.js` (hanya di peramban); pengirim `src/push.js`; langganan `pw_langganan`; mesin percakapan `src/lapor_mesin.js`; kabar `public/data/alun/kabar.json`. | Aturan satu mesin di AGENTS.md (2.15, 2.16, 2.48). Peringatan gempa, tsunami, dan gunung api sudah dihitung Worker untuk CAP dan email EWS; push memakai hasil yang sama. |
| D3 | Tidak pernah menulis "aman", "bebas bencana", atau "tidak berisiko". Kelas rendah ditulis "kelas rendah menurut data BNPB". Kelas kosong ditulis "belum terukur", tidak pernah rendah atau 0. | Aturan induk dan potensi-hidromet. |
| D4 | Status resmi (BMKG untuk gempa dan tsunami, PVMBG untuk gunung api, BNPB untuk kabar harian) diteruskan apa adanya dengan nama lembaganya. Hitungan kita (perkiraan guncangan, jarak) selalu terpisah. Perkiraan guncangan berpil "hipotesis" karena model belum diuji pada laporan Dirasakan. | K6 Tangga, D13 tsunami-genangan, AGENTS.md 2.48. |
| D5 | Koordinat GPS untuk F-A tidak disimpan di server, di log, atau di URL. Dikirim di badan POST, dipakai sekali, lalu dibuang. | Aturan privasi induk dan PWA D4. Rute lama `GET /api/lapor/daerah?lat=&lon=` tidak ditiru. |
| D6 | Nama merek di layar dan notifikasi adalah Centurisk97, tidak pernah "Pantau Bencana". | Aturan pemilik (memori "Tanpa Pantau Bencana"). |

### F-A Risiko di Lokasi Saya

| No | Keputusan | Alasan |
| --- | --- | --- |
| D7 | Alur: GPS perangkat (atau desa yang dipilih) -> `cari(lat, lon)` atau `pusat(kodeDesa)` -> kode desa -> baris desa di `kelas_desa/<prov>.json` -> enam kelas bahaya hidrometeorologi (banjir, banjir bandang, longsor, gelombang ekstrem dan abrasi, karhutla, kekeringan) dari kolom baseline. | Kode desa dari `cari` dan kolom pertama berkas kelas desa memakai format Kemendagri yang sama. Kode kab dari `cari` (`11.06`) dinormalisasi tanpa titik (`1106`) untuk kunci berkas. |
| D8 | Kartu punya dua bagian terpisah: **Bahaya di desa ini** (kelas bahaya desa BNPB) dan **Risiko kabupaten/kota (IRBI)** untuk gempa bumi, tsunami, dan gunung api. Kelas IRBI per bahaya dihitung dengan `InariskHitung.kelas(skor, kolom)` dari `irbi.json` tahun terbaru, tidak dengan ambang baru. | IRBI adalah indeks risiko kab, bukan kelas bahaya desa; keduanya tidak dicampur dalam satu daftar. |
| D9 | Gunung api terdekat: dari `gunungapi_level` (level terkini) dan koordinat kawah serta radius rekomendasi di `gunungapi_status.json`. Tampil bila jarak garis lurus paling jauh 50 km. Bila radius tidak ada di sumber, ditulis "radius rekomendasi belum tercantum". | Level hampir waktu nyata di D1; koordinat dan radius di aset. |
| D10 | Tindakan yang dianjurkan: butir `sebelum[]` dari `public/lapor/edukasi.json` untuk bahaya berkelas sedang atau tinggi, dengan satu baris sumber per topik (bukan per butir, karena sumber di berkas memang per topik). Tidak ada kalimat buatan AI atau agent. Tampil publik bergantung Q13. | Larangan PRD induk dan D35 lapor-ai. |
| D11 | Ubin lama "Tingkat risiko" (indeks komposit `risiko_kecamatan.json`, belum diuji balik) tidak dipakai di kartu F-A dan tetap di tempatnya sampai Q3 dijawab. | Dua angka risiko dari dua cara di satu kartu membingungkan. |
| D12 | Kelas proyeksi dan gerakan tanah tidak ditampilkan pada rilis pertama. | Proyeksi tanpa tahun dasar, skenario, dan periode; gerakan tanah hanya prakiraan bulanan tanpa workflow yang memperbaruinya. |

### F-B Notifikasi Gempa dan Erupsi

| No | Keputusan | Alasan |
| --- | --- | --- |
| D13 | Pilihan jenis resmi disimpan di tabel samping baru `pw_langganan_resmi` (satu baris per `pw_langganan.id`): `jenis_resmi` bitmask (1 gempa dan tsunami, 2 erupsi, 4 kabar resmi harian), `prakiraan` (1 atau 0), serta `lat` dan `lon` pusat kecamatan. Tanpa `ALTER TABLE` pada `pw_langganan`. | CHECK `jenis BETWEEN 1 AND 15` di 0163 tidak bisa diubah; migrasi baru repo memakai tabel samping (0184, 0191). Kolom `prakiraan` = 0 membuat langganan hanya-resmi mungkin tanpa melanggar CHECK lama; penerima prakiraan di `pw_inti.penerima` melewati baris itu. |
| D14 | Pusat kecamatan dihitung saat langganan dibuat atau diubah: rata-rata `pusat()` semua desa berkode awalan `kec_kode` dari pencari desa, lalu disimpan di `pw_langganan_resmi`. Langganan lama diisi sekali oleh rutin isi-ulang. | Geometri kecamatan di repo berkunci nama, bukan kode; pencari desa sudah memegang kode. |
| D15 | Sumber peristiwa gempa dan tsunami: baris baru di tabel D1 `peringatan` jenis `gempa` bersumber `BMKG` dan jenis `tsunami` bersumber `InaTEWS`, yang ditulis `periksaPeringatan` tiap menit. Gempa yang hanya terdeteksi USGS (`Deteksi Pantau Bencana` di D1) tidak memicu push. | Aturan pemicu (M 5 di darat atau dekat kecamatan, Dirasakan MMI IV, tsunami kode 1-3) sudah jalan dan diuji untuk CAP. |
| D16 | Penerima gempa: langganan dengan bit 1 yang pusat kecamatannya bernilai `nilaiGempa(g, lat, lon).gempa > 0` (radius menurut magnitudo di `src/ews.js`) atau `.tsunami > 0`. | Aturan yang sama dengan email EWS; tidak memakai model guncangan untuk memilih penerima, karena model itu belum diuji. |
| D17 | Isi notifikasi gempa memakai judul dan teks baris `peringatan` yang ditulis `src/peringatan.js` (lembaga sumber di depan, wilayah, kedalaman, Dirasakan). Tsunami: judul "Info Tsunami BMKG", isi teks potensi BMKG apa adanya. Isi dipotong paling panjang 300 karakter (batas `public/sw-lapor.js`). | Teks resmi tidak dirakit ulang; tidak ada label "Peringatan Dini" yang diturunkan dari regex. |
| D18 | Sumber peristiwa erupsi: baris `gunungapi_ubah` dengan `naik = 1` (MAGMA tiap 30 menit). Penerima: bit 2 dan pusat kecamatan dalam radius rekomendasi ditambah 10 km, paling sedikit 15 km dari kawah; bila radius tidak ada, 15 km. Letusan tanpa kenaikan level tidak memicu push (Q5). | Gunung yang meletus beberapa kali sehari pada level yang sama akan mengirim pesan tiap hari. |
| D19 | Gempa, tsunami, dan erupsi tidak ditahan jam tenang dan tidak menunggu menit 29. | Peristiwa geologi tidak bisa ditunda. |
| D20 | Penerima dihitung sekali saat peristiwa lahir (satu pindai `pw_langganan_resmi`, paling banyak 5.000 baris) dan disimpan sebagai larik id urut jarak di kolom `antre` peristiwa. Tiap putaran mengirim potongan berikutnya dari larik itu. | Tidak memindai ulang tiap menit (kuota baca D1 Free pernah menjatuhkan situs). |
| D21 | Kiriman resmi berjalan di invokasi cron gempa (`CRON_GEMPA`), sesudah `Ews.prosesGempa`, dengan anggaran = 45 dikurangi subrequest yang sudah dipakai invokasi itu (penghitung di pembungkus `fetch`), paling banyak 20 per menit. Urutan: tsunami, gempa, erupsi. Prakiraan tetap di `peringatanTiapMenit` menit 29, tidak disentuh. | Batas 50 subrequest per invokasi akun Free dipakai bersama penarikan BMKG, USGS, MAGMA, dan email EWS. Tidak menambah jadwal cron. |
| D22 | `src/push.js` `kirimKe` menerima TTL opsional; gempa dan tsunami memakai TTL 15 menit, erupsi 1 jam, kabar harian 6 jam. Bawaan 3 jam untuk pemanggil lama tidak berubah. | Pesan gempa yang tiba 3 jam terlambat menyesatkan. |
| D23 | Dedup per perangkat per peristiwa di `pw_resmi_kirim`; jeda per jenis di `pw_resmi_jeda`; jeda global `pw_kendali.jeda` tetap menghentikan semuanya. | Pola `pw_kirim_harian` dan `pw_kendali`. |

### F-C Lapor Kegiatan

| No | Keputusan | Alasan |
| --- | --- | --- |
| D24 | Lapor Kegiatan adalah mode sesi baru di mesin yang sama (pola orang hilang `sesi.cari`), dibuka dengan kata "lapor kegiatan" di WA dan kartu layanan di web. Bukan jenis baru di `JENIS`. | Kelompok isian kejadian (korban, rumah, pengungsian) tidak relevan, dan saringan topik `RE_KEJADIAN` dirancang untuk kata bencana. |
| D25 | Kategori memakai daftar 20 kategori Lapor Kegiatan resmi InaRISK (`get-nama-kegiatan-posgagah`, sudah dipetakan di paket inarisk), dikelompokkan ke "menaikkan risiko" dan "menurunkan risiko", ditambah "Lainnya". Daftar ditarik dan dibekukan ke berkas di PI-07, lalu ditinjau pemilik (Q7). | Satu daftar kategori dengan InaRISK; tidak mengarang kategori. |
| D26 | Hasil berupa tiket `KG-DDMMYY-NN` di tabel baru `lapor_kegiatan`, tampil di meja `/lapor/meja` dengan saringan "Kegiatan". Tidak membuat kejadian, tidak masuk Buku Besar, tidak publik. | D7 induk. Tabel terpisah karena CHECK nomor `LA-` di `lapor_sesi`. |
| D27 | Nama orang di uraian disamarkan sebelum disimpan dan sebelum dikirim ke AI. Nama badan usaha atau lahan disimpan di uraian dan hanya terlihat staf. Mesin tidak menulis "pelaku" atau "penyebab". | Aturan desa-waspada dan insiden-kaya; laporan warga bukan bukti hukum. |
| D28 | Foto mengikuti K75. Lokasi wajib; waktu boleh "sudah lama berlangsung". Penerusan ke BPBD memakai aksi meja `teruskan` yang ada; instansi lain menunggu Q8. | Kondisi seperti tanggul retak bisa berlangsung berbulan-bulan. |

### F-D Kartu Gempa Terbaru

| No | Keputusan | Alasan |
| --- | --- | --- |
| D29 | Kartu di beranda `/lapor` membaca `/api/gempa/terbaru?jam=24`. Tampil hanya bila ada gempa BMKG M 5,0 atau lebih dalam 24 jam, atau gempa yang memicu baris `peringatan` untuk kab/kota pengguna. | Kartu yang selalu ada untuk gempa kecil menjadi kebisingan. Daftar Dirasakan BMKG berupa teks bebas tanpa kode, jadi tidak dicocokkan sendiri. |
| D30 | Isi: magnitudo, kedalaman, waktu, wilayah, teks potensi tsunami BMKG apa adanya, tautan "Peta guncangan BMKG" (`shakemap`). Bila `tsunami.kode` kosong, kartu tidak menulis apa pun tentang tsunami. | `uraiPotensi`: kosong berarti BMKG tidak menyebut, bukan tidak berpotensi. |
| D31 | Perkiraan guncangan dihitung di peramban dengan model `GempaGuncangan.pasang(model)` lewat jalur yang meneruskan lat dan lon pusat gempa (seperti `kecamatan()`), karena `tebakJenis` butuh koordinat untuk gempa M 7 atau lebih di kedalaman 15 sampai 50 km. Ditulis dengan kata skala MMI dan pil "hipotesis". | Model belum diuji pada laporan Dirasakan (`n_laporan: 0`). |
| D32 | `guncangan.js` tidak diubah dan tidak dimuat Worker. | Halaman `/gempa` memuatnya sebagai skrip klasik; penerima push memakai `nilaiGempa` (D16). |

### F-E Kabar Resmi Harian

| No | Keputusan | Alasan |
| --- | --- | --- |
| D33 | Sumber: `public/data/alun/kabar.json`. Kolom `kab_kode` di berkas itu berisi `"<prov>\|<nama kab>"`; dicocokkan ke kode kab 4 digit lewat daftar nama kab yang sama dengan pencari wilayah. Nama yang tidak cocok dicatat dan tidak dikirim. | Kunci berkas bukan kode wilayah. |
| D34 | Peristiwa lahir saat `dibuat` berubah, `dibuat` paling lama 30 jam, dan ada kejadian `baru: true`. Berkas basi tidak memicu. | Berkas diperbarui dari laporan harian, tanpa workflow tersendiri; berkas yang telat di-commit tidak boleh mengirim kejadian lama sebagai baru. |
| D35 | Satu notifikasi per perangkat per hari: "Laporan Harian BNPB: 2 kejadian baru di Kab. X (banjir, tanah longsor)". Angka korban dan rumah tidak ditulis. Ditahan jam tenang 22.00 sampai 05.00 WIB. | Isi pendek; bukan peringatan mendesak. |
| D36 | Berjalan di cron utama menit 33 (bukan menit 29, supaya tidak berbagi anggaran 40 kiriman prakiraan), paling banyak 30 kiriman per putaran. Siaran pers bnpb.go.id tidak dikirim pada rilis pertama (Q9). | Tidak menambah jadwal cron. |

### Pengerja

| No | Keputusan | Alasan |
| --- | --- | --- |
| D37 | `warga-api`: rute, migrasi, cron, `src/push.js` (TTL opsional), mesin percakapan, `scripts/lapor/lokal.mjs`. `layar-peta`: `public/lapor/**`. `penulis-gerbang`: gerbang. Pemeriksa `security-reviewer`, `guard-api`, `migrasi-idempoten`, `validasi-model`, `selera-angka`, `inp-reviewer`. Tidak ada agent baru. | Semua berkas sudah punya pemilik. |

## Pertanyaan terbuka untuk pemilik (Q)

| Q | Pertanyaan | Bawaan sementara |
| --- | --- | --- |
| Q1 | Notifikasi gempa dan erupsi meneruskan status resmi BMKG dan PVMBG. Label "bukan peringatan resmi" di PWA tidak cocok. Boleh judul "Info Gempa BMKG" dan "Info PVMBG" dengan kalimat kecil "diteruskan Centurisk97"? | **[BAWAAN SEMENTARA]** Ya. |
| Q2 | Penerima gempa memakai radius magnitudo EWS (`nilaiGempa`). Perlu ambang lain? | **[BAWAAN SEMENTARA]** Radius EWS. |
| Q3 | Ubin "Tingkat risiko" lama (indeks komposit buatan sendiri, belum diuji balik) diganti kartu F-A? | **[BAWAAN SEMENTARA]** Tidak diganti dulu; dibahas sesudah F-A ditinjau pemilik. |
| Q4 | Jenis baru menyala otomatis bagi pelanggan lama? | **[BAWAAN SEMENTARA]** Gempa dan erupsi menyala untuk pelanggan baru; pelanggan lama melihat pita "Jenis baru" dan menyalakannya sendiri. Kabar resmi harian mati sampai dinyalakan. |
| Q5 | Letusan tanpa kenaikan level (misalnya gunung Level III yang meletus beberapa kali sehari) dikirim? | **[BAWAAN SEMENTARA]** Tidak; hanya kenaikan level. |
| Q6 | Notifikasi penurunan level gunung api? | **[BAWAAN SEMENTARA]** Tidak (PWA Q10). |
| Q7 | Daftar 20 kategori Lapor Kegiatan InaRISK dipakai apa adanya, atau perlu kategori tambahan (misalnya jalur evakuasi tertutup)? | **[BAWAAN SEMENTARA]** Apa adanya ditambah "Lainnya". |
| Q8 | Lapor Kegiatan diteruskan ke instansi selain BPBD? | **[BAWAAN SEMENTARA]** Tidak; hanya meja BNPB dan aksi `teruskan` ke BPBD. |
| Q9 | Siaran pers bnpb.go.id ikut dikirim sebagai kabar? | **[BAWAAN SEMENTARA]** Tidak pada rilis pertama. |
| Q10 | Paling banyak 20 notifikasi resmi per menit (sekitar 1.200 per jam). Gempa besar bisa menjangkau semua 5.000 langganan. Cukup, atau perlu plan berbayar atau Cloudflare Queues? | **[BAWAAN SEMENTARA]** 20 per menit, urut jarak dari pusat gempa. |
| Q11 | Lapor Kegiatan dibuka untuk warga umum sejak awal? | **[BAWAAN SEMENTARA]** Sama dengan pintu Lapor Bencana yang berlaku saat tiket dibangun. |
| Q12 | Tsunami dari USGS ikut disebut? | **[BAWAAN SEMENTARA]** Tidak; hanya BMKG. |
| Q13 | `edukasi.json` bercatatan "perlu ditinjau Direktorat Kesiapsiagaan BNPB sebelum publik". Boleh butir `sebelum[]` tampil publik di kartu F-A sebelum tinjauan itu? | **[BAWAAN SEMENTARA]** Tidak. Bagian tindakan di F-A disembunyikan di belakang bendera `PI_TINDAKAN` sampai pemilik menjawab; kartu tetap tampil tanpa tindakan. |
| Q14 | Kabar resmi harian bergantung pada laporan harian yang diterbitkan manual. Perlu workflow tersendiri untuk `alun_kabar.py`? | **[BAWAAN SEMENTARA]** Tidak; F-E mengikuti terbitan laporan harian dan diam bila berkas basi. |

## Fase

| Fase | Isi | Syarat |
| --- | --- | --- |
| F0 | Paket ini, bagian AGENTS.md, tiket PI-00 | pemilik menerima paket |
| F1 | F-D Kartu Gempa Terbaru dan F-A Risiko di Lokasi Saya (layar, tanpa push) | PI-01 sampai PI-04 |
| F2 | F-C Lapor Kegiatan | PI-05 sampai PI-07 |
| F3 | F-B dan F-E notifikasi ke perangkat uji (`PW_UJI`) | PI-08 sampai PI-12, kunci VAPID warga dan migrasi produksi oleh pemilik |
| F4 | Notifikasi terbuka untuk publik | jawaban Q1, Q10 dan PW-13 (kebijakan privasi) |
