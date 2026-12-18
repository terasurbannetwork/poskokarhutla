# Paparan Penanganan Bencana Sosial Papua, 16 Desember 2026

- Bangun: `PYTHONUTF8=1 python buat.py "../Revisi 2"` dari folder ini (Python 3.14, PowerPoint untuk PDF). Revisi 1 memakai data 13 Desember, Revisi 2 data 14 Desember.
- Versi per topik: `python buat.py "../Versi per Topik/Revisi 2" --per-topik`. Isi sama, ditambah rekap kebutuhan lima provinsi.
- Paparan per rapat (satu deck tiap rapat): `python buat.py "../Paparan per Rapat/Revisi 8" --rapat mimika` (tambah `--foto` untuk versi opsi berfoto) dan `--rapat jayapura` (Revisi 2: slide kejadian dan dampak per kabupaten sebelum pengungsi, garis batas provinsi di peta, ikon di semua pil, kolom permohonan sebelum tiba, informasi kunci tebal lewat **teks**; Revisi 3: slide Ringkasan di awal dan slide langkah bernomor dengan pil penanggung jawab, gaya paparan Hidromet Basah 301126 di masterpiece; Revisi 4: judul sampul Jayapura tiga baris lebih kecil lewat skala; Revisi 5: blok judul sampul berpusat di tengah; Revisi 6: data Papua Tengah Kodam XXIX/Mambruk 15 Desember 2026 lewat data_harian/2026-12-15.json, slide bencana alam Tanah Papua dari data/gis-bnpb; Revisi 7: barang LogPal yang sudah tiba, laporan Tim D3 14 Desember, di Papua Tengah dan Papua Pegunungan; Revisi 8: judul jadi Paparan Kebencanaan per provinsi, empat bab (kondisi umum Tanah Papua, bencana alam, konflik sosial, langkah penanganan), rapat malam hanya Provinsi Papua, langkah kelima kesiapsiagaan musim hujan, opsi foto kegiatan Tim BNPB di Nabire). Urutan: kondisi umum Tanah Papua, bencana alam di provinsi, konflik sosial di provinsi, langkah penanganan.
- Bab bencana alam: banjir dan longsor 2016–2026 dari `data/gis-bnpb`, prakiraan dari `data/prakiraan.json`, gempa merusak dari `public/gempa/data/katalog_merusak.json` (tanggal dan magnitudo diperiksa assert). Cangkang Aceh hanya tiga bab; `alat.py` menambah bab keempat lewat `Deck._bab_empat` bila `bagian` berisi empat nama.
- `--foto` membaca kolase di `insidental/konflik-mimika-2026-12-05/masukan/foto-151226/` (gitignore).
- Fungsi rapat Jayapura lama (Papua dan Papua Pegunungan: `hr_jp`, `hk_jp`, `h12`, `h13`, `h14`) disimpan, tidak dipakai susunan per rapat.
- `alat.py` mesin gambar bersama, juga dipakai `kebencanaan-ntt-2026-12-18/sumber/buat.py`. Ikon dan cangkang dibaca dari folder paparan Bengkulu dan Aceh.
- Angka situasi: laporan Tim D3 per hari di `data_harian/`. Memperbarui: tambah JSON hari baru, ubah `HARI` di `buat.py`.
- Kebutuhan logistik dihitung dari standar Perka BNPB 7/2008 dikali jumlah jiwa.
- `data/prakiraan.json`: cuplikan prakiraan sistem 14 Desember 2026.
- Jadwal kunjungan tidak disimpan di repo karena memuat rute dan nama rombongan.

## Revisi 9 (15 Desember 2026), Papua Tengah saja

- Tanpa slide pembatas bab: `Deck(..., pembatas=not RAPAT)`.
- Bab Bencana Alam Papua Tengah jadi 5 slide (7–11): kejadian per tahun 2016–2026 (`alam_tahun`), banjir dan longsor per kab (`alam_bl`), peta prakiraan banjir per kab berlabel pil (`alam_prakiraan`), peta titik panas per kecamatan dari sistem sendiri (`alam_karhutla`), gempa (`alam_gempa`).
- Titik panas dan perkiraan luas: `data/karhutla_papua.json`, diturunkan dari `peta_karhutla.json` dan `peta_karhutla_wil.json` centurisk97.id (dibuat 15 Des 05.01 WIB), 1 Januari–14 Desember 2026.
- `tabel(..., grup=[(label, n kolom)])` di `alat.py`: kepala kolom berkelompok; label kosong = kepala setinggi dua baris.
- Posisi label pil peta Papua Tengah di `POS_LBL`. Deck malam (Provinsi Papua) belum memakai bab baru ini.
- Bangun: `PYTHONUTF8=1 python buat.py "../Paparan per Rapat/Revisi 9" --rapat mimika [--foto]`.

## Revisi 10 (16 Desember 2026)

- Deck malam Provinsi Papua memakai bab Bencana Alam lengkap (slide 7–11: kejadian per tahun, banjir dan longsor per kabupaten, peta prakiraan berpil, peta titik panas per kecamatan dari sistem, gempa). Daftar isi 3–6, 7–11, 12–14, 15.
- Slide 15 Papua: jamban 38, sama dengan jumlah per posko di slide 13.
- Naskah kedua rapat: `cd naskah && python bangun_naskah.py "../../Paparan per Rapat/Revisi 10" pt|pa`. Isi di `isi_naskah.py` (Papua Tengah) dan `isi_naskah_pa.py` (Papua). Deck Papua Tengah di Revisi 10 adalah salinan Revisi 9 tanpa perubahan.

## Revisi 11 (16 Desember 2026)

Pemilik: "yang prov papua juga pake foto ya". Opsi foto kini berlaku juga untuk rapat Jayapura.

- `buat.py --rapat jayapura --foto`: slide 15 baru `hfoto_pa`, kolase Posko Tabita dan Posko AURI (Tim BNPB, 9 Desember 2026), dikonversi dari webp ke `masukan/foto-161226/*.jpg` (gitignore). Bab 3 jadi slide 12–15, Langkah 16, Penutup 17.
- `naskah/bangun_naskah.py <keluar> paf`: naskah opsi foto, 17 slide, satu halaman tambahan untuk slide 15.
- `Paparan per Rapat/Revisi 11/` = salinan Revisi 10, ditambah deck dan naskah Papua opsi foto di `Foto/`.

## Revisi 12 (16 Desember 2026)

Pemilik meneruskan arahan "bandingkan dengan data kita dan medsos, jangan diambil blek dari yang dikasih", lalu memutuskan (fokus Provinsi Papua):
- Bangunan rusak Kota Jayapura memakai Laporan Harian BNPB 3 Desember 2026: 4 rumah rusak berat dan 22 ruko (26), menggantikan 7 bangunan Kogabwilhan III. Berita (Kompas) menyebut 30 ruko dan 11 rumah.
- Meninggal dunia 62 (Kogabwilhan III dan Polri; 59 akibat kerusuhan, 3 akibat penembakan); 2 orang belum terpilah per provinsi tampil sebagai baris sendiri di slide 5.
- Hanya berlaku untuk `--rapat jayapura` (variabel `RJ` di `buat.py`); deck Papua Tengah tidak berubah.

## Revisi 13 (16 Desember 2026): Provinsi Papua 7 lembar

Pemilik: "7 lembar, khusus papua tok", "daftar isi yang ga penting-penting", "lebih to the point dan ga bertele-tele", "slide 7, 8, 11, 13, 15 tidak usah" (nomor dari deck 16 slide Revisi 12).

- Deck: `python buat.py "<keluaran>" --rapat jayapura --ringkas`. Susunannya sampul, ringkasan dengan kalimat yang dipadatkan, prakiraan banjir, titik panas, kerusuhan Jayapura, bantuan, dan penutup. Deck ini tanpa daftar isi (`Deck(daftar=False)` di `alat.py`) dan tanpa versi foto.
- Naskah: `python naskah/bangun_naskah.py "<keluaran>" par`, isinya di `naskah/isi_naskah_par.py`. Lima langkah dibacakan di slide ringkasan.
- Di folder `Foto/` Revisi 13 hanya ada deck Papua Tengah.

## Revisi 14 (16 Desember 2026): koreksi Revisi 13

Revisi 13 keliru: nomor slide 7, 8, 11, 13, 15 diambil dari deck tanpa foto, padahal pemilik memakai deck foto 17 slide. Revisi 14 mengikuti perintah apa adanya. Dari deck foto Revisi 12, daftar isi dan slide 7 (riwayat bencana), 8 (banjir dan longsor per kabupaten), 11 (gempa), 13 (posko), dan 15 (foto) dibuang. Hasilnya 11 lembar: sampul, ringkasan, Tanah Papua (3 slide), prakiraan banjir, titik panas, kerusuhan Jayapura, bantuan, lima langkah, dan penutup. Perintahnya tetap `--ringkas`. Naskah `par` diturunkan dari naskah `pa` lewat peta nomor slide di `naskah/isi_naskah_par.py`.
