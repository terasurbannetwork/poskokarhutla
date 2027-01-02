# Resep deck BNPB: satu cara untuk semua harness

Berlaku untuk siapa pun yang mengerjakan: aplikasi Claude, Claude Code di T3 Code, Codex, OpenCode, Antigravity, Kiro. Pemilik, 14 Des 2026: "harness apapun yang dipakai, outputnya sama".
Berkas ini sumber bersama untuk jalur dan selera deck. Memory Claude tidak terbaca harness lain, jadi **koreksi baru pemilik soal deck ditulis di bagian 4 berkas ini**, di giliran yang sama.

Urutan menang bila bertabrakan: permintaan pemilik di chat, keputusan pemilik yang terbaru, berkas ini, lalu bawaan skill.

## 1. Pilih jalur

| Permintaan | Jalur | Mulai dari |
| --- | --- | --- |
| Paparan: rakor, kuliah umum, audiensi, pengenalan sistem, kerja sama | Mesin ppt-konsultan (bagian 2) | `npm run deck -- mulai <nama>` |
| Memperbarui deck yang hanya ada PDF-nya | Mesin ppt-konsultan. Halaman lama disusun ulang, tidak ditempel sebagai gambar | sama |
| Paparan kebencanaan per provinsi | Pembangun Bengkulu | `data/laporan-bnpb/paparan/kebencanaan-bengkulu-2026-12-14/sumber/` (baca README-nya) |
| Paparan karhutla per provinsi | Generator paparan wilayah | `data/laporan-bnpb/paparan/papsel-2026-11-17/` Revisi 2 |
| Laporan harian, penanganan, mingguan, insidental | Generator masing-masing | `data/laporan-bnpb/README.md` dan `generator/README.md` |
| Revisi PPTX yang sudah disunting pemilik | Sunting berkas itu langsung, jangan dibangun ulang | berkas terakhir dari pemilik |

Di luar tabel ini: pakai mesin ppt-konsultan. Jangan merakit deck baru dengan python-pptx, pptxgenjs, atau HTML ke PDF sendiri.
Skill tinggal di `~/.claude/skills/ppt-konsultan`. Harness tanpa fitur skill cukup membaca berkasnya langsung. Bila sandbox menolak menulis ke folder itu, minta izin ke pemilik; jangan pindah cara.

## 2. Langkah untuk paparan

1. Baca `bnpb/references/standar-paparan/STANDAR.md` di folder skill, lalu "Mulai di sini" di `SKILL.md`.
2. **Lihat** deck rujukan di `data/laporan-bnpb/masterpiece/` yang topiknya paling dekat, minimal enam halaman, sebelum menulis apa pun.
3. `npm run deck -- mulai <nama>` menyalin pola paparan terbaru yang disetujui pemilik ke proyek baru. Acuan lain boleh disebut di belakangnya, misalnya `proyek-nataru-011226`.
4. Ganti seluruh isi di `gambar/` dan `spek/bangun_spek.py`. Pola yang dipertahankan: sampul berfoto, daftar isi, pembatas bab, ringkasan, satu diagram khusus per slide isi, slide pesan layar penuh, KRIS sebelum penutup, penutup berfoto.
5. `npm run deck -- bangun <nama>`. Bila mesin menolak, perbaiki isi atau spek. Jangan melonggarkan pemeriksa dan jangan keluar dari mesin.
6. Render dan **lihat tiap halaman**, sandingkan dengan rujukan di langkah 2. Yang terasa lebih kosong, lebih polos, atau lebih seragam dari rujukan dibuat ulang.
7. `npm run deck -- serah <nama> rapor.md`. Rapor ditulis pemeriksa yang tidak ikut membuat deck; bila harness tidak punya subagent, sebut itu ke pemilik.
8. Simpan ke `data/laporan-bnpb/<jenis>/<topik>-<tanggal>/Revisi N/` berisi PPTX dan PDF bernama sama. Bahan dari pemilik masuk `masukan/`.

Perintah di atas sama di Windows dan Mac. Contoh `.venv/bin/python` di `SKILL.md` berarti `.venv/Scripts/python.exe` di Windows.
Deck dari jalur lain tetap diperiksa: `npm run deck -- periksa <berkas.pptx>`.

## 3. Laporan selesai

Sebut tiga hal ini, apa adanya: jalur yang dipakai dari bagian 1, hasil pemeriksa, dan lokasi berkasnya. Bila ada langkah yang dilewati, katakan yang mana.

## 4. Selera pemilik (terbaru menang)

Rincian lama ada di `bnpb/references/keputusan-pemilik.md` dan `selera-pemilik.md` di folder skill. Yang berikut paling sering dilanggar atau lebih baru dari berkas itu.

**Tampilan**
- Kepala tabel selalu rata tengah, juga kepala kelompok dan subkolom.
- Kartu tanpa garis warna di tepi atas atau samping. Pembeda kartu memakai latar tint atau kepala navy.
- Tinggi kotak daftar mengikuti isinya dengan jarak antarentri seragam. Dasar kartu terakhir di kolom kiri dan kanan sejajar.
- Teks lebih dari dua baris rata kanan-kiri; satu atau dua baris rata kiri.
- Legenda peta dan legenda warna rata tengah.
- Peta multipanel: ruang panel ikut kepadatan. Zona dengan kejadian terbanyak di atas dan paling besar, bukan zona yang wilayahnya paling luas (pemilik 20 Des 2026: "itu space gede buat yang lebih padet"). Laporan harian: otomatis di `rincian.py` sejak folder 2026-12-20.
- Ringkasan tidak berupa tiga kotak seragam. Slide yang berpasangan ditaruh berurutan dengan baris yang sama.
- Kolom usulan atau status di tabel paling kanan.
- Logo KRIS di tiap slide, logo BerAKHLAK tidak dipakai. Pengecualian: deck sidang disertasi tanpa KRIS.
- Ikon pesawat kertas tidak dipakai karena terbaca sebagai pedang.
- Slide OMC di laporan harian, semua provinsi dengan susunan sama (pemilik 22 Des 2026): kiri penyemaian (armada, bahan semai, tabel sorti), kanan peta dan cuaca (peta wilayah atau jalur semai, evaluasi atau observasi, prediksi dan hujan). Angka utama cuaca di kotak oranye, butirnya pil berikon, bukan kalimat polos. Bagian cuaca tidak boleh menyisakan ruang kosong.
- Pembaruan 1 Jan 2027: evaluasi OMC pindah ke kiri (satu pita pola laporan 18 sampai 21 Des: ikon hujan, baris pil dan kalimat, kartu persen oranye di kanan; tinggi pita sama di semua slide OMC. Asal persen wajib tertulis (pil "Alat lapangan" atau "Satelit GSMaP"); Prediksi dan Aktual dalam mm tampil di samping kartu persen bila laporannya memuat angkanya, wajib untuk evaluasi satelit.), tabel hujan per daerah sasaran tetap ada di bawah peta, bahan semai ringkas. Isi dan komponennya sama di semua daerah; contoh kode `data/laporan-bnpb/harian/2027-01/2027-01-01/omc_buat.py`.

**Kalimat**
- Kalimat lengkap dan aktif dengan pelaku jelas. Bukan "diusulkan" atau "terpusat", bukan frasa menggantung.
- Bahasa profesional yang dipahami pembaca lintas bidang. Tanpa kata "dulu", tanpa singkatan atau istilah buatan sendiri.
- Judul tidak diawali angka dan tidak bernada menyalahkan ("baru dua", "tetapi belum").
- Peringkat memakai ambang yang bisa dijelaskan ("10 kejadian atau lebih"), bukan potongan N teratas.
- Satuan ditulis `Judul (Satuan)`. Pembandingnya setara. Tanpa kata "lawan".
- Baris Sumber hanya sumber dan tanggal.
- Nama dan gelar Kepala BNPB: Letnan Jenderal TNI Dr. Kristomei Sianturi, S.Sos., M.Si. (Han).

**Paparan per provinsi**
- Tanpa subjudul di bawah judul slide dan tanpa pil "Jakarta, tanggal" di sampul.
- Tulis "prakiraan banjir Siaga", bukan "Siaga" saja.
- Isi paparan adalah data yang benar, langsung dipaparkan. Jangan memuat catatan kerja: perbandingan angka antarsumber, "perlu dipastikan", "menunggu data", hitungan kurang atau cukup buatan sendiri. Hal yang belum pasti dilapor di chat (pemilik 1 Jan 2027). Judul bagian "Riwayat Bencana", bukan "Perulangan Bencana".
- Bagian daerah dibuka slide kejadian di kabupaten mana (lokasi dan dampak), baru pengungsi dan kebutuhan, bantuan, lalu langkah. Jangan langsung tabel pengungsi.
- Semua pil satu tabel berikon dan seragam, termasuk "Normal". Labelnya jelas artinya ("Belum tercatat tiba", bukan "Perlu dipastikan").
- Tabel permohonan dan barang tiba: kolom Permohonan dulu, baru Tiba. Informasi kunci di sel tabel yang panjang ditebalkan.
- Rentang tanggal pakai strip ("16–17 Desember"), bukan "sampai". Panel pendukung seperti prakiraan cuaca diberi judul yang menyebut kaitannya ("di lokasi pengungsian").
- Peta beberapa provinsi memakai garis batas provinsi tebal dan nama provinsi. Saat melapor ke pemilik, sebut nomor slide tiap butir.

**Pemeriksaan visual (pelajaran deck sidang disertasi, Des 2026)**
- Sesak bukan hanya teks yang luber. Periksa juga jarak teks ke garis pemisah, garis kartu, dan dasar kotak; harus ada jarak yang jelas.
- Bila pemilik menunjuk satu slide yang mepet, periksa seluruh deck, bukan hanya slide itu.
- Kartu yang sejajar memakai ukuran huruf dan tinggi yang sama.
- Perbaiki kotak sesak dengan memendekkan kalimat atau mengubah ukuran kotak, bukan dengan mengecilkan huruf di bawah 10 pt.
- "Desainnya udah bagus, isinya dilengkapi" berarti tata letak tetap dan isi ditambah. "Fusion" berarti isi dua versi digabung dan diperiksa ke bahan sumber, sedangkan desain yang sekarang dipertahankan.
- Slide padat teks: tebalkan satu frasa kunci per butir (navy), hasil atau keputusan diberi oranye; jangan menebalkan sekalimat penuh (pemilik 29 Des 2026).
- Kit portabel untuk membuat deck di luar repo ini ada di `D:\Project\Work\BNPB\kit-deck` (zip `kit-deck.zip`). Koreksi selera baru ditulis juga ke `references/selera.md` di kit itu.

**Berkas**
- Tiap revisi masuk folder `Revisi N` baru, tanpa akhiran v2 atau (rev3). Laporan harian mulai dari Revisi 1 tiap tanggal.
- "Naskah" atau "script" berarti naskah Word dari mesin naskah baku di folder `naskah/` proyek acuan, bukan Word polos.
- "Versi lama lebih bagus" berarti pertahankan yang disukai lalu perbaiki, bukan kembalikan apa adanya. Saat meniru deck lama, hal yang sudah dihapus pemilik sesudah tanggal deck itu tetap dihapus.
