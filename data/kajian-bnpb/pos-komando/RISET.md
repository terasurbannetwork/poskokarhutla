# RISET: Pos Komando Digital

Riset ini dari dokumen dan kode repo. Pencarian web tidak dilakukan. Butir bertanda **[ingatan]** perlu dicek sebelum dipakai sebagai dasar. Butir bertanda **[korpus]** dari ringkasan di `data/kajian-bnpb/pustaka/`.

## 1. Sudah ada lawan belum ada

| Kebutuhan | Sudah ada | Berkas | Belum ada |
| --- | --- | --- | --- |
| Laporan situasi, rencana operasi, laporan kejadian, penunjuk renkon, dibekukan per versi | ya | `src/pb_dokumen.js` (rakit dari data, bekukan ke R2, `kunciBeku`), tabel `pb_dokumen` | rencana operasi yang ditulis staf per periode |
| Kejadian bernomor dan fasenya | ya | `migrations/0120_sk_kejadian.sql`, `src/siklus_kejadian.js`, `src/kejadian_tautan.js` | struktur komando per kejadian |
| Log status dan riwayat append-only | ya | `dl_tindak`, `dl_tindak_log` (`src/hak.js` 473, 474), `src/dalops_tindak.js`; dipakai ulang kaji ulang di `src/hak.js` 1491 sampai 1519 | tugas pos komando di mesin itu |
| Organisasi luar per klaster | ya | `src/tiga_w.js`, `public/siklus/tiga_w.js` | rapat dan notulen |
| Register orang, nomor WA, persetujuan, antrean WA | ya | `migrations/0095_lapangan_orang.sql` (`orang`, `orang_setuju`, `wa_antre`), `src/lapangan_wa.js` | pengingat tenggat |
| Segel dan verifikasi | ya | `src/segel.js`, `migrations/0171_segel.sql` (`jenis` ber-CHECK `lk, lkb, pb, lj`) | segel untuk ROP dan notulen |
| Pelajaran dan rekomendasi pasca kejadian | ya | `src/kaji_ulang.js`, `src/kaji_ulang_rakit.js` | bahan koordinasi untuk kaji ulang |
| Cakupan wilayah BPBD | ya | paket `cakupan-wilayah`, `src/lapor_meja_hak.js` | pos kab/kota di `/instansi` |
| Papan komando SKPDB | tidak | disebut diusulkan di `paritas-bencana/PRD.md` baris 149, Q11 bawaan "di luar lingkup" | semuanya; lihat K3 |

Pencarian `komando`, `notulen`, `periode operasi` di `src/` hanya menemukan label "Posko dan rapat koordinasi" di `src/bencana.generated.js` baris 22 (nama kemampuan registri) dan kalimat saran di `src/meja.js` baris 894. Tidak ada tabel atau rute untuk fitur ini. `src/posko.js` adalah Ruang Posko regu karhutla dan tidak terkait.

## 2. Dasar hukum dan istilah

- Sistem komando: SKPDB, Perka BNPB 3/2016 dan Juklak 10/2023 berlaku; Perka 10/2008 dan 14/2010 tidak berlaku, jangan dirujuk [korpus: `paritas-bencana/RISET.md` baris 115].
- "ICS = SKPDB di semua tingkat"; Posko PDB dipimpin komandan, didukung K/L, pemda provinsi, koordinator bantuan internasional; delapan klaster nasional (SK Kepala BNPB 173/2014): Kesehatan; Pencarian dan Penyelamatan; Logistik; Pengungsian dan Perlindungan; Pendidikan; Sarana dan Prasarana; Ekonomi; Pemulihan Dini [korpus: `pustaka/4-ndpba.md` baris 158, hal. 90].
- Penerapan tidak merata di BPBD provinsi dan kabupaten [korpus: `pustaka/4-ndpba.md` baris 429, hal. 200]. Itu alasan alat ini berguna.
- Status darurat: rapat koordinasi instansi menghasilkan rekomendasi; aktivasi komando minimal Pos Komando dan Pos Lapangan menjadi indikator kapasitas daerah [korpus: `pustaka/6-pedoman-status-darurat.md` baris 18 dan 28].
- Susunan SKPDB: komandan, staf komando (humas, penghubung, keselamatan), staf umum (operasi, perencanaan, logistik, administrasi dan keuangan) **[ingatan, perlu cek ke teks Perka 3/2016]**. Karena itu D4 di KEPUTUSAN berpil hipotesis.

## 3. Praktik pembanding (ICS FEMA) [ingatan]

- Formulir yang lazim: ICS 201 (ringkasan insiden), 202 (sasaran periode), 203 (daftar penugasan organisasi), 204 (penugasan), 205 (komunikasi), 207 (bagan organisasi), 213 (pesan umum), 214 (log kegiatan), 215 (lembar kerja rencana operasi). Dipakai di sini hanya sebagai inspirasi isian: sasaran, penugasan, bagan, log.
- Siklus perencanaan "Planning P": penilaian awal, sasaran, rapat taktik, rapat perencanaan, rencana tindak insiden disahkan, pengarahan periode operasi, pelaksanaan, penilaian. Periode operasi lazim 12 sampai 24 jam. Dipakai sebagai urutan alur di ALUR.md, bukan sebagai istilah di layar.
- Tidak ada kode luar yang disalin dan tidak ada pemeriksaan GitHub. Bila pemilik ingin pembanding perangkat lunak, itu pekerjaan riset terpisah.

## 4. Kesimpulan untuk rancangan

1. Yang kurang adalah objek (jabatan, periode, rapat, notulen, tugas), bukan dokumen situasi. Sitrep dan renops cukup ditunjuk.
2. Semua yang punya status dan riwayat memakai mesin `dl_tindak`; semua yang membeku memakai pola `pb_dokumen`; semua WA lewat `wa_antre`.
3. Nama orang tidak boleh masuk repo atau log; register `orang` sudah ada untuk itu.
4. Risiko terbesar: rancangan jabatan menyimpang dari Perka karena teks lengkapnya tidak di repo (Q2).
