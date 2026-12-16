# ALUR: Dalops v2

## Yang berlaku (K4-K7)

1. Staf membuka `/bnpb/dalops-v2` (dari menu lama: Pantau, "Pantau Dalops v2"). Halaman Pantau Dalops tampil seperti biasa; panel kiri ringkas. Peramban mencatat mode v2.
2. Staf memilih butir ringkas (mis. Logbook). Halaman itu tampil dengan panel kiri ringkas yang sama; butirnya ditandai aktif.
3. Halaman yang tidak ada di menu ringkas dibuka lewat "Halaman lain (n)". Lipatan itu terbuka sendiri bila halaman yang sedang dibuka ada di dalamnya, dan ingat terbuka atau tertutup per tab.
4. "Kembali ke menu lama" membuka `/bnpb/dalops`; mode v2 mati dan menu lengkap kembali di semua halaman.

## Arsip: rancangan layar peta tunggal (ditolak pemilik K4, tidak berlaku)


## A1. Buka halaman

1. Staf membuka `/bnpb/dalops-v2`. Halaman memanggil `GET /api/dalops/banjir` sebagai pemeriksa akses; 401 atau 403 menampilkan kartu masuk yang sama dengan Dalops lama.
2. Halaman memuat paralel: `/api/dalops/<jenis>` untuk delapan jenis logbook dan karhutla, `/data/peta_karhutla_kab.json`, `/banjir/data/gunungapi_status.json`, `/prediksi/data/prediksi.json`, `/data/bpbd.json`. Satu sumber yang gagal tidak menghentikan yang lain; jenisnya tertulis "belum termuat".
3. Peta dan tab Berlangsung tampil dengan periode Sepekan, semua jenis, semua provinsi.

## A2. Menyaring

1. Staf mengganti Periode, Jenis, Provinsi, atau mengetik nama kab/kota.
2. Ubin, peta, dan ketiga tab dihitung ulang dari data yang sudah dimuat, tanpa unduh ulang.
3. Pilihan disimpan di alamat halaman (`#p=7&j=banjir,longsor&prov=33`), jadi tautan bisa dibagikan ke rekan piket.

## A3. Menanyai BPBD

1. Staf membuka tab Perlu ditanya.
2. Tiap baris menunjukkan alasan (kabar basi, angka belum ada, kabar luar).
3. Tombol WA per baris membuka WhatsApp dengan pesan dari mesin pesan yang sudah ada; staf memilih grup BPBD sendiri. Tombol "Kirim semua lewat WA" membuat satu pesan gabungan untuk baris yang tampil.

## A4. Melihat rincian

1. Staf mengklik baris di salah satu tab atau wilayah di peta.
2. Panel berganti ke rincian kab; peta terbang ke wilayah itu dan menyorotnya.
3. Tombol Kembali (atau Esc) mengembalikan panel ke tab dan posisi gulir sebelumnya.

## A5. Kosong dan galat

- Tanpa kejadian dalam periode: "Tidak ada kejadian tercatat dalam periode ini." Tidak pernah "aman".
- Sumber gagal: chip jenis bertanda "belum termuat" dan tidak dihitung, bukan 0.
