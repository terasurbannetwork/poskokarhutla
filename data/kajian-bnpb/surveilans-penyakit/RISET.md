# RISET: Surveilans penyakit pascabencana

Status bukti dipisah tegas: **[REPO]** terbaca di kode atau dokumen repo dan dikutip dengan berkas:baris; **[INGATAN]** pengetahuan umum penulis yang belum diverifikasi; bagian 3 sudah diperiksa di SV-00 (2 Des 2026), butir bagian 4 masih ingatan umum.

## 1. Yang SUDAH ada di repo

| Kemampuan | Letak | Pemakaian ulang |
| --- | --- | --- |
| Status layanan faskes per kab per kejadian, empat warna, usulan mesin dan status resmi staf, riwayat append-only | `src/lifeline.js` (rute), `src/lifeline_usulan.js:5` (daftar layanan), `:72` (aturan faskes: hanya kuning, merah dan hijau tidak pernah diusulkan otomatis), `public/siklus/lifeline.js` | Tautan tampilan (D8). Pola rute, bukti, laju, dan cache usulan ditiru. Tidak diubah. |
| Isyarat warga `sehat:faskes_penuh` dan meja dampak `faskes_rusak` | `src/lifeline_usulan.js:11`, `:13` | Tetap isyarat Lifeline; bukan sumber kasus. |
| Meja pengungsi: titik pengungsian, tanggal buka dan tutup, jumlah jiwa, enam sektor kebutuhan termasuk `keb_kesehatan` ada atau tidak | `src/meja_spek.js:41` (SEKTOR), `:251-257` (meja `pengungsi`, kolom `titik_id` kode TP-), `:270` (`jiwa_total`), `:403` (status berjalan atau ditutup), `:430` (tanda `kebutuhan_kurang`) | Penyebut (jiwa) dan daftar pos terbuka. `keb_kesehatan` tetap sektor kebutuhan, bukan kasus. |
| Tempat pengungsian dan pengungsi per jiwa dari BPBD tahap lanjutan | `data/kajian-bnpb/lapor-lanjutan/` (`lj_objek`, jenis `titik`), keputusan bahwa keadaan kesehatan perorangan disimpan di kolom `pribadi` terpisah dan tidak pernah ke AI (`KEPUTUSAN-LANJUTAN.md` D4, D19) | Surveilans tidak menyentuh `lj_objek`; data perorangan tetap di sana. |
| Klaster Kesehatan sebagai satu dari delapan klaster PB nasional | `public/inti/klaster.js:5` (`kunci: "kesehatan"`), paket `data/kajian-bnpb/tiga-w/` | Penghubung ke organisasi pelaksana klaster kesehatan di 3W; tidak menjadi sumber kasus. |
| Gerbang tampil model dan pembanding persistensi dan klimatologi | `scripts/umum/gerbang.py` (`entri`, `tulis`, `putusan`, aturan: tampil hanya bila batas bawah selang 95% selisih di atas nol), `scripts/umum/pembanding.py` (`persistensi` baris 14, `klimatologi` 23, `samakan_alarm` 42, `bootstrap_blok` 117) | Uji sinyal (SV-12). |
| Penyamaran angka kecil, penolakan nomor telepon di teks bebas | `src/lifeline.js:17` (`adaNomor`, lokal, belum diekspor: SV-05 mengekspornya), `src/meja_spek.js:55-59` (`teksBersih`) | Catatan bebas surveilans. |
| Nomor kejadian dan kab terdampak | `src/kejadian_tautan.js`, `sk_kejadian_kab`, `src/siklus_kejadian.js:44` (`dalamBP`) | Cakupan wilayah BPBD. |
| Antrean luring di peramban | `public/inti/antre.js` (dipakai Keterpaduan dan Lapor luring) | Formulir pos tanpa sinyal. |
| Fasilitas kesehatan berkoordinat (OSM, Overture, Wikidata) dengan label cakupan `estimasi-model` | `data/kajian-bnpb/siklus/RISET.md` butir 5, `PRD.md` F2-05 | Konteks "faskes sekitar" di peta kelak; tidak jadi isian wajib. |

## 2. Yang BARU (tidak ada di repo)

Hitungan kasus penyakit per pos per hari; pembanding terhadap hari sebelumnya; sinyal ambang; pelacakan "sudah diteruskan ke dinas kesehatan"; kartu di halaman kejadian; tautan faskes. Pencarian `SKDR`, `EWARS`, `EWARN`, `surveilans`, `diare`, `leptospirosis` di `data/`, `docs/`, `src/` pada 1 Des 2026 tidak menemukan paket, kode, atau kutipan sumber (kecocokan hanya potongan huruf di HTML laporan lama). Tidak ada ambang penyakit yang bersumber di repo.

## 3. Rujukan dan status verifikasinya (SV-00, diperiksa 2 Des 2026)

Status: TERVERIFIKASI berarti teks sumber terbaca dan dirujuk di bawah; TIDAK DITEMUKAN berarti teks utamanya tidak bisa dibaca. Kutipan langsung dibatasi, selebihnya parafrase.

| Rujukan | Status | Isi terbaca (parafrase) | Dipakai untuk |
| --- | --- | --- | --- |
| Pedoman Algoritma SKDR, edisi revisi 2021, Direktorat Surveilans dan Karantina Kesehatan, Kemenkes. Salinan: dinkes.lebakkab.go.id/public/deploy/pdf/1659692960_4008d38cc2b5e34a1040.pdf. Lampiran 1, hlm. 203-206; bab diare akut hlm. 1; leptospirosis hlm. 95-100 | TERVERIFIKASI | SKDR melaporkan penyakit per kode. Diare akut, diare berdarah, tersangka dengue (kode C), pneumonia, dan tersangka chikungunya memakai nilai ambang "peningkatan kasus 2 kali dari periode waktu sebelumnya". Untuk tersangka dengue tabel menulis tidak ada kriteria KLB; kriteria KLB DBD (naik 2 kali, atau sebelumnya tidak ada kasus, atau kematian naik lebih dari 50 persen) berlaku untuk DBD. Leptospirosis (kode R): kriteria KLB mengacu Permenkes 1501/2010. ILI (kode Y) tertulis tanpa nilai ambang. Setiap alert dikirim ke verifikasi dinas kesehatan kab/kota. Edisi 2021 tidak memuat "ISPA" sebagai penyakit terpisah; yang ada ILI dan pneumonia. Masa inkubasi di tabel: diare akut 1-3 hari, tersangka dengue 4-7 hari, tersangka leptospirosis 3-7 hari. Banjir disebut faktor risiko leptospirosis dan surveilans intensif di wilayah banjir dianjurkan (bab leptospirosis, nomor halaman tepatnya belum dicocokkan). | Q2; penentuan bahwa ambang resmi berbentuk rasio dua kali, bukan hitungan mutlak |
| Peraturan Menteri Kesehatan 1501/Menkes/Per/X/2010 tentang jenis penyakit menular tertentu yang dapat menimbulkan wabah dan upaya penanggulangan, Kemenkes, 2010. Teks: pasal.id/peraturan/permen/permenkes-1501-menkes-per-x-2010 (halaman itu sendiri berstatus belum ditinjau; naskah resmi di jdih.kemkes.go.id perlu dicocokkan oleh pemilik) | TERVERIFIKASI (dari salinan sekunder) | Pasal 4 ayat (1): daftar penyakit termasuk DBD (huruf c) dan leptospirosis (huruf l); diare akut tidak masuk daftar ini. Pasal 6: tujuh kriteria KLB, antara lain kasus terus naik tiga periode berturut-turut (b), naik dua kali atau lebih dibanding periode sebelumnya (c), dan kasus sebulan naik dua kali atau lebih dibanding rata-rata bulanan tahun sebelumnya (d); angka kematian kasus naik 50 persen atau lebih (f). Pasal 7 dan 8: KLB ditetapkan kepala dinas kesehatan kab/kota, lalu provinsi, lalu Menteri. Status berlaku di salinan itu tidak diperiksa terhadap peraturan pengganti. | D7 (KLB bukan milik kita); dasar bentuk rasio dua kali |
| WHO, Early Warning Alert and Response in Emergencies: an operational guide, Geneva, 2022, ISBN 978-92-4-006358-7. Teks: mhewc.org/wp-content/uploads/2025/09/9789240063587-eng.pdf. Bagian 5.1.7 dan 6.4 (Tabel 13, hlm. 63); verifikasi sinyal di bagian alert | TERVERIFIKASI | Tiap penyakit prioritas wajib punya ambang alert; jenisnya nilai tetap, rata-rata bergerak, atau tren historis. Ambang ditentukan menurut konteks, musiman, kekebalan, dan risiko lingkungan, tidak ada angka global tunggal. Contoh di panduan: diare berdarah lima kasus per minggu, kasus VHF satu kasus (hanya contoh ilustrasi). Setiap sinyal diverifikasi secepatnya, idealnya dalam 24 jam sejak dilaporkan. Panduan ini menggantikan EWARN edisi 2012. Leptospirosis ada di daftar contoh penyakit; diare, ISPA, dan dengue tidak diberi angka ambang baku. | Bentuk laporan, alur verifikasi, dasar bahwa ambang kita boleh disetel konteks |
| Sphere Handbook 2018 (edisi keempat), Health Standard 2.1.2 (surveilans, deteksi wabah, respons dini) | TIDAK DITEMUKAN (teks utama 403/tidak terbaca) | Hanya ringkasan sekunder (The Friendly Sphere Handbook, 2026) yang terbaca: sistem peringatan dini yang disesuaikan konteks, dengan laporan dari 90 persen fasilitas kesehatan tiap minggu. Halaman dan kata asli 2018 belum dicocokkan. | Alasan memantau dan acuan cakupan pelaporan; bukan sumber angka |
| Rentang waktu leptospirosis dan DBD pascabanjir, termasuk jendela delapan minggu pada Q4 | TIDAK DITEMUKAN sebagai angka pascabanjir | Yang bersumber hanya masa inkubasi SKDR (lepto 3-7 hari, dengue 4-7 hari) dan penyebutan banjir sebagai faktor risiko. Tidak ada jendela pascabanjir resmi yang terbaca. | Q4 tetap bawaan, bukan angka bersumber |

Perbedaan penting dengan bawaan: (1) ambang resmi SKDR untuk diare, dan untuk DBD dalam konteks KLB, berbentuk rasio dua kali periode sebelumnya tanpa batas minimal kasus; bawaan Q3 kita menambah minimal kasus dan rasio tiga kali, serta memakai hitungan mutlak tujuh hari untuk DBD dan leptospirosis. (2) ISPA bukan penyakit SKDR 2021; padanannya pneumonia (rasio dua kali) dan ILI (tanpa ambang). (3) Kriteria Pasal 6 dihitung per periode yang sesuai penyakit (jam, hari, minggu), bukan per tiga hari. Q3 perlu keputusan pemilik: pakai bentuk resmi (rasio dua kali, tanpa minimal) berdampingan dengan bawaan, atau tetap bawaan. Sampai dijawab, bawaan tetap berjalan dan HIPOTESIS.

Aturan pakai: angka resmi tidak menggantikan ambang kita; ambang di kode tetap berpil HIPOTESIS sampai lolos gerbang (KEPUTUSAN D6). Yang boleh dikutip sebagai sumber hanyalah butir TERVERIFIKASI di atas.

## 4. Pelajaran desain dari praktik surveilans darurat (ingatan umum)

1. Sinyal dini bergantung pada konsistensi pelaporan harian atau mingguan dari tempat yang sama; lonjakan palsu muncul bila jumlah pos yang melapor berubah. Karena itu cakupan pelaporan (pos lapor dibanding pos terbuka) tampil di samping sinyal dan menjadi syarat data cukup.
2. Pengungsi bertambah di hari-hari awal, jadi angka kasus mentah naik walau laju per jiwa tidak. Penyebut jiwa dari meja pengungsi dipakai bila ada dan, bila tidak ada, laju tidak ditampilkan (bukan nol).
3. Satu laporan "nihil" yang sengaja ditekan jauh lebih berguna daripada diam. Tombol lapor nihil ada di formulir.
4. Mesin menyusun fakta, manusia berwenang menetapkan (pola Lifeline D3 dan Kaji ulang D6).
5. Tanpa label kejadian lonjakan yang dikonfirmasi, tidak ada cara mengukur sinyal. Sumber label menjadi Q12.

## 5. Risiko

| Risiko | Penanganan |
| --- | --- |
| Pos kecil: hitungan satu atau dua kasus bisa mengidentifikasi orang | Penyamaran sel kurang dari 5 (Q7), tanpa nama, tanpa catatan bebas bernomor |
| Selisih antar-tampilan (selisih dua sumber atau hari berurutan) membuka angka tersamar | Tampilan tidak menghitung selisih antar sel tersamar; rincian pos hanya untuk peran staf (KEAMANAN-PRIVASI) |
| Sinyal dikira status KLB | Label tertulis "perlu dicek"; tanpa kata KLB; tombol "diteruskan ke dinas kesehatan" |
| Data bolong dibaca sebagai tenang | Empat label dengan "belum cukup data" sebagai bawaan; cakupan tampil |
| Pos tidak punya sinyal | Antrean luring (D14) |
