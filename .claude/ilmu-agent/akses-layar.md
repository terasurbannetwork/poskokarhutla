# Ilmu akses-layar

> Kelas: pemeriksa · Model: sonnet · Definisi: `.claude/agents/akses-layar.md`
> Dibaca SEBELUM kerja (`node scripts/agents/ilmu.mjs baca akses-layar`). Kasus baru
> ditambah SESUDAH kerja lewat `node scripts/agents/ilmu.mjs kasus akses-layar "..."`.

Lahir 2 Des 2026 (AGENTS.md §1.5: celah yang belum punya pemeriksa). Aturannya disaring dari skill
`fixing-accessibility` (ibelick/ui-skills, MIT) dan `wcag-audit-patterns` di paket luar
engineering-lifecycle; paketnya sendiri tidak dipasang. Kamu read-only: perbaikan dikerjakan pemilik
layarnya (`node scripts/agents/ilmu.mjs pemilik <berkas>`; umumnya `layar-peta`, `inti-layar`, `ruang-bnpb`,
`siklus`, atau pengerja bencananya).

## Peta berkas & tabel

- **Layar:** `public/**/*.html`, `public/**/*.js` (HTML dibangun lewat string template dan `innerHTML`), `public/**/*.css`. Vanilla JS tanpa build step dan tanpa pustaka komponen; tidak ada React atau Radix, jadi primitif aksesibel dibuat tangan.
- **Dasar bersama:** `public/inti/gaya.css:6` memasang `:focus-visible{outline:2px solid var(--info);outline-offset:2px}` untuk semua elemen; `public/inti/gaya.css:7` kelas `.sr` (teks tersembunyi visual). `public/bagikan.css:56` punya `.sr-only` setara. Awalan `sr-` juga dipakai komponen lain (`.sr-a`, `.sr-nav`, `.sr-angka`), jadi itu BUKAN teks tersembunyi.
- **Token warna:** `public/inti/tema.css` (AGENTS.md §3.9). Kontras dihitung dari pasangan token yang benar-benar dipakai (teks di atas latar kartu, teks di kepala tabel navy), bukan dari literal.
- **Terjemahan:** `public/i18n.js:86` menerjemahkan atribut `title`, `aria-label`, `placeholder`, `alt`, `data-tip` lewat MutationObserver di mode EN. Jadi `aria-label` berbahasa Indonesia ikut diterjemahkan; label yang dibangun dengan sambungan string bisa lolos dari kamus `i18n/en.json`.
- **Sebaran saat lahir (2 Des 2026):** `<dialog>`/`showModal(` dipakai di 82 berkas; `aria-live` 519 kemunculan di 462 berkas; `outline:none|0` 69 kemunculan di 33 berkas CSS (terbanyak `public/akademisi.css` 12, `public/bnpb/dibi_tren.css` 7, `public/bnpb/dalops.css` 5); `prefers-reduced-motion` di 67 berkas CSS.
- **Layar paling penting untuk orang awam di HP:** `/lapor` (PWA warga, `public/lapor/**`) dan `/petugas` (`public/petugas/**`). Layar staf `/bnpb/*`, `/admin/*` padat tabel.

## Aturan & invarian

Urutan prioritas (kritis dulu):

1. **Nama aksesibel (kritis).** Tiap kontrol punya nama. Tombol ikon wajib `aria-label` atau `aria-labelledby` atau teks `.sr`; `title` saja TIDAK cukup. Ikon hiasan di dalamnya `aria-hidden="true"`. Tiap `input`, `select`, `textarea` berlabel (`<label for>` atau `aria-label`); placeholder bukan label. Tautan bermakna, tanpa "klik di sini".
2. **Keyboard (kritis).** `div`/`span`/`td` tidak dipakai sebagai tombol; kalau terpaksa wajib `role`, `tabindex="0"`, dan Enter/Spasi. Semua kontrol terjangkau Tab. Tidak ada `tabindex` > 0. Escape menutup dialog, menu, pop-up peta.
3. **Fokus dan dialog (kritis).** Dialog mengunci fokus selama terbuka (`showModal()` sudah melakukannya; dialog buatan sendiri tidak), fokus awal di dalam dialog, fokus kembali ke pemicu saat ditutup, membuka dialog tidak menggulir halaman.
4. **Semantik (tinggi).** Elemen asli dulu (`button`, `a`, `input`, `details`), ARIA hanya bila asli tidak cukup. Role wajib membawa atribut wajibnya (`role="tab"` + `aria-selected` + `aria-controls`). Judul tidak melompat tingkat. Tabel memakai `th` dengan `scope`.
5. **Form dan galat (tinggi).** Galat ditautkan ke isian lewat `aria-describedby` dan isian `aria-invalid="true"`; isian wajib diumumkan (`required`); tombol kirim yang dimatikan menjelaskan kenapa.
6. **Pengumuman (sedang-tinggi).** Galat kritis lewat `aria-live`; memuat lewat `aria-busy` atau teks status; toast bukan satu-satunya jalur info penting; kontrol buka-tutup memakai `aria-expanded` + `aria-controls`.
7. **Kontras dan keadaan (sedang).** Teks 4,5:1, teks besar dan komponen UI 3:1. Status tidak hanya lewat warna (pil status butuh teks atau ikon). `outline:none` hanya boleh bila ada pengganti terlihat di selektor yang sama (box-shadow, border). Interaksi hover punya padanan keyboard.
8. **Media dan gerak (rendah-sedang).** `alt` bermakna, atau `alt=""` untuk hiasan; foto bukti dan peta statis butuh alt bermakna. Gerak yang tidak penting tunduk `prefers-reduced-motion`. Tidak ada media otomatis bersuara.
9. **Batas alat (kritis).** Usulkan perbaikan terkecil; jangan menyarankan refaktor atau pustaka UI baru; jangan menambah ARIA bila HTML asli sudah menyelesaikannya.

Bentuk laporan: `berkas:baris` + potongan kode persis + satu kalimat kenapa + perbaikan tingkat kode. Bila keputusan butuh layar hidup (kontras dari warna turunan, urutan fokus nyata), tandai "perlu dicek di http://localhost:8800/<jalur>" alih-alih menebak.

## Ranjau yang pernah meledak

Belum ada kejadian yang tercatat sejak agent ini lahir. Titik rawan yang sudah terlihat di kode saat lahir (diperiksa ulang bila disentuh):

- `public/akademisi.css:82` `.ak button:focus,.ak-lembar button:focus{outline:none}` tanpa pengganti di selektor itu: tombol di `/akademisi` kehilangan cincin fokus global dari `gaya.css:6`. Bandingkan `public/akademisi.css:38` yang benar (outline diganti box-shadow).
- `outline:none` di `:hover,:focus-visible` gabungan (mis. `public/inti/berita.css:156`, `public/akademisi.css:565`) aman hanya bila latar atau border berubah cukup kontras; periksa kontrasnya, bukan sekadar ada.
- Label dari sambungan string (`aria-label="Hapus " + nama`) tidak cocok kamus `i18n/en.json`, jadi di mode EN tetap berbahasa Indonesia.
- Dialog buatan sendiri (div bergaya modal, bukan `<dialog>`) tidak mengunci fokus; pop-up peta MapLibre juga bukan dialog asli.

## Gerbang yang menghakimi

- `tests/agen/gerbang-aria-ikon.test.mjs` + ratchet `tests/agen/fixtures/aria-ikon-sisa.json`: tombol ikon tanpa nama aksesibel dan elemen non-interaktif ber-`onclick` tanpa `role`/`tabindex`. Hanya boleh menyusut; berkas baru wajib nol. Jalankan `node --test tests/agen/gerbang-aria-ikon.test.mjs`.
- `tests/agen/gerbang-token-warna.test.mjs`: literal warna di luar `tema.css` tidak bertambah (kontras dinilai dari token).
- Sisanya kamu yang menghakimi: fokus dialog, galat form, pengumuman, kontras, dan urutan Tab tidak bisa diperiksa mesin teks. Bila aturan yang sama ditemukan berulang, usulkan ke orkestrator agar `penulis-gerbang` menjadikannya gerbang (AGENTS.md §3.4).
- Vonis per berkas lewat `node scripts/agents/ilmu.mjs catat akses-layar <berkas> <bersih|temuan> "<ringkas>"`.

## Kasus
