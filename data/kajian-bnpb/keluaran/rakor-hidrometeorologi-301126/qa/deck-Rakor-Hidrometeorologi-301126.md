# Laporan QA deck Rakor-Hidrometeorologi-301126

Berkas `Rakor-Hidrometeorologi-301126.pptx` dan `Rakor-Hidrometeorologi-301126.pdf`, spek `deck`, diperiksa 29-11-2026 21.34 WIB.
Vonis: **LOLOS**. Kosakata vonis LOLOS dan GAGAL mengikuti qa/periksa.py (Buku Pegangan S39); LULUS, GAGAL RINGAN, dan GAGAL BERAT hanya untuk pindaian anti-AI per bab naskah.

Pesan kunci: Prakiraan hujan lebat periode 30 November–3 Desember mencakup sembilan provinsi; pemerintah daerah perlu memastikan kesiapan per provinsi, sementara BNPB dan unsur terkait telah memulai langkah kesiapsiagaan dan respons.

| Kelompok | Pemeriksaan | Vonis | Rincian |
| --- | --- | --- | --- |
| Font | pdffonts PDF deck hanya Roboto | LOLOS | Roboto-Bold, Roboto-BoldItalic, Roboto-Italic, Roboto-Regular |
| Font | qa/periksa.py D-4 Font hanya Roboto | LOLOS | – |
| Font | qa/periksa.py D-5 Huruf terkecil | LOLOS | – |
| Font | qa/periksa.py D-23 Glif di luar Roboto nol | LOLOS | – |
| Ikon | Gambar raster hanya logo, foto Commons, peta dasar, dan ikon (S37) | LOLOS | – |
| Ikon | Ikon garis dari registri tema.json ikon dalam lingkaran (B5.14; konsep asing ditolak saat membangun) | LOLOS | 66 ikon; D-25 asal ikon per berkas masih antre di qa/cakupan.json |
| Tata letak | Gerbang mesin deck scripts/periksa.py (footer, nomor, garis bingkai, batas 6 pt, D-17 PDF, D-22, D-24, D-8) | LOLOS | 12 slide, huruf terkecil 6.9 pt, 81 angka, judul PDF [2, 2, 2, 1, 2, 1, 1, 1, 1, 1] baris |
| Tata letak | qa/periksa.py T-2 Jumlah halaman PDF = dokumen asal | LOLOS | – |
| Tata letak | qa/periksa.py D-17 Judul paling banyak 2 baris, tanpa teks terpotong | LOLOS | – |
| Tata letak | qa/periksa.py T-6 Kerangka slide (Buku Pegangan: garis y95 dan y507,6, nomor halaman, pil CUT OFF di slide data) | LOLOS | – |
| Tata letak | qa/periksa.py T-7 Teks slide tidak beririsan; isi >= 7 pt dari tepi bawah panel (Buku Pegangan Alur kerja 4) | LOLOS | – |
| Tata letak | qa/periksa.py D-14 Label keyakinan di tabel dan kartu | LOLOS | – |
| Tata letak | qa/periksa.py D-9 Hex di luar tema.json nol | LOLOS | – |
| Tata letak | qa/periksa.py D-16 Format angka id-ID | LOLOS | – |
| Tata letak | qa/periksa.py D-22 Angka ketikan nol | LOLOS | – |
| Tata letak | qa/periksa.py D-6 Angka silang | LOLOS | – |
| Tata letak | Garis besar: pesan_kunci, lalu pesan, jenis_slide S35, judul_bentuk S7 tiap slide isi (S34) | LOLOS | – |
| Tata letak | Tiap slide isi selain navigasi memuat grafik native, tabel native, atau peta (S36) | LOLOS | – |
| Tata letak | Dua slide isi berurutan tidak berjenis sama, kecuali seri dan lampiran (S35) | LOLOS | navigasi > grafik > tabel > grafik > matriks > rekomendasi |
| Tata letak | Judul slide isi tidak kembar setelah angka dibuang (S6) | LOLOS | – |
| Tata letak | Paling banyak 6 butir per kotak teks (S38) | LOLOS | – |
| Anti-AI | qa/periksa.py D-1 Em dash nol | LOLOS | – |
| Anti-AI | qa/periksa.py D-2 Titik tengah nol | LOLOS | – |
| Anti-AI | qa/periksa.py D-3 Emoji nol | LOLOS | – |
| Anti-AI | qa/periksa.py D-10 Istilah terlarang nol | LOLOS | – |
| Anti-AI | qa/periksa.py T-4 Bebas AI slop (ANTI-SLOP.md, qa/slop.py ambang final) | LOLOS | – |
| Anti-AI | qa/periksa.py T-8 Ambang anti-AI per bab dan slide: vonis LULUS (Buku Pegangan Angka & copy; qa/slop.py AMBANG_KODE) | LOLOS | – |

## Garis besar (S6, S34)

Judul dibaca berurutan sebagai ringkasan sebelum dikirim.

| Slide | Jenis | Judul | Pesan |
| --- | --- | --- | --- |
| 1 | sampul | – | – |
| 2 | daftar-isi | – | – |
| 3 | pembatas-seksi | – | – |
| 4 | navigasi; deskriptif | Peringatan hujan meluas; kesiapan lapangan perlu dipastikan per provinsi | Ringkasan situasi dan hasil yang dibutuhkan |
| 5 | grafik; temuan | Curah hujan maksimum di Bali mencapai {{angka:hujan.h1/fmt=1}} mm dalam sehari pada akhir November | Kondisi hujan teramati sebelum periode prakiraan rapat |
| 6 | tabel; deskriptif | Kejadian akhir November dan respons BPBD per lokasi | Kejadian dan respons yang tercantum pada ringkasan resmi terbaru |
| 7 | grafik; temuan | Rekap BNPB memuat {{angka:omc.sortie}} sortie OMC Aceh; kesiapan daerah perlu dilaporkan per provinsi | Tindakan pusat yang sudah terdokumentasi dan konfirmasi yang perlu diminta |
| 8 | matriks; temuan | Lima ({{angka:deputi.count}}) fungsi BNPB: data kesiapan per provinsi | Data yang perlu dibawa tiap deputi untuk konfirmasi provinsi |
| 9 | rekomendasi; temuan | Enam ({{angka:arahan.count}}) arahan kesiapsiagaan perlu disepakati pemerintah daerah | Arahan yang perlu disepakati pemerintah daerah |
| 10 | lampiran; deskriptif | A1. Provinsi Aceh sampai NTT | Matriks provinsi dan status ringkasan data lima deputi |
| 11 | lampiran; deskriptif | A2. Provinsi Kalimantan sampai Papua | Matriks provinsi dan status ringkasan data lima deputi |
| 12 | penutup | – | – |
