# ALUR: Lapor Bencana tahap pra-bencana

## A. Risiko di Lokasi Saya (F-A)

1. Warga membuka beranda `/lapor`. Kartu "Risiko di lokasi saya" menampilkan tombol **Pakai lokasi saya** dan tautan **Pilih desa**.
2. Warga mengetuk Pakai lokasi saya. Peramban meminta izin GPS.
   - Diizinkan: koordinat dikirim sekali lewat `POST /api/lapor/risiko` badan `{lat, lon}`.
   - Ditolak atau gagal: kartu menampilkan pencarian desa (pencarian wilayah K29), lalu `POST /api/lapor/risiko` badan `{desa}`.
3. Worker mengembalikan desa, enam kelas bahaya desa, kelas IRBI kab untuk gempa, tsunami, dan gunung api, gunung api terdekat, butir tindakan (bila bendera menyala), dan tanggal data.
4. Kartu menampilkan "Desa X, Kec. Y, Kab. Z" dengan tombol **Bukan desa ini**, lalu bagian Bahaya di desa ini, bagian Risiko kabupaten/kota, dan gunung api terdekat.
5. Bahaya desa sedang atau tinggi punya tombol buka-tutup **Yang bisa disiapkan** (bila `PI_TINDAKAN` menyala).
6. Kode desa terakhir disimpan di perangkat (localStorage, tanpa koordinat) agar kunjungan berikutnya langsung tampil, dengan tombol **Perbarui**.

## B. Notifikasi Gempa dan Erupsi (F-B)

### Berlangganan

1. Warga membuka kartu kelola peringatan (sudah ada). Bagian baru "Kabar resmi" berisi kotak Gempa dan tsunami, Erupsi gunung api, Kabar resmi harian, dan bagian "Prakiraan" bisa dimatikan seluruhnya.
2. Pelanggan baru: gempa dan erupsi tercentang bawaan, kabar harian tidak (Q4).
3. Pelanggan lama: kartu menampilkan pita "Jenis baru: gempa dan erupsi" dengan tombol **Nyalakan**.
4. Simpan memanggil `POST /api/lapor/peringatan/langganan` dengan kolom tambahan `jenis_resmi` dan `prakiraan`. Worker menghitung pusat kecamatan dan menyimpannya di `pw_langganan_resmi`.

### Gempa dan tsunami

1. Invokasi cron gempa tiap menit: `perbaruiGempa` menyimpan gempa BMKG baru, `periksaPeringatan` menulis baris `peringatan` (gempa Waspada atau Siaga, tsunami Awas), `Ews.prosesGempa` mengirim email EWS.
2. `jalankanResmi` membaca baris `peringatan` baru bersumber BMKG atau InaTEWS, membentuk peristiwa, dan menghitung penerima sekali dengan `nilaiGempa` pada pusat kecamatan. Larik penerima urut jarak disimpan di kolom `antre`.
3. Masih di invokasi yang sama, sesuai sisa anggaran (paling banyak 20), notifikasi dikirim mulai dari yang terdekat. Sisa antrean dilanjutkan menit berikutnya.
4. Warga menerima judul dan teks baris peringatan, misalnya "Gempa M5,6" dan "45 km Barat Daya Kab. Garut. Kedalaman 10 km. Dirasakan: III Garut." Tsunami: "Info Tsunami BMKG" dan teks potensi BMKG apa adanya.
5. Klik membuka `/lapor/?dari=gempa&id=<id>`, kartu F-D terbuka di atas.

### Erupsi

1. Tiap 30 menit `perbaruiGunungapi` menulis kenaikan level ke `gunungapi_ubah` dengan `naik = 1`.
2. `jalankanResmi` membaca kenaikan baru, mengambil koordinat kawah dan radius dari `gunungapi_status.json`, menghitung penerima dalam radius plus penyangga.
3. Isi: "Info PVMBG: Gunung X Level III (Siaga)" dan "Radius rekomendasi 5 km dari kawah." Klik membuka kartu gunung api di F-A.

## C. Lapor Kegiatan (F-C)

1. Web: warga mengetuk kartu layanan **Lapor kegiatan**. WA: warga mengetik "lapor kegiatan".
2. Bot: "Kegiatan atau kondisi ini menaikkan risiko bencana, atau menurunkan risiko?" (dua tombol atau pilihan bernomor).
3. Bot menampilkan kategori InaRISK sesuai arah, ditambah Lainnya.
4. Lokasi: bagikan lokasi WA, GPS web, atau nama desa.
5. Waktu: "Kapan mulai terlihat?" dengan pilihan Hari ini, Minggu ini, Sudah lama berlangsung, atau tanggal.
6. Uraian bebas; AI mengurai berkutipan seperti laporan kejadian; nama orang disamarkan.
7. Foto (boleh lebih dari satu, aturan K75).
8. "Sudah melapor ke siapa?" (belum, RT/RW atau desa, BPBD, dinas lain, lainnya).
9. Ringkasan, betulkan dengan kalimat biasa, lalu kirim.
10. Bot membalas nomor `KG-DDMMYY-NN` dan kalimat tetap: "Laporan ini diterima petugas dan tidak tampil publik."
11. Staf melihatnya di meja saringan Kegiatan, mengubah status, dan bisa meneruskan ke BPBD kab/kota. Pelapor menerima kabar status bila setuju dikabari (D32 induk).

## D. Kartu Gempa Terbaru (F-D)

1. Beranda memanggil `/api/gempa/terbaru?jam=24` (cache tepi 60 detik).
2. Kartu tampil bila syarat terpenuhi (M 5,0 atau peringatan di kab pengguna); bila lebih dari satu, yang terbaru.
3. Isi resmi BMKG di atas, garis pemisah, lalu "Perkiraan guncangan di lokasi Anda" dihitung di peramban dari kode desa tersimpan F-A, GPS bila sudah diizinkan, atau kecamatan langganan pertama. Tanpa ketiganya: tombol Hitung untuk lokasi saya.
4. Tautan Peta guncangan BMKG dan Panduan saat gempa (topik gempa `edukasi.json`, mengikuti Q13).

## E. Kabar Resmi Harian (F-E)

1. Laporan Harian BNPB terbit; `alun_kabar.py` memperbarui `kabar.json`.
2. Cron utama menit 33 melihat `dibuat` berubah dan paling lama 30 jam, mengumpulkan kejadian `baru: true`, memetakan `"<prov>|<nama kab>"` ke kode kab.
3. Penerima: bit kabar harian dan kab langganan ada di daftar. Satu notifikasi per perangkat per hari; ditahan bila jam tenang.
4. Klik membuka tab Alun-alun pada kejadian tersebut.

## F. Staf

1. Staf membuka rute staf `resmi/ringkas` (ditampilkan di meja): jumlah langganan per jenis per kab, riwayat peristiwa resmi beserta hasil kirim, tombol jeda per jenis.
2. Jeda gempa menghentikan kiriman gempa baru; peristiwa tetap dicatat "dilewati, dijeda". Jeda global `pw_kendali.jeda` menghentikan semua jenis.
