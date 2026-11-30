# BAB 5 Kesimpulan dan Rekomendasi

## 5.1 Kesimpulan

1. Portal berita, Instagram, Reels, Threads, TikTok, dan halaman Facebook dapat dipantau tanpa biaya lewat jalur resmi atau halaman publik. Grup Facebook tidak dapat dibaca lewat jalur resmi mana pun sejak April 2024. X berbayar per post yang dibaca dan ditunda sampai sistem stabil.
2. Portal berita tetap sumber paling andal dan paling stabil. Media sosial menambah kecepatan dan laporan langsung dari lokasi, tetapi lebih ramai kabar ulang dan hoaks.
3. Rancangan paling sederhana yang tetap efektif menjalankan semuanya di Mac mini kantor: penarik terpisah per sumber, pengolah yang memakai ulang mesin berita yang sudah ada, model bahasa murah hanya untuk kabar yang lolos saringan, model sinyal kejadian per kabupaten dalam jendela 3 jam, dan verifikasi oleh piket Pusdalops.
4. Empat lapis cadangan model, penarik berita cadangan di GitHub Actions, dan pemantau tanda hidup membuat sistem tidak berhenti diam-diam bila satu bagian gagal.
5. Sistem dapat bekerja dengan jeda 15 sampai 30 menit selama Mac mini menyala. Semua sinyal tampil di dashboard pemantauan, sedangkan notifikasi WhatsApp hanya dikirim untuk kandidat kejadian baru.
6. Biayanya sekitar Rp113 ribu per bulan ditambah sekitar Rp178 ribu sekali untuk uji pemilihan model, atau sekitar Rp1,5 juta pada tahun pertama, turun hampir 99 persen dari rancangan awal.

## 5.2 Rekomendasi

:::aksi
#### Hari 1 sampai 2
Pimpinan memutuskan rancangan ini. BNPB menyiapkan akun Instagram Business resmi, mengajukan izin Instagram, Threads, dan akses konten halaman publik Facebook ke Meta, dan membuka akun OpenRouter atas nama lembaga dengan saldo prabayar.
#### Minggu 1 sampai 2
Tim Sus IT BNPB memasang penarik dan pengolah di Mac mini, menguji balik lima model bahasa pada arsip berita, lalu membangun sinyal kejadian, dashboard pemantauan, notifikasi WhatsApp kejadian baru, dan lapis cadangan.
#### Minggu 3 sampai 4
Sistem berjalan berdampingan dengan piket. Instagram, Threads, dan halaman Facebook masuk begitu izin turun. Pimpinan menilai hasilnya dan memutuskan langkah berikutnya, termasuk apakah volume X perlu diukur dan apakah Meta Content Library diajukan lewat kampus mitra untuk riset.
:::

## 5.3 Keputusan yang diminta

:::keputusan
#### Keputusan 1: semua berjalan di Mac mini kantor
Rekomendasi: penarik, pengolah, penyimpanan kabar, dan notifikasi dijalankan di Mac mini, dengan GitHub Actions sebagai cadangan penarik berita. Satu tambahan yang disarankan bila risiko listrik padam dinilai besar adalah catu daya cadangan untuk Mac mini dan modem.
#### Keputusan 2: model bahasa dipilih lewat uji balik
Rekomendasi: lima model murah diuji pada arsip berita terhadap logbook Pusdalops dengan biaya sekitar Rp178 ribu sekali, lalu yang terbaik dipakai sebagai model utama dan terbaik kedua dari pembuat lain sebagai model kedua.
#### Keputusan 3: saldo prabayar sebagai batas belanja
Rekomendasi: saldo OpenRouter diisi Rp150 ribu per bulan atas nama lembaga. Bila habis, sistem pindah ke model lokal di Mac mini tanpa biaya.
#### Keputusan 4: verifikasi oleh piket Pusdalops, X ditunda
Rekomendasi: sinyal diperiksa piket Pusdalops yang sudah bertugas 24 jam, tanpa verifikator tambahan. X tidak dipantau dulu; sesudah sistem stabil, volumenya diukur tiga hari dengan batas belanja sekitar Rp82 ribu sebelum diputuskan.
:::
