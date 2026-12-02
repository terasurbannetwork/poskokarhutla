# PRD: Pelacak Rumah Rusak sampai Dihuni

Dokumen pendamping KEPUTUSAN-RUMAH.md. Nomor fitur `F-n` dirujuk TIKET dan RENCANA-UJI.

## Tujuan

Pimpinan dan BPBD dapat menjawab untuk satu kejadian: berapa rumah di tahap mana, rumah mana yang macet, mana yang sudah diserahterimakan dengan bukti, dan mana yang sudah dihuni; dan untuk satu rumah: riwayat lengkap dari verifikasi sampai dihuni, dengan foto bergeotag dan segel pada serah terima.

## Peran

| Peran | Melakukan | Tidak boleh |
| --- | --- | --- |
| BPBD kab/kota (profil PIC) | Angkat rumah, impor daftar, isi SK dan dana untuk daerahnya sendiri, tunjuk fasilitator, terima serah terima | Melihat kab lain |
| BPBD provinsi | Membaca semua kab di provinsinya, mengisi atas nama kab bila diizinkan Q3 | Melihat provinsi lain |
| Fasilitator lapangan | Foto progres dari kamera, isian kunjungan dihuni | Mengubah SK atau dana |
| Staf Deputi RR (peran staf yang ada) | Menerima, koreksi berjejak, mundur tahap beralasan, melihat nasional | Menghapus jejak |
| Pimpinan dan BP | Membaca papan dan hitungan | Menulis |
| Publik | Hanya halaman verifikasi segel (sampul) | Selain itu tidak ada |

## Fitur

| ID | Fitur | Wajib |
| --- | --- | --- |
| F-1 | Angkat rumah dari objek `rumah` tahap 2 (RB, RS, RR saja) satu per satu atau massal per berkas, dengan pratinjau dan hitungan yang akan masuk | ya |
| F-2 | Impor CSV hasil verifikasi atau SK penerima (kolom tetap, pratinjau galat per baris, tanpa pencocokan nama) | ya |
| F-3 | Isi satu rumah manual (kab, desa, titik, tingkat, KK) | ya |
| F-4 | Daur hidup tujuh tahap dengan bukti per tahap (ALUR bagian 2) dan sisi keluar ditolak atau mundur | ya |
| F-5 | Catatan SK penerima per rumah: nomor, tanggal, penerbit (teks), tanpa unggahan berkas penuh di fase ini | ya |
| F-6 | Catatan dana per tahap pencairan: nomor tahap, nilai, tanggal, rujukan dokumen; koreksi dengan baris pembatal | ya |
| F-7 | Foto progres dari kamera dengan stempel, antrean luring, penanda `foto_jauh`, `foto_lama`, `foto_dobel` | ya |
| F-8 | Serah terima: berita acara (nomor, tanggal, foto), titik beku, segel jenis `rd` | ya |
| F-9 | Kunjungan dihuni: satu kunjungan fasilitator sesudah masa tunggu dengan foto dan isian ya atau tidak | ya |
| F-10 | Papan per kab: rumah per tahap dan tingkat, macet, selisih terhadap meja `rehab` dan Jitupasna | ya |
| F-11 | Papan nasional per kejadian: per provinsi dan kab, kab "belum didata" ditandai | ya |
| F-12 | Daftar tanda untuk ditinjau: `dobel_titik`, `foto_jauh`, `foto_lama`, `macet`, `di_atas_acuan`, `tanpa_foto` | ya |
| F-13 | Kartu riwayat satu rumah (laci jejak) dengan foto, tanpa data pribadi bagi peran yang tidak berhak | ya |
| F-14 | Cetak A4 berita acara serah terima ber-QR segel | tidak (RD-11) |
| F-15 | Ekspor hitungan per kab untuk Laporan Berkala | tidak (Q10) |

## Larangan

- Tidak ada tampilan publik rumah atau KK, tidak ada peta titik rumah di `public/`.
- Tidak ada angka rupiah di `public/`, di keluaran segel, di WA, atau di URL.
- Tidak ada pencocokan orang dari nama atau NIK.
- Tidak pernah menulis "aman", "layak huni" sebagai vonis mesin, atau "sesuai ketentuan"; status "dihuni" adalah pernyataan petugas dengan bukti, bukan penilaian sistem.
- Tidak ada tabel rumah rusak kedua dan tidak ada buku kejadian kedua.
- Tidak ada foto dari galeri dan tidak ada foto wajah.
- Tidak mengubah meja `rehab`, `sk_jitupasna`, atau `rekapTingkat`.

## Ukuran keberhasilan (bisa diperiksa)

1. Tiap rumah bertahap `serah_terima` atau lebih memiliki setidaknya satu foto kamera bertitik dan satu segel, atau tanda `tanpa_foto`.
2. Hitungan papan sama dengan hitungan langsung di tabel (uji T3).
3. Nol kolom pribadi atau rupiah terbaca oleh peran tanpa hak (uji T8, T9).
4. Selisih terhadap meja `rehab` tampil sebagai selisih, tidak diam-diam disamakan.
