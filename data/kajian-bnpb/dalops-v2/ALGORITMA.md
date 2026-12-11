# ALGORITMA: Dalops v2

## Yang berlaku (K4-K7): menu ringkas

1. Sumber: `menuUntuk(sesi)` di Worker (hak per sesi), lalu tiap butir pintu staf membawa `ringkas` bila rutenya ada di `RINGKAS` (`src/peta_situs.js`).
2. Mode: `kini = /bnpb/dalops-v2` -> `mp-versi = 2`; `kini = /bnpb/dalops` -> hapus; selain itu baca `mp-versi`. Tanpa `localStorage`, v2 hanya di `/bnpb/dalops-v2`.
3. Ringkas = tiap grup registri, butir ber-`ringkas` dengan nama `ringkas`; grup kosong dibuang; grup satu butir tanpa kepala.
4. Halaman lain = tiap grup registri, butir tanpa `ringkas`, kecuali `/bnpb/dalops` (diwakili "Kembali ke menu lama"). n = jumlah butirnya.
5. Bila ringkas kosong (API lama tanpa `ringkas`), menu lengkap lama yang digambar.

## Arsip: rancangan layar peta tunggal (ditolak pemilik K4, tidak berlaku)


Semua aturan yang sudah ada dipakai lewat mesinnya (`DalopsHitung`, `DalopsKarhutla`); bagian ini hanya menjelaskan gabungan baru di `public/bnpb/dalops_v2_hitung.js`.

## 1. Baris lintas jenis

- Logbook (banjir, longsor, gempa, cuaca, kekeringan, gelombang, permukiman, udara): `H.kelompok(d.kejadian, d.hari)`, lalu saring periode dengan aturan Dalops lama: periode n hari = `selisih(hari, terakhir) < n`; rentang = `terakhir >= dari` dan `(mulai atau terakhir) <= sampai`. Berlangsung = `!surut`.
- Karhutla: `DalopsKarhutla.rakit(kab, d.kejadian, jendela)`. Berlangsung = `!padam` (belum padam lebih dari 0 ha pada hari data terakhir, satelit).
- Gunung api: gunung dengan level 2 sampai 4 (Waspada, Siaga, Awas) dari `gunungapi_status.json`. Selalu berlangsung; tidak ikut saringan periode.

## 2. Urut kegentingan (tab Berlangsung)

Urut menurun, lalu nama naik:
1. berlangsung sebelum selesai;
2. meninggal ditambah hilang;
3. status darurat ditetapkan, atau gunung api Siaga dan Awas (level 3 ke atas);
4. jiwa mengungsi;
5. jiwa terdampak;
6. lama dalam hari (`H.lama` untuk logbook, hari belum padam berturut-turut untuk karhutla).
Nilai kosong diurut sebagai paling kecil, tidak diganti 0 di layar.

## 3. Ubin

Dihitung dari baris sesudah saringan Periode, Jenis, Provinsi, dan Cari.
- Kab/kota berlangsung: banyak `kab_kode` sah yang unik dari baris logbook yang berlangsung; baris tingkat provinsi dan tanpa kode tidak dihitung (`kabSah`).
- Jiwa terdampak, Jiwa mengungsi, Meninggal dan hilang: jumlah nilai yang dilaporkan dari baris logbook. Bila tidak ada satu pun nilai, ubin tertulis "belum dilaporkan".
- Karhutla belum padam: banyak kab/kota belum padam dan jumlah hektare belum padam (satelit). Tidak dijumlah dengan logbook.
- Perlu ditanya: banyak baris antrean.

## 4. Antrean Perlu ditanya

- Logbook: `H.perluDitanya(baris, hari, H.KATA[jenis])` per jenis (belum selesai, kabar lebih dari sehari atau KK, jiwa, tinggi air banjir belum ada, atau kabar luar "kemungkinan selesai").
- Karhutla: `DalopsKarhutla.perluDitanya(baris, hari)` (belum padam tanpa kabar BPBD hari data).
- Gabungan urut: kabar luar "kemungkinan selesai" dulu, lalu umur kabar terlama (belum pernah ada kabar = terlama), lalu nama.
- Alasan per baris tampil sebagai chip: kabar luar, umur kabar, dan data yang belum ada diringkas jadi satu chip ("3 data belum ada"), rinciannya di `title`.
- Pesan WA per baris: `H.pesanWA(x, hari, kata)` untuk logbook, `DalopsKarhutla.pesanWA(x, x.hari, tanggal)` untuk karhutla.
- Pesan WA gabungan ("Kirim semua lewat WA"): hanya baris logbook, lewat penyesuai `pesanTanya` ke `H.pesanKurang` (minta "kondisi terkini" ditambah data yang belum ada), dipotong 40 baris. Baris karhutla dikirim per baris karena isinya angka satelit, bukan permintaan data.

## 5. Prakiraan

- `st = H.statusDariPrediksi(prediksi, Besok.levelSel)`; per jenis berprakiraan (`H.PRAK`: banjir, longsor, cuaca, gelombang, udara, karhutla) `H.statusKab(st, kunci)` lalu `H.siaga(sk, sudah, min)`; min 2 (Siaga) bawaan, 1 bila Waspada dinyalakan (KEPUTUSAN Q6).
- `sudah` = kab/kota dengan baris jenis yang sama dalam periode.
- Gabungan urut: level tertinggi, yang sudah ada kejadian, lalu nama.
- Pesan WA: `H.pesanSiaga(x, st.hari, H.KATA[jenis])`.
