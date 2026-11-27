# PRD: Akun BPBD hanya melihat daerahnya

## 1. Tujuan

PIC BPBD yang sudah masuk lewat alur profil (sandi lembaga, pilih profil, PIN) langsung melihat daerahnya sendiri di layar kerja dan dasbor, tanpa harus mencari daerahnya di peta atau daftar seluruh Indonesia (KEPUTUSAN K1).

## 2. Pengguna

| Pengguna | Cakupan |
| --- | --- |
| PIC BPBD kab/kota (sesi profil aktif) | kab/kotanya sendiri |
| PIC BPBD provinsi (sesi profil aktif) | semua kab/kota di provinsinya (K4) |
| Staf BNPB, admin, pemirsa | tidak berubah, seluruh Indonesia |
| Pengunjung tanpa akun | tidak berubah |

## 3. Fitur

| No | Fitur | Layar | Jenis batas | Tiket |
| --- | --- | --- | --- | --- |
| F-1 | Dalops untuk BPBD di `/instansi/dalops`: data tiap jenis bencana disaring di Worker ke cakupan akun; baca saja | `/instansi/dalops` | **akses** (server) | CW-02, CW-03, CW-04 |
| F-2 | Log tindak lanjut Usulan langkah dibaca BPBD hanya untuk kab/kota dalam cakupan, tanpa tombol ubah, tanpa nama staf pengisi (Q5) | `/instansi/dalops` | akses (server) | CW-03 |
| F-3 | Bagian Dalops yang datanya khusus staf disembunyikan untuk BPBD (logbook harian, meja catatan dan Laporan Masuk staf, rincian dampak per desa, Lifeline, semua tulisan dan dummy) | `/instansi/dalops` | akses (server tetap menolak) | CW-04 |
| F-4 | PIC BPBD yang sudah PIN bisa membuka halaman peta yang terkunci (peta utama, peta bencana, `/prediksi`, `/monitor`) seperti akun pemirsa; halaman terkunci lain dialihkan ke `/instansi` (K7) | gerbang halaman | **akses** (server) | CW-01 |
| F-5 | Peta utama terbang ke daerah BPBD dan menyaring isi tab; pil "BPBD <nama>" dengan tombol "Seluruh Indonesia"; tetap bisa digeser | `/` | tampilan (data publik) | CW-06 |
| F-6 | `/instansi/data-bencana` mengunci wilayah awal ke cakupan akun dari `/api/instansi/saya`, bukan dari URL; pil wilayah sama dengan F-5 | `/instansi/data-bencana` | tampilan (data publik) | CW-05 |
| F-7 | Menu pintu `instansi` memuat "Pantau Dalops" | menu | - | CW-01 |
| F-8 | Halaman peta bencana aktif di registri (`/banjir`, `/pesisir`, `/cuaca`, `/gempa`, `/udara`, `/gunungapi`, `/kekeringan`), `/prediksi`, dan `/monitor` terbang ke daerah dan menyaring butir berwilayah, menyembunyikan angka nasional yang tidak bisa dipecah (D16) | halaman peta bencana | tampilan | CW-07 |
| F-9 | Peta utama mode BPBD: tab Saham tidak ada; Laporan dan Operasi tampil versi daerahnya (F-14, F-15); tab yang disembunyikan pemilik untuk umum tetap tersembunyi; daftar tab ditulis Worker dan ditegakkan gerbang (D13, D14, Q12) | `/` | **akses** (server) | CW-08 |
| F-10 | Tab Dalops di peta utama membuka `/instansi/dalops` untuk BPBD (D15) | `/` | - | CW-08 |
| F-11 | Kejadian bencana di `/lapor` (tab Alun-alun kabar resmi dan `/lapor/hari-ini`) dan kompleks api di tab Insight dan Simulasi peta utama disaring ke daerah BPBD | `/lapor`, `/` | tampilan (data publik) | CW-09, CW-08 |
| F-12 | Laporan warga terverifikasi di Alun-alun `/lapor` disaring ke daerah BPBD; butir yang hanya membawa nama kab tanpa provinsi tidak ditampilkan saat tersaring (D16); meja `/lapor/meja` tetap tersaring di server seperti sekarang | `/lapor` | tampilan (data publik); meja: akses | CW-09 |
| F-14 | Tab Laporan BPBD: Laporan karhutla harian terkunci ke daerahnya (kab/kota hanya baris kab/kotanya), Paparan per daerah untuk BPBD provinsi; Laporan bencana harian BNPB tidak tampil (K9, D20) | `/`, `/laporan`, `/paparan` | tampilan (data publik) | CW-11 |
| F-15 | Tab Operasi BPBD: base, armada, gerak, renlap, dan temuan operasi udara hanya untuk daerahnya, disaring di Worker (K11, D21) | `/operasi` | **akses** (server) | CW-10 |
| F-13 | Monitor deteksi api terbuka untuk BPBD dengan data tersaring `lingkupSql` yang sudah ada (K8, D18) | `/monitor` | akses (server) | CW-01 |

Batas **akses** berarti data di luar cakupan tidak pernah dikirim Worker. Batas **tampilan** berarti data publik tetap bisa dibuka siapa saja; layar hanya memulai dan menyaring ke daerah BPBD (K3). Dokumen dan teks layar tidak boleh menyebut batas tampilan sebagai pengaman.

## 4. Kriteria berhasil

- BPBD kab/kota yang membuka `/instansi/dalops` hanya menerima baris kejadian kab/kotanya (diuji dengan dua akun dari provinsi berbeda dan dua kab dalam satu provinsi).
- Sesi akun tanpa sesi profil mendapat 401 `profil_perlu` di semua rute baru.
- PIC BPBD sesudah PIN bisa membuka peta utama dan peta bencana, yang mulai di daerahnya; sesudah keluar, halaman peta mengalihkan ke `/masuk`.
- Tab Saham dan halaman terkunci di luar daftar BPBD tidak bisa dibuka BPBD, juga lewat tautan langsung.
- `/bnpb/dalops` untuk staf tidak berubah (uji lama tetap hijau).

## 5. Larangan

Tidak ada sesi, tabel, atau jenis akun baru; satu-satunya perubahan kuki adalah Path `sesi_profil` (D1). Tidak ada pengalihan sesudah PIN (D4). Tidak ada salinan aturan wilayah (D3). Tidak ada nama PIC, id akun, atau token di atribut halaman (D8). Tidak menulis "aman". Kosong tidak ditulis nol: kab/kota tanpa kejadian tertulis "Belum ada kejadian tercatat untuk <nama>".
