# RISET: Surveilans penyakit pascabencana

Status bukti dipisah tegas: **[REPO]** terbaca di kode atau dokumen repo dan dikutip dengan berkas:baris; **[INGATAN]** pengetahuan umum penulis yang belum diverifikasi di repo atau di sumber aslinya, wajib diperiksa di SV-00 sebelum dipakai sebagai dasar angka.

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

## 3. Rujukan dan status verifikasinya

| Rujukan | Isi menurut ingatan | Status | Dipakai untuk |
| --- | --- | --- | --- |
| SKDR Kemenkes (Sistem Kewaspadaan Dini dan Respons) | Pelaporan mingguan penyakit potensial KLB dari puskesmas, dengan peringatan dini otomatis dan verifikasi berjenjang oleh dinas kesehatan kabupaten dan kota | [INGATAN] belum diverifikasi; akses data butuh izin Kemenkes | Q2; ambang per penyakit bila dikutip resmi |
| Peraturan menteri kesehatan tentang jenis penyakit menular tertentu yang dapat menimbulkan wabah dan tentang kriteria kejadian luar biasa | Penetapan KLB dan wabah ada pada pejabat kesehatan; kriteria KLB memuat peningkatan kejadian dibanding periode sebelumnya | [INGATAN] nomor dan pasal tidak ditulis karena belum diperiksa | D7 (KLB bukan milik kita); dasar hipotesis rasio peningkatan |
| WHO EWARN (Early Warning, Alert and Response Network) dalam keadaan darurat | Pelaporan sindrom mingguan dari fasilitas kesehatan, daftar penyakit prioritas darurat (diare akut, demam akut dengan ruam dan tanpa ruam, penyakit pernapasan akut, dan lain-lain), ambang peringatan dan verifikasi dalam 24 sampai 48 jam | [INGATAN] belum diverifikasi | Bentuk laporan dan alur verifikasi; ambang resmi bila dikutip |
| Sphere Handbook, standar kesehatan | Layanan kesehatan esensial, pengendalian penyakit menular, dan surveilans dini dalam respons | [INGATAN] belum diverifikasi | Alasan memantau, bukan sumber angka |
| Pedoman tata laksana leptospirosis dan DBD pascabanjir | Leptospirosis muncul beberapa hari sampai beberapa minggu sesudah kontak air banjir; DBD mengikuti genangan tempat berkembang nyamuk dengan jeda mingguan | [INGATAN] rentang pasti belum diverifikasi | Q4 (jendela delapan minggu adalah bawaan, bukan angka bersumber) |

Aturan pakai: butir [INGATAN] tidak boleh menjadi angka di kode atau di layar sebelum SV-00 menutupnya dengan kutipan berkas, nomor peraturan, dan halaman. Sampai itu, semua ambang berpil HIPOTESIS (KEPUTUSAN D6).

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
