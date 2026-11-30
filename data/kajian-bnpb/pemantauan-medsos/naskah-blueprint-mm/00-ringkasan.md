# Ringkasan Blueprint

:::kalimat
Blueprint ini merinci rancangan teknis sistem pemantauan kabar kebencanaan versi biaya rendah: semua penarik, pengolah, penyimpanan kabar, dan bot WhatsApp berjalan di Mac mini kantor yang menyala 24 jam, dengan model bahasa murah lewat OpenRouter dan Cloudflare paket gratis hanya untuk sinyal, keputusan piket, dan status sumber. Dokumen ini memuat sumber dan penariknya, bentuk data, langkah pengolahan, model sinyal kejadian, dashboard, notifikasi, lapis cadangan, perlindungan data, dan ukuran keberhasilan, dan menjadi bahan awal paket dokumen modul sebelum kode ditulis.
:::

:::kartu
Mac mini | Tempat semua penarik, pengolah, penyimpanan kabar, dan bot WhatsApp, dijadwalkan launchd tiap 15 menit (TikTok 30 menit)
4 tabel D1 | Sinyal, keputusan piket, notifikasi, dan ringkasan status sumber; kabar per butir tidak pernah masuk D1
4 lapis | Cadangan penggolongan: model utama, model kedua, model lokal, penyaring kata
0 nama akun | Nama akun warga tidak masuk model bahasa, Cloudflare, dashboard, maupun notifikasi
:::

## Prinsip rancangan

:::temuan
#### 1. Satu penarik per sumber
Sumber yang gagal atau berubah aturan hanya mematikan penariknya sendiri. Status tiap sumber tampil di dashboard.
#### 2. Pakai ulang mesin yang ada
Penentu wilayah, penyaring bahasa, dan pengelompok cerita dari pipeline berita, pencocok kejadian, penarik TikTok, serta antrean kirim bot WhatsApp dipakai ulang tanpa salinan.
#### 3. Mesin tidak pernah mencatat kejadian
Sinyal hanya bahan periksa. Kejadian baru dicatat piket sesudah BPBD atau sumber resmi lain mengonfirmasi.
#### 4. Kabar tinggal di Mac mini
Kabar mentah dan kabar bersih disimpan di basis data berkas di Mac mini selama 30 hari, dan kabar bersih disalin tiap jam ke R2 privat sebagai arsip cadangan. Cloudflare hanya menerima sinyal, keputusan piket, dan status sumber, sehingga tetap pada paket gratis.
#### 5. Tidak ada kegagalan yang diam
Tiap putaran menulis tanda hidup; bila tanda hidup berhenti lebih dari 30 menit, GitHub Actions gagal dan mengirim surel, dan dashboard menampilkan peringatan.
:::
