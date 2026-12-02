/* Penanda perhatian meja (LA-48; ALGORITMA A21, KEPUTUSAN D64, K47, Q34). Fungsi murni: tanpa DOM, tanpa jaringan.
   Urutan, bukan penyaring: laporan tanpa penanda tetap tampil. Bukan nilai kebenaran laporan dan bukan peringkat pelapor.
   Penanda dihitung dari kolom yang sudah ada di jawaban rute daftar (barisMeja, src/lapor_tampil.js). Penanda yang kolomnya belum dikirim
   Worker tidak menyala (tidak ditebak dari data lain): Foto sah butuh lencana foto, GPS butuh ketelitian lokasi. */
export const J_BELUM_DIBUKA = 6 * 3600e3;   // HIPOTESIS (Q34): 6 jam sebelum "lama belum dibuka" menyala; bobot sama (1) untuk semua penanda
const ada = n => Number.isFinite(n) && n > 0;
const jam = ms => Math.floor(ms / 3600e3);

/* tiap penanda: id, label, ikon (sprite meja.html), bobot, nyala(baris, kini) -> teks sebab atau null. sumber = kolom jawaban rute daftar; null = belum ada */
export const PENANDA_PERHATIAN = [
  {id: "korban", label: "Korban", ikon: "m-korban", bobot: 1, sumber: "dampak.meninggal, dampak.hilang",
    nyala: b => ada(b.dampak?.meninggal) || ada(b.dampak?.hilang) ? "Pelapor menyebut korban meninggal atau hilang." : null},
  {id: "foto_sah", label: "Foto sah", ikon: "m-foto", bobot: 1, sumber: null, nyala: () => null},   // kolom lencana foto belum ada di jawaban Worker
  {id: "gps", label: "GPS", ikon: "m-lokasi", bobot: 1, sumber: null, nyala: () => null},   // kolom ketelitian lokasi belum ada di jawaban Worker
  {id: "lama_belum_dibuka", label: "Lama belum dibuka", ikon: "m-lonceng", bobot: 1, sumber: "status, tanggap.dibuka, terkirim",
    nyala: (b, kini) => b.status === "baru" && b.tanggap?.dibuka == null && kini - b.terkirim > J_BELUM_DIBUKA
      ? `Belum dibuka petugas sejak ${jam(kini - b.terkirim)} jam lalu (batas ${jam(J_BELUM_DIBUKA)} jam, masih hipotesis).` : null},
  {id: "gugus_kuat", label: "Gugus kuat", ikon: "m-gugus", bobot: 1, sumber: "gugus.label",
    nyala: b => b.gugus?.label === "gugus kuat" ? "Satu gugus dengan laporan dari beberapa pelapor berbeda. Bukan verifikasi." : null},
  {id: "terverifikasi", label: "Terverifikasi", ikon: "m-centang", bobot: 1, sumber: "periksa",   // tingkat bpbd belum ada di jawaban Worker
    nyala: b => b.periksa === "valid" || b.periksa === "sebagian" ? `Pengecekan lapangan terakhir: ${b.periksa === "valid" ? "valid" : "sebagian benar"}.` : null},
  {id: "susulan", label: "Ada susulan", ikon: "m-ulang", bobot: 1, sumber: "adaSusulan",
    nyala: b => b.adaSusulan ? "Pelapor mengirim susulan sesudah laporan pertama." : null},
];

/* penanda yang menyala: [{id, label, ikon, sebab}] */
export const penanda = (baris, kini = Date.now()) => PENANDA_PERHATIAN.flatMap(p => { const sebab = p.nyala(baris, kini); return sebab ? [{id: p.id, label: p.label, ikon: p.ikon, sebab}] : []; });
export const skor = (baris, kini = Date.now()) => penanda(baris, kini).length;   // jumlah penanda, 0 sampai 7
/* urutan Perhatian: jumlah penanda menurun, lalu waktu terima menaik (tertua dulu) */
export const bandingPerhatian = kini => (a, b) => skor(b, kini) - skor(a, kini) || a.terkirim - b.terkirim;
