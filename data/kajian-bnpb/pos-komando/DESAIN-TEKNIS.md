# DESAIN-TEKNIS: Pos Komando Digital

## Berkas

| Berkas | Isi | Pengerja |
| --- | --- | --- |
| `migrations/0193_pos_komando.sql` | tabel `po_*`, indeks, pemicu append-only; hanya `CREATE ... IF NOT EXISTS`. Nomor diambil saat PO-01 (terakhir yang ada 0192). | warga-api |
| `tests/warga/migrasi_beku.json` | sidik migrasi beku | warga-api |
| `src/po_konst.js` | katalog jabatan, seksi, jenis rapat, jenis butir, status, batas | warga-api |
| `src/po_hitung.js` | fungsi murni: periode, tumpang tindih, lewat tenggat, hitungan papan, kanonik, sidik, kunci tugas | warga-api |
| `src/hak.js` | bagian "Pos komando": `MATRIKS_PO`, `pelakuPoTulis`, `pelakuPoBaca`, `pelakuPoSahkan`, semua SQL `po_*` (gerbang `tests/agen/gerbang-d1.test.mjs` mewajibkan SQL di sini) | warga-api |
| `src/pos_komando.js` | rute, validasi, hak, digabung ke `RUTE_SIKLUS` | warga-api |
| `src/pos_komando_beku.js` | rakit, bekukan, segel, baca beku (pola `src/pb_dokumen.js`) | warga-api |
| `src/pos_komando_ingat.js` | langkah cron pengingat tenggat | warga-api |
| `src/siklus.js` | tambah `posko` ke `RE_HAL`; gabung rute (PO-10a) | warga-api |
| `src/hak.js` (`dlTindakTerkini`) | saring kunci berawalan `komando\|` dari daftar Dalops (pola `kaji\|`) | warga-api |
| `public/siklus/posko.js`, `posko.css`, `posko_rapat.js`, `posko_cetak.css` | layar | siklus |
| `public/siklus/kejadian.js` | pasang kartu "Pos komando" | siklus |
| `tests/warga/pos_komando*.test.mjs`, `tests/siklus/layar_pos_komando.test.mjs` | uji integrasi dan layar | warga-api, siklus |
| `scripts/agents/roster.json` dan peta modul | glob berkas baru supaya tiap berkas tepat satu pemilik | mekanik-mesin |

Tidak ada berkas di `public/data`, tidak ada folder baru di `public/` atau `scripts/`.

## Skema (0193), ringkas

```sql
po_posko     (id TEXT PK 16, kejadian_id TEXT NOT NULL REFERENCES sk_kejadian(id), tingkat CHECK IN ('pusat','provinsi','kabkota','lapangan'),
              prov TEXT, kab4 TEXT, nama TEXT CHECK length 3..120, status CHECK IN ('buka','tutup') DEFAULT 'buka',
              dibuka INT, ditutup INT, oleh TEXT <=40, dibuat INT, diubah INT)
po_penugasan (id INTEGER PK AUTOINCREMENT, posko_id REFERENCES po_posko, jabatan TEXT CHECK IN (katalog), orang_id TEXT NULL REFERENCES orang(id),
              unit_teks TEXT NULL <=120, mulai INT, oleh TEXT <=40, CHECK (orang_id IS NOT NULL OR unit_teks IS NOT NULL))   -- append-only
po_periode   (id TEXT PK 16, posko_id, nomor INT, mulai INT, akhir INT CHECK akhir > mulai, status CHECK IN ('draf','disahkan','ditutup'),
              sitrep_ref TEXT NULL <=40, dibuat INT, oleh TEXT, UNIQUE (posko_id, nomor))
po_rencana   (periode_id TEXT PK REFERENCES po_periode, sasaran <=1500, strategi <=1500, keselamatan <=1500, sumber_daya <=1500, diubah INT, oleh TEXT)
po_rapat     (id TEXT PK 16, posko_id, periode_id NULL, jenis CHECK IN ('pengarahan','koordinasi','perencanaan','evaluasi','lain'),
              judul <=120, jadwal INT, tempat <=120, status CHECK IN ('terjadwal','berlangsung','selesai','batal'), dibuat INT, oleh TEXT)
po_peserta   (rapat_id, orang_id NULL, unit_teks NULL, hadir INT NULL CHECK IN (0,1), CHECK (orang_id IS NOT NULL OR unit_teks IS NOT NULL))
po_notulen   (id INTEGER PK AUTOINCREMENT, rapat_id, jenis CHECK IN ('bahasan','keputusan','tugas','koreksi'), teks <=400, mengganti INT NULL,
              tugas_id TEXT NULL, oleh TEXT, waktu INT)                                                                    -- append-only
po_tugas     (id TEXT PK 16, posko_id, periode_id NULL, rapat_id NULL, seksi TEXT CHECK IN (katalog), judul <=160, tenggat INT,
              orang_id NULL, unit_teks NULL, kunci TEXT UNIQUE (dl_tindak), dibuat INT, oleh TEXT)
po_beku      (id INTEGER PK AUTOINCREMENT, jenis CHECK IN ('rop','notulen','struktur'), ref_id TEXT, versi INT, sidik TEXT 64 hex,
              kunci_r2 TEXT, dibuat INT, oleh TEXT, UNIQUE (jenis, ref_id, versi))                                        -- append-only
```

Pemicu: `po_penugasan`, `po_notulen`, `po_beku` menolak UPDATE dan DELETE. Indeks: `po_posko(kejadian_id)`, `po_periode(posko_id, mulai)`, `po_tugas(posko_id, tenggat)`, `po_tugas(orang_id)`, `po_rapat(posko_id, jadwal)`. Tanpa kolom `dummy`. Tanpa nama atau nomor. `oleh` memakai identitas yang muat 40 (batas `dl_tindak.oleh`).

## Rute (semua `private, no-store`; 503 berpesan migrasi bila tabel belum ada)

| Rute | Hak | Isi |
| --- | --- | --- |
| `GET /api/siklus/posko?kejadian=` | baca | daftar pos (ringkas) |
| `GET /api/siklus/posko/:id` | baca | papan: struktur, periode, rencana, rapat, tugas dengan status dari `dl_tindak`, hitungan |
| `POST /api/siklus/posko` | tulis | buka pos |
| `POST /api/siklus/posko/:id/tutup` | sahkan | tutup pos |
| `POST /api/siklus/posko/:id/jabatan` | tulis | pasang atau serah terima |
| `POST /api/siklus/posko/:id/periode` | tulis | buat periode |
| `PUT /api/siklus/posko/periode/:id/rencana` | tulis | isi ROP (hanya periode draf) |
| `POST /api/siklus/posko/periode/:id/sahkan` | sahkan | bekukan ROP, segel |
| `POST /api/siklus/posko/:id/rapat`, `.../rapat/:rid/status`, `.../rapat/:rid/peserta` | tulis | rapat |
| `POST /api/siklus/posko/rapat/:rid/notulen` | tulis | tambah butir; `.../bekukan` membekukan notulen |
| `POST /api/siklus/posko/:id/tugas` | tulis | tugas baru |
| `POST /api/siklus/posko/tugas/:tid/status` | tulis | status lewat `dlStmtTindak` dan `dlStmtTindakLog` |
| `GET /api/siklus/posko/tugas/:tid/riwayat` | baca | riwayat status |
| `GET /api/siklus/posko/beku/:id?fmt=json\|html` | baca | versi beku |
| `GET /api/instansi/siklus/posko/...` | BPBD | baca-saja pos wilayahnya (PO-13, Q14) |

Staf: `modOK` atau `stafPeran(["pusdalops","koordalops"])` plus `dalamWilayahStaf` untuk tulis; baca menambah `pimpinan`. `oleh` selalu dari sesi, tidak dari body. Fungsi tulis yang memakai `dlStmtTindak*` memeriksa hak sendiri (catatan KU di paket kaji ulang). Batas laju sesuai ALGORITMA 11. Halaman `/siklus/posko` tidak terbuka bagi sesi instansi (kuki berjalur); BPBD membaca lewat `/api/instansi/siklus/posko/*` dan tab di `/instansi` mengikuti `public/instansi_kaji_ulang.js`.

## Dipakai ulang, bukan disalin

| Yang dipakai | Dari |
| --- | --- |
| tulis sekali ke R2 dan sidik | pola `src/pb_dokumen.js` (`kunciBeku`, `onlyIf etagDoesNotMatch`) |
| `batchBersegel`, sampul | `src/segel.js`, `sampulPb` di `src/pb_dokumen.js` |
| status tugas | `dlStmtTindak`, `dlStmtTindakLog`, `dlTindakLaju` di `src/hak.js` |
| penyaring teks | `teks()` di `src/pusdalops_umum.js` (menolak nomor telepon dan surel) |
| `lajuOK`, `lambat`, `bersih` | `src/pb_isian.js` |
| antrean WA | `wa_antre` (migrasi 0095), gateway `src/lapangan_wa.js` |
| peran dan wilayah | `src/staf.js` (`stafPeran`, `dalamWilayahStaf`) |
| jejak objek | `sk_jejak` |
| kejadian | `sk_kejadian`, `src/siklus_kejadian.js` |

## Keputusan teknis (ADR ringkas)

| ADR | Isi |
| --- | --- |
| A1 | Tidak mengubah `pb_dokumen` karena CHECK jenis; `po_beku` terpisah dengan pola sama (D8). |
| A2 | Segel jenis `pb` dengan rujukan `po:<id>` karena `segel.jenis` ber-CHECK (D9). PO-08 memeriksa batas `rujukan` 120 dan `dasar` 120. |
| A3 | `RE_KUNCI` banjir (`src/dalops_tindak.js` baris 13) sudah menolak kunci `komando\|` dan tidak diubah. Yang diubah adalah penyaring `dlTindakTerkini` (`src/hak.js` baris 466, `kunci < 'kaji\|' OR kunci >= 'kaji}'`): kunci `komando\|` ikut disaring supaya tidak memakan LIMIT 2000 daftar Dalops. |
| A4 | Pengingat sebagai langkah di cron yang ada (batas lima jadwal akun Free); tidak menambah jadwal. |
| A5 | Tanpa unggah berkas; tanpa R2 selain beku. |
