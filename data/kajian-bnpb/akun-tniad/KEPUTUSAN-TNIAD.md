# KEPUTUSAN-TNIAD: Akun TNI Angkatan Darat (lihat saja, semua bencana, profil Kasad dan staf)

Dokumen ini menang atas semua dokumen lain di folder ini. Keputusan pemilik dicatat apa adanya. Hal yang belum diputuskan ada di bagian Q dan tidak dijawab dengan karangan; bawaan sementaranya ditandai **[BAWAAN SEMENTARA]**.

## Masalah

Centurisk97 belum punya akun untuk TNI Angkatan Darat di tingkat pusat. Akun instansi yang ada untuk TNI hanya `kodam` dan `kodim` (`src/instansi.js`), yaitu akun kerja lapangan per wilayah (tugas api, foto, laporan, inventaris). Akun pemirsa (`src/pemirsa.js`) bisa membatasi tampilan, tetapi tidak punya profil dan PIN.

## Keputusan pemilik (21 Des 2026)

| No | Keputusan |
| --- | --- |
| K1 | "Buatkan akun Centurisk untuk TNI Angkatan Darat. Dibatasi aja, yang gaperlu gausah ditampilin di akun itu." |
| K2 | Pemilik memilih bentuk B: akun lihat dengan daftar halaman khusus TNI AD, bukan akun kerja tingkat pusat di atas Kodam. |
| K3 | "Kasad akses atas nama TNI AD." Akun mewakili lembaga TNI AD; Kepala Staf Angkatan Darat adalah pemakai utamanya. |
| K4 | "Lihat doang." Akun tidak menulis apa pun. |
| K5 | "Semua bencana." Semua halaman bencana yang aktif di registri, cakupan nasional. |
| K6 | "Pake PIN/profil." Satu akun lembaga; sesudah sandi tampil layar pilih profil, tiap profil masuk dengan PIN sendiri (pola paket `data/kajian-bnpb/profil-bpbd/`). |
| K7 | "Akun kasad dan staff aja." Profil hanya dua golongan: Kasad dan staf. |
| K8 | Profil dibuat langsung oleh tim kita ("lu"), tanpa pendaftaran mandiri dan tanpa persetujuan admin. |
| K9 | Kasad dan staf melihat halaman yang sama ("sama"). Golongan hanya untuk label dan log. |
| K10 | "Kdam kodim gausah." Akun TNI AD tidak melihat rekap Kodam dan Kodim; akun `kodam` dan `kodim` tidak disentuh. |
| K11 | Profil staf "1 aja": akun berisi tepat 2 profil, 1 Kasad dan 1 staf. |
| K12 | Dalops tidak dibuka ("ga"). |
| K13 | Data per profil hanya nama, pangkat, jabatan, dan foto ("ini aja"). Tanpa NRP, HP, dan surel. Profil Kasad diisi pejabat yang menjabat sekarang: Jenderal TNI Tandyo Budi Revita, dilantik 15 Okt 2026 (Keppres 106/TNI/2026, rilis Setkab). |
| K14 | "Pake logo TNI AD aja, crop dan spacingnya yang bener." Foto kedua profil = lambang TNI AD (Kartika Eka Paksi, berkas domain publik Wikimedia Commons `Insignia of the Indonesian Army.svg`), `foto_profil_tniad.jpg` di folder ini: JPEG persegi 512 px latar putih, logo di tengah, piksel terjauhnya di 84% jari-jari supaya tidak terpotong lingkaran `.pf-foto`. |

## Keputusan rancangan (agent, bisa dibatalkan pemilik)

| No | Keputusan | Alasan |
| --- | --- | --- |
| D1 | Akun lembaga = satu akun pemirsa (`pemirsa`) bertab tunggal `tniad`, dibuat Super Admin di `/admin/akun`. Tab `tniad` tidak boleh digabung tab lain (pemicu D1 di migrasi 0198). Rancangan awal `instansi_akun` jenis baru ditinggalkan: CHECK jenis, 16 rujukan FK, dan kolom NIP, surel, HP wajib di `instansi_profil` bertabrakan dengan K13. | K2, K4; pemirsa sudah lihat saja. |
| D2 | Profil dan PIN memakai tabel sendiri `pemirsa_profil`, `pemirsa_sesi_profil`, `pemirsa_profil_log` (migrasi 0198, SQL di fungsi `pp*` `src/hak.js`, rute di `src/pemirsa_profil.js`). Rumus PIN sama dengan profil BPBD (HMAC bergaram berkunci `PROFIL_KUNCI`, `pinSah`, `pinSementara` dari `src/profil.js`); salah 5 kali = terkunci 15 menit; sesi profil paling lama 12 jam dan tidak melewati sesi akun. Sesudah sandi, akun tanpa profil hanya bisa membuka `/pemirsa/profil`. | K6; mesin PIN satu. |
| D3 | Profil punya kolom golongan `kasad` atau `staf`. Tepat satu profil `kasad` aktif per akun. | K7. |
| D4 | Langkah "3 PIC wajib lalu disetujui admin" tidak berlaku: profil Kasad dan staf dibuat Super Admin lewat tombol profil di baris akun `/admin/akun`; PIN tampil sekali. | K8. |
| D5 | Lihat saja ditegakkan di Worker: akun pemirsa hanya boleh GET pada daftar izin (`pemirsaLihat` di `src/staf.js`); `tniad` menambah baca Operasi (`IZIN_PEMIRSA_TNIAD`: peta, monitor, nilai operasi dan titik, renlap, kepatuhan, papan SK, tindakan, ringkas, misi). Semua tulis tetap 403. Halaman memakai `data-baca-saja`. | K4; menu bukan penjaga hak. |
| D6 | Halaman dibuka lewat gerbang halaman Worker (`arahTniad` di `src/gerbang_halaman.js`): peta utama dengan tab `TAB_TNIAD`, semua halaman bencana aktif dengan semua tabnya, `/prediksi` tab Besok, Tangga, Dampak, dan `/monitor`. Halaman lain dialihkan ke `/`. Tanpa saringan wilayah. | K2, K5, K9, K12. |
| D7 | Data profil (nama, pangkat, jabatan) hanya di D1 dan R2 di balik sesi; tidak pernah di repo, `public/`, atau log. Sandi dan PIN diserahkan ke pemilik sekali, tidak disimpan di berkas. | Repo publik. |
| D8 | Akun `kodam` dan `kodim` tidak berubah. | K10. |

## Daftar halaman (usulan, menunggu cek pemilik)

| Dibuka | Disembunyikan |
| --- | --- |
| Peta utama karhutla: Peta, Insight, Berita, Tren, Dampak, Metode, Simulasi, Monitor | Tab Pelaporan dan semua isian |
| Halaman bencana aktif: banjir, pesisir, cuaca, gempa, udara, gunung api, kekeringan, longsor, dengan semua tabnya | Saham |
| `/prediksi` (Besok, Tangga, Dampak) | Kemitraan kampus, Direktori, Akademisi |
| `/monitor` | LogPal, Ruang Unit, Meja kerja staf, Pos komando |
| | Dalops (K12) |
| | Data pribadi pelapor, korban, pengungsi, orang hilang |
| Tab Operasi peta utama, baca saja | Biaya kontrak operasi udara, halaman `/admin/*` |

## Pertanyaan terbuka

Semua sudah dijawab pemilik 21 Des 2026 (K11 sampai K13).
