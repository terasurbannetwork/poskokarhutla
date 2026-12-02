# ALGORITMA: Sinyal surveilans penyakit

Semua angka ambang di berkas ini adalah **HIPOTESIS (bawaan sementara, KEPUTUSAN Q3)**. Tidak satu pun dikutip dari sumber resmi (RISET bagian 3: belum terverifikasi). Tiap ambang tampil berlabel hipotesis sampai (a) SV-00 menggantinya dengan angka bersumber atau memutuskan tetap, dan (b) gerbang tampil lolos (bagian 7). Kode menyimpan ambang di satu konstanta (`public/inti/surveilans_konst.js`, ditandai `HIPOTESIS`), bukan tersebar.

## 1. Masukan dan kunci

Baris `sv_laporan`: (kejadian_id, kab4, sumber, pos, tanggal, penyakit, kelompok, kasus, nihil). `sumber` salah satu `pos`, `faskes`, `skdr`. `penyakit` salah satu `diare`, `ispa`, `dbd`, `lepto`. `kelompok` salah satu `balita`, `dewasa` (lima tahun ke atas). Untuk satu kunci (kejadian, kab4, sumber, pos, tanggal, penyakit, kelompok) yang berlaku adalah baris terbaru (D12). Semua perhitungan di bawah dikerjakan per sumber, tidak pernah lintas sumber.

## 2. Tiga keadaan data

| Keadaan | Wujud di tabel | Makna |
| --- | --- | --- |
| belum lapor | tidak ada baris untuk (pos, tanggal) | tidak diketahui; tidak dihitung nol |
| lapor nihil | baris berangka 0 dengan `nihil = 1` | ada pelaporan, tidak ada kasus baru |
| lapor berangka | baris `kasus` 1 sampai 9.999 | kasus baru hari itu |

Sel individual yang dikosongkan di formulir (tidak diisi) tidak membuat baris dan memakai keadaan belum lapor untuk penyakit itu. Hari tanpa laporan di sebuah pos tidak diinterpolasi.

## 3. Agregasi per kab

Hari h, kab k, sumber s, penyakit p: `K(h) = jumlah kasus (kedua kelompok) dari pos yang melapor di hari h`. Cakupan hari h: `C(h) = pos yang melapor di hari h / pos terbuka di kab k pada hari h`. Pos terbuka untuk sumber `pos` diambil dari meja pengungsi (berjalan, belum ditutup, `src/meja_spek.js:403`) ditambah pos yang pernah melapor dan belum ditandai tutup; untuk `faskes` penyebutnya adalah faskes yang pernah melapor di kejadian itu (tidak ada daftar resmi), sehingga cakupan `faskes` hanya "n faskes melapor" tanpa persen. Angka kab dengan satu sumber tidak pernah ditambah angka sumber lain.

## 4. Sinyal (HIPOTESIS)

Hanya dihitung bila data cukup (bagian 4.1). Misal hari terakhir t. Jendela baru: `B3 = K(t-2) + K(t-1) + K(t)`; ketiga hari wajib punya laporan (hari tanpa laporan membuat data tidak cukup, tidak diisi nol). Jendela dasar: tujuh hari t-10 sampai t-4; `D3 = (jumlah K pada hari dasar yang punya laporan) / (banyak hari dasar yang punya laporan) x 3`, yaitu rata-rata harian dikali tiga supaya setara jendela baru.

### 4.1 Data cukup

Syarat semuanya (hipotesis): sedikitnya 5 dari 7 hari dasar punya laporan dari sedikitnya satu pos; tiga hari jendela baru lengkap; cakupan rata-rata jendela baru minimal 50 persen dan tidak berbeda lebih dari 20 poin dari cakupan dasar, naik maupun turun (menjaga lonjakan palsu karena jumlah pos yang melapor berubah). Tidak terpenuhi: label "belum cukup data" beserta alasan satu kalimat yang paling membatasi.

### 4.2 Penyakit sering (diare, ispa)

- Meningkat, perlu dicek: `B3 >= 5` dan `B3 / max(D3, 1) >= 2`.
- Melewati ambang, perlu dicek segera: `B3 >= 10` dan `B3 / max(D3, 1) >= 3`.
- Selainnya, data cukup: "tidak terdeteksi peningkatan".

Penyebut `max(D3, 1)` mencegah pembagian nol dan sengaja hati-hati (condong menaikkan sinyal bila dasar nol). Rasio dua sebagai titik awal meniru bentuk kriteria KLB "peningkatan dua kali lipat dibanding periode sebelumnya" (Permenkes 1501/2010 Pasal 6 huruf c, TERVERIFIKASI di RISET bagian 3; SKDR 2021 memakai rasio dua kali tanpa minimal kasus untuk diare dan DBD, berbeda dari bawaan di atas: rasio tiga kali untuk "melewati ambang" dan minimal kasus. Q3 perlu keputusan pemilik; bawaan tetap HIPOTESIS).

### 4.3 Penyakit jarang (dbd, lepto)

Penyakit ini jarang dan rasio tidak stabil, maka hitungan mutlak dalam tujuh hari terakhir `S7`:
- Meningkat, perlu dicek: `S7 >= 2` di satu kab.
- Melewati ambang, perlu dicek segera: `S7 >= 5` di satu kab, atau kasus pada dua pos berbeda di kab yang sama dalam tujuh hari.

Data cukup untuk penyakit jarang hanya mensyaratkan tujuh hari terakhir lengkap pelaporannya (tanpa hari bolong) dan cakupan minimal 50 persen. Tidak ada rasio dan tidak ada dasar.

### 4.4 Label dan kata

Empat label (D5): "belum cukup data" (abu), "tidak terdeteksi peningkatan" (netral, tanpa warna hijau), "meningkat, perlu dicek" (kuning), "melewati ambang, perlu dicek segera" (merah). Setiap label ditemani huruf (B, N, T, M; bukan hanya warna) dan pil "hipotesis" bila gerbang belum lolos. Teks tidak pernah memuat "aman", "bebas", "KLB", "wabah", atau "terkendali".

## 5. Laju per jiwa

Bila meja pengungsi punya `jiwa_total` terbaru untuk pos (`src/meja_spek.js:270`): `laju = kasus tujuh hari / jiwa x 1.000`. Tanpa jiwa: laju tidak ditampilkan (tulisan "jumlah jiwa belum ada"), bukan nol. Laju hanya dihitung per sumber `pos`. Laju tidak ikut menentukan sinyal (sinyal memakai hitungan), hanya info, karena jumlah jiwa meja berubah lambat dan sering telat.

## 6. Penyamaran sel kecil (Q7)

Sel (pos, hari, penyakit, kelompok) dengan 1 sampai 4 kasus tampil "kurang dari 5" bagi semua peran selain penginput baris itu, Pusdalops, Koordalops, dan Super Admin. Sinyal selalu dihitung dari angka asli di server; pada peran tersamar, angka kab yang diturunkan dari sel tersamar tidak ditampilkan sebagai selisih atau rincian. Angka 0 tidak disamarkan: nol yang dilaporkan tampil nol (D4). BPBD termasuk peran tersamar (sel asli hanya untuk penginput baris itu, Pusdalops, Koordalops, Super Admin). Hitungan kab berjumlah 5 atau lebih tampil apa adanya; 1 sampai 4 tampil "kurang dari 5"; 0 tampil 0.

## 7. Gerbang tampil dan uji balik (SV-12)

Sinyal "meningkat" dan "melewati ambang" diperlakukan sebagai alarm biner. Uji: terhadap kejadian beserta label lonjakan terkonfirmasi (KEPUTUSAN Q12), bandingkan alarm sistem dengan alarm pembanding pada jumlah alarm sama (`scripts/umum/pembanding.py samakan_alarm:42`):
1. persistensi: alarm bila `B3` hari terakhir melebihi `B3` tujuh hari sebelumnya (`persistensi:14`);
2. klimatologi: hanya bila data historis ada (Q2, Q13) (`klimatologi:23`).

Metrik dan selang 95 persen lewat `scripts/umum/gerbang.py` (`entri`, `putusan`); tampil tanpa pil hipotesis hanya bila batas bawah selang selisih lebih dari nol dan, untuk prospektif, vonis `lolos`. Kriteria dikunci di `RENCANA-UJI.md` bagian "Kriteria uji balik" sebelum satu label dilihat. Tanpa label atau tanpa pembanding yang cukup: berlabel hipotesis selamanya, itu hasil yang sah.

## 8. Kebutaan yang dilaporkan jujur

Per sumber dan penyakit, kartu catatan menulis berapa kejadian yang punya label lonjakan sedangkan sinyal tidak pernah naik (kebutaan), dan berapa alarm yang tidak dikonfirmasi. Dilaporkan sesudah ada label; sebelum itu tertulis "belum ada label uji".

## 9. Tautan Lifeline faskes

Hanya baca. Untuk (kejadian, kab4): ambil sel Lifeline `faskes` (`src/lifeline.js` kisi) dan tampilkan warna status resmi dan usulan. Bila status resmi merah atau kuning DAN sinyal sumber mana pun "meningkat" atau lebih, laci menulis dua fakta berdampingan: "faskes di kab ini berstatus terganggu menurut staf" dan "kasus penyakit meningkat menurut sumber pos". Tidak ada rumus gabungan dan tidak ada skor.

## 10. Hal yang tidak dihitung

Prakiraan penyakit dari iklim, angka kematian, kasus per 100.000 penduduk kab, rata-rata nasional, perbandingan antar kejadian, dan gabungan antar sumber.
