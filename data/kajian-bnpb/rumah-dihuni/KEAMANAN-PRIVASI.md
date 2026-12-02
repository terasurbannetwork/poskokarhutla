# KEAMANAN-PRIVASI: Rumah Dihuni

Repo ini publik. Tidak ada data nyata, nama, NIK, nomor HP, atau koordinat rumah di repo, di contoh uji, atau di dokumen ini.

## 1. Klasifikasi data

| Data | Kelas | Di mana | Siapa membaca |
| --- | --- | --- | --- |
| Nama KK, pemilik, NIK, alamat jalan, HP | pribadi | `rd_rumah.pribadi` (D1) | BPBD wilayahnya, staf Deputi RR |
| Koordinat rumah | pribadi (menunjuk keluarga) | `rd_rumah.lat/lon`, `rd_foto.lat/lon` | idem; tidak pernah di `public/`, tidak ke peramban publik, tidak di respons segel |
| Foto rumah dan berita acara | pribadi | R2 `rumah-dihuni/`, privat | idem lewat rute berizin |
| Nilai dana, nilai SK | keuangan | `rd_dana` | staf Deputi RR, peran fiskal, BPBD wilayahnya |
| Tahap, tingkat, desa, kab, tanda | operasional | `rd_rumah`, `rd_jejak` | peran staf, BPBD, pimpinan (tanpa pribadi dan uang untuk Pimpinan dan BP) |
| Hitungan per kab | agregat | dihitung saat dibaca | peran sesi; tidak publik |
| Sampul segel | publik terbatas | `segel` | siapa saja lewat kode |

## 2. Matriks hak (tanpa peran baru)

| Tindakan | BPBD kab/kota (wilayahnya) | BPBD provinsi | Fasilitator | Staf Deputi RR | Pimpinan, BP | Publik |
| --- | --- | --- | --- | --- | --- | --- |
| Baca hitungan dan tanda | ya | ya (provinsinya) | tugasnya | ya | ya | tidak |
| Baca pribadi | ya | ya | tugasnya | ya | tidak | tidak |
| Baca uang | ya | ya | tidak | ya | tidak (Q16) | tidak |
| Angkat, impor, SK, dana, terima | ya | sesuai Q3 | tidak | ya | tidak | tidak |
| Foto dan kunjungan | ya | tidak | ya | tidak | tidak | tidak |
| Mundur tahap (balik) | tidak | tidak | tidak | ya, beralasan | tidak | tidak |
| Cabut segel | tidak | tidak | tidak | ya, beralasan | tidak | tidak |
| Verifikasi segel | - | - | - | - | - | ya (sampul saja) |

Cakupan wilayah dari `cakupanMeja` dan `dalamWilayah`; rumah di luar wilayah dijawab "tidak ada" (404 sama dengan tidak ditemukan), supaya keberadaan tidak bocor. Pemetaan peran ke `sk_staf`, `sk_instansi`, `admin` final di RD-02 dan diperiksa `guard-api` serta `security-reviewer`.

## 3. Ancaman dan penangkal

| Ancaman | Penangkal | Uji |
| --- | --- | --- |
| Peran tanpa hak membaca pribadi atau uang | `rd*` memilih kolom menurut tingkat baca; tidak ada `SELECT *` ke respons | T8, T9 |
| IDOR: ubah id rumah milik kab lain | `dalamWilayah` di tiap rute id, 404 seragam | T7 |
| Foto dari galeri atau foto palsu | hanya kamera; tidak ada jaminan penuh, jadi ada tanda `foto_jauh`, `foto_lama`, `foto_dobel`, tinjauan BPBD; tidak mengklaim anti-palsu | T11, T12 |
| Foto dicuri lewat tautan | tanpa tautan terbuka, `private, no-store`, URL berumur pendek | T10 |
| Penyuntikan HTML dari isian | semua teks lewat `textContent`/`teks` di layar, tidak `innerHTML`; CSP skrip klasik | T15 |
| CSV berbahaya (rumus lembar kerja) | nilai diawali `=`, `+`, `-`, `@` ditolak di kolom teks atau diberi awalan apostrof saat diekspor (ekspor tidak ada di fase ini) | T14 |
| Pemalsuan serah terima | segel menempel titik beku; sidik dihitung ulang tiap verifikasi; segel bukan tanda tangan elektronik dan tidak ditulis sebagai itu | T13 |
| Ubah riwayat | pemicu tolak `UPDATE` dan `DELETE`; koreksi = baris baru | T4 |
| Pembanjiran impor atau unggah | batas ukuran, batas baris, `ujiLaju` per pelaku, antrean luring dengan `klien_id` unik (idempoten) | T16 |
| Kebocoran lewat log | log Worker memuat id rumah dan kode, tidak memuat `pribadi`, NIK, atau nilai uang (pola `console.warn(JSON.stringify({segel: "tidak_cocok", kode, jenis}))` di `src/segel.js:95`) | T17 |
| Kebocoran lewat WA | tidak ada pesan WA yang memuat data rumah di fase ini | T18 |
| Pencocokan orang diam-diam | tidak ada indeks pada nama atau NIK; tidak ada rute cari nama | T19 |

## 4. Privasi dan UU PDP

- Dasar pengumpulan: penanganan bencana oleh BPBD (tugas dan fungsi), bukan persetujuan warga; rincian dasar hukum ditulis staf hukum BNPB (belum ada di repo; ditandai pertanyaan untuk pemilik di RD-12).
- Minimisasi: tidak ada foto wajah; NIK opsional; jiwa hanya bilangan; kunjungan tidak merekam nama anggota.
- Retensi: 5 tahun sejak penutupan berkas Lapor Lanjutan (D17, Q6); pengosongan `pribadi` dan penghapusan foto R2, jejak tahap dan segel tetap.
- Hak subjek data (akses, koreksi, hapus): lewat BPBD pengelola; sanggah tercatat (Q15). Tidak ada kanal langsung KK di fase ini (Q12).
- Foto berita acara bisa memuat tanda tangan dan nama; diperlakukan pribadi.

## 5. Yang tidak boleh terjadi

Tidak ada koordinat atau nama KK di `public/`, URL, parameter kueri, ekspor segel, pesan WA, atau gambar bagikan OG. Tidak ada angka rupiah di keluaran peran tanpa hak. Tidak pernah ada klaim "aman", "layak huni" sebagai penilaian mesin, atau "tanda tangan elektronik". Kunci API dan secret tidak masuk berkas yang dilacak.
