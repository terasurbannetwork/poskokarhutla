# DESIGN-SYSTEM: Lapor Bencana tahap pra-bencana

Semua gaya memakai token `public/inti/tema.css` dan kelas `lapor.css` yang ada (AGENTS.md 3.9). Tidak ada palet baru. Kepala kartu berupa nama seksi berikon, tanpa kalimat kesimpulan (AGENTS.md 3.5 pembaruan 11 Nov). Tanpa titik tengah pemisah teks; tanpa bar warna di sisi kartu.

## Kartu Risiko di Lokasi Saya

```
[ikon lokasi] Risiko di lokasi saya
Desa Ujung Batu, Kec. Ujung Batu, Kab. Rokan Hulu      [Bukan desa ini]
----------------------------------------------------------------
Bahaya di desa ini
Banjir                     [Tinggi]    Yang bisa disiapkan  v
Kebakaran hutan dan lahan  [Sedang]    Yang bisa disiapkan  v
Tanah longsor              [Rendah]
Kekeringan                 [Belum terukur]
----------------------------------------------------------------
Risiko kabupaten/kota (IRBI)
Gempa bumi                 [Sedang]
Tsunami                    [Belum terukur]
----------------------------------------------------------------
Gunung api terdekat
Tidak ada gunung api dalam 50 km dari lokasi ini.
----------------------------------------------------------------
Sumber: kelas bahaya desa InaRISK BNPB (ditarik 26 Nov 2026), IRBI BNPB 2025, PVMBG.
```

- Pil kelas memakai gaya kelas bahaya desa yang sudah dipakai `public/potensi/` (kelas `st-chip` dan `DP.chipFakta`), **bukan** `.lp-pred-chip lv1-lv3` yang berarti tingkat peringatan Waspada sampai Awas. Kelas rendah tidak berwarna peringatan. Belum terukur abu dengan garis putus.
- Kalimat gunung api dalam 50 km: "Gunung X, Level III (Siaga), 12 km dari lokasi ini. Radius rekomendasi 5 km." Pil level memakai warna level PVMBG yang sudah dipakai di `/gunungapi`.
- "Yang bisa disiapkan" (bila `PI_TINDAKAN` menyala) membuka daftar butir lalu satu baris sumber topik di bawahnya ("Sumber: BNPB, Buku Saku Tanggap Tangkas Tangguh 2019"); sumber tidak ditempel per butir karena berkas hanya menyimpannya per topik.
- Baris sumber kecil berwarna redup boleh ada di kartu warga, karena ini layar warga, bukan kartu laporan staf (aturan tanpa kaki sumber berlaku untuk layar laporan).
- Tidak ada peta di kartu ini.

## Keadaan kartu

| Keadaan | Tampilan |
| --- | --- |
| Awal | Tombol utama Pakai lokasi saya, tautan Pilih desa |
| Memuat | Kerangka tiga baris abu, tanpa teks "memuat" yang berkedip |
| GPS ditolak | "Izin lokasi tidak diberikan. Pilih desa Anda." dan pencarian desa terbuka |
| Di luar wilayah | "Lokasi ini di luar wilayah Indonesia yang kami petakan." |
| Desa tanpa data | Semua hidromet "Belum terukur", kalimat "Data kelas bahaya untuk desa ini belum tersedia." |
| Hasil | Seperti bagan di atas |

## Kartu Gempa Terbaru

```
[ikon gempa] Gempa terbaru                              2 jam lalu
M 5,6   Kedalaman 10 km
45 km Barat Daya Kab. Garut, Jawa Barat
Tidak berpotensi tsunami                               Info BMKG
----------------------------------------------------------------
Perkiraan guncangan di lokasi Anda        [Hipotesis]
Dirasakan banyak orang di dalam rumah; jendela dan pintu bergetar.
[Peta guncangan BMKG]   [Panduan saat gempa]
```

- Bila `tsunami.kode` 1 sampai 3: baris tsunami tebal dengan warna tingkat Awas dari token, teks BMKG apa adanya, di atas magnitudo.
- Pil Hipotesis memakai pil hipotesis yang sudah ada di layar `/potensi` dan `/docs`, dengan `title` "Perkiraan model guncangan Centurisk97, belum diuji pada laporan Dirasakan BMKG".
- Angka magnitudo memakai koma desimal (EYD).

## Kelola peringatan (perluasan)

- Bagian "Kabar resmi" di bawah "Prakiraan": tiga kotak centang berikon (Gempa dan tsunami, Erupsi gunung api, Kabar resmi harian), deretan penuh selebar kartu dan terbagi rata (aturan deretan pilihan).
- Bagian "Prakiraan" punya sakelar Nyala atau Mati; Mati membuat langganan hanya berisi kabar resmi.
- Pita jenis baru untuk pelanggan lama: satu baris dengan tombol Nyalakan dan tombol tutup.

## Lapor Kegiatan

- Kartu layanan baru di kisi layanan beranda: ikon daun dan palu, label "Lapor kegiatan", keterangan "Kegiatan yang menaikkan atau menurunkan risiko".
- Pilihan arah dua tombol selebar penuh: "Menaikkan risiko" (ikon segitiga peringatan) dan "Menurunkan risiko" (ikon tunas). Warna netral, bukan merah dan hijau, agar tidak dibaca sebagai vonis.
- Label jalur di panel isian: "Kegiatan".
- Meja: pil saringan "Kegiatan" dan ikon sendiri di peta `JENIS` meja.

## Notifikasi

| Jenis | Judul | Isi (paling panjang 300 karakter) |
| --- | --- | --- |
| Gempa | Judul baris `peringatan`, misalnya "Gempa M5,6" | Teks baris `peringatan`: wilayah, kedalaman, Dirasakan |
| Tsunami | Info Tsunami BMKG | Teks potensi tsunami BMKG apa adanya |
| Erupsi | Info PVMBG: Gunung X Level III (Siaga) | Radius rekomendasi 5 km dari kawah. |
| Kabar harian | Laporan Harian BNPB | 2 kejadian baru di Kab. X (banjir, tanah longsor). |

Kalimat kecil "Diteruskan Centurisk97" ditambahkan di akhir isi gempa, tsunami, dan erupsi bila Q1 disetujui. Ikon notifikasi memakai ikon PWA yang ada; `tag` per jenis dan per peristiwa agar pesan baru menggantikan pesan lama sejenis.
