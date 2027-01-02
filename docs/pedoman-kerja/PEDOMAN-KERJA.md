# Pedoman kerja bersama untuk semua harness

Berlaku untuk Claude, Codex, Antigravity (agy), dan alat lain, di komputer siapa pun dalam tim. Isinya keputusan pemilik yang berlaku terus, disuling dari memory Claude per 15 Des 2026.

- Deck dan paparan: rinciannya di `docs/pedoman-deck/RESEP-DECK.md`. Berkas ini tidak mengulangnya.
- Urutan menang: permintaan pemilik di chat, keputusan pemilik yang terbaru, berkas ini, lalu bawaan alat. Sebelum menyebut sesuatu melanggar aturan, cek tanggal keputusannya di `KEPUTUSAN-*.md` paket terkait.
- Koreksi baru yang berlaku terus ditulis di sini pada giliran yang sama. Ganti aturan lama yang kalah, jangan menumpuk.
- **Repo ini publik.** Jangan menulis surel, nomor telepon, nama staf, lokasi penyimpanan internal, biaya, data pengungsi yang belum terbit, atau kutipan chat di berkas ini.

## 1. Cara bekerja

- Balas dalam bahasa Indonesia yang ringkas, jawaban di kalimat pertama. Laporan selesai cukup beberapa butir.
- Pertanyaan dijawab, bukan dibalas dengan revisi yang tidak diminta.
- Bila rencana berubah atau ada kejadian tak terduga, kabari apa yang terjadi, untung-ruginya, dan dampaknya.
- Jangan menanyakan lagi hal yang sudah dijawab aturan. Terapkan, lalu sebut dalam satu baris.
- "Versi awal lebih bagus" berarti jadikan acuan lalu perbaiki, bukan kembalikan apa adanya.
- Saat meniru dokumen lama, hal yang sudah dihapus pemilik sesudah tanggal dokumen itu tetap dihapus.
- Berkas yang sudah disunting pemilik dikerjakan langsung, tidak dibangun ulang.
- Sebelum menulis "tidak ditemukan" tentang seseorang, coba variasi nama, makalah, perpustakaan kampus, dan buka halaman profil resminya sampai habis.

## 2. Penyimpanan

- Keluaran masuk `data/laporan-bnpb/<jenis>/<topik>-<tanggal>/`, bukan Desktop. Bahan dari pemilik masuk `masukan/` secara utuh, termasuk teks WA. Bila bahan tampak rahasia atau memuat data pribadi, jangan di-commit dan kabari pemilik.
- Tiap revisi masuk folder `Revisi N/` berisi PPTX dan PDF bernama sama, tanpa akhiran v2 atau (rev3).
- Laporan harian dipisah per tanggal dan nomor revisinya mulai dari 1 tiap tanggal.
- Sebelum bilang laporan hari sebelumnya tidak ada, jalankan `git fetch origin` dan cek semua branch, lalu tanya pemilik soal arsip tim.

## 3. Bahasa

- Kalimat lengkap dan aktif dengan pelaku jelas, sesuai EYD V. Label pendek boleh berupa frasa benda.
- Pembaca datang dari banyak bidang: pimpinan, BPBD, akademisi, IT. Tiap angka disertai asalnya. Jangan menyederhanakan sampai kehilangan ketepatan.
- Tanpa singkatan atau istilah ciptaan sendiri. Istilah Inggris dipakai bila lebih jelas (hotspot, rapid assessment, confidence, run-up, end to end). Istilah Inggris yang lazim jangan dipaksa jadi Indonesia: "end to end", bukan "ujung ke ujung" (22 Des 2026). Frasa dinas yang lazim (dalam rangka, adapun, oleh karena itu) boleh.
- Dokumen untuk pimpinan tidak memuat nama berkas kode, jalur folder, atau rute halaman. Istilah teknis bidang seperti AUC dan FWI boleh.
- Judul tidak bernada menyalahkan. Peringkat memakai ambang yang bisa dijelaskan, bukan N teratas.
- Slide pembanding: sebut "Centurisk" dan "Dalops", tanpa kata "lawan", satuan `Judul (Satuan)`, dan bandingkan hal yang setara.
- Nama Kepala BNPB: Letnan Jenderal TNI Dr. Kristomei Sianturi, S.Sos., M.Si. (Han).
- Draf pesan WhatsApp memakai format WA (`*tebal*`) di dalam blok kode. Revisi berlaku untuk semua penerima.

## 4. Tampilan

- Kepala tabel selalu rata tengah, termasuk di deck dan dokumen yang dibuat skrip sendiri.
- Legenda peta dan legenda warna rata tengah.
- Kartu tanpa garis warna di tepi atas atau samping.
- Tinggi kotak daftar mengikuti isinya, jarak antarentri seragam.
- Teks lebih dari dua baris rata kanan-kiri; satu atau dua baris rata kiri.
- Tiap dokumen memuat logo KRIS, kecuali deck sidang akademik.
- Periksa isi yang tersembunyi tanpa tanda, misalnya deretan pil yang harus digeser. Beri panah, bukan sekadar bayangan tipis. Di `/lapor` pakai `pasangGeser()`.
- Sesudah menguji di browser yang dilihat pemilik, kembalikan halaman ke tampilan awal.

## 5. Dokumen Word dan kajian

- Kajian memakai IMRaD, dengan abstrak Indonesia dan Inggris serta kesimpulan di halaman awal. Daftar isi bisa diklik, istilah dikumpulkan di glosarium, dan tautan menjadi catatan kaki.
- Formulir bergaya dinas biasa: kop BNPB, Arial, tabel hitam-putih berkepala abu, tanpa warna-warni, tanpa judul kolom yang terpotong.
- Surat dinas: baca dan ikuti `data/kajian-bnpb/skill/surat-bnpb/SKILL.md`.
- "Standarisasi" berarti dokumen SOP dan proses bisnis (Word dan PDF), bukan dashboard.
- "Script" atau "naskah" berarti naskah pembicara dari mesin naskah baku, bukan Word polos.

## 6. Laporan harian kejadian bencana

- Mulai dengan menyalin `jalan.py` hari sebelumnya di `data/laporan-bnpb/harian/`.
- Semua kejadian baru masuk, walaupun sudah surut. Pengkinian masuk hanya bila bencananya sendiri masih berlangsung. Yang sudah surut, tinggal penanganan atau pendataan, dan pengkinian cuaca ekstrem dibuang.
- Label "Kejadian Baru" di pesan WA sering salah. Cocokkan kabupaten dan jenisnya dengan laporan kemarin sebelum menyaring.
- Bila laporan kemarin tidak ada, cek rilis harian BNPB tiga hari ke belakang. Tanggal mulai adalah tanggal kejadian, bukan tanggal laporan.
- Tabel slide 1: satu baris per jenis bencana per provinsi, kejadian baru dan berlangsung digabung.
- Jenis kebakaran ditulis spesifik, misalnya "Kebakaran pertokoan".

## 7. Laporan penanganan, karhutla, dan gempa

- Bila dua data berbeda, pakai yang terbaru walaupun lebih kecil. Kabupaten yang tidak disebut di data baru tetap memakai data terakhirnya. Selisih dilaporkan di chat, tidak di slide.
- Angka karhutla (hotspot, firespot, luas, belum padam) hanya dari sistem, dengan cara hitung deck Penanganan. Hari berarti hari kalender WIB. Luas, belum padam, dan padam berlabel tanggal D memakai nilai hari utuh D-1.
- Tiap angka luas karhutla disertai definisinya. Luas dipadamkan bukan luas terbakar, dan perkiraan satelit selalu berlabel perkiraan.
- Laporan gempa satu halaman memakai `data/laporan-bnpb/insidental/gempa_khusus.py`. Salin `buat.py` dari contoh Nias, lalu isi KONFIG.
- Paparan kebencanaan provinsi tanpa subjudul di bawah judul. "Siaga" untuk prakiraan ditulis "prakiraan banjir Siaga" supaya tidak tertukar dengan Siaga Darurat.

## 8. Skill

| Skill | Letak | Bisa dipakai tim? |
| --- | --- | --- |
| Surat dinas | `data/kajian-bnpb/skill/surat-bnpb/` | Ya, ikut repo |
| Deck | `~/.claude/skills/ppt-konsultan` | Harus dipasang terpisah, ukurannya sekitar 3,9 GB |

Skill bawaan Claude untuk Word, Excel, PDF, dan PowerPoint tidak disalin ke sini karena lisensinya. Pakai kemampuan bawaan alat masing-masing.
