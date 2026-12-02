/* Notifikasi resmi pra-bencana ke langganan peringatan warga (paket data/kajian-bnpb/lapor-prabencana, PI-09, PI-10; F-B gempa, tsunami, erupsi; F-E kabar harian).
   Satu mesin per kemampuan, tanpa salinan (D2): pemicu gempa dan tsunami = baris tabel `peringatan` yang ditulis src/peringatan.js (gempa bersumber BMKG,
   tsunami bersumber InaTEWS; Deteksi USGS tidak memicu, D15); penerima gempa = src/ews.js `nilaiGempa` di pusat kecamatan langganan (D16); kenaikan gunung api =
   src/gunungapi.js `kenaikanGunungapi` (D18); koordinat kawah dan radius = aset /banjir/data/gunungapi_status.json; kabar = aset /data/alun/kabar.json (D33-D35);
   pengirim = src/push.js `kirimKe` dengan TTL pendek (D22); langganan = pw_langganan + tabel samping pw_langganan_resmi (migrasi 0196). D1 hanya lewat src/hak.js.
   Status resmi diteruskan apa adanya dengan nama lembaganya (D4, Q1 bawaan: "Info Gempa BMKG", "Info PVMBG", "diteruskan Centurisk97"). Tidak ada kata yang
   menjanjikan keselamatan; GPS pengguna tidak pernah disimpan (lat dan lon langganan = pusat kecamatan).
   Bagian atas murni (diuji tests/lapor/prabencana_resmi.test.mjs tanpa jaringan); jalankanResmi di bawah memakai D1, aset, dan push. */
import {nilaiGempa, GEMPA_UMUR_MAKS} from "./ews.js";
import {kenaikanGunungapi} from "./gunungapi.js";
import {kirimKe, mati} from "./push.js";
import {buatWilayah} from "./lapor_wilayah.js";
import {JENIS_LABEL} from "../public/lapor/alun_kabar.js";
import * as H from "./hak.js";
import {idLangganan, tahanSampai, tglWib} from "./pw_inti.js";

const MENIT = 60e3, JAM = 3600e3;
export const BIT = {gempa: 1, tsunami: 1, erupsi: 2, kabar: 4};
export const TTL = {gempa: 900, tsunami: 900, erupsi: 3600, kabar: 6 * 3600};   // detik (D22)
export const TERLAMBAT = 30 * MENIT, KABAR_BASI = 30 * JAM, JANGKAU_GUNUNG_MIN = 15, MAKS_PER_MENIT = 20, MAKS_KABAR = 30, ISI_MAKS = 300;
/* sesudah ini kiriman yang belum selesai dihentikan (catatan "kedaluwarsa"): gempa memakai umur EWS (src/ews.js GEMPA_UMUR_MAKS, 2 jam); erupsi 24 jam; kabar 12 jam */
export const umurKirim = j => ({gempa: GEMPA_UMUR_MAKS, tsunami: GEMPA_UMUR_MAKS, erupsi: 24 * JAM, kabar: 12 * JAM})[j];   // fungsi, bukan konstanta: ews.js bisa belum selesai dievaluasi (impor melingkar worker.js)
export const ERUPSI_TERLAMBAT = 2 * JAM;   // kenaikan level yang baru terbaca lebih dari 2 jam sesudah dicatat (cron mati, migrasi baru) tidak dikirim
const LEVEL_GA = {1: ["I", "Normal"], 2: ["II", "Waspada"], 3: ["III", "Siaga"], 4: ["IV", "Awas"]};
const TERUS = " Diteruskan Centurisk97.";

/* potong pada batas kata, paling panjang n karakter termasuk elipsis (public/sw-lapor.js memotong isi di 300) */
export function potongKata(s, n = ISI_MAKS) {
  const t = String(s ?? "").replace(/\s+/g, " ").trim();
  if (t.length <= n) return t;
  const a = t.slice(0, n - 1), i = a.lastIndexOf(" ");
  return (i > n * 0.5 ? a.slice(0, i) : a).replace(/[\s,.;:]+$/, "") + "…";
}
const isiResmi = teks => potongKata(teks, ISI_MAKS - TERUS.length) + TERUS;
const hash = s => { let h = 5381; for (const c of String(s)) h = (h * 33 + c.charCodeAt(0)) >>> 0; return h.toString(36); };
const idAman = (awal, x) => { const id = awal + x; return id.length <= 160 ? id : `${awal}${x.slice(0, 140)}~${hash(x)}`; };
const sahTitik = (lat, lon) => Number.isFinite(lat) && Number.isFinite(lon) && lat >= -11.5 && lat <= 6.5 && lon >= 94 && lon <= 142;
const jarakKm = (a, b, c, d) => { const r = Math.PI / 180, x = Math.sin((c - a) * r / 2) ** 2 + Math.cos(a * r) * Math.cos(c * r) * Math.sin((d - b) * r / 2) ** 2; return 12742 * Math.asin(Math.sqrt(x)); };

/* ALGORITMA 2: pusat kecamatan = rata-rata pusat() semua desa berkode awalan kec_kode, lewat pencari desa (src/lapor_wilayah.js). Tanpa desa -> null. */
export async function pusatKec(wil, kec) {
  if (!/^\d{2}\.\d{2}\.\d{2}$/.test(String(kec || ""))) return null;
  const desa = (await wil.cariNama("", kec + ".")).filter(d => d.tingkat === "desa" && d.kode.startsWith(kec + "."));
  const titik = (await Promise.all(desa.map(d => wil.pusat(d.kode).catch(() => null)))).filter(p => p && sahTitik(p.lat, p.lon));
  if (!titik.length) return null;
  const lat = titik.reduce((s, p) => s + p.lat, 0) / titik.length, lon = titik.reduce((s, p) => s + p.lon, 0) / titik.length;
  return sahTitik(lat, lon) ? {lat: Math.round(lat * 1e4) / 1e4, lon: Math.round(lon * 1e4) / 1e4, n: titik.length} : null;
}

/* waktu gempa dari baris peringatan: src/peringatan.js menulis berlaku_hingga = waktu gempa + 12 jam (Siaga dan tsunami) atau + 6 jam (Waspada).
   Dibaca balik di sini supaya tabel gempa tidak perlu dibaca lagi; ubah bersama bila aturan berlaku di peringatan.js berubah. */
export const waktuGempa = r => r.berlaku_hingga - (r.jenis === "tsunami" || r.tingkat === "Siaga" ? 12 : 6) * JAM;
/* magnitudo dari judul ("Gempa M5,6") atau teks tsunami ("... M7,1."), tulisan src/peringatan.js */
export function magDari(r) {
  const m = /\bM(\d{1,2}(?:[,.]\d+)?)/.exec(`${r.judul || ""} ${r.teks || ""}`);
  return m ? Number(m[1].replace(",", ".")) : null;
}

/* ALGORITMA 3: satu baris peringatan -> peristiwa. Mengembalikan {id, jenis, dibuat, data, lewat?} (lewat = alasan tidak dikirim, tetap dicatat). */
export function peristiwaGempa(r, kini) {
  if (!["gempa", "tsunami"].includes(r.jenis) || r.sumber !== (r.jenis === "gempa" ? "BMKG" : "InaTEWS")) return null;   // Deteksi USGS dan sumber lain: tidak memicu (D15)
  const t = waktuGempa(r), m = magDari(r), id = idAman("p:", r.kunci);
  const judul = r.jenis === "tsunami" ? "Info Tsunami BMKG" : potongKata(`Info Gempa BMKG: ${r.judul}`, 120);
  const data = {judul, isi: isiResmi(r.teks || r.judul), url: `/lapor/?dari=gempa&id=${encodeURIComponent(r.kunci.slice(0, 120))}`, tag: `rg-${hash(r.kunci)}`, ttl: TTL[r.jenis],
    lat: r.lat, lon: r.lon, m, t};
  const ev = {id, jenis: r.jenis, dibuat: kini, data};
  if (r.lat == null || r.lon == null || !sahTitik(r.lat, r.lon)) return {...ev, lewat: "dilewati, tanpa titik"};
  if (!Number.isFinite(m)) return {...ev, lewat: "dilewati, magnitudo tidak terbaca"};
  if (kini - t > TERLAMBAT) return {...ev, lewat: "dilewati, terlambat"};
  return ev;
}
/* penerima gempa dan tsunami (D16): bit 1, pusat kecamatan bernilai nilaiGempa().gempa > 0 atau .tsunami > 0. Satu baris per endpoint (kecamatan terdekat), urut jarak.
   Baris tsunami hanya ada bila BMKG menyatakan potensi kode 1-3 (src/peringatan.js), jadi potensi diteruskan sebagai "berpotensi tsunami" agar TSUNAMI_KM berlaku. */
export function penerimaGempa(p, calon) {
  const g = {lat: p.data.lat, lon: p.data.lon, mag: p.data.m, potensi: p.jenis === "tsunami" ? "berpotensi tsunami" : ""};
  const per = new Map();
  for (const r of calon) {
    if (!(r.jenis_resmi == null || r.jenis_resmi & BIT.gempa) || r.lat == null || r.lon == null) continue;
    const n = nilaiGempa(g, r.lat, r.lon);
    if (!(n.gempa > 0 || n.tsunami > 0)) continue;
    const ada = per.get(r.endpoint); if (!ada || n.jarak < ada.jarak) per.set(r.endpoint, {id: r.id, jarak: n.jarak});
  }
  return [...per.values()].sort((a, b) => a.jarak - b.jarak || (a.id < b.id ? -1 : 1)).map(x => x.id);
}

/* ALGORITMA 4: kenaikan level gunung api -> peristiwa. s = baris gunung di gunungapi_status.json (lat, lon, radius_km boleh null). */
const namaGunung = n => /^(gunung|gn\.?)\s/i.test(n) ? n : `Gunung ${n}`;
export const jangkauGunung = radius => Math.max(JANGKAU_GUNUNG_MIN, (Number.isFinite(radius) && radius > 0 ? radius : 5) + 10);
export function peristiwaErupsi(u, s, kini) {
  const [rom, nm] = LEVEL_GA[u.ke] || [String(u.ke), ""], radius = Number.isFinite(s?.radius_km) && s.radius_km > 0 ? s.radius_km : null;
  const judul = potongKata(`Info PVMBG: ${namaGunung(u.nama)} Level ${rom}${nm ? ` (${nm})` : ""}`, 120);
  const isi = radius != null ? `Radius rekomendasi ${String(radius).replace(".", ",")} km dari kawah.` : "Radius rekomendasi belum tercantum di sumber.";
  const ev = {id: idAman("ga:", `${u.nama}:${u.ke}:${u.waktu}`), jenis: "erupsi", dibuat: kini,
    data: {judul, isi: isiResmi(isi), url: `/lapor/?dari=gunungapi&nama=${encodeURIComponent(u.nama)}`, tag: `ga-${hash(u.nama)}-${u.ke}`, ttl: TTL.erupsi,
      nama: u.nama, ke: u.ke, lat: s?.lat ?? null, lon: s?.lon ?? null, radius, jangkau: jangkauGunung(radius), t: u.waktu}};
  if (!(u.ke > u.dari)) return {...ev, lewat: "dilewati, bukan kenaikan"};
  if (!s || !sahTitik(Number(s.lat), Number(s.lon))) return {...ev, lewat: "dilewati, tanpa koordinat"};
  if (kini - u.waktu > ERUPSI_TERLAMBAT) return {...ev, lewat: "dilewati, terlambat"};
  return ev;
}
export function penerimaErupsi(p, calon) {
  const {lat, lon, jangkau} = p.data, per = new Map();
  if (!sahTitik(lat, lon)) return [];
  for (const r of calon) {
    if (!(r.jenis_resmi == null || r.jenis_resmi & BIT.erupsi) || r.lat == null || r.lon == null) continue;
    const j = jarakKm(r.lat, r.lon, lat, lon); if (j > jangkau) continue;
    const ada = per.get(r.endpoint); if (!ada || j < ada.j) per.set(r.endpoint, {id: r.id, j});
  }
  return [...per.values()].sort((a, b) => a.j - b.j || (a.id < b.id ? -1 : 1)).map(x => x.id);
}
export const cariGunung = (status, nama) => (status?.gunung || []).find(g => String(g.nama).toLowerCase() === String(nama).toLowerCase()) || null;

/* ALGORITMA 5: kabar harian. "35|Pacitan" -> "3501" lewat daftar nama kab yang sama dengan pencari wilayah (public/data/desa_cari.json .kab). */
export const normKab = s => String(s ?? "").toLowerCase().replace(/^kota\s+administrasi\s+/, "kota ").replace(/^administrasi\s+/, "").replace(/^(kabupaten|kab\.?)\s+/, "")
  .replace(/[^a-z0-9]+/g, " ").trim();
export function petaKab(kabNama) {   // kabNama: {"35.01": "Pacitan", ...}
  const m = new Map();
  for (const [kode, nama] of Object.entries(kabNama || {})) m.set(`${kode.slice(0, 2)}|${normKab(nama)}`, {kode: kode.replace(".", ""), nama});
  return m;
}
export const namaTampilKab = n => /^kota\s/i.test(n) ? n.replace(/^kota\s+administrasi\s+/i, "Kota ") : `Kab. ${String(n).replace(/^administrasi\s+/i, "")}`;
export function kodeKab(peta, kabKode) {
  const [prov, ...nama] = String(kabKode ?? "").split("|");
  return /^\d{2}$/.test(prov) && nama.length ? peta.get(`${prov}|${normKab(nama.join("|"))}`) || null : null;
}
/* -> {ev, tidakCocok} atau {ev: null, alasan}. dibuatTerakhir = penanda terbitan terakhir yang sudah diproses. */
export function peristiwaKabar(kabar, dibuatTerakhir, kini, peta) {
  const t = Date.parse(kabar?.dibuat);
  if (!kabar?.dibuat || !Number.isFinite(t)) return {ev: null, alasan: "kabar tidak terbaca"};
  if (kabar.dibuat === dibuatTerakhir) return {ev: null, alasan: "terbitan sama"};
  if (kini - t > KABAR_BASI) return {ev: null, alasan: "kabar basi"};
  const perKab = {}, tidakCocok = [];
  for (const k of kabar.kejadian || []) {
    if (k?.baru !== true) continue;
    const x = kodeKab(peta, k.kab_kode);
    if (!x) { tidakCocok.push(String(k.kab_kode ?? "(kosong)").slice(0, 80)); continue; }
    const a = perKab[x.kode] ||= {nama: namaTampilKab(x.nama), jenis: [], n: 0};
    a.n++; const j = String(JENIS_LABEL[k.jenis] || String(k.jenis || "kejadian lain").replace(/_/g, " ")).toLowerCase(); if (!a.jenis.includes(j)) a.jenis.push(j);
  }
  if (!Object.keys(perKab).length) return {ev: null, alasan: "tanpa kejadian baru", tidakCocok};
  return {ev: {id: idAman("kabar:", kabar.dibuat), jenis: "kabar", dibuat: kini, data: {hari: kabar.hari || null, perKab, url: "/lapor/?dari=kabar", tag: `kabar-${tglWib(kini)}`, ttl: TTL.kabar, t}}, tidakCocok};
}
export function penerimaKabar(p, calon) {
  const per = new Map();
  for (const r of calon) if ((r.jenis_resmi == null || r.jenis_resmi & BIT.kabar) && p.data.perKab[r.kab_kode] && !per.has(r.endpoint)) per.set(r.endpoint, r.id);
  return [...per.values()].sort();
}
const daftarKata = xs => xs.length <= 1 ? xs.join("") : xs.length === 2 ? xs.join(" dan ") : `${xs.slice(0, -1).join(", ")}, dan ${xs.at(-1)}`;
/* teks kabar untuk satu perangkat: semua kab langganannya yang punya kejadian baru, satu pesan (D35). Angka korban dan rumah tidak ditulis. */
export function teksKabar(data, kabs) {
  const ada = [...new Set(kabs)].map(k => data.perKab[k]).filter(Boolean);
  if (!ada.length) return null;
  const n = ada.reduce((s, x) => s + x.n, 0), jenis = [...new Set(ada.flatMap(x => x.jenis))];
  return {judul: "Kabar resmi BNPB", isi: isiResmi(`Laporan Harian BNPB: ${n} kejadian baru di ${daftarKata(ada.map(x => x.nama))} (${jenis.join(", ")}).`), url: data.url, tag: data.tag};
}

/* ---------------- penghitung subrequest invokasi cron (D21) ----------------
   Akun Workers Free: 50 subrequest per invokasi. Pembungkus fetch global menghitung SEMUA fetch di isolat sejak mulaiHitung() di awal scheduled();
   permintaan lain yang kebetulan berjalan bersamaan di isolat yang sama ikut terhitung, jadi angkanya condong lebih (aman terhadap batas: kiriman
   tertunda ke menit berikutnya, tidak pernah melewati). Pengikat (D1, R2, ASSETS) tidak lewat fetch global; jalankanResmi mengurangi anggaran 1 per aset yang dimuat. */
export const BATAS_SUB = 50, CADANGAN_SUB = 5, ANGGARAN_TANPA_HITUNG = 10;
let HITUNG = null;
export function mulaiHitung() {
  if (!globalThis.fetch?.__pwHitung) {
    const asli = globalThis.fetch, bungkus = (...a) => { if (HITUNG) HITUNG.n++; return asli(...a); };
    bungkus.__pwHitung = true; globalThis.fetch = bungkus;
  }
  HITUNG = {n: 0};
}
export const subTerpakai = () => HITUNG ? HITUNG.n : null;
/* anggaran kiriman = min(maks, sisa - 5); tanpa penghitung (pemanggil di luar scheduled) anggaran konservatif 10 */
export const anggaranDari = (maks, terpakai) => terpakai == null ? Math.min(maks, ANGGARAN_TANPA_HITUNG) : Math.max(0, Math.min(maks, BATAS_SUB - terpakai - CADANGAN_SUB));

/* ---------------- cron ---------------- */
const C = H.pelakuPwCron;
const siap = env => !!(env.VAPID_PUBLIK_WARGA && env.VAPID_PRIVAT_WARGA && /^(mailto:|https:\/\/)/.test(env.VAPID_SUBJEK || ""));
const tanpaTabel = e => /no such table/i.test(String(e?.message));
const muatAset = env => async jalur => { const r = await env.ASSETS.fetch(new Request("https://aset.lokal" + jalur)); if (!r.ok) { r.body?.cancel?.(); throw new Error(`aset ${jalur} ${r.status}`); } return r.json(); };
const TEMBOLOK = {ga: null, gaT: 0, peta: null, wil: null};
const JENIS_GEO = ["tsunami", "gempa", "erupsi"];

/* opsi: {jenis: daftar jenis yang dilahirkan dan dikirim (bawaan tsunami, gempa, erupsi; kabar dipanggil terpisah di menit 33), maks, terpakai: () => subrequest terpakai, muat} */
export async function jalankanResmi(env, kini, opsi = {}) {
  if (!siap(env)) return {lewat: "kunci VAPID warga belum terpasang"};
  const jenis = opsi.jenis || JENIS_GEO, maks = opsi.maks ?? (jenis.includes("kabar") ? MAKS_KABAR : MAKS_PER_MENIT);
  const muat = opsi.muat || muatAset(env), terpakai = opsi.terpakai || subTerpakai;
  let aset = 0;   // aset yang dimuat invokasi ini (dihitung sebagai subrequest)
  let ken; try { ken = await H.pwKendali(env, C); } catch (e) { if (tanpaTabel(e)) return {lewat: "migrasi 0163 belum diterapkan"}; throw e; }
  if (ken.jeda === "1") return {lewat: "jeda"};
  let st; try { st = await H.pwrStatus(env, C); } catch (e) { if (tanpaTabel(e)) return {lewat: "migrasi 0196 belum diterapkan"}; throw e; }
  const dijeda = new Set((await H.pwrJeda(env, C)).map(r => r.jenis)), uji = env.PW_UJI === "1", hasil = {lahir: 0, lewat: 0, kirim: {ok: 0, gagal: 0, mati: 0}};
  const calon = new Map(), calonUntuk = async bit => calon.get(bit) || (calon.set(bit, await H.pwrCalon(env, C, bit, uji)), calon.get(bit));
  const tulis = [], lahirkan = async (ev, penerima, tahan = null) => {
    if (!ev) return;
    if (ev.lewat) { hasil.lewat++; tulis.push(H.pwrPeristiwaStmt(env, C, {...ev, selesai: true, catatan: ev.lewat})); return; }
    if (dijeda.has(ev.jenis)) { hasil.lewat++; tulis.push(H.pwrPeristiwaStmt(env, C, {...ev, selesai: true, catatan: "dilewati, jenis dijeda staf"})); return; }
    const antre = penerima(ev, await calonUntuk(BIT[ev.jenis]));   // D20: penerima dihitung SEKALI saat lahir
    hasil.lahir++; tulis.push(H.pwrPeristiwaStmt(env, C, {...ev, antre, selesai: !antre.length, ditahan_sampai: tahan, catatan: antre.length ? null : "tanpa penerima"}));
  };

  /* 1. lahirkan peristiwa baru */
  if (jenis.includes("gempa") || jenis.includes("tsunami")) {
    const sejak = Number(st.peringatan_sejak) || kini - TERLAMBAT;   // putaran pertama: tidak menarik peringatan lama
    const baris = await H.pwrPeringatanBaru(env, C, sejak).catch(e => tanpaTabel(e) ? [] : Promise.reject(e));
    for (const r of baris) if (jenis.includes(r.jenis)) await lahirkan(peristiwaGempa(r, kini), penerimaGempa);
    if (baris.length) tulis.push(H.pwrStatusStmt(env, C, "peringatan_sejak", Math.max(...baris.map(r => r.dibuat))));
    else if (!st.peringatan_sejak) tulis.push(H.pwrStatusStmt(env, C, "peringatan_sejak", sejak));
  }
  if (jenis.includes("erupsi")) {
    const sejak = Number(st.gunungapi_sejak) || kini - ERUPSI_TERLAMBAT;
    const naik = await kenaikanGunungapi(env, sejak).catch(e => tanpaTabel(e) ? [] : Promise.reject(e));   // src/gunungapi.js, naik = 1 saja (Q5, Q6)
    if (naik.length) {
      if (!TEMBOLOK.ga || kini - TEMBOLOK.gaT > 10 * MENIT) { TEMBOLOK.ga = await muat("/banjir/data/gunungapi_status.json").catch(() => null); TEMBOLOK.gaT = kini; aset++; }
      for (const u of [...naik].reverse()) await lahirkan(peristiwaErupsi(u, cariGunung(TEMBOLOK.ga, u.nama), kini), penerimaErupsi);
      tulis.push(H.pwrStatusStmt(env, C, "gunungapi_sejak", Math.max(...naik.map(u => u.waktu))));
    } else if (!st.gunungapi_sejak) tulis.push(H.pwrStatusStmt(env, C, "gunungapi_sejak", sejak));
  }
  if (jenis.includes("kabar")) {
    const kabar = await muat("/data/alun/kabar.json").catch(() => null); aset++;
    if (kabar?.dibuat && kabar.dibuat !== st.kabar_dibuat) {
      if (!TEMBOLOK.peta) { const d = await muat("/data/desa_cari.json").catch(() => null); aset++; if (d?.kab) TEMBOLOK.peta = petaKab(d.kab); }
      const {ev, alasan, tidakCocok} = TEMBOLOK.peta ? peristiwaKabar(kabar, st.kabar_dibuat, kini, TEMBOLOK.peta) : {ev: null, alasan: "daftar kab tidak terbaca"};
      if (tidakCocok?.length) { console.log("kabar resmi: nama kab tidak cocok", JSON.stringify(tidakCocok.slice(0, 20))); hasil.tidak_cocok = tidakCocok.length; }
      if (ev) await lahirkan(ev, penerimaKabar, tahanSampai(kini, 1)); else hasil.kabar = alasan;   // jam tenang 22.00-05.00 WIB (D35), fungsi yang sama dengan prakiraan
      if (TEMBOLOK.peta) tulis.push(H.pwrStatusStmt(env, C, "kabar_dibuat", kabar.dibuat));
    }
  }
  if (tulis.length) { await H.pwBatch(env, C, tulis); tulis.length = 0; }

  /* 2. kirim potongan antrean, urut tsunami, gempa, erupsi (SQL), dalam anggaran subrequest */
  let anggaran = anggaranDari(maks, terpakai()) - aset;
  hasil.anggaran = Math.max(0, anggaran);
  const belum = (await H.pwrPeristiwaBelum(env, C, kini)).filter(ev => jenis.includes(ev.jenis));
  const envW = {...env, VAPID_PUBLIK: env.VAPID_PUBLIK_WARGA, VAPID_PRIVAT: env.VAPID_PRIVAT_WARGA};
  for (const ev of belum) {
    const data = JSON.parse(ev.data), antre = JSON.parse(ev.antre || "[]");
    if (dijeda.has(ev.jenis)) { tulis.push(H.pwrPeristiwaMajuStmt(env, C, ev.id, ev.kursor, true, 0, 0, 0, "dihentikan, jenis dijeda staf")); continue; }
    if (kini - (data.t ?? ev.dibuat) > umurKirim(ev.jenis)) { tulis.push(H.pwrPeristiwaMajuStmt(env, C, ev.id, ev.kursor, true, 0, 0, 0, "dihentikan, kedaluwarsa")); continue; }
    if (anggaran <= 0) break;
    const potong = antre.slice(ev.kursor, ev.kursor + anggaran);
    const baris = potong.length ? new Map((await H.pwrKirimBaris(env, C, potong)).map(r => [r.id, r])) : new Map();
    const kunciKirim = ev.jenis === "kabar" ? `kabar:${tglWib(kini)}` : ev.id;   // kabar: satu pesan per perangkat per hari WIB (D35)
    const dev = new Map(); for (const id of potong) { const r = baris.get(id); if (r && !dev.has(r.endpoint)) dev.set(r.endpoint, {r, perangkat: await idLangganan(r.endpoint, "")}); }
    const sudah = new Set(dev.size ? await H.pwrSudah(env, C, kunciKirim, [...dev.values()].map(x => x.perangkat)) : []);
    const kirim = [...dev.values()].filter(x => !sudah.has(x.perangkat)).map(x => ({...x, isi: ev.jenis === "kabar" ? teksKabar(data, String(x.r.kabs || x.r.kab_kode).split(",")) : {judul: data.judul, isi: data.isi, url: data.url, tag: data.tag}})).filter(x => x.isi);
    anggaran -= kirim.length;
    const hasilKirim = await Promise.all(kirim.map(x => kirimKe(envW, [{id: x.r.id, endpoint: x.r.endpoint, p256dh: x.r.p256dh, auth: x.r.auth}], x.isi, `r${hash(ev.id)}`, kini, data.ttl ?? TTL[ev.jenis]).then(([h]) => h)));
    let ok = 0, gagal = 0, matiN = 0;
    hasilKirim.forEach((h, i) => {
      if (h.status >= 200 && h.status < 300) { ok++; tulis.push(H.pwrKirimStmt(env, C, kirim[i].perangkat, kunciKirim, kini)); }
      else if (mati(h.status)) { matiN++; tulis.push(H.pwHapusIdStmt(env, C, kirim[i].r.id)); }   // langganan mati: baris pw_langganan dihapus, baris samping ikut (ON DELETE CASCADE)
      else gagal++;
    });
    const kursor = ev.kursor + potong.length, selesai = kursor >= antre.length;
    tulis.push(H.pwrPeristiwaMajuStmt(env, C, ev.id, kursor, selesai, ok, gagal, matiN, null));
    Object.assign(hasil.kirim, {ok: hasil.kirim.ok + ok, gagal: hasil.kirim.gagal + gagal, mati: hasil.kirim.mati + matiN});
  }
  if (tulis.length) await H.pwBatch(env, C, tulis);
  return hasil;
}

/* isi-ulang pusat kecamatan langganan lama (sebelum 0196), dipanggil malas dari cron menit 33, paling banyak n per putaran (D14) */
export async function isiPusatLama(env, n = 10, wil = null) {
  let baris; try { baris = await H.pwrTanpaPusat(env, C, n); } catch (e) { if (tanpaTabel(e)) return {lewat: "migrasi 0196 belum diterapkan"}; throw e; }
  if (!baris.length) return {isi: 0};
  wil ||= TEMBOLOK.wil ||= buatWilayah(muatAset(env));
  const pusat = new Map(); for (const b of baris) if (!pusat.has(b.kec_kode)) pusat.set(b.kec_kode, await pusatKec(wil, b.kec_kode).catch(() => null));
  await H.pwBatch(env, C, baris.map(b => { const p = pusat.get(b.kec_kode); return H.pwrIsiPusatStmt(env, C, b.id, p?.lat ?? null, p?.lon ?? null); }));
  return {isi: baris.length, tanpa_pusat: baris.filter(b => !pusat.get(b.kec_kode)).length};
}
export const bersihResmi = async (env, kini) => { try { await H.pwrBersih(env, C, kini); } catch (e) { if (!tanpaTabel(e)) throw e; } };
