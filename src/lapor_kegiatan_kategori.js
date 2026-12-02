/* Cermin src/lapor_kegiatan_kategori.json (berkas beku kategori Lapor Kegiatan, lapor-prabencana D25, Q7) sebagai modul JS.
   Alasan: rute Worker diuji di Miniflare dengan aturan modul ESModule saja (tests/warga/_bnpb.mjs), jadi impor .json memutus semua uji Worker.
   Isi WAJIB sama persis dengan berkas JSON; dijaga tests/lapor/prabencana_kegiatan.test.mjs. Ubah JSON-nya, lalu salin ke sini. */
export default {
  "sumber": "BAWAAN SEMENTARA, menunggu daftar InaRISK (Q7)",
  "catatan": "KEPUTUSAN-PRABENCANA D25: kategori = 20 kategori Lapor Kegiatan resmi InaRISK (get-nama-kegiatan-posgagah) dengan arah naik atau turun, ditambah Lainnya. Daftar nama itu belum ada di repo (data/kajian-bnpb/inarisk dan cermin src/inarisk.js hanya memuat id kegiatan 20 dan 4, bukan nama kategorinya). Sampai daftar ditarik dan ditinjau pemilik (Q7), hanya Lainnya; pelapor menjelaskan kegiatannya di uraian. Jangan menambah nama kategori karangan di sini.",
  "arah": {
    "naik": "Menaikkan risiko",
    "turun": "Menurunkan risiko"
  },
  "kategori": [
    {"nama": "Lainnya", "arah": null}
  ]
};
