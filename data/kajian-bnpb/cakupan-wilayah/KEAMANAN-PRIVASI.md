# KEAMANAN-PRIVASI: Akun BPBD hanya melihat daerahnya

## 1. Matriks hak

| Pelaku | `/api/dalops/*` (staf) | `/api/instansi/dalops/*` | `/instansi/dalops` | Halaman peta (`HALAMAN_BPBD`) | Halaman terkunci lain |
| --- | --- | --- | --- | --- | --- |
| Staf Pusdalops, Koordalops, Pimpinan, admin | seperti sekarang | 401 | 303 ke `/bnpb/dalops` | seperti sekarang | seperti sekarang |
| Pemirsa | seperti sekarang | 401 | 303 ke `/instansi` | tab miliknya (tidak berubah) | tidak berubah |
| BPBD, sesi profil aktif | 401 | baca, tersaring | halaman | lolos, tab daftar BPBD | 303 ke `/instansi` |
| BPBD, sesi akun tanpa profil | 401 | 401 `profil_perlu` | 303 ke `/instansi` | 303 ke `/masuk` (form sandi menerima akun BPBD, K21) | 303 ke `/masuk` |
| Akun Polri, TNI (belum dibuat) | 401 | 403 | 403 | 303 ke `/masuk` (`akunDariProfil` hanya pemda) | 303 ke `/masuk` |
| Tanpa sesi | 401 | 401 | 303 | 303 ke `/masuk` | 303 ke `/masuk` |

Halaman peta yang dibuka BPBD membaca data publik (`public/data/**`); yang dibuka gerbang adalah cangkang halamannya, sama dengan pemirsa. Tab yang tidak ada di daftar BPBD ditolak juga lewat tautan langsung (D14, D17).

## 2. Data yang boleh keluar ke BPBD

Daftar izin kolom baris kejadian Dalops (hanya kolom ini yang dikirim; kolom lain dibuang di Worker):

- dari `baris()`: `id`, `prov`, `prov_kode`, `kab`, `kab_kode`, `mulai`, `pertama`, `terakhir`, `n_laporan`, `kk`, `jiwa`, `mengungsi`, `kk_u`, `rumah_terendam`, `n_kec`, `n_desa`, `tinggi_cm`, `surut`, `kondisi` (Q3), `md`, `hilang`, `status_darurat`;
- dari `rakit()` (Q8, dibuka sesudah `security-reviewer` memeriksa isi nyata di CW-02): `kec`, `desa`, `riwayat`, `upaya`, `terlibat`, `kebutuhan`, `kendala`, `upaya_tgl`, `pusat`.

Jenis selain banjir dibuat oleh pipeline lain (`karhutla`, `gempa`, dan seterusnya); CW-02 mencatat bentuk tiap jenis dari pembuatnya dan menetapkan daftar izin per jenis sebelum jenis itu dibuka. Jenis tanpa pembuat tercatat tidak dibuka (D12). Kolom baru yang ditambahkan pipeline kelak **tidak** ikut otomatis; harus masuk daftar izin lewat tiket.

Rekap Laporan Masuk: `jenis`, `prov`, `lokasi`, `tempat`, `sifat`, `status`, `label`, ditambah kunci hari `tanggal`, `diterima`, `jam`, `status`, `laporan`, `menonjol`, `lewat`, `alasan`.

Log tindak lanjut: kunci, status, waktu ubah. Tanpa `catatan` (Q10) dan tanpa nama pengisi (Q5).

Tidak pernah dikirim ke BPBD: teks logbook asli, nama petugas Pusdalops, nama staf pengisi log tindak lanjut, catatan teks bebas staf, rincian dampak per desa paket dampak-peringatan, catatan meja staf, data kab/kota atau provinsi lain.

## 3. Kuki dan atribut halaman

- `sesi_profil` kini berjalur `/` (K7), sama dengan `sesi_pemirsa` dan `sesi_masuk`: `HttpOnly; Secure; SameSite=Lax`, token hanya tersimpan sebagai hash di D1 (profil-bpbd). Kuki akun lembaga `sesi_instansi` tetap sempit, jadi layar kerja tetap butuh dua kuki.
- Karena kuki profil kini terkirim ke semua rute, `tolakOrigin` berlaku di semua POST yang membawanya; `security-reviewer` memeriksa di CW-01 bahwa tidak ada rute yang memperlakukan kuki profil sebagai hak tulis selain rute yang memang memanggil `akunAktif` atau `akunDariProfil`.
- Atribut `data-bpbd-wilayah` dan `data-bpbd-tab` hanya memuat tingkat, kode provinsi, nama kab/kota, label lembaga, dan nama tab (D8). Tanpa nama PIC, NIP, HP, email, id akun, id profil, atau token. Halaman yang memuat atribut dikirim `cache-control: private, no-store`, `vary: cookie`, tanpa `ETag`, di host mana pun, supaya tidak tersimpan untuk pengunjung lain.
- Kuki lama di tiga Path lama selalu dihapus saat kuki profil terbit atau dihapus (D1), supaya token yang sudah dicabut tidak terbaca lebih dulu.

## 4. Data publik tetap publik

Saringan wilayah di halaman peta, `/lapor`, dan Data Bencana adalah tampilan: berkas `public/data/**` tetap aset statis terbuka, dan cangkang halaman peta tetap terkunci seperti sekarang untuk selain staf, pemirsa, dan BPBD. Teks layar dan dokumen tidak boleh menyebut saringan tampilan sebagai pengaman.

## 5. Jejak

`catatKerja` (`src/instansi.js:140-143`) hanya mencatat tulisan oleh sesi profil, dan rute baru paket ini semuanya `GET`, jadi pembukaan Dalops **tidak** tercatat di log profil, sama dengan layar baca BPBD lain. Tidak ada log baru (Q11). Masuk, PIN salah, dan terkunci tetap tercatat oleh alur profil-bpbd.

## 6. Repo publik

Tidak ada data Dalops, nama, atau nomor di repo. Uji memakai berkas Dalops karangan di fixture dengan nama kab nyata tanpa angka nyata.

## 6. Risiko yang diterima (QA 27 Nov 2026)

| Risiko | Kenapa diterima | Batas |
| --- | --- | --- |
| Baris Dalops lintas kab dan baris tingkat provinsi dikirim utuh, termasuk `desa`, `kec`, `riwayat` kab lain dalam baris yang sama | Satu kejadian logbook mencakup beberapa kab; memotong baris akan membuat angka kejadian tidak utuh (ALGORITMA 2.2, Q2, Q8 diterima pemilik) | Hanya baris yang salah satu kab-nya dalam cakupan; daftar izin kolom tetap berlaku |
| Temuan operasi tanpa `kab_kode` dari armada base provinsi sampai ke akun kab dengan koordinat se-provinsi; saringan poligon hanya di peramban | Kolom `kab_kode` tidak pernah diisi pengisi mana pun (D23); tanpa ini BPBD melihat nol temuan padahal ada | Data operasi base provinsi memang terbuka untuk BPBD kab di provinsi itu (Q14); saringan peramban adalah tampilan, **bukan pengaman** |
| Rute Dalops BPBD mengurai berkas nasional dari R2 (`JSON.parse`) | Rute staf hanya meneruskan berkas; BPBD harus disaring | Hasil saringan disimpan sementara per wilayah dan versi berkas; bila berkas di R2 produksi terlalu besar untuk batas CPU Worker Free, pemecahan per provinsi di pipeline (DESAIN-TEKNIS A3) adalah keputusan pemilik |
