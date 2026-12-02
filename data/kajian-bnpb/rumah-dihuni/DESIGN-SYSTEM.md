# DESIGN-SYSTEM: Rumah Dihuni

Tiru pola halaman kejadian `/siklus` dan layar Pulih (`public/siklus/pulih.js`). Token hanya dari `public/inti/tema.css`; tidak ada palet atau literal warna baru (gerbang `tests/agen/gerbang-token-warna.test.mjs`). Aturan kartu AGENTS.md 3.5: kartu `.ex.ex-std` dari `public/inti/kartu.css`, kepala = nama seksi berikon, tanpa kalimat kesimpulan, tanpa kaki Sumber, definisi kolom di `title` kepala tabel, tabel `.ex-tabel` menempel penuh dengan kepala navy bertulisan putih, jarak antarkartu 20 px, tanpa huruf kapital semua, tanpa titik tengah sebagai pemisah. Urutan: token, atom, blok, layar.

## Atom dan keadaannya

| Atom | Keadaan |
| --- | --- |
| Pil tahap | tujuh tahap berurut, `ditolak`, `mundur`; tiap warna dari token status; teks Indonesia |
| Pil tanda | `dobel_titik`, `foto_jauh`, `foto_lama`, `macet`, `di_atas_acuan`, `tanpa_foto`; dengan ikon dan `title` penjelas |
| Pil tingkat | RB, RS, RR |
| Sel angka | angka Indonesia (titik ribuan), `null` tampil "belum didata", tidak pernah "0" untuk kosong |
| Tombol ikon | polos tanpa garis luar (memori: ikon tanpa garis luar) |
| Pilih foto | tombol kamera satu-satunya; tanpa tombol galeri |

## Blok

1. Kartu "Ringkasan rumah": hitungan per tahap sebagai deretan pil selebar penuh, dibagi rata.
2. Kartu "Rumah": tabel per tahap, kolom: desa, tingkat, tahap, hari di tahap, tanda, foto (jumlah), aksi. Halaman 50 baris, urut menurut hari di tahap menurun.
3. Kartu "Tanda untuk ditinjau": daftar per jenis tanda dengan hitungan; ketuk membuka tabel tersaring.
4. Kartu "Macet": rumah di tahap lebih dari batas.
5. Kartu "Selisih terhadap meja Rehab dan Jitupasna": tiga kolom sumber berdampingan, kolom selisih; kepala tabel menjelaskan bahwa angka tidak dijumlah.
6. Laci "Riwayat rumah": jejak berurut waktu dengan foto kecil; kolom pribadi hanya muncul bagi peran berhak, tanpa nilai uang bagi peran lain.
7. Kartu "Foto progres": kisi foto per titik; penanda jarak dan umur.
8. Kartu "Serah terima": nomor berita acara, tanggal, kode segel, tautan verifikasi.

## Layar

- Tab "Rumah" pada halaman kejadian `/siklus/kejadian` (BPBD dan staf).
- Layar fasilitator `/siklus/rumah-foto` mode seluler: daftar rumah tugas, pilih titik, kamera, kirim; satu tangan, tombol besar, status antrean luring terlihat.
- Papan nasional `/siklus/rumah` (staf dan pimpinan).

## Wireframe teks

```
[Ringkasan]  terverifikasi 120 | bersk 90 | danacair 70 | dibangun 40 | selesai 18 | serah 12 | dihuni 6
[Rumah]      tabel; filter tahap, tingkat, tanda; ekspor tidak ada di fase ini
[Tanda]      dobel_titik 3 | foto_jauh 5 | macet 11
```

(Angka contoh hanya untuk menggambarkan susunan; tidak ada data dummy di repo.)

## Teks

Semua teks Indonesia lewat skill `bahasa-indonesia-plain`: lugas, tidak menghakimi KK, tidak memakai kata "layak huni" sebagai vonis, tidak "aman". Galat menyebut apa yang terjadi dan apa yang bisa dilakukan. Kode web klien dirujukkan ke skill `modern-web-guidance` sebelum ditulis (AGENTS global butir 8).

## Interaksi (INP)

Ketuk tab, filter, dan paginasi tidak boleh membekukan layar: chrome kontrol segera, tabel berat ditunda; render tabel per halaman, bukan 10 ribu baris. Pemeriksa `inp-reviewer`.
