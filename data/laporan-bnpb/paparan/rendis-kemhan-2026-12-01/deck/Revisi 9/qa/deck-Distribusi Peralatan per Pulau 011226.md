# Laporan QA deck Distribusi Peralatan per Pulau 011226

Berkas `Distribusi Peralatan per Pulau 011226.pptx` dan `Distribusi Peralatan per Pulau 011226.pdf`, spek `ringkas`, diperiksa 01-12-2026 22.50 WIB.
Vonis: **LOLOS**. Kosakata vonis LOLOS dan GAGAL mengikuti qa/periksa.py (Buku Pegangan S39); LULUS, GAGAL RINGAN, dan GAGAL BERAT hanya untuk pindaian anti-AI per bab naskah.

Pesan kunci: Peralatan dibagi ulang di dalam provinsi menurut keseringan bencana; total provinsi tetap.

| Kelompok | Pemeriksaan | Vonis | Rincian |
| --- | --- | --- | --- |
| Font | pdffonts PDF deck hanya Roboto | LOLOS | Roboto-Bold, Roboto-Italic, Roboto-Regular |
| Font | qa/periksa.py D-4 Font hanya Roboto | LOLOS | – |
| Font | qa/periksa.py D-5 Huruf terkecil | LOLOS | – |
| Font | qa/periksa.py D-23 Glif di luar Roboto nol | LOLOS | – |
| Ikon | Gambar raster hanya logo, foto Commons, peta dasar, dan ikon (S37) | LOLOS | – |
| Ikon | Ikon garis dari registri tema.json ikon dalam lingkaran (B5.14; konsep asing ditolak saat membangun) | LOLOS | 10 ikon; D-25 asal ikon per berkas masih antre di qa/cakupan.json |
| Tata letak | Gerbang mesin deck scripts/periksa.py (footer, nomor, garis bingkai, batas 6 pt, D-17 PDF, D-22, D-24, D-8) | LOLOS | 11 slide, huruf terkecil 6.5 pt, 119 angka, judul PDF [2, 1, 1, 1, 1, 1, 1, 1, 1, 1] baris |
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
| Tata letak | Dua slide isi berurutan tidak berjenis sama, kecuali seri dan lampiran (S35) | LOLOS | peta > peta > peta > peta > peta > peta > peta > peta |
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
| 3 | peta; deskriptif | Ringkasan Nasional Keseringan Bencana dan Peralatan | Ringkasan nasional keseringan bencana dan peralatan |
| 4 | peta; deskriptif | Keseringan Bencana dan Peralatan di {{tempat:Sumatra}} | Sumatra: keseringan bencana dan perubahan peralatan per provinsi |
| 5 | peta; deskriptif | Keseringan Bencana dan Peralatan di {{tempat:Jawa}} | Jawa: keseringan bencana dan perubahan peralatan per provinsi |
| 6 | peta; deskriptif | Keseringan Bencana dan Peralatan di {{tempat:Kalimantan}} | Kalimantan: keseringan bencana dan perubahan peralatan per provinsi |
| 7 | peta; deskriptif | Keseringan Bencana dan Peralatan di {{tempat:Sulawesi}} | Sulawesi: keseringan bencana dan perubahan peralatan per provinsi |
| 8 | peta; deskriptif | Keseringan Bencana dan Peralatan di {{tempat:Maluku}} | Maluku: keseringan bencana dan perubahan peralatan per provinsi |
| 9 | peta; deskriptif | Keseringan Bencana dan Peralatan di {{tempat:Papua}} | Papua: keseringan bencana dan perubahan peralatan per provinsi |
| 10 | peta; deskriptif | Keseringan Bencana dan Peralatan di {{tempat:Bali dan Nusa Tenggara}} | Bali dan Nusa Tenggara: keseringan bencana dan perubahan peralatan per provinsi |
| 11 | penutup | – | – |
