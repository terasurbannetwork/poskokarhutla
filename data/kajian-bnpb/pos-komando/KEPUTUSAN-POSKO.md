# KEPUTUSAN-POSKO: Pos Komando Digital per kejadian

Dokumen ini menang atas semua dokumen lain di folder ini. Keputusan pemilik dicatat apa adanya. Hal yang belum diputuskan ada di bagian Q dan tidak dijawab dengan karangan; bawaan sementaranya ditandai **[BAWAAN SEMENTARA]**.

## Masalah

Sitrep dan renops sudah ada: `src/pb_dokumen.js` merakit dan membekukan laporan situasi, rencana operasi, laporan kejadian, dan penunjuk renkon dari data sistem. Yang belum ada adalah rumah komandonya: siapa memegang jabatan apa di pos komando sebuah kejadian, rencana operasi tiap periode yang disusun staf, rapat koordinasi beserta notulen dan keputusannya, serta tugas per seksi dengan tenggat dan status. Hari ini hal itu hidup di grup WA dan kertas, jadi tidak ada jejak, tidak ada pengingat tenggat, dan Kaji ulang pasca-kejadian tidak punya bahan koordinasi selain hitungan 3W.

## Keputusan pemilik (1 Des 2026)

| No | Keputusan |
| --- | --- |
| K1 | Pemilik: "Pos Komando Digital (ICS): struktur komando per kejadian, rencana operasi harian, rapat koordinasi dan notulennya, tugas per seksi dengan tenggat. Sitrep dan renops sudah ada, rumah komandonya belum." |
| K2 | Fitur besar: paket dokumen dulu, baru kode (AGENTS.md 3.7). |
| K3 | Turunan dari K1: butir "papan komando SKPDB" yang tadinya "di luar lingkup" di `data/kajian-bnpb/paritas-bencana/KEPUTUSAN-PARITAS.md` Q11 kini masuk lingkup lewat paket ini. Gladi tetap milik program Siklus Bencana. Catatan tindak lanjut untuk sesi induk: ubah baris Q11 di paket paritas dan `data/kajian-bnpb/PERTANYAAN-TERBUKA.md` agar menunjuk ke sini; paket ini tidak menyunting paket lain. |

## Keputusan rancangan (agent, bisa dibatalkan pemilik)

| No | Keputusan | Alasan |
| --- | --- | --- |
| D1 | Satu pos komando selalu menempel pada satu kejadian Buku Besar (`sk_kejadian.id`). Pos komando tidak pernah membuat kejadian, mengubah fasenya, atau menjadi buku kejadian kedua. Boleh dibuka bila fase kejadian terverifikasi, tanggap, atau transisi. | AGENTS.md 2.7 dan 2.9: tidak ada dua buku kejadian. |
| D2 | Istilah di layar dan dokumen: "Pos Komando" dan SKPDB (Sistem Komando Penanganan Darurat Bencana, Perka BNPB 3/2016, Juklak 10/2023). "ICS" hanya dipakai sebagai pembanding di RISET, bukan di layar. | `data/kajian-bnpb/KERANGKA.md` baris 117 (M16) dan baris 280: komando memakai SKPDB, bukan istilah ICS. Lihat Q1. |
| D3 | Satu kejadian boleh punya lebih dari satu pos: tingkat `pusat`, `provinsi`, `kabkota`, `lapangan` (Pos Lapangan). | Pedoman status darurat menyebut aktivasi komando minimal Pos Komando dan Pos Lapangan (`data/kajian-bnpb/pustaka/6-pedoman-status-darurat.md`). |
| D4 | Jabatan berasal dari katalog tetap di kode (`src/po_konst.js`), bukan tabel: komandan; staf komando (humas, penghubung, keselamatan); staf umum (operasi, perencanaan, logistik, administrasi dan keuangan). Delapan klaster nasional dipakai sebagai label seksi tugas, tidak sebagai jabatan. Isi katalog berpil hipotesis sampai dicek ke teks Perka (Q2). | Teks lengkap Perka tidak ada di repo; hanya ringkasan NDPBA hal. 90. |
| D5 | Penugasan jabatan adalah baris append-only. Pemegang jabatan = baris terbaru per jabatan. Serah terima = baris baru, bukan ubah baris lama. Yang disimpan `orang_id` dari register `orang` atau teks unit, tidak pernah nama atau nomor. | Pola `dl_tindak_log`; AGENTS.md 2.3 (register orang) dan 2.38. |
| D6 | Periode operasi adalah objek: nomor urut per pos, mulai, akhir, status (draf, disahkan, ditutup). Bawaan 24 jam (Q6). Periode tidak boleh tumpang tindih. | "Rencana operasi harian" dari K1. |
| D7 | Rencana operasi periode (ROP) = isian terstruktur staf (sasaran, strategi, keselamatan, sumber daya) ditambah tugas per seksi. Angka situasi tidak diketik ulang: ROP hanya menunjuk sitrep beku yang sudah ada (`pb_dokumen`). | Satu mesin dokumen; angka antarsumber tidak dijumlah. |
| D8 | Versi beku ROP, notulen, dan struktur disimpan di tabel `po_beku` dan R2 privat dengan pola yang sama dengan `pb_dokumen` (tulis sekali, `onlyIf etagDoesNotMatch "*"`, sidik SHA-256). Tidak menambah jenis di `pb_dokumen` karena `CHECK (jenis IN (...))` di migrasi 0131 butuh bangun ulang tabel. | Hindari mengubah tabel milik paket lain. |
| D9 | Segel memakai jenis `pb` yang ada dengan `rujukan = "po:<id beku>"`. `segel.jenis` ber-CHECK `lk, lkb, pb, lj` (migrasi 0171), jadi tidak ada jenis baru. | Paket segel-dokumen. |
| D10 | Rapat punya jadwal, peserta, dan butir notulen. Butir notulen append-only; koreksi = butir baru yang menunjuk butir lama. Notulen dibekukan sesudah rapat berstatus selesai. | Notulen adalah catatan keputusan, tidak boleh diam-diam berubah. |
| D11 | Tugas per seksi disimpan di `po_tugas` (isi, seksi, tenggat, penanggung). Status dan riwayatnya hidup di mesin log tindak lanjut yang ada (`dl_tindak`, `dl_tindak_log`) dengan kunci berawalan `komando\|<id kejadian>\|<id tugas>`. Tidak ada mesin status kedua. | Pola `ku_rekomendasi` (kaji ulang): `src/hak.js` 1491 sampai 1519. |
| D12 | Pengingat tenggat lewat antrean `wa_antre` yang ada, jenis `posko_tenggat`, dikirim gateway yang ada. Tanpa router WA bersama, tanpa membaca WA masuk, tanpa balasan. | Pemilik melarang router WA bersama (paket keterpaduan). |
| D13 | Hak: tulis oleh moderator atau staf Pusdalops dan Koordalops (wilayah staf dicek); sahkan oleh Koordalops atau Super Admin; Pimpinan baca; akun BPBD baca-saja untuk pos di wilayahnya (Q14). Pemirsa, instansi lain, dan publik tidak. | Pola `kaji_ulang`, `pb_dokumen`, cakupan wilayah. |
| D14 | Tidak ada model, skor, atau AI di paket ini. Semua hitungan murni (tenggat, hitungan papan, tumpang tindih). Tidak ada klaim "aman". | Menghindari hipotesis yang butuh uji balik. |
| D15 | Layar hidup di `public/siklus/**` sebagai anak `/siklus` (kartu di halaman kejadian, daftar pos, papan pos), bukan folder modul baru dan bukan halaman Dalops. | Folder baru di `public/` butuh paket sendiri; `public/siklus` sudah punya paket. |
| D16 | Awalan nama tabel `po_`; kata "posko" tidak dipakai di kode baru karena `src/posko.js` adalah Ruang Posko regu karhutla. | Hindari tabrakan nama. |

## Pertanyaan terbuka untuk pemilik (Q)

| Q | Pertanyaan | Bawaan sementara | Menahan |
| --- | --- | --- | --- |
| Q1 | Judul permintaan menulis "(ICS)". Istilah di layar: "Pos Komando" dan SKPDB, atau ICS? | **[BAWAAN SEMENTARA]** Pos Komando dan SKPDB (D2). | PO-10 |
| Q2 | Daftar jabatan standar benar sesuai Perka 3/2016 dan Juklak 10/2023? Teks lengkapnya belum ada di repo. | **[BAWAAN SEMENTARA]** katalog D4, ditandai hipotesis di layar. | PO-03 |
| Q3 | Siapa yang menulis: hanya Pusdalops, Koordalops, moderator? | **[BAWAAN SEMENTARA]** ya. | tidak menahan |
| Q4 | Siapa mengesahkan ROP? | **[BAWAAN SEMENTARA]** Koordalops atau Super Admin; Pimpinan hanya membaca. | PO-08 |
| Q5 | Nama pemegang jabatan boleh tampil di versi beku dan cetak? | **[BAWAAN SEMENTARA]** ya, nama dari register `orang` hanya di R2 privat dan cetak staf; tidak di log, jejak, WA, atau repo. | PO-08 |
| Q6 | Panjang dan jam mulai periode operasi? | **[BAWAAN SEMENTARA]** 24 jam, mulai 07.00 WIB. | PO-05 |
| Q7 | Jam pengingat WA dan batasnya? | **[BAWAAN SEMENTARA]** 07.00 dan 15.00 WIB; H-1 dan sesudah lewat tenggat; paling banyak 3 pengingat per tugas. | PO-09 |
| Q8 | Status tugas selain Belum, Dikerjakan, Selesai (misalnya Tertahan)? | **[BAWAAN SEMENTARA]** tiga status; "lewat tenggat" dihitung, bukan status. | tidak menahan |
| Q9 | Pegawai BPBD yang belum ada di register `orang` boleh dipasang ke jabatan? | **[BAWAAN SEMENTARA]** boleh lewat teks unit tanpa orang; tidak membuat baris `orang` dari sini. | PO-04 |
| Q10 | Lampiran (SK pembentukan, foto papan tulis) di fase pertama? | **[BAWAAN SEMENTARA]** belum; teks saja. | tidak menahan |
| Q11 | Retensi data pos komando? | **[BAWAAN SEMENTARA]** disimpan sampai pemilik memutuskan; tidak ada penghapusan otomatis. | tidak menahan |
| Q12 | Jenis bencana apa saja? | **[BAWAAN SEMENTARA]** semua jenis kejadian Buku Besar; karhutla tidak dikecualikan. | tidak menahan |
| Q13 | Ringkasan pos komando (jumlah pos aktif, tugas lewat tenggat) di Layar Pimpinan atau Laporan Berkala? | **[BAWAAN SEMENTARA]** belum; fase 2. | PO-14 |
| Q14 | Akun BPBD (sesi profil) boleh menulis di pos kab/kota wilayahnya? | **[BAWAAN SEMENTARA]** baca-saja dulu. | PO-13 |
