/* Hak meja Lapor Bencana per akun (KEPUTUSAN-LAPOR-AI K63, D94-D98). Fungsi murni: dipakai server lokal sekarang dan rute Worker /api/lapor/meja* nanti.
   BNPB (admin, staf Q12) melihat semua. BPBD masuk dengan akun lembaga pemda yang sudah ada (Ruang Instansi jenis pemkab, pemkot, pemprov,
   termasuk anggota undangan /masuk): tingkat kab melihat kab/kota itu, tingkat provinsi semua kab/kota di provinsinya. Wilayah dibaca dari
   kode wilayah laporan (hasil GPS atau desa terpilih), bukan dari isian pelapor. */

export const JENIS_LEMBAGA_BPBD = new Set(["pemkab", "pemkot", "pemprov"]);   // Q53: semua anggota akun pemda; Q54: polres, kodim belum

/* nama kab/kota baku untuk dicocokkan: instansi_akun.kab menyimpan nama ("Bogor", "Kota Bogor", "Kota Administrasi Jakarta Timur"),
   data wilayah laporan memakai pola yang sama; "Kabupaten" dibuang, "Kota Administrasi" disamakan dengan "Kota" ("Bogor" lawan "Kota Bogor" tetap beda). */
/* Perluasan KEPUTUSAN-CAKUPAN ALGORITMA 2.1 (CW-01): "Administrasi " di depan nama dibuang (Kepulauan Seribu: akun "Administrasi Kepulauan Seribu" lawan logbook
   "Kepulauan Seribu"), lalu alias salah ketik dan nama lama dipetakan ke nama di public/geo/kabupaten. ALIAS_KAB adalah cermin ALIAS_KAB di
   scripts/data/logbook_bersih.py (sekitar baris 40, dalam bentuk baku: huruf kecil, tanpa "Kab."); daftar itu hanya ada di Python, jadi salinannya ditulis di sini.
   Bila daftar Python bertambah, tambahkan di sini juga. */
const ALIAS_KAB = {"lima puluh": "lima puluh kota", "limapuluh": "lima puluh kota", "maluku tenggara barat": "kepulauan tanimbar", "bireun": "bireuen",
  "kutai kertanegara": "kutai kartanegara", "mamuju utara": "pasangkayu", "siau tagulandang biaro": "kepulauan siau tagulandang biaro", "sangihe": "kepulauan sangihe",
  "grobongan": "grobogan", "toba samosir": "toba", "kota makasar": "kota makassar", "purwerejo": "purworejo", "puworejo": "purworejo"};
export const bakuKab = t => {
  const b = String(t || "").toLowerCase().replace(/\s+/g, " ").trim().replace(/^kota administrasi\s+/, "kota ").replace(/^(kabupaten\s+|kab\.\s*)/, "").replace(/^administrasi\s+/, "").trim();
  return Object.hasOwn(ALIAS_KAB, b) ? ALIAS_KAB[b] : b;
};

/* akun: {bnpb: true} untuk sesi admin/staf, atau akun lembaga {jenis, tingkat, prov, kab (kode "31.75" atau nama dari instansi_akun.kab), wilayah, nama anggota}.
   Hasil null = tidak berhak membuka meja. */
export function cakupanMeja(akun) {
  if (!akun) return null;
  if (akun.bnpb) return {jenis: "bnpb", label: "BNPB", pelaku: akun.nama || "Admin BNPB"};
  if (!JENIS_LEMBAGA_BPBD.has(akun.jenis) || akun.status && akun.status !== "aktif") return null;
  const prov = String(akun.prov || "").slice(0, 2);
  if (!/^\d{2}$/.test(prov)) return null;
  if (akun.tingkat === "prov") return {jenis: "bpbd", tingkat: "prov", prov, kab: null, label: `BPBD ${akun.wilayah || `Provinsi ${prov}`}`, pelaku: `BPBD ${akun.wilayah || `Provinsi ${prov}`}${akun.nama ? `, ${akun.nama}` : ""}`};
  const kab = String(akun.kab || ""), kode = /^\d{2}\.\d{2}$/.test(kab) ? kab : null;
  if (kode ? !kode.startsWith(prov) : !bakuKab(kab)) return null;
  // label dari nama kab, bukan instansi_akun.wilayah ("Pemerintah Kabupaten Bogor" bukan nama BPBD)
  const nama = kode ? (akun.wilayah || kode) : /^kota /i.test(kab) ? kab.replace(/^kota administrasi /i, "Kota ") : `Kabupaten ${kab.replace(/^(kabupaten|kab\.)\s+/i, "")}`;
  return {jenis: "bpbd", tingkat: "kab", prov, kab: kode, kabNama: kode ? null : bakuKab(kab), label: `BPBD ${nama}`, pelaku: `BPBD ${nama}${akun.nama ? `, ${akun.nama}` : ""}`};
}

/* wilayah laporan: {provKode, kabKode} dari isian lokasi. Laporan tanpa wilayah hanya untuk BNPB. */
export function dalamWilayah(c, w) {
  if (!c) return false;
  if (c.jenis === "bnpb") return true;
  if (!w?.provKode) return false;
  if (c.tingkat === "prov") return w.provKode === c.prov;
  return c.kab ? w.kabKode === c.kab : w.provKode === c.prov && bakuKab(w.kab) === c.kabNama;
}

/* Lapor Kegiatan (lapor-prabencana KEAMANAN-PRIVASI, matriks hak): BNPB melihat semua; BPBD hanya laporan kegiatan yang sudah diteruskan BNPB ke wilayahnya.
   Aturan wilayah tetap dalamWilayah di atas (tidak disalin); w = wilayah laporan kegiatan {provKode, kabKode, kab}. */
export const TERUSAN_KG = new Set(["diteruskan", "ditindaklanjuti", "selesai"]);
/* pernahDiteruskan: laporan yang sudah diteruskan lalu ditandai tidak valid tetap terlihat BPBD wilayahnya (jejak keputusannya sendiri); yang ditolak BNPB sebelum diteruskan tidak */
export const lihatKegiatan = (c, w, status, pernahDiteruskan = false) => dalamWilayah(c, w) && (c?.jenis === "bnpb" || TERUSAN_KG.has(status) || (status === "tidak_valid" && !!pernahDiteruskan));

/* KEPUTUSAN-CAKUPAN D3: satu fungsi cakupan untuk semua layar BPBD (meja, Dalops, halaman peta); nama lain, bukan salinan */
export const cakupanBpbd = cakupanMeja;

/* KEPUTUSAN-CAKUPAN ALGORITMA 2 (dipakai CW-02, CW-03): satu nilai kab_kode baris Dalops, "PP|Nama Kab" atau "PP|(provinsi)", dalam cakupan c?
   Kembalian false (tolak), true (terima), atau "provinsi" (terima, baris tingkat provinsi untuk akun kab, Q2 bawaan; pemanggil memberi label).
   Akun kab berkode "PP.KK" (bukan keluaran buat massal) ditolak: tidak ada tebakan kode ke nama. */
export function dalamCakupanDalops(c, kabKode) {
  if (!c) return false;
  if (c.jenis === "bnpb") return true;
  const s = String(kabKode ?? ""), i = s.indexOf("|"); if (i < 0) return false;
  const p = s.slice(0, i), n = s.slice(i + 1);
  if (!/^\d{2}$/.test(p) || p !== c.prov) return false;
  if (c.tingkat === "prov") return true;
  if (c.tingkat !== "kab") return false;
  if (n === "(provinsi)") return "provinsi";
  if (c.kab || !c.kabNama) return false;
  return bakuKab(n) === c.kabNama;
}

/* aksi meja: lihat, balas, status, bukti, bukti-publik. BPBD tidak membuka kembali tiket Selesai atau Tidak valid (D96). */
const AKSI_BPBD = new Set(["lihat", "balas", "status", "bukti", "bukti-publik", "periksa", "tindakan", "ambil", "tarik", "tayang"]);   // tarik: halaman publik hari ini (lapor-kejadian LK-07, Q18 bawaan)   // ambil: PF-08, hanya profil BPBD (dicek di rute)   // periksa, tindakan: K69-K70
export function bolehAksi(c, aksi, dari = null, ke = null) {
  if (!c) return false;
  if (c.jenis === "bnpb") return true;
  if (!AKSI_BPBD.has(aksi)) return false;
  if (aksi === "status" && ["selesai", "tidak_valid"].includes(dari)) return false;
  if (aksi === "status" && ke === "diteruskan") return false;   // meneruskan hanya BNPB (D97), juga lewat jalur status
  return true;
}
/* daftar tujuan status yang ditawarkan ke akun ini */
export const pindahUntuk = (c, dari, semua) => (semua || []).filter(ke => bolehAksi(c, "status", dari, ke));

/* ---- PF-08 (profil-bpbd K12, ALGORITMA 13): label penangan dan waktu respons per BPBD. Fungsi murni. ---- */
export const labelAmbil = (nama, jabatan, labelBpbd) => `Ditangani: ${nama}, ${jabatan} ${labelBpbd}`;
/* persentil peringkat terdekat pada urutan naik (n >= 1): p90 = nilai ke ceil(0.9 n) */
export const persentil = (larik, p) => { const a = [...larik].sort((x, y) => x - y); return a.length ? a[Math.max(0, Math.ceil(p * a.length) - 1)] : null; };
export const RESPONS_MINIMAL = 5, RESPONS_HARI = 30;
/* laporan: [{kab (kunci BPBD), masuk, dilihat|null, ambil|null}] -> per BPBD. Kurang dari 5 laporan = tanpa median dan p90 (Q10). Selisih negatif dibuang dan dihitung. Menit bulat. */
export function hitungRespons(laporan) {
  const per = new Map();
  for (const l of laporan) { if (!per.has(l.kab)) per.set(l.kab, []); per.get(l.kab).push(l); }
  const menit = ms => Math.round(ms / 6e4);
  return [...per].map(([kab, ls]) => {
    const r = {kab, laporan: ls.length};
    if (ls.length < RESPONS_MINIMAL) return {...r, cukup: false, catatan: "belum cukup data"};
    let dibuang = 0; const d = [], h = [];
    for (const l of ls) {
      if (l.dilihat != null) { const x = l.dilihat - l.masuk; x < 0 ? dibuang++ : d.push(x); }
      if (l.ambil != null) { const x = l.ambil - l.masuk; x < 0 ? dibuang++ : h.push(x); }
    }
    return {...r, cukup: true, belum_dilihat: ls.filter(l => l.dilihat == null).length, belum_diambil: ls.filter(l => l.ambil == null).length, dibuang,
      dilihat: d.length ? {n: d.length, median: menit(persentil(d, 0.5)), p90: menit(persentil(d, 0.9))} : null, ditangani: h.length ? {n: h.length, median: menit(persentil(h, 0.5)), p90: menit(persentil(h, 0.9))} : null};
  });
}
