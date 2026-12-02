# DESIGN-SYSTEM: Surveilans penyakit pascabencana

Aturan umum repo tetap berlaku: token di `public/inti/tema.css`, tanpa literal warna baru (gerbang `tests/agen/gerbang-token-warna.test.mjs`), kartu standar `.ex.ex-std` dari `public/inti/kartu.css` (AGENTS.md 3.5), tanpa kapital berlebih, tanpa kalimat kesimpulan di kepala atau isi kartu, kartu tidak menempel (jarak 20 px), tanpa pil kategori ganda. Tiru bentuk `public/siklus/lifeline.js` dan `public/siklus/lifeline.css`; tidak ada palet sendiri.

## Kartu "Surveilans penyakit" di halaman kejadian

Urutan: dua kartu terpisah di halaman `/siklus/kejadian/<KJ>`, sesudah kartu Status layanan.

1. Kepala = nama seksi berikon: "Surveilans penyakit" (ikon palang kesehatan, jalur svg dari `IKON.faskes`). Bukan kalimat temuan.
2. Baris kendali: pemilih sumber (segmen penuh lebar, dibagi rata, berikon: Pos pengungsian, Faskes, SKDR) dan tombol "Lapor kasus" (ikon polos tanpa garis luar). SKDR tampil nonaktif dengan teks "belum tersambung" selama Q2 belum dijawab.
3. Tabel `.ex-tabel` kab x penyakit untuk sumber terpilih (kepala tabel navy tua bertulisan putih, rata tengah). Satu sel = tombol dengan huruf status (B, N, T, M), angka tiga hari terakhir, ikon jam bila datanya lewat 24 jam, dan titik kecil bila sinyal hipotesis. Sel tersamar tulis "<5".
4. Di bawah tabel, satu baris cakupan per kab: "Pos lapor 3 dari 5" (angka, bukan persen berdiri sendiri).

Kartu kedua: "Cakupan pelaporan", daftar pos yang belum melapor hari ini (peran staf saja).

## Laci kab

Dibuka seketika dari klik sel; isi berat dimuat sesudahnya lewat `nanti()` (INP, AGENTS.md 2 dan `~/.claude/INP.md`). Isi, urut: (1) judul kab dan jendela pantau; (2) deret harian tujuh sampai 28 hari berupa grafik batang kecil interaktif dengan tooltip saat sorot (aturan grafik repo); (3) baris "Faskes di kab ini" dengan warna Lifeline dan tombol "Buka status faskes"; (4) bagian "Riwayat koreksi"; (5) tombol "Catat sudah diteruskan". Tiap bagian dalam laci adalah kartu sendiri, tidak menempel.

## Warna dan huruf

| Label | Pewarna token | Huruf |
| --- | --- | --- |
| belum cukup data | `line` (abu) | B |
| tidak terdeteksi peningkatan | netral tanpa isi warna (garis tipis) | N |
| meningkat, perlu dicek | `warn` | T |
| melewati ambang, perlu dicek segera | `bad` | M |

Tidak ada warna `ok` (hijau) di seluruh modul. Huruf menjaga buta warna dan pembaca layar; `aria-label` tiap sel memuat kab, penyakit, label, angka, dan "hipotesis" bila ada.

## Teks

Bahasa polos lewat skill `bahasa-indonesia-plain`: "meningkat, perlu dicek" bukan "anomali"; "belum lapor" bukan "null". Hitungan memakai format Indonesia (titik ribuan). Nama penyakit: diare akut, ISPA, DBD, leptospirosis. Tidak boleh ada kata aman, bebas, wabah, KLB, terkendali.

## Formulir

Satu layar: pilih pos, tanggal, kisi 4 penyakit x 2 kelompok dengan bidang bilangan, tombol "Lapor nihil" dan "Kirim". Tombol dan bidang cukup besar untuk jempol (min 44 px). Status antrean luring tampil sebagai garis kecil di atas tombol: "menunggu kirim" atau "terkirim". Konfirmasi sebelum "Lapor nihil" (menimpa sel berisi).

## Ringkasan di Dalops (SV-10)

Satu baris per kejadian berfase aktif: nama kejadian, jumlah kab dengan sinyal meningkat atau lebih per sumber, tautan ke halaman kejadian. Memakai komponen baris ringkasan Lifeline di `public/bnpb/dalops*.js`.

## Tinjau

`http://localhost:8800/siklus` lalu buka kejadian uji; tiap tiket layar ditutup dengan tautan itu (AGENTS.md 3.8).
