# DESAIN-TEKNIS: Lapor Bencana tahap pra-bencana

## Berkas

| Berkas | Baru atau ubah | Pemilik | Isi |
| --- | --- | --- | --- |
| `src/lapor_risiko.js` | baru | `warga-api` | Rute `POST /api/lapor/risiko`, fungsi murni `risikoTitik` |
| `src/pw_resmi.js` | baru | `warga-api` | Fungsi murni peristiwa dan penerima gempa, tsunami, erupsi, kabar harian; `pusatKec`; `jalankanResmi` |
| `src/pw_peringatan.js` | ubah | `warga-api` | Terima dan kembalikan `jenis_resmi` dan `prakiraan` pada `langganan`, `ubah`, `status`; isi `pw_langganan_resmi` |
| `src/pw_inti.js` | ubah | `warga-api` | `penerima` prakiraan melewati baris dengan `prakiraan = 0` |
| `src/push.js` | ubah kecil | `warga-api` | `kirimKe` menerima TTL opsional; bawaan 3 jam tetap |
| `src/worker.js` | ubah | `warga-api` | Panggil `jalankanResmi` di invokasi `CRON_GEMPA` sesudah `Ews.prosesGempa`; kabar harian di cron utama menit 33; penghitung subrequest |
| `src/lapor_mesin.js`, `src/lapor_spek.js` | ubah | `warga-api` | Mode `kegiatan`, isian `kg_*` |
| `src/lapor_ai.js` | ubah | `warga-api` | Simpan `lapor_kegiatan`, meja daftar dan rincian, aksi status dan teruskan untuk `KG-` |
| `src/hak.js` | ubah | `warga-api` | Hak meja kegiatan dan rute staf peringatan resmi |
| `src/lapor_kegiatan_kategori.json` | baru | `warga-api` | 20 kategori InaRISK yang dibekukan, dengan arah naik atau turun |
| `migrations/0196_pw_resmi.sql` | baru | `warga-api` | `pw_langganan_resmi`, `pw_resmi_peristiwa`, `pw_resmi_kirim`, `pw_resmi_jeda`, `pw_resmi_status` |
| `migrations/0197_lapor_kegiatan.sql` | baru | `warga-api` | `lapor_kegiatan` |
| `public/lapor/risiko.js` | baru | `layar-peta` | Kartu F-A |
| `public/lapor/gempa_kartu.js` | baru | `layar-peta` | Kartu F-D (memuat `public/gempa/guncangan.js` sebagai skrip klasik) |
| `public/lapor/peringatan.js` | ubah | `layar-peta` | Bagian Kabar resmi, pita jenis baru, pilihan "prakiraan" dimatikan |
| `public/lapor/index.html`, `lapor.js`, `lapor.css` | ubah | `layar-peta` | Slot kartu, kartu layanan Lapor kegiatan, aksi `kegiatan` |
| `public/lapor/meja.js` | ubah | `layar-peta` | Entri `kegiatan` di `JENIS`, saringan, rincian |
| `scripts/lapor/lokal.mjs` | ubah | `warga-api` | Tiruan lokal rute baru untuk tinjau di localhost:8800 |
| `tests/lapor/prabencana_*.test.mjs` | baru | `warga-api`, `layar-peta` | Uji murni dan rute |
| `tests/agen/gerbang-prabencana.test.mjs` | baru | `penulis-gerbang` | Gerbang larangan |

`public/gempa/guncangan.js`, `src/peringatan.js`, `src/ews.js`, `src/gunungapi.js`, dan `src/gempa.js` hanya dibaca atau diimpor, tidak diubah. `public/sw-lapor.js` sudah mengambil `tag` dari payload dan tidak diubah.

Nomor migrasi 0196 dan 0197 sesuai keadaan 2 Des 2026 (terakhir 0191); dipakai nomor kosong berikutnya bila sudah terpakai saat tiket dibangun.

## Skema D1

```sql
-- 0196_pw_resmi.sql (tanpa ALTER pada tabel lama)
CREATE TABLE IF NOT EXISTS pw_langganan_resmi (
  langganan_id TEXT PRIMARY KEY REFERENCES pw_langganan(id) ON DELETE CASCADE,
  jenis_resmi INTEGER NOT NULL DEFAULT 0 CHECK (jenis_resmi BETWEEN 0 AND 7),   -- 1 gempa+tsunami, 2 erupsi, 4 kabar harian
  prakiraan INTEGER NOT NULL DEFAULT 1 CHECK (prakiraan IN (0, 1)),
  lat REAL CHECK (lat IS NULL OR lat BETWEEN -11.5 AND 6.5),                     -- pusat kecamatan, bukan lokasi pengguna
  lon REAL CHECK (lon IS NULL OR lon BETWEEN 94 AND 142)
);
CREATE TABLE IF NOT EXISTS pw_resmi_peristiwa (
  id TEXT PRIMARY KEY CHECK (length(id) <= 160),       -- p:<kunci peringatan>, ga:<nama>:<level>:<waktu>, kabar:<dibuat>
  jenis TEXT NOT NULL CHECK (jenis IN ('gempa','tsunami','erupsi','kabar')),
  dibuat INTEGER NOT NULL,
  data TEXT NOT NULL,                                  -- JSON: judul, isi, url, tag, ttl
  antre TEXT NOT NULL DEFAULT '[]',                    -- JSON larik langganan_id urut prioritas, dihitung sekali
  kursor INTEGER NOT NULL DEFAULT 0,
  selesai INTEGER NOT NULL DEFAULT 0,
  ok INTEGER NOT NULL DEFAULT 0, gagal INTEGER NOT NULL DEFAULT 0, mati INTEGER NOT NULL DEFAULT 0,
  catatan TEXT
);
CREATE INDEX IF NOT EXISTS pwrp_belum ON pw_resmi_peristiwa(selesai, dibuat);
CREATE TABLE IF NOT EXISTS pw_resmi_kirim (
  perangkat TEXT NOT NULL,                             -- hash endpoint, pola pw_kirim_harian
  peristiwa TEXT NOT NULL,
  waktu INTEGER NOT NULL,
  PRIMARY KEY (perangkat, peristiwa)
);
CREATE TABLE IF NOT EXISTS pw_resmi_jeda (
  jenis TEXT PRIMARY KEY CHECK (jenis IN ('gempa','tsunami','erupsi','kabar')),
  oleh TEXT, sejak INTEGER
);
CREATE TABLE IF NOT EXISTS pw_resmi_status (
  kunci TEXT PRIMARY KEY CHECK (kunci IN ('peringatan_sejak','gunungapi_sejak','kabar_dibuat')),
  nilai TEXT NOT NULL
);
```

```sql
-- 0197_lapor_kegiatan.sql
CREATE TABLE IF NOT EXISTS lapor_kegiatan (
  id INTEGER PRIMARY KEY,
  nomor TEXT UNIQUE CHECK (nomor GLOB 'KG-[0-9][0-9][0-9][0-9][0-9][0-9]-[0-9]*'),
  sesi_id INTEGER,
  arah TEXT CHECK (arah IN ('naik','turun')),
  kategori TEXT CHECK (length(kategori) <= 60),
  desa_kode TEXT, kab_kode TEXT CHECK (kab_kode IS NULL OR kab_kode GLOB '[0-9][0-9][0-9][0-9]'),
  lat REAL, lon REAL,
  waktu TEXT, uraian TEXT CHECK (length(uraian) <= 4000),
  dihubungi TEXT, foto TEXT,                           -- JSON kunci R2 lapor/
  status TEXT NOT NULL DEFAULT 'baru'
    CHECK (status IN ('baru','dilihat','ditelaah','diteruskan','ditindaklanjuti','selesai','tidak_valid')),
  dibuat INTEGER NOT NULL, diubah INTEGER
);
CREATE INDEX IF NOT EXISTS lk_kab_dibuat ON lapor_kegiatan(kab_kode, dibuat);
```

Koordinat laporan kegiatan adalah lokasi kegiatan yang dilaporkan, disimpan seperti laporan kejadian; D5 berlaku untuk F-A.

## Rute

| Rute | Hak | Isi |
| --- | --- | --- |
| `POST /api/lapor/risiko` | publik, header `x-pb: 1`, `lajuIP` 60 per jam | badan `{lat, lon}` atau `{desa}`; jawaban `risikoTitik`; tanpa log badan |
| `POST /api/lapor/peringatan/langganan` dan `ubah` | publik (ada) | kolom tambahan `jenis_resmi` 0..7 dan `prakiraan` 0..1; bila `prakiraan` 0, `jenis` tetap diisi nilai lama atau 15 agar CHECK lama terpenuhi |
| `POST /api/lapor/peringatan/status` | publik (ada) | kembalikan `jenis_resmi` dan `prakiraan` |
| `GET /api/lapor/peringatan/resmi/ringkas` | staf | jumlah langganan per jenis per kab, 50 peristiwa terakhir dengan hasil kirim |
| `POST /api/lapor/peringatan/resmi/jeda` | staf | jeda atau lanjut per jenis |
| `POST /api/lapor/pesan` | ada | mode kegiatan di mesin |
| meja `/api/lapor/meja/*` | staf | daftar dan rincian ikut `KG-` |

## Data yang dibaca Worker

- `kelas_desa/<prov>.json`, `irbi.json`, `gunungapi_status.json`, `edukasi.json`, `kabar.json` diambil dari aset statis lewat `env.ASSETS.fetch` (pola yang sudah dipakai `pw_peringatan.js` untuk `prediksi.json` dan `periksaJenisBaru`), ditembolok di memori isolat: kelas desa dan IRBI 1 jam, gunung api dan kabar 10 menit.
- `InariskHitung.kelas` diimpor dari `public/bnpb/inarisk_hitung.js` (berkas itu sudah mengekspor `module.exports` untuk Node; PI-03 memeriksa apakah bundler Worker menerimanya, bila tidak dipindah ke modul bersama yang diimpor peramban dan Worker, tanpa salinan).
- Tabel D1 yang dibaca: `peringatan` (sejak kursor `peringatan_sejak`), `gunungapi_ubah` dan `gunungapi_level`.

## Cron

Tidak ada jadwal baru.

- Invokasi `CRON_GEMPA` (tiap menit): `perbaruiGempa` -> (menit kelipatan 30 + 7) `perbaruiGunungapi` -> `periksaPeringatan` -> `Ews.prosesGempa` -> **`jalankanResmi`** (gempa, tsunami, erupsi) dengan anggaran dari penghitung subrequest.
- Invokasi cron utama: menit 29 prakiraan (tidak berubah); **menit 33 kabar harian**; menit 17 bersih-bersih ditambah retensi tabel `pw_resmi_*`.
