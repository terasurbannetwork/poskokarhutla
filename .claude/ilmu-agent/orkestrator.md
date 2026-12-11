# Ilmu orkestrator

> Sesi induk (Opus). Dibaca sebelum merakit agent: `node scripts/agents/ilmu.mjs baca orkestrator`.
> Pelajaran merakit ditambah lewat `node scripts/agents/ilmu.mjs kasus orkestrator "..."`.

## Peta berkas & tabel

- Armada: `scripts/agents/roster.json` → `npm run agents:build` → `.claude/agents/*.md`, `.claude/ilmu-agent/KATALOG.md`.
- Router, kebijakan model, peta modul: `AGENTS.md` §1, §1.3, §2.
- Gerbang armada: `npm run uji:agen` (`tests/agen/*.test.mjs`).

## Aturan & invarian

- Rakitan 1 pengerja + 1–3 pemeriksa; pemeriksa tidak pernah pengerja yang sama.
- Perubahan model/indeks risiko selalu diakhiri `validasi-model`.
- Subagent tidak commit/push/deploy; sesi induk yang commit, per path.

## Ranjau yang pernah meledak

- Checkout dipakai bersama beberapa sesi Claude (mis. sesi port PFVI menyunting `scripts/data/pfvi.py`
  dan `scripts/sebaran/pfvi_balik.py` saat armada dipasang 15 Okt 2026). Commit dengan path spesifik.
- Berkas `* 2.*` dari sinkronisasi iCloud/Finder ikut commit b6f645f (termasuk `.env 2` berisi kunci FIRMS),
  dihapus di 3b90271 dan kini ditolak `.gitignore`. Kuncinya masih ada di riwayat git: rotasi kunci FIRMS.

## Gerbang yang menghakimi

- `npm run uji:agen`, `npm run agents:check`, `npm run uji:warga`.

## Kasus

- 2026-10-15 · Armada 14 agent dipasang dari pola gemah-ripah; ilmu awal diisi oleh empat agent Sonnet paralel.
- 2026-10-21 · 2026-10-21 Halaman baru di public/bnpb/ tidak bisa dibuka langsung sebagai aset: worker menjawab 404 untuk /bnpb/*.html yang tak ada di BNPB_BERSIH (src/worker.js). Brief pengerja ruang-bnpb yang melarang src/** membuat halaman tak terjangkau; uji http.server statis meloloskannya. Halaman BNPB baru = rute di RUTE_BNPB (src/bnpb.js) + BNPB_BERSIH + tests/warga/bnpb.test.mjs + cakupan.json + tests/bnpb/layar.test.mjs, diuji lewat wrangler dev, bukan server statis.
- 2026-10-29 · Pemilik 29 Okt 2026: kalau datanya tidak diketahui, ambil dari data publik; kalau data publiknya tak ada, fiturnya tidak dibuat (jangan mengarang angka atau isian contoh).
- 2026-10-30 · hotspot72.json kolom hitung: 0 = deteksi ganda piksel yang sama di hari yang sama (harian.py), BUKAN penanda industri. Titik industri sudah dibuang pipeline sebelum hotspot72; daftar sumber panas tetap ada di public/data/titik_palsu.json (sumber_statis, lewati kawah). Kontrak kunjungan 30 Okt sempat salah dan mengecap hampir semua kompleks Kaltim sebagai dugaan.
- 2026-11-04 · 4 Nov 2026: deck BNPB dibangun dengan skill deck-bnpb (mesin lama) karena hook menunjuk ke sana; hasilnya sampul tanpa penyaji, tanpa daftar isi, tanpa pembatas seksi. Satu-satunya pembangun PPT pemilik = ~/.claude/skills/ppt-konsultan (bnpb/scripts/deck.py, akar bnpb/assets/proyek-*). Istilah: hotspot, bukan titik panas; sumber 'Diolah BNPB', bukan Pantau Bencana. Gerbang: tests/agen/gerbang-skill-deck.test.mjs.
- 2026-11-26 · Ruang Unit RU-000 (26 Nov 2026): P-5, P-9, P-12 disahkan sesuai bawaan karena pemilik menerima semua bawaan sementara 25 Nov ('gas semua bawaan'). P-5: rangkai uji:layar ke uji dan terbit.yml, tanpa uji:unit (RU-017). P-9: hak baca lewat P_UNIT_BACA di DT, HALAMAN_STAF tidak disentuh, tautan di grup staf peta situs. P-12: kutipan gerbang G-1 dari data/hukum/seed.sql (dilacak git). RU-019 dan RU-020 tidak lagi tertahan.
- 2026-11-27 · 27 Nov 2026: commit lewat GIT_INDEX_FILE sementara (read-tree HEAD lalu commit) yang lama atau diulang membalik commit sesi lain yang masuk di sela read-tree dan commit (K7 e2791f564 menghapus rapor_peringatan.py dari dab40da53, pre-push uji:layar gagal untuk semua sesi). Read-tree dan commit wajib dalam satu perintah cepat tanpa hook lambat; sesudah commit jalankan cek: tiap berkas di commit, baris tambahan commit sesi lain sebelumnya tidak boleh hilang.
- 2026-12-02 · Pemeriksa kepatuhan paket (pola skill spec-to-code-compliance, 2 Des 2026): sebelum tiket besar dinyatakan selesai, kirim pemeriksa bersih yang mengambil tiap klaim KEPUTUSAN/PRD/TIKET (larangan 'aman', kosong bukan nol, data pribadi tidak di public/) lalu mencari bukti berkas:baris dan memberi vonis COCOK, CELAH (klaim tanpa kode), atau MENYIMPANG (kode beda dari klaim), plus JALUR TAK TERDOKUMENTASI. Klaim tanpa bukti tidak boleh disimpulkan cocok; ragu = tandai, jangan tebak.
- 2026-12-02 · Paket skill luar (engineering-lifecycle.zip, 2 Des 2026) tidak dipasang: proses dan agent-nya menduplikasi roster dan §3.2/§3.7, agent-nya model inherit tanpa batas tool, impeccable mengunduh dan menjalankan biner tiap sesi tanpa izin. Yang diambil hanya teks, disaring ke ilmu security-reviewer, inp-reviewer, layar-peta, mekanik-mesin, plus agent akses-layar dan gerbang aria-ikon dan workflow-aman. Paket luar berikutnya: baca dulu, ambil teks ke ilmu, jangan pasang skrip.
- 2026-12-11 · 11 Des 2026, Dalops v2: pemilik minta ECRS untuk 'Dalops yang berantakan' tapi yang dimaksud panel kiri Pusdalops (77 butir), bukan layar Pantau Dalops. Rombakan layar peta tunggal ditolak ('yang pantau dalops gausah diubah2 lagi'), dan usulan menghapus v2 bikin pemilik marah ('perubahannya jadi dalops v2'). Pelajaran: sebelum merombak, tanya bagian layar mana yang dimaksud (tunjuk tangkapan layar); jangan pernah mengusulkan hapus hasil kerja yang pemilik minta, cukup tawarkan menyimpannya.
