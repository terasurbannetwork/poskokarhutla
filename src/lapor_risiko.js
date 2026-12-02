/* Risiko di Lokasi Saya, F-A Lapor Bencana pra-bencana (data/kajian-bnpb/lapor-prabencana, ALGORITMA 1, KEPUTUSAN D7-D12, tiket PI-02).
   Satu mesin per kemampuan (D2): desa dari src/lapor_wilayah.js (cari, pusat), kelas desa dari public/data/kelas_desa/<prov>.json,
   kelas IRBI dari public/bnpb/inarisk_hitung.js (diimpor, tidak disalin), gunung api: level dari D1 gunungapi_level (fungsi diinjeksi),
   koordinat kawah dan radius dari public/banjir/data/gunungapi_status.json, tindakan dari public/lapor/edukasi.json di belakang bendera PI_TINDAKAN (Q13).
   Privasi (D5): koordinat hanya dari badan POST, dipakai sekali di memori, tidak dicatat, tidak disimpan, tidak dikembalikan, tidak dibaca dari URL.
   Kelas kosong = "belum_terukur", tidak pernah rendah atau 0 (D3). Tanpa akses D1 langsung: level gunung api lewat deps.levelGunung. */
import * as IHmodul from "../public/bnpb/inarisk_hitung.js";

/* skrip klasik: Node (package type:module) memasang globalThis.InariskHitung; bundler yang membungkusnya sebagai CommonJS memberi module.exports lewat default */
const IH = () => globalThis.InariskHitung || IHmodul.default;

export const BAHAYA_DESA = ["BNJ", "BDG", "LSR", "GEL", "KHT", "KEK"];   // urutan kolom kelas_desa (berkas: "bahaya")
export const NAMA_BAHAYA = {BNJ: "Banjir", BDG: "Banjir bandang", LSR: "Tanah longsor", GEL: "Gelombang ekstrem dan abrasi", KHT: "Kebakaran hutan dan lahan", KEK: "Kekeringan"};
export const KOLOM_IRBI = ["gempabumi", "tsunami", "gunungapi"];
export const NAMA_IRBI = {gempabumi: "Gempa bumi", tsunami: "Tsunami", gunungapi: "Gunung api"};
export const TOPIK_EDUKASI = {BNJ: "banjir", BDG: "banjir", LSR: "longsor", GEL: "gelombang-pasang", KHT: "karhutla", KEK: "kekeringan"};
const KELAS = ["belum_terukur", "rendah", "sedang", "tinggi"], URUT = {tinggi: 0, sedang: 1, rendah: 2, belum_terukur: 3};
export const GUNUNG_KM = 50;          // D9
export const BASI_MENIT = 90;         // sama dengan BASI_MENIT di src/gunungapi.js (konstanta itu tidak diekspor); ALGORITMA 1
const NAMA_LEVEL = {1: "Normal", 2: "Waspada", 3: "Siaga", 4: "Awas"}, ROMAWI = {1: "I", 2: "II", 3: "III", 4: "IV"};
const KODE_DESA = /^\d{2}\.\d{2}\.\d{2}\.\d{4}$/;

export const kab4 = kode => String(kode || "").replace(/\./g, "").slice(0, 4);   // "11.06" -> "1106"
export const dalamKotak = (lat, lon) => Number.isFinite(lat) && Number.isFinite(lon) && Math.abs(lat) <= 12 && lon >= 94 && lon <= 142;   // kotak kasar Indonesia, pola pw_peringatan arah
export function haversineKm(a, b) {
  const r = Math.PI / 180, dLat = (b.lat - a.lat) * r, dLon = (b.lon - a.lon) * r;
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLon / 2) ** 2;
  return 2 * 6371 * Math.asin(Math.min(1, Math.sqrt(h)));
}
const angka = v => v.toLocaleString("id-ID", {maximumFractionDigits: 1});
const urutkan = (xs, urutKode) => xs.sort((a, b) => URUT[a.kelas] - URUT[b.kelas] || urutKode.indexOf(a.bahaya) - urutKode.indexOf(b.bahaya));

/* kelas satu digit kolom baseline: 1..3 -> rendah..tinggi; 0, kosong, atau digit lain -> belum terukur */
export function kelasDigit(baseline, i) {
  const d = Number(String(baseline ?? "")[i]);
  return Number.isInteger(d) && d >= 1 && d <= 3 ? KELAS[d] : "belum_terukur";
}

/* gunung api terdekat dalam 50 km. status: "ada" | "tidak_ada" | "tidak_terbaca". Level hanya dari D1 (levelGunung), koordinat dan radius dari aset. */
/* gunung terdekat dalam 50 km dari aset (tanpa level); undefined = aset tidak terbaca, null = tidak ada */
export function calonGunung(titik, statusAset) {
  const daftar = Array.isArray(statusAset?.gunung) ? statusAset.gunung.filter(g => Number.isFinite(g?.lat) && Number.isFinite(g?.lon) && g.nama) : null;
  if (!daftar || !titik) return undefined;
  return daftar.map(g => ({g, j: haversineKm(titik, g)})).filter(x => x.j <= GUNUNG_KM).sort((a, b) => a.j - b.j)[0] || null;
}
export function gunungTerdekat(titik, statusAset, level, kini, dariDesa) {
  const calon = calonGunung(titik, statusAset);
  if (calon === undefined) return {status: "tidak_terbaca", gunung: null, kalimat: "Status gunung api sedang tidak terbaca."};
  if (!calon) return {status: "tidak_ada", gunung: null, kalimat: `Tidak ada gunung api dalam ${GUNUNG_KM} km dari ${dariDesa ? "tengah desa ini" : "lokasi ini"}.`};
  const dibuat = level ? (typeof level.dibuat === "number" ? level.dibuat : Date.parse(level.dibuat)) : NaN;
  const basi = !level || (typeof level.basi === "boolean" ? level.basi : !Number.isFinite(dibuat) || kini - dibuat > BASI_MENIT * 60e3);
  const peta = new Map((level?.gunung || []).map(x => [String(x.nama).trim().toLowerCase(), Number(x.level)]));
  const lv = basi ? null : peta.get(String(calon.g.nama).trim().toLowerCase());
  const lvSah = Number.isInteger(lv) && lv >= 1 && lv <= 4 ? lv : null;
  const radiusKm = Number.isFinite(calon.g.radius_km) && calon.g.radius_km > 0 ? calon.g.radius_km : null;
  const jarakKm = Math.round(calon.j * 10) / 10, dari = dariDesa ? "dari tengah desa" : "dari lokasi ini";
  const gunung = {nama: calon.g.nama, level: lvSah, namaLevel: lvSah ? NAMA_LEVEL[lvSah] : null, jarakKm, radiusKm, dariDesa: !!dariDesa};
  if (!lvSah) return {status: "tidak_terbaca", gunung, kalimat: `Gunung ${calon.g.nama}, ${angka(jarakKm)} km ${dari}. Status gunung api sedang tidak terbaca.`};
  const rad = radiusKm ? `Radius rekomendasi ${angka(radiusKm)} km.` : "Radius rekomendasi belum tercantum.";
  return {status: "ada", gunung, kalimat: `Gunung ${calon.g.nama}, Level ${ROMAWI[lvSah]} (${NAMA_LEVEL[lvSah]}), ${angka(jarakKm)} km ${dari}. ${rad}`};
}

/* Fungsi murni (ALGORITMA 1). masukan: {wilayah: hasil cari() atau pusat().wilayah, titik: {lat, lon} untuk jarak, dariDesa: bool, pusat: {lat, lon} pusat desa}.
   data: {kelasProv, irbi, statusGunung, level, edukasi, tindakan: bool, kini}. Semua data boleh null: bagiannya jadi belum terukur atau tidak terbaca. */
export function risikoTitik(masukan, data = {}) {
  const w = masukan?.wilayah;
  if (!w?.kode) return {galat: "di_luar_wilayah"};
  const k4 = kab4(w.kabKode), baris = (data.kelasProv?.kab?.[k4] || []).find(r => r[0] === w.kode) || null;
  const desaBahaya = urutkan(BAHAYA_DESA.map((b, i) => ({bahaya: b, nama: NAMA_BAHAYA[b], kelas: baris ? kelasDigit(baris[3], i) : "belum_terukur"})), BAHAYA_DESA);
  const H = IH(), irbi = data.irbi, tahun = Array.isArray(irbi?.tahun) && irbi.tahun.length ? Math.max(...irbi.tahun) : null;
  const kabRisiko = urutkan(KOLOM_IRBI.map(kolom => {
    const skor = irbi && tahun ? H.skor(irbi, k4, tahun, kolom) : null, kl = skor === null ? null : H.kelas(skor, kolom, tahun);
    return {bahaya: kolom, nama: NAMA_IRBI[kolom], kelas: kl ? kl.toLowerCase() : "belum_terukur"};
  }), KOLOM_IRBI);
  const gunungapi = gunungTerdekat(masukan.titik, data.statusGunung, data.level, data.kini ?? Date.now(), masukan.dariDesa);
  const tindakan = [];
  if (data.tindakan && Array.isArray(data.edukasi?.topik)) {
    const perTopik = new Map();
    for (const d of desaBahaya) {
      if (d.kelas !== "tinggi" && d.kelas !== "sedang") continue;
      const id = TOPIK_EDUKASI[d.bahaya], t = data.edukasi.topik.find(x => x.id === id);
      const butir = Array.isArray(t?.sebelum) ? t.sebelum.filter(s => typeof s === "string" && s.trim()) : [];
      const sumber = Array.isArray(t?.sumber) ? t.sumber.filter(s => s?.judul).map(s => ({lembaga: s.lembaga || "", judul: s.judul, url: s.url || ""})) : [];
      if (!butir.length || !sumber.length) continue;   // tanpa butir bersumber tidak ada tindakan; tidak ada kalimat pengganti
      const x = perTopik.get(id) || {topik: id, judul: t.judul || "", bahaya: [], butir, sumber};
      x.bahaya.push(d.bahaya); perTopik.set(id, x);
    }
    tindakan.push(...perTopik.values());
  }
  return {
    // pusat desa (data publik batas desa), bukan titik GPS; bentuk desa ini disimpan layar di localStorage lapor-risiko-desa (dibaca kartu gempa)
    desa: {kode: w.kode, nama: w.desa, kec: w.kec, kab: w.kab, kabKode: w.kabKode, kab4: k4, provKode: w.provKode, prov: w.prov,
      lat: Number.isFinite(masukan.pusat?.lat) ? masukan.pusat.lat : null, lon: Number.isFinite(masukan.pusat?.lon) ? masukan.pusat.lon : null},
    tepat: masukan.dariDesa ? true : !!w.tepat, dari: masukan.dariDesa ? "desa" : "lokasi",
    desaAdaData: !!baris, desaBahaya, kabRisiko, irbiTahun: tahun, gunungapi, tindakan,
    tanggal_data: {kelas_desa: data.kelasProv?.dibuat ?? null, irbi: irbi?.dibuat ?? null, gunungapi: data.level?.dibuat ?? null},
  };
}

/* I/O: muat data lalu hitung. deps: {muat(path) -> Promise<json>, wilayah: cari (dengan .pusat), levelGunung?: (nama) -> Promise<{dibuat, gunung:[{nama, level}]}>, tindakan: bool}.
   Kembali [kode, isi]. Tembolok per isolat dipegang pemanggil (muatTembolok). */
export async function hitungRisiko(deps, badan, kini = Date.now()) {
  let w = null, titik = null, dariDesa = false, pusat = null;
  if (typeof badan?.desa === "string") {
    if (!KODE_DESA.test(badan.desa)) return [400, {galat: "kode_desa_tidak_sah", pesan: "Kode desa tidak sah."}];
    const p = await deps.wilayah.pusat(badan.desa).catch(() => null);
    if (!p) return [404, {galat: "di_luar_wilayah", pesan: "Desa ini tidak ada di data wilayah kami."}];
    w = p.wilayah; titik = {lat: p.lat, lon: p.lon}; dariDesa = true; pusat = {lat: p.lat, lon: p.lon};
  } else if (badan && badan.lat != null && badan.lon != null) {
    const lat = Number(badan.lat), lon = Number(badan.lon);
    if (!Number.isFinite(lat) || !Number.isFinite(lon)) return [400, {galat: "koordinat_tidak_sah", pesan: "Koordinat tidak sah."}];
    if (!dalamKotak(lat, lon)) return [404, {galat: "di_luar_wilayah", pesan: "Lokasi ini di luar wilayah Indonesia yang kami petakan."}];
    w = await deps.wilayah(lat, lon).catch(() => null);
    if (!w) return [404, {galat: "di_luar_wilayah", pesan: "Lokasi ini di luar wilayah Indonesia yang kami petakan."}];
    titik = {lat, lon};
    const p = await deps.wilayah.pusat(w.kode).catch(() => null); if (p) pusat = {lat: p.lat, lon: p.lon};
  } else return [400, {galat: "badan_tidak_sah", pesan: "Kirim lokasi atau kode desa."}];
  const lunak = f => f.catch(() => null);   // berkas hilang = bagian itu belum terukur, bukan galat
  const [kelasProv, irbi, statusGunung, edukasi] = await Promise.all([
    lunak(deps.muat(`/data/kelas_desa/${w.provKode}.json`)), lunak(deps.muat("/data/inarisk/irbi.json")), lunak(deps.muat("/banjir/data/gunungapi_status.json")),
    deps.tindakan ? lunak(deps.muat("/lapor/edukasi.json")) : null]);
  /* level hanya untuk satu gunung terdekat (baca D1 lewat kunci utama nama, tanpa pindai tabel; gerbang d1-pindai) */
  const calon = calonGunung(titik, statusGunung);
  const level = calon && deps.levelGunung ? await lunak(Promise.resolve().then(() => deps.levelGunung(calon.g.nama))) : null;
  const r = risikoTitik({wilayah: w, titik, dariDesa, pusat}, {kelasProv, irbi, statusGunung, level, edukasi, tindakan: !!deps.tindakan, kini});
  titik = null;
  return r.galat ? [404, {galat: r.galat}] : [200, r];
}

/* tembolok per isolat: kelas desa dan IRBI 1 jam, gunung api dan edukasi 10 menit (DESAIN-TEKNIS "Data yang dibaca Worker") */
export function muatTembolok(muat, jamFn = () => Date.now()) {
  const simpan = new Map();
  const umur = p => (/^\/data\/(kelas_desa|inarisk)\//.test(p) ? 3600e3 : 600e3);
  return async p => {
    const c = simpan.get(p), t = jamFn();
    if (c && t - c.t < umur(p)) return c.d;
    const d = await muat(p);
    simpan.set(p, {t, d}); return d;
  };
}

/* pencarian desa: teks 2-60 karakter, hanya baris tingkat desa dari wilayah.cariNama, paling banyak 10. Kembali [kode, isi]. */
export async function cariDesa(wilayah, teks) {
  const q = String(teks ?? "").trim();
  if (q.length < 2 || q.length > 60) return [400, {galat: "cari_tidak_sah", pesan: "Ketik 2 sampai 60 huruf."}];
  const h = await wilayah.cariNama(q, "").catch(() => null);
  if (!h) return [503, {galat: "cari_gagal", pesan: "Pencarian belum bisa dimuat."}];
  return [200, {hasil: h.filter(x => x.tingkat === "desa").slice(0, 10).map(x => ({kode: x.kode, desa: x.desa, kec: x.kec, kab: x.kab}))}];
}

const JAM = 3600e3;
const json = (kode, isi) => new Response(JSON.stringify(isi), {status: kode, headers: {"content-type": "application/json; charset=utf-8", "cache-control": "no-store"}});
async function bacaBadan(req) { try { const t = await req.text(); if (t.length > 2000) return null; const o = JSON.parse(t || "null"); return o && typeof o === "object" && !Array.isArray(o) ? o : null; } catch { return null; } }

/* Rute POST /api/lapor/risiko: badan {lat, lon} atau {desa} -> risiko; badan {cari} -> {hasil: [{kode, desa, kec, kab}]}. deps: {muat: env -> (path -> Promise<json>), wilayah: env -> cari, levelGunung?: env -> Promise<{dibuat, gunung}>,
   laju: (env, req, aksi, batas, kini) -> Response|null (lajuIP src/bnpb.js, wajib), tindakan?: env -> bool (bawaan env.PI_TINDAKAN === "1")}.
   Tidak ada console.* di jalur ini: badan permintaan tidak pernah tercatat. */
export function buatRuteRisiko(deps) {
  /* laju wajib disuntikkan pemanggil (src/lapor_ai.js memberi lajuIP src/bnpb.js). Berkas ini tidak mengimpor bnpb.js, baik statis (lingkaran impor
     di mesin lokal) maupun import() dinamis (bundel Worker gagal mulai: "Top-level await in module is unsettled", terbit 2 Des 2026). */
  if (typeof deps.laju !== "function") throw new Error("buatRuteRisiko: deps.laju wajib (lajuIP)");
  const laju = deps.laju, tindakanNyala = deps.tindakan || (env => env?.PI_TINDAKAN === "1");
  let envKini = null;
  const tembolok = muatTembolok(p => deps.muat(envKini)(p));   // satu tembolok per isolat; pemuat aset diambil dari env permintaan saat tembolok kosong
  const muatDari = env => p => { envKini = env; return tembolok(p); };
  async function risiko(env, req, kini) {
    if (req.headers.get("x-pb") !== "1") return json(403, {galat: "kiriman wajib membawa header x-pb: 1"});
    const b = await bacaBadan(req);
    if (b && typeof b.cari === "string") {   // pencarian desa untuk kartu ini (M2): mesin cariNama yang sama dengan /api/lapor/cari, tanpa nomor WA, laju sendiri
      const lj = await laju(env, req, "lapor.risiko.cari", [[JAM, 120]], kini); if (lj) return lj;
      return json(...await cariDesa(deps.wilayah(env), b.cari));
    }
    const lj = await laju(env, req, "lapor.risiko", [[JAM, 60]], kini); if (lj) return lj;
    if (!b) return json(400, {galat: "badan_tidak_sah", pesan: "Isi permintaan tidak terbaca."});
    const badan = typeof b.desa === "string" ? {desa: b.desa.slice(0, 20)} : {lat: b.lat, lon: b.lon};   // hanya badan; parameter URL tidak dibaca
    const [kode, isi] = await hitungRisiko({muat: muatDari(env), wilayah: deps.wilayah(env), levelGunung: deps.levelGunung ? nama => deps.levelGunung(env, nama) : null, tindakan: !!tindakanNyala(env)}, badan, kini);
    return json(kode, isi);
  }
  return {"POST /api/lapor/risiko": (env, req) => risiko(env, req, Date.now())};
}
