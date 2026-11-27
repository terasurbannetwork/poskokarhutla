# Ringkasan Eksekutif

:::kalimat
Kabar pertama tentang bencana hampir selalu muncul di media sosial dan portal berita sebelum laporan resmi tiba. Whitepaper ini mengusulkan agar BNPB memantau kabar itu secara otomatis di satu Mac mini kantor yang sudah menyala 24 jam, mengubahnya menjadi sinyal kejadian per kabupaten, dan menyerahkan keputusan kepada piket Pusdalops, dengan biaya sekitar Rp113 ribu per bulan.
:::

:::kartu
Rp113 ribu | Biaya per bulan, ditambah sekitar Rp178 ribu sekali di awal untuk uji pemilihan model
Sekitar Rp1,5 juta | Biaya tahun pertama, turun hampir 99 persen dari rancangan awal
Empat lapis | Cadangan model bahasa: model utama, model kedua, model lokal di Mac mini, penyaring kata
15 sampai 30 menit | Jeda dari kabar terbit sampai muncul di layar piket, selama Mac mini menyala
:::

## Gagasan utama

:::temuan
#### 1. Kabar publik adalah sumber peringatan dini yang belum dipakai
Warga, media lokal, dan instansi daerah mengabarkan kejadian dalam hitungan menit. BNPB belum punya cara teratur untuk menangkap kabar itu sebelum laporan resmi masuk.
#### 2. Mesin memberi sinyal, manusia memutuskan
Sistem tidak pernah mencatat kejadian sendiri. Sistem mengelompokkan kabar menjadi sinyal, dan piket Pusdalops yang sudah bertugas 24 jam memutuskan apakah sinyal itu benar sebelum BPBD dihubungi.
#### 3. Semua berjalan di satu Mac mini, dengan cadangan berlapis
Penarik, pengolah, dan penyimpanan kabar berjalan di Mac mini kantor. Bila model bahasa, penarik, atau Mac mini itu sendiri gagal, ada cadangan dan pemantau yang memberi tahu, sehingga sistem tidak berhenti diam-diam.
#### 4. Jalur gratis untuk hampir semua sumber
Portal berita, Instagram, Threads, TikTok, dan halaman Facebook dapat dipantau tanpa biaya lewat jalur resmi atau halaman publik. Grup Facebook tidak dapat dibaca lewat jalur resmi mana pun sejak April 2024. X berbayar per post yang dibaca dan ditunda sampai sistem stabil.
#### 5. Notifikasi hanya untuk kejadian baru
Semua sinyal tampil di dashboard pemantauan. Notifikasi WhatsApp hanya dikirim untuk kandidat kejadian baru yang belum tercatat, supaya piket tidak terbiasa mengabaikannya.
:::

## Keputusan yang diminta

:::keputusan
#### Keputusan 1: semua berjalan di Mac mini kantor
Rekomendasi: penarik, pengolah, penyimpanan kabar, dan notifikasi dijalankan di Mac mini, dengan GitHub Actions sebagai cadangan penarik berita bila Mac mini mati.
#### Keputusan 2: model bahasa dipilih lewat uji balik
Rekomendasi: lima model murah diuji pada arsip berita terhadap logbook Pusdalops dengan biaya sekitar Rp178 ribu sekali, lalu yang terbaik dipakai sebagai model utama.
#### Keputusan 3: saldo prabayar sebagai batas belanja
Rekomendasi: saldo OpenRouter diisi Rp150 ribu per bulan atas nama lembaga. Bila habis, sistem pindah ke model lokal di Mac mini tanpa biaya.
#### Keputusan 4: verifikasi oleh piket Pusdalops, X ditunda
Rekomendasi: sinyal diperiksa piket yang sudah ada, tanpa verifikator tambahan. X tidak dipantau dulu; sesudah sistem stabil, volumenya diukur tiga hari dengan batas belanja sekitar Rp82 ribu sebelum diputuskan.
:::
