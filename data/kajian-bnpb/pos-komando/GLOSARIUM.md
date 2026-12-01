# GLOSARIUM: Pos Komando Digital

| Istilah | Arti di paket ini |
| --- | --- |
| Pos komando | pusat pengendalian penanganan darurat satu kejadian pada satu tingkat; tabel `po_posko`. Berbeda dari Ruang Posko regu karhutla (`src/posko.js`). |
| Pos lapangan | pos komando tingkat `lapangan` di bawah pos kab/kota |
| SKPDB | Sistem Komando Penanganan Darurat Bencana (Perka BNPB 3/2016, Juklak 10/2023); padanan ICS |
| ICS | Incident Command System; hanya pembanding di RISET, bukan istilah layar |
| Komandan | jabatan pimpinan pos komando |
| Staf komando | humas, penghubung, keselamatan (hipotesis, Q2) |
| Staf umum | operasi, perencanaan, logistik, administrasi dan keuangan (hipotesis, Q2) |
| Seksi | jabatan yang memikul tugas; dipakai sebagai kelompok di papan tugas |
| Klaster | delapan klaster nasional; label tugas, bukan jabatan |
| Periode operasi | rentang waktu berurutan tempat satu ROP berlaku, bawaan 24 jam dari 07.00 WIB |
| ROP | rencana operasi periode: sasaran, strategi, keselamatan, sumber daya, tugas |
| Sitrep, renops | dokumen yang sudah ada di `src/pb_dokumen.js`; ROP menunjuknya, tidak menggantikannya |
| Rapat koordinasi | pertemuan terjadwal pos; jenis pengarahan, koordinasi, perencanaan, evaluasi, lain |
| Notulen | butir bahasan, keputusan, tugas dari satu rapat; append-only |
| Butir koreksi | butir notulen yang menunjuk butir lama; tidak mengubahnya |
| Tugas | pekerjaan berseksi dengan tenggat dan penanggung; status di `dl_tindak` |
| Lewat tenggat | tugas tidak selesai dan tenggat sudah lampau; dihitung, bukan status |
| Serah terima | baris penugasan baru untuk jabatan yang sama |
| Versi beku | isi yang ditulis sekali ke R2 privat dengan sidik; perbaikan = versi baru |
| Sidik | SHA-256 dari JSON kanonik |
| Segel | kode verifikasi pada versi beku; bukan tanda tangan elektronik |
| Kunci tugas | `komando\|<id kejadian>\|<id tugas>` di `dl_tindak.kunci` |
| Pengingat | pesan WA lewat `wa_antre` jenis `posko_tenggat`; satu arah |
| Hipotesis | label untuk susunan jabatan sampai Q2 dijawab |
