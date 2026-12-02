# GLOSARIUM: Rumah Dihuni

| Istilah | Arti di modul ini |
| --- | --- |
| KK | Kepala keluarga yang menghuni rumah; satuan penerima bantuan. Dicatat sebagai teks pribadi, bukan kunci pencocokan. |
| Rumah rusak, RB, RS, RR | Tingkat rusak berat, sedang, ringan menurut angka modul Siklus (lebih dari 70 persen, 30 sampai 70 persen, kurang dari 30 persen; keputusan K10 Lapor Lanjutan). Di sini adalah hasil verifikasi. |
| Verifikasi | Pemeriksaan petugas atas rumah yang dilaporkan rusak; menghasilkan tingkat dan tanggal. Berbeda dari laporan awal di `rumah_rusak`. |
| SK penerima | Surat keputusan pejabat daerah yang menetapkan daftar penerima bantuan. Sistem mencatat nomor, tanggal, penerbit; bukan berkas aslinya di fase ini. |
| Dana stimulan | Bantuan dana siap pakai untuk memperbaiki atau membangun kembali rumah (Juklak 5/2024; teks belum ada di repo). Besarannya tidak dikodekan sebagai hak. |
| Tahap pencairan | Pencairan dana ke-n untuk satu rumah; bukan sama dengan tahap daur hidup. |
| Tahap (daur hidup) | Salah satu dari tujuh langkah: terverifikasi, bersk, danacair, dibangun, selesai_bangun, serah_terima, dihuni. |
| Foto progres | Foto kamera bergeotag pada titik mulai, tengah, selesai, serah, kunjungan. |
| Stempel foto | Empat baris di pita bawah foto: waktu server, koordinat, wilayah, petugas dan tugas. Tampilan untuk manusia; kebenaran di kolom D1. |
| Fasilitator | Petugas yang memotret dan mengunjungi rumah atas penunjukan BPBD; bukan peran akun baru. |
| Serah terima | Pernyataan BPBD bahwa rumah diserahkan kepada KK, dengan berita acara dan foto; titik beku. |
| Dihuni | Pernyataan petugas, berbukti satu kunjungan sesudah masa tunggu, bahwa rumah ditempati. Bukan penilaian layak huni oleh sistem. |
| Titik beku | Versi isi yang sidiknya dikunci (`rd_serah`); tidak pernah ditimpa. |
| Segel | Kode 10 karakter dan sidik yang menempel pada titik beku; halaman `/verifikasi/<kode>` memeriksa sampulnya. Bukan tanda tangan elektronik. |
| Sidik | Sha256 isi kanonik atau byte foto tanpa EXIF. |
| Tanda | Penanda untuk ditinjau manusia: `dobel_titik`, `foto_jauh`, `foto_lama`, `foto_dobel`, `macet`, `di_atas_acuan`, `tanpa_foto`, `tanpa_titik`, `serah_tak_dihuni`, `mundur_berdana`, `sumber_batal`. Tanda tidak menolak apa pun. |
| Macet | Rumah di satu tahap lebih dari 60 hari (asumsi internal). |
| Belum didata | Keadaan kab atau tahap tanpa data; berbeda dari nol. |
| Berdampingan, tidak dijumlah | Aturan: angka jejak, meja `rehab`, dan Jitupasna ditampilkan bersama dengan labelnya, tidak digabung. |
| Asumsi-kebijakan | Label angka tanpa pasal sumber di repo (mis. tarif 60/30/15 juta). |
| R3P | Rencana Rehabilitasi dan Rekonstruksi Pascabencana; paling lama 90 hari (Perban 5/2017). |
| Jitupasna | Pengkajian kebutuhan pascabencana; di repo `sk_jitupasna`. |
| Meja Rehab-rekon | Meja `rehab` di `src/meja_spek.js:206`: catatan agregat usulan per kab. |
| Buku Besar Kejadian | `sk_kejadian`, nomor `KJ-`; satu-satunya buku kejadian. |
| Hibah RR | Hibah rehabilitasi dan rekonstruksi ke pemda (Perban 4/2024); bukan bagian modul ini. |
| Tahap 2 | Data lanjutan BPBD di Lapor Bencana (`lj_*`), paket `lapor-lanjutan`. |
