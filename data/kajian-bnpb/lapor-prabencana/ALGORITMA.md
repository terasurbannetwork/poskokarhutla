# ALGORITMA: Lapor Bencana tahap pra-bencana

Semua fungsi di bawah murni (masukan data, keluaran data) dan diuji tanpa jaringan, kecuali pembungkus I/O yang disebut.

## 1. Risiko di titik (F-A)

```
risikoTitik({lat, lon} | {desa}):
  w = desa ? dariKodeDesa(desa) : cari(lat, lon)            # src/lapor_wilayah.js (cari, pusat)
  bila w kosong -> {galat: "di_luar_wilayah"}
  kab4 = w.kabKode tanpa titik ("11.06" -> "1106")
  baris = kelasDesa[w.provKode].kab[kab4] cari kolom 0 == w.kode
  desaBahaya = untuk i, b di BAHAYA(BNJ,BDG,LSR,GEL,KHT,KEK):
      k = baris ? angka(baris[3][i]) : 0                    # kolom baseline, digit ke-i
      {bahaya: b, kelas: k ? ["rendah","sedang","tinggi"][k-1] : "belum_terukur"}
  kabRisiko = untuk kolom di (gempabumi, tsunami, gunungapi):
      skor = irbi.nilai[kab4][kolom] tahun terbaru
      {bahaya: kolom, kelas: InariskHitung.kelas(skor, kolom) atau "belum_terukur"}
  ga = gunung di gunungapi_level (level terkini), koordinat dan radius dari gunungapi_status.json,
       jarak(titik atau pusat desa, kawah) <= 50 km, urut jarak, ambil 1
  tindakan = PI_TINDAKAN ? untuk tiap bahaya desa sedang/tinggi:
       t = edukasi.topik.find(id == peta(b)); {butir: t.sebelum, sumber: t.sumber}
     : []
  kembali {desa, kec, kab, tepat: w.tepat, desaBahaya, kabRisiko, gunungapi: ga, tindakan, tanggal_data}
```

- `dariKodeDesa` memakai `pusat(kodeDesa)` dan data nama desa yang sama dengan `cari`; tidak ada fungsi pencari kedua.
- Peta bahaya ke topik edukasi (larik `topik`, dicari dengan `id`): BNJ dan BDG -> `banjir`, LSR -> `longsor`, GEL -> `gelombang-pasang`, KHT -> `karhutla`, KEK -> `kekeringan`.
- Urutan tampil per bagian: tinggi, sedang, rendah, belum terukur; di dalam kelas yang sama urut BAHAYA.
- Jarak memakai haversine. Untuk masukan desa, jarak dari pusat desa dan ditulis "dari tengah desa".
- Data basi: `gunungapi_level` lebih tua dari 90 menit (`BASI_MENIT` di `src/gunungapi.js`) -> gunung api ditulis "status gunung api sedang tidak terbaca".

## 2. Pusat kecamatan langganan (F-B)

```
pusatKec(kec_kode):
  ds = semua desa di data nama desa dengan kode berawalan kec_kode + "."
  bila kosong -> null
  kembali rata-rata (lat, lon) dari pusat(d) untuk d di ds
```

Dipanggil di rute `langganan` dan `ubah`, dan sekali oleh rutin isi-ulang untuk langganan lama. Hasil disimpan di `pw_langganan_resmi.lat/lon`. Langganan dengan pusat `null` tidak menerima gempa dan erupsi (dicatat).

## 3. Peristiwa dan penerima gempa (F-B)

```
peristiwaGempa(env, sejak):
  baris = SELECT * FROM peringatan
          WHERE jenis IN ('gempa','tsunami') AND sumber IN ('BMKG','InaTEWS') AND dibuat > sejak
  untuk tiap baris belum ada di pw_resmi_peristiwa -> peristiwa {id: "p:" + kunci, jenis, judul, teks, lat, lon, m}
penerimaGempa(p, langganan):                                # langganan = baris pw_langganan_resmi + pw_langganan
  g = {lat: p.lat, lon: p.lon, mag: p.m, potensi: p.jenis == 'tsunami' ? p.teks : ""}
  untuk tiap r dengan r.jenis_resmi & 1 dan r.lat tidak null:
     n = nilaiGempa(g, r.lat, r.lon)                        # src/ews.js, radius menurut magnitudo
     ikut = n.gempa > 0 atau n.tsunami > 0
  satu baris per endpoint (kecamatan terdekat); urut n.jarak naik -> larik id
```

- Baris `peringatan` tanpa lat atau lon (di luar kotak CHECK) tidak punya penerima dan dicatat "dilewati, tanpa titik".
- Peristiwa yang dibuat lebih dari 30 menit sesudah waktu gempa tidak dikirim; dicatat "dilewati, terlambat".
- Teks: `judul` dan `teks` baris `peringatan` apa adanya, dipotong 300 karakter pada batas kata. Jenis `tsunami`: judul "Info Tsunami BMKG".

## 4. Peristiwa dan penerima erupsi (F-B)

```
peristiwaErupsi(env, sejak):
  SELECT nama, dari, ke, waktu FROM gunungapi_ubah WHERE naik = 1 AND waktu > sejak   # kenaikanGunungapi
  -> peristiwa {id: "ga:" + nama + ":" + ke + ":" + waktu, nama, ke}
penerimaErupsi(p, langganan, statusAset):
  s = statusAset.gunung[p.nama]                             # koordinat kawah, radius_km (boleh null)
  bila s tanpa koordinat -> [] dan catat "dilewati, tanpa koordinat"
  r_jangkau = max(15, (s.radius_km ?? 5) + 10)
  langganan dengan jenis_resmi & 2 dan jarak(r.lat, r.lon, kawah) <= r_jangkau
```

- Teks: judul "Info PVMBG: Gunung {nama} Level {romawi(ke)} ({nama level})", isi "Radius rekomendasi {radius} km dari kawah." atau "Radius rekomendasi belum tercantum di sumber."
- Penurunan level dan letusan tanpa kenaikan level tidak memicu (Q5, Q6).

## 5. Kabar resmi harian (F-E)

```
peristiwaKabar(kabar, dibuatTerakhir, kini):
  bila kabar.dibuat == dibuatTerakhir atau kini - kabar.dibuat > 30 jam -> []
  per kejadian baru == true: kab4 = kodeKab(kab_kode)       # "35|Pacitan" -> "3501" lewat daftar nama kab
                             bila kab4 null -> catat "nama kab tidak cocok"
  kelompok per kab4 -> {kab, jenis[] unik}
penerimaKabar(p, langganan): jenis_resmi & 4 dan kab_kode cocok; satu per endpoint per hari WIB
teks: "Laporan Harian BNPB: {n} kejadian baru di {kab} ({jenis, dipisah koma})"
```

## 6. Kartu gempa dan perkiraan guncangan (F-D, peramban)

```
kartuGempa(daftar, kabPengguna, peringatanKab):
  calon = daftar dengan sumber BMKG, waktu <= 24 jam,
          dan (m >= 5,0 atau peringatanKab berisi gempa itu untuk kabPengguna)
  ambil terbaru
perkiraanDiLokasi(M, g, titik):                              # M = GempaGuncangan.pasang(model)
  mmi = mmi lewat jalur yang meneruskan {lat, lon} pusat gempa (pola M.kecamatan),
        sehingga tebakJenis tidak melempar galat untuk M >= 7 di kedalaman 15-50 km
  bila galat atau mmi < 3 atau mmi > 8 -> "di luar rentang model"
  kalimat = KALIMAT_MMI[bulat(mmi)]
```

`KALIMAT_MMI` hanya memuat deskripsi skala MMI baku (III: dirasakan di dalam rumah seperti truk lewat; IV: dirasakan banyak orang di dalam rumah, jendela dan pintu bergetar; V: dirasakan hampir semua orang, benda kecil bergeser; VI: dirasakan semua orang, plester dinding bisa retak; VII: bangunan lemah rusak; VIII: bangunan biasa rusak sebagian). Tidak ada anjuran tindakan dari angka MMI.

## 7. Lapor Kegiatan (F-C)

- Mode `sesi.kegiatan = {}` dibuka oleh `KATA_KEGIATAN = /^(lapor )?kegiatan$/i` atau aksi web.
- Urutan isian tetap: `kg_arah`, `kg_kategori`, `kg_lokasi`, `kg_waktu`, `kg_uraian`, `kg_foto`, `kg_dihubungi`. Isian berikutnya = isian pertama yang masih kosong; tidak ada kelompok dampak.
- AI hanya mengurai: arah dan kategori ditebak dari cerita bila jelas (berkutipan), selain itu ditanyakan. Saringan luar topik memakai daftar kata kegiatan selama mode aktif, diturunkan dari nama 20 kategori.
- Nama orang di uraian disamarkan (`samarkan` untuk nomor, NIK, surel; `samarkanNama` untuk nama) sebelum disimpan, sebelum masuk transkrip, dan sebelum dikirim ke AI, termasuk ke penerjemah bila pelapor memakai bahasa selain Indonesia. **Batasan:** `samarkanNama` hanya menangkap nama sesudah sapaan atau kata "bernama" (huruf besar atau kecil); nama tanpa penanda itu, misalnya "Budi Santoso menebang", tidak tertangkap. Ini penyamaran sebagian, bukan penuh; laporan tetap hanya dibaca petugas.
- Nomor: `KG-` + tanggal WIB `DDMMYY` + urut harian, pola `lpNomorBerikut` pada tabel `lapor_kegiatan`.

## 8. Antrean dan anggaran kirim resmi

```
jalankanResmi(env, kini, sisaSubrequest):                    # invokasi CRON_GEMPA, sesudah Ews.prosesGempa
  bila pw_kendali.jeda -> lewat
  lahirkan peristiwa baru (gempa, tsunami, erupsi) yang jenisnya tidak dijeda; hitung penerima sekali -> kolom antre
  anggaran = min(20, sisaSubrequest - 5)
  untuk peristiwa belum selesai urut (tsunami, gempa, erupsi), lalu waktu:
     kirim antre[kursor : kursor + anggaran], lewati endpoint yang ada di pw_resmi_kirim
     catat hasil, majukan kursor, kurangi anggaran
```

- `sisaSubrequest` dihitung dari penghitung di pembungkus `fetch` invokasi itu (ditambah di PI-10); bila penghitung tidak tersedia, anggaran 10.
- F-E berjalan di cron utama menit 33 dengan fungsi yang sama tetapi hanya jenis `kabar`, anggaran 30.
