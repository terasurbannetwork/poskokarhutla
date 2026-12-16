# Laporan QA deck Distribusi Peralatan per Provinsi 011226

Berkas `Distribusi Peralatan per Provinsi 011226.pptx` dan `Distribusi Peralatan per Provinsi 011226.pdf`, spek `rendis`, diperiksa 01-12-2026 20.16 WIB.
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
| Tata letak | Gerbang mesin deck scripts/periksa.py (footer, nomor, garis bingkai, batas 6 pt, D-17 PDF, D-22, D-24, D-8) | LOLOS | 84 slide, huruf terkecil 6.5 pt, 891 angka, judul PDF [2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1] baris |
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
| Tata letak | Dua slide isi berurutan tidak berjenis sama, kecuali seri dan lampiran (S35) | LOLOS | peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel > peta > tabel |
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
| 4 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Aceh}} | Aceh: peta keseringan bencana dan peringkat kab/kota |
| 5 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Aceh}} | Aceh: perubahan peralatan per kab/kota |
| 6 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Sumatera Utara}} | Sumatera Utara: peta keseringan bencana dan peringkat kab/kota |
| 7 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Sumatera Utara}} | Sumatera Utara: perubahan peralatan per kab/kota |
| 8 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Sumatera Barat}} | Sumatera Barat: peta keseringan bencana dan peringkat kab/kota |
| 9 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Sumatera Barat}} | Sumatera Barat: perubahan peralatan per kab/kota |
| 10 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Riau}} | Riau: peta keseringan bencana dan peringkat kab/kota |
| 11 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Riau}} | Riau: perubahan peralatan per kab/kota |
| 12 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Jambi}} | Jambi: peta keseringan bencana dan peringkat kab/kota |
| 13 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Jambi}} | Jambi: perubahan peralatan per kab/kota |
| 14 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Sumatera Selatan}} | Sumatera Selatan: peta keseringan bencana dan peringkat kab/kota |
| 15 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Sumatera Selatan}} | Sumatera Selatan: perubahan peralatan per kab/kota |
| 16 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Bengkulu}} | Bengkulu: peta keseringan bencana dan peringkat kab/kota |
| 17 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Bengkulu}} | Bengkulu: perubahan peralatan per kab/kota |
| 18 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Lampung}} | Lampung: peta keseringan bencana dan peringkat kab/kota |
| 19 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Lampung}} | Lampung: perubahan peralatan per kab/kota |
| 20 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Kepulauan Bangka Belitung}} | Kepulauan Bangka Belitung: peta keseringan bencana dan peringkat kab/kota |
| 21 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Kepulauan Bangka Belitung}} | Kepulauan Bangka Belitung: perubahan peralatan per kab/kota |
| 22 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Kepulauan Riau}} | Kepulauan Riau: peta keseringan bencana dan peringkat kab/kota |
| 23 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Kepulauan Riau}} | Kepulauan Riau: perubahan peralatan per kab/kota |
| 24 | pembatas-seksi | – | – |
| 25 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Jawa Barat}} | Jawa Barat: peta keseringan bencana dan peringkat kab/kota |
| 26 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Jawa Barat}} | Jawa Barat: perubahan peralatan per kab/kota |
| 27 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Jawa Tengah}} | Jawa Tengah: peta keseringan bencana dan peringkat kab/kota |
| 28 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Jawa Tengah}} | Jawa Tengah: perubahan peralatan per kab/kota |
| 29 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:D.I. Yogyakarta}} | D.I. Yogyakarta: peta keseringan bencana dan peringkat kab/kota |
| 30 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:D.I. Yogyakarta}} | D.I. Yogyakarta: perubahan peralatan per kab/kota |
| 31 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Jawa Timur}} | Jawa Timur: peta keseringan bencana dan peringkat kab/kota |
| 32 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Jawa Timur}} | Jawa Timur: perubahan peralatan per kab/kota |
| 33 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Banten}} | Banten: peta keseringan bencana dan peringkat kab/kota |
| 34 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Banten}} | Banten: perubahan peralatan per kab/kota |
| 35 | pembatas-seksi | – | – |
| 36 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Kalimantan Barat}} | Kalimantan Barat: peta keseringan bencana dan peringkat kab/kota |
| 37 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Kalimantan Barat}} | Kalimantan Barat: perubahan peralatan per kab/kota |
| 38 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Kalimantan Tengah}} | Kalimantan Tengah: peta keseringan bencana dan peringkat kab/kota |
| 39 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Kalimantan Tengah}} | Kalimantan Tengah: perubahan peralatan per kab/kota |
| 40 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Kalimantan Selatan}} | Kalimantan Selatan: peta keseringan bencana dan peringkat kab/kota |
| 41 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Kalimantan Selatan}} | Kalimantan Selatan: perubahan peralatan per kab/kota |
| 42 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Kalimantan Timur}} | Kalimantan Timur: peta keseringan bencana dan peringkat kab/kota |
| 43 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Kalimantan Timur}} | Kalimantan Timur: perubahan peralatan per kab/kota |
| 44 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Kalimantan Utara}} | Kalimantan Utara: peta keseringan bencana dan peringkat kab/kota |
| 45 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Kalimantan Utara}} | Kalimantan Utara: perubahan peralatan per kab/kota |
| 46 | pembatas-seksi | – | – |
| 47 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Sulawesi Utara}} | Sulawesi Utara: peta keseringan bencana dan peringkat kab/kota |
| 48 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Sulawesi Utara}} | Sulawesi Utara: perubahan peralatan per kab/kota |
| 49 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Sulawesi Tengah}} | Sulawesi Tengah: peta keseringan bencana dan peringkat kab/kota |
| 50 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Sulawesi Tengah}} | Sulawesi Tengah: perubahan peralatan per kab/kota |
| 51 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Sulawesi Selatan}} | Sulawesi Selatan: peta keseringan bencana dan peringkat kab/kota |
| 52 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Sulawesi Selatan}} | Sulawesi Selatan: perubahan peralatan per kab/kota |
| 53 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Sulawesi Tenggara}} | Sulawesi Tenggara: peta keseringan bencana dan peringkat kab/kota |
| 54 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Sulawesi Tenggara}} | Sulawesi Tenggara: perubahan peralatan per kab/kota |
| 55 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Gorontalo}} | Gorontalo: peta keseringan bencana dan peringkat kab/kota |
| 56 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Gorontalo}} | Gorontalo: perubahan peralatan per kab/kota |
| 57 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Sulawesi Barat}} | Sulawesi Barat: peta keseringan bencana dan peringkat kab/kota |
| 58 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Sulawesi Barat}} | Sulawesi Barat: perubahan peralatan per kab/kota |
| 59 | pembatas-seksi | – | – |
| 60 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Maluku}} | Maluku: peta keseringan bencana dan peringkat kab/kota |
| 61 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Maluku}} | Maluku: perubahan peralatan per kab/kota |
| 62 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Maluku Utara}} | Maluku Utara: peta keseringan bencana dan peringkat kab/kota |
| 63 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Maluku Utara}} | Maluku Utara: perubahan peralatan per kab/kota |
| 64 | pembatas-seksi | – | – |
| 65 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Papua}} | Papua: peta keseringan bencana dan peringkat kab/kota |
| 66 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Papua}} | Papua: perubahan peralatan per kab/kota |
| 67 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Papua Barat}} | Papua Barat: peta keseringan bencana dan peringkat kab/kota |
| 68 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Papua Barat}} | Papua Barat: perubahan peralatan per kab/kota |
| 69 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Papua Selatan}} | Papua Selatan: peta keseringan bencana dan peringkat kab/kota |
| 70 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Papua Selatan}} | Papua Selatan: perubahan peralatan per kab/kota |
| 71 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Papua Tengah}} | Papua Tengah: peta keseringan bencana dan peringkat kab/kota |
| 72 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Papua Tengah}} | Papua Tengah: perubahan peralatan per kab/kota |
| 73 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Papua Pegunungan}} | Papua Pegunungan: peta keseringan bencana dan peringkat kab/kota |
| 74 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Papua Pegunungan}} | Papua Pegunungan: perubahan peralatan per kab/kota |
| 75 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Papua Barat Daya}} | Papua Barat Daya: peta keseringan bencana dan peringkat kab/kota |
| 76 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Papua Barat Daya}} | Papua Barat Daya: perubahan peralatan per kab/kota |
| 77 | pembatas-seksi | – | – |
| 78 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Bali}} | Bali: peta keseringan bencana dan peringkat kab/kota |
| 79 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Bali}} | Bali: perubahan peralatan per kab/kota |
| 80 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Nusa Tenggara Barat}} | Nusa Tenggara Barat: peta keseringan bencana dan peringkat kab/kota |
| 81 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Nusa Tenggara Barat}} | Nusa Tenggara Barat: perubahan peralatan per kab/kota |
| 82 | peta; deskriptif | Peta Keseringan Bencana Kab/Kota di {{tempat:Nusa Tenggara Timur}} | Nusa Tenggara Timur: peta keseringan bencana dan peringkat kab/kota |
| 83 | tabel; deskriptif | Perubahan Peralatan Kab/Kota di {{tempat:Nusa Tenggara Timur}} | Nusa Tenggara Timur: perubahan peralatan per kab/kota |
| 84 | penutup | – | – |
