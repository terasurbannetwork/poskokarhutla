# BAB 2 Metode

## 2.1 Telaah dokumen platform

Kajian ini membaca dokumentasi resmi pengembang tiap platform yang dapat dibuka per 20 sampai 26 November 2026: Instagram Graph API (pencarian tagar), Threads API (pencarian kata kunci), Graph API Facebook (akses konten halaman publik dan catatan perubahan versi 19.0 tentang Groups API), Meta Content Library, X API (daftar harga), dan TikTok Research Tools (syarat kelayakan). Bila dokumen resmi tidak memuat angka, kajian ini memakai ulasan pihak ketiga dan menandai angka itu sebagai perlu diperiksa ulang.

## 2.2 Telaah pustaka

Pustaka yang ditelaah mencakup penelitian deteksi gempa dari Twitter, survei pengolahan unggahan media sosial saat darurat, alat penggolongan kabar darurat yang dipakai lembaga kemanusiaan, dan pengalaman PetaBencana.id di Indonesia. Telaah ini dipakai untuk menentukan langkah pengolahan dan alasan verifikasi oleh manusia.

## 2.3 Telaah sistem yang sudah berjalan

Kajian ini membaca kode dan keluaran yang sudah ada di repositori sistem Centurisk97:

- pipeline berita karhutla, yang menarik Google News RSS dan menulis berkas berita publik;
- penarik TikTok per tagar lewat peramban lokal tanpa login;
- pengolah post media sosial kurasi admin;
- pembuat peringatan dari berita untuk semua bencana;
- bot WhatsApp dan pengatur otomatis di Mac mini kantor;
- pemakaian Cloudflare (Worker, D1, R2) dan GitHub Actions oleh sistem.

Ukuran keluaran per 20 November 2026 dihitung langsung dari berkas datanya: 3.987 artikel karhutla dari 1.108 sumber dalam jendela 120 hari.

## 2.4 Penyusunan rancangan hemat

Setiap butir biaya rancangan awal diperiksa dengan tiga pertanyaan: apakah butir itu dapat diganti sesuatu yang sudah dimiliki BNPB, apakah volumenya dapat dikurangi tanpa menurunkan cakupan kejadian, dan apakah butir itu dapat dipakai hanya saat diperlukan. Butir yang tetap diperlukan diberi cadangan, supaya penghematan tidak membuat sistem berhenti diam-diam.

## 2.5 Perhitungan biaya

Biaya dihitung dari perkiraan volume dikali harga satuan. Asumsi yang dipakai:

- kurs Rp16.500 per dolar Amerika Serikat;
- sekitar 20.000 kabar mentah per hari, dan sekitar 3.000 kabar per hari yang lolos penyaring kata (perkiraan, terukur pada minggu pertama);
- penggolongan dikirim 20 kabar per permintaan, dengan 1.500 token instruksi, 4.000 token kabar, dan 1.200 token keluaran per permintaan;
- harga model bahasa per juta token dari daftar model OpenRouter pada 26 November 2026, dan harga Claude Haiku 5.5 dari Anthropic sebagai pembanding;
- sekitar lima kandidat kejadian baru per hari yang diringkas model bahasa;
- uji balik pemilihan model pada contoh 50.000 kabar arsip untuk lima model;
- biaya isi saldo OpenRouter sekitar 5,5 persen;
- cadangan 10 persen untuk perubahan harga dan volume.

Mutu model bahasa tidak dinilai dari klaim penyedia, tetapi dari uji balik berita arsip terhadap logbook Pusdalops, tanpa pelabelan data uji terpisah.
