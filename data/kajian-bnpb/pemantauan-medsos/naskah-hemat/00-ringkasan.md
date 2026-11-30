# Ringkasan untuk Pimpinan

:::kalimat
Pemantauan kabar kebencanaan di portal berita, Instagram, Threads, dan TikTok dapat dijalankan seluruhnya di Mac mini kantor yang sudah menyala 24 jam, dengan model bahasa murah lewat OpenRouter, seharga sekitar Rp113 ribu per bulan. Server sewaan, Cloudflare berbayar, penarik pihak ketiga, dan verifikator tambahan tidak diperlukan, dan sistem tetap berjalan bila salah satu bagiannya gagal.
:::

:::kartu
Rp113 ribu | Biaya per bulan, ditambah sekitar Rp178 ribu sekali di awal untuk uji pemilihan model
Turun hampir 99 persen | Dibandingkan Paket Mulai Rp8,8 juta dan Paket Lengkap Rp59,2 juta per bulan
Empat lapis | Cadangan model bahasa: model utama, model kedua, model lokal di Mac mini, penyaring kata
15 sampai 30 menit | Jeda dari kabar terbit sampai layar piket, sama dengan rancangan awal
:::

## Lima butir mahal yang dicoret

:::temuan
#### 1. Penarik pihak ketiga (Rp7,4 juta per bulan)
Dulu dipakai untuk memperluas Instagram di luar batas 30 tagar per minggu, menarik TikTok tanpa peramban sendiri, dan menarik Facebook. Penarik TikTok sudah berjalan lewat peramban di Mac mini, batas 30 tagar cukup bila tagar dipilih per jenis bencana, dan halaman Facebook BPBD, pemerintah daerah, serta media lokal dibaca lewat jalur resmi Meta setelah izin turun. Grup Facebook tidak dapat dibaca lewat jalur resmi mana pun sejak Meta mencabut Groups API pada April 2024.
#### 2. Server virtual (Rp1 juta sampai Rp2 juta per bulan)
Dulu dipakai untuk menjalankan penarik 24 jam. Mac mini kantor (M4, memori 16 GB) sudah menyala 24 jam untuk bot WhatsApp, sehingga semua penarik dan pengolah dijalankan di sana.
#### 3. Cloudflare Workers Paid (Rp412 ribu sampai Rp825 ribu per bulan)
Dulu dianggarkan untuk kelebihan kuota D1 bila setiap kabar disimpan sebagai baris D1. Kabar kini disimpan di Mac mini; Cloudflare hanya menerima sinyal dan keputusan piket, puluhan baris per hari, jauh di bawah batas paket gratis.
#### 4. Verifikator tambahan (Rp24 juta per bulan)
Dicoret. Sinyal diperiksa piket Pusdalops yang sudah bertugas 24 jam.
#### 5. Model bahasa mahal (Rp2,8 juta sampai Rp7,2 juta per bulan)
Diganti model murah lewat OpenRouter, misalnya DeepSeek V4.1 Flash, yang membaca hanya kabar yang lolos penyaring kata. Ringkasan rutin disusun program; model hanya meringkas kandidat kejadian baru.
:::

## Empat keputusan yang diminta

:::keputusan
#### Keputusan 1: semua berjalan di Mac mini kantor
Rekomendasi: penarik, pengolah, penyimpanan kabar, dan notifikasi dijalankan di Mac mini, dengan GitHub Actions sebagai cadangan penarik berita bila Mac mini mati.
#### Keputusan 2: model bahasa dipilih lewat uji balik
Rekomendasi: lima model murah diuji pada arsip berita yang sama terhadap logbook Pusdalops, lalu yang paling sering cocok dipakai. Anggaran memakai harga DeepSeek V4.1 Flash sebagai batas atas.
#### Keputusan 3: saldo prabayar sebagai batas belanja
Rekomendasi: saldo OpenRouter diisi Rp150 ribu per bulan. Saldo prabayar tidak bisa terlampaui; bila habis, sistem pindah ke model lokal di Mac mini tanpa biaya.
#### Keputusan 4: X ditunda sampai sistem stabil
Rekomendasi: X tidak dipantau dulu, karena biayanya dihitung per post terbaca dan jumlah post per hari belum terukur. Sesudah sistem stabil, volume X diukur tiga hari dengan batas belanja sekitar Rp82 ribu sebelum diputuskan.
:::

## Batas kajian

Harga model dibaca dari OpenRouter pada 26 November 2026 dan cepat berubah. Mutu model murah untuk kabar berbahasa Indonesia belum diuji; urutan pilihan baru pasti sesudah uji balik. Volume 3.000 kabar per hari sesudah disaring adalah perkiraan.
