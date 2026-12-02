/* Peringatan dini warga Pantau Bencana: rute /api/lapor/peringatan/* dan cron (paket data/kajian-bnpb/pwa-peringatan, PW-06, PW-07, PW-09).
   Fungsi murni (peristiwa, teks, penerima, titik) di src/pw_inti.js. D1 hanya lewat src/hak.js. */
import {Besok} from "./lapor_besok.js";
import {kirimKe, mati} from "./push.js";
import * as H from "./hak.js";
import {lajuIP} from "./bnpb.js";
import {modAtauStaf, stafOK} from "./staf.js";
import {adminOK} from "./worker.js";
import {pusatKec, isiPusatLama} from "./pw_resmi.js";
import {JENIS_PW, MAKS_KEC, MAKS_LANGGANAN, PER_MENIT, endpointSah, tglWib, tahanSampai, hitungPeristiwa, hitungDariStatus, teksNotif, penerima, idLangganan, titikTerdekat, NAMA_HARI, label} from "./pw_inti.js";
const kunciSah = (p256dh, auth) => /^[A-Za-z0-9_-]{80,100}$/.test(p256dh || "") && /^[A-Za-z0-9_-]{20,30}$/.test(auth || "");

/* ---------------- rute /api/lapor/peringatan/* (dipetakan dari src/lapor_ai.js) ---------------- */
const P = H.pelakuPwPublik, C = H.pelakuPwCron;
const json = (kode, isi) => new Response(JSON.stringify(isi), {status: kode, headers: {"content-type": "application/json; charset=utf-8", "cache-control": "no-store"}});
const galat = (kode, pesan) => json(kode, {galat: pesan});
const JAM = 3600e3;
async function badan(req) { try { const t = await req.text(); if (t.length > 4000) return null; const o = JSON.parse(t || "{}"); return o && typeof o === "object" ? o : null; } catch { return null; } }
const kunciPublik = env => env.VAPID_PUBLIK_WARGA || "";
const siap = env => !!(env.VAPID_PUBLIK_WARGA && env.VAPID_PRIVAT_WARGA && /^(mailto:|https:\/\/)/.test(env.VAPID_SUBJEK || ""));

export function buatRutePeringatan({wilayah, muat}) {
  async function kecInfo(env, kode) {
    if (!/^\d{2}\.\d{2}\.\d{2}$/.test(kode || "")) return null;
    const d = (await wilayah(env).cariNama("", kode))[0];
    return d?.kec && d.kabKode ? {kec_kode: kode, kab_kode: d.kabKode.replace(".", ""), kec_nama: String(d.kec).slice(0, 80), prov: d.provKode, desa: d.kode} : null;
  }
  async function langganan(env, req, kini) {
    if (req.headers.get("x-pb") !== "1") return galat(403, "kiriman wajib membawa header x-pb: 1");
    const lj = await lajuIP(env, req, "pw.langganan", [[JAM, 10]], kini); if (lj) return lj;
    const b = await badan(req); if (!b) return galat(400, "Isi permintaan tidak terbaca.");
    if (!endpointSah(b.endpoint) || !kunciSah(b.kunci?.p256dh, b.kunci?.auth)) return galat(400, "Langganan peramban tidak sah.");
    const kodes = [...new Set((Array.isArray(b.kec) ? b.kec : []).map(String))].slice(0, MAKS_KEC + 1);
    if (!kodes.length || kodes.length > MAKS_KEC) return galat(400, `Pilih 1 sampai ${MAKS_KEC} kecamatan.`);
    const ambang = [1, 2, 3].includes(b.ambang) ? b.ambang : 1, bahasa = b.bahasa === "en" ? "en" : "id";
    const info = []; for (const k of kodes) { const x = await kecInfo(env, k); if (!x) return galat(400, `Kecamatan ${k} tidak dikenal.`); info.push(x); }
    const lama = await H.pwMilik(env, P, b.endpoint);
    if (!lama.length && (await H.pwJumlah(env, P)) >= MAKS_LANGGANAN) return galat(503, "Kuota peringatan sedang penuh. Coba lagi nanti.");   // Q7
    /* PI-11 (lapor-prabencana D13, Q4): jenis resmi (1 gempa dan tsunami, 2 erupsi, 4 kabar harian) dan prakiraan nyala/mati di tabel samping 0196.
       Tanpa jenis_resmi: nilai lama dipertahankan; pelanggan baru mendapat gempa dan erupsi; pelanggan lama tanpa baris samping tetap 0 (menyalakan sendiri). */
    const resmiLama = await H.pwrMilik(env, P, b.endpoint).catch(e => /no such table/i.test(String(e?.message)) ? null : Promise.reject(e));   // null = migrasi 0196 belum ada
    const jrMinta = Number.isInteger(b.jenis_resmi) && b.jenis_resmi >= 0 && b.jenis_resmi <= 7 ? b.jenis_resmi : null, prMinta = b.prakiraan === 0 || b.prakiraan === 1 ? b.prakiraan : null;
    const jenis_resmi = jrMinta ?? resmiLama?.[0]?.jenis_resmi ?? (lama.length ? 0 : 3), prakiraan = resmiLama === null ? 1 : prMinta ?? resmiLama?.[0]?.prakiraan ?? 1;
    if (resmiLama === null && prMinta === 0) return galat(503, "Pilihan kabar resmi belum aktif di server. Coba lagi nanti.");
    if (!prakiraan && !jenis_resmi) return galat(400, "Pilih paling sedikit satu jenis peringatan.");
    const jenisMinta = Number.isInteger(b.jenis) && b.jenis >= 1 && b.jenis <= 15 ? b.jenis : null;
    const jenis = jenisMinta ?? (prakiraan ? 15 : lama[0]?.jenis ?? 15);   // prakiraan mati: kolom jenis tetap terisi supaya CHECK 0163 (1..15) lolos
    const uji = env.PW_UJI === "1" && b.uji === true ? 1 : 0;
    const stmts = [H.pwHapusLainStmt(env, P, b.endpoint, info.map(x => x.kec_kode))];
    for (const x of info) {
      const id = await idLangganan(b.endpoint, x.kec_kode);
      stmts.push(H.pwSimpanStmt(env, P, {...x, id, endpoint: b.endpoint, p256dh: b.kunci.p256dh, auth: b.kunci.auth, jenis, ambang, bahasa, uji}, kini));
      if (resmiLama !== null) { const c = await pusatKec(wilayah(env), x.kec_kode).catch(() => null); stmts.push(H.pwrSimpanStmt(env, P, id, jenis_resmi, prakiraan, c?.lat ?? null, c?.lon ?? null)); }   // pusat kecamatan, bukan lokasi pengguna (D14)
    }
    await H.pwBatch(env, P, stmts);
    return json(200, {ok: true, kec: info.map(x => ({kode: x.kec_kode, nama: x.kec_nama})), jenis, ambang, jenis_resmi: resmiLama === null ? null : jenis_resmi, prakiraan});
  }
  async function status(env, req, kini) {
    if (req.headers.get("x-pb") !== "1") return galat(403, "kiriman wajib membawa header x-pb: 1");
    const lj = await lajuIP(env, req, "pw.status", [[JAM, 60]], kini); if (lj) return lj;
    const b = await badan(req); if (!b || !endpointSah(b.endpoint)) return galat(400, "Langganan peramban tidak sah.");
    const r = await H.pwMilik(env, P, b.endpoint);
    const rs = r.length ? await H.pwrMilik(env, P, b.endpoint).catch(e => /no such table/i.test(String(e?.message)) ? null : Promise.reject(e)) : [];
    return json(200, {aktif: r.length > 0, kec: r.map(x => ({kode: x.kec_kode, nama: x.kec_nama})), jenis: r[0]?.jenis ?? null, ambang: r[0]?.ambang ?? null,
      resmi_tersedia: rs !== null, jenis_resmi: !r.length || rs === null ? null : rs[0]?.jenis_resmi ?? 0, prakiraan: !r.length ? null : rs?.[0]?.prakiraan ?? 1});
  }
  async function berhenti(env, req, kini) {
    if (req.headers.get("x-pb") !== "1") return galat(403, "kiriman wajib membawa header x-pb: 1");
    const lj = await lajuIP(env, req, "pw.berhenti", [[JAM, 20]], kini); if (lj) return lj;
    const b = await badan(req); if (!b || !endpointSah(b.endpoint)) return galat(400, "Langganan peramban tidak sah.");
    await H.pwBerhenti(env, P, b.endpoint); return json(200, {ok: true});
  }
  /* arahan: tingkat 3 hari kab dari kecamatan, dan tiga titik berkumpul terdekat dari titik tengah desa pertama kecamatan atau GPS perangkat (tidak dicatat) */
  async function arah(env, req, url, kini) {
    const lj = await lajuIP(env, req, "pw.arah", [[JAM, 120]], kini); if (lj) return lj;
    const x = await kecInfo(env, String(url.searchParams.get("kec") || "")); if (!x) return galat(400, "Kecamatan tidak dikenal.");
    const lat = Number(url.searchParams.get("lat")), lon = Number(url.searchParams.get("lon"));
    let asal = Number.isFinite(lat) && Number.isFinite(lon) && Math.abs(lat) <= 12 && lon >= 94 && lon <= 142 ? {lat, lon} : null;
    if (!asal) { const c = await wilayah(env).pusat(x.desa); if (c) asal = {lat: c.lat, lon: c.lon}; }
    const [osm, ib, Pr] = await Promise.all([muat(env)(`/data/osm_nasional/${x.prov}.json`).catch(() => null), muat(env)(`/data/osm_nasional/ibadah/${x.prov}.json`).catch(() => null), muat(env)("/prediksi/data/prediksi.json").catch(() => null)]);
    const k = Pr?.kab?.find(r => r.id === x.kab_kode), KOL = Pr ? Object.fromEntries(Object.entries(Pr.kode).map(([c, v]) => [c, v.kol])) : {};
    const hari = k ? Pr.kode.HJN.hari.map((t, i) => ({tanggal: t, nama: NAMA_HARI(t), butir: JENIS_PW.map(([c]) => ({jenis: c, label: label(c), lv: Besok.levelKode(k, KOL, i + 1, c)})).filter(b => b.lv != null)})) : [];
    return new Response(JSON.stringify({kec: x.kec_nama, kab: k?.nama || null, hari, titik: asal ? titikTerdekat(asal, osm, ib) : [], catatan: "Jarak garis lurus, bukan rute. Tempat ini belum tentu ditetapkan sebagai titik evakuasi."}),
      {headers: {"content-type": "application/json; charset=utf-8", "cache-control": "private, max-age=300"}});
  }
  /* cari kecamatan tanpa akun: hanya kecamatan (bukan desa), paling banyak 12 */
  async function cari(env, req, url, kini) {
    const lj = await lajuIP(env, req, "pw.cari", [[JAM, 300]], kini); if (lj) return lj;
    const q = String(url.searchParams.get("q") || "").slice(0, 60); if (q.trim().length < 2) return json(200, {hasil: []});
    const h = (await wilayah(env).cariNama(q, "")).filter(x => x.tingkat === "kec").slice(0, 12).map(x => ({kode: x.kode, judul: x.judul, sub: x.sub}));
    return json(200, {hasil: h});
  }
  /* staf (PW-07): angka agregat saja (tanpa endpoint, kunci, atau isi peristiwa). Tabel belum ada (migrasi 0163) = "belum tersedia", bukan 0 dan bukan 500. */
  const belum = e => /no such table/i.test(String(e?.message));
  const BELUM = {tersedia: false, catatan: "Peringatan dini belum aktif: migrasi 0163 belum diterapkan."};
  async function ringkas(env, req, kini) {
    if (!await stafOK(env, req, ["pusdalops"])) return galat(403, "perlu masuk sebagai admin atau staf Pusdalops");
    /* tiap panggilan membaca sampai MAKS_LANGGANAN baris (kuota baca D1 Free 5 juta sehari): dibatasi sesudah hak, supaya tamu tidak menghabiskan jatah */
    const lj = await lajuIP(env, req, "pw.staf.ringkas", [[JAM, 120]], kini); if (lj) return lj;
    try {
      const S = H.pelakuLpStaf, r = await H.pwRingkasStaf(env, S, kini), ken = await H.pwKendali(env, S);
      /* jejak jeda (migrasi 0192): belum diterapkan = "belum tersedia", bukan "tidak pernah dijeda" */
      let jejak; try { const j = await H.pwJedaTerakhir(env, S); jejak = j ? {nyala: j.nyala === 1, oleh: j.oleh, waktu: new Date(j.waktu).toISOString()} : null; } catch (e) { if (!belum(e)) throw e; jejak = {tersedia: false}; }
      const per = new Map(); let ok = 0, gagal = 0, mati = 0;
      for (const e of r.peristiwa) {
        ok += e.ok; gagal += e.gagal; mati += e.mati;
        let daftar = []; try { daftar = JSON.parse(e.ringkas).daftar || []; } catch {}
        for (const j of new Set(daftar.map(x => x.jenis))) { const k = `${tglWib(e.dibuat)}|${j}`; per.set(k, (per.get(k) || 0) + 1); }
      }
      return json(200, {tersedia: true, jeda: ken.jeda === "1", jeda_terakhir: jejak, langganan: r.langganan, peristiwa_7_hari: {total: r.peristiwa.length, ok, gagal, mati,
        per_hari_jenis: [...per].map(([k, n]) => { const [tanggal, jenis] = k.split("|"); return {tanggal, jenis, n}; }).sort((a, b) => a.tanggal < b.tanggal ? 1 : a.tanggal > b.tanggal ? -1 : a.jenis < b.jenis ? -1 : 1)}});
    } catch (e) { if (belum(e)) return json(200, BELUM); throw e; }
  }
  async function jeda(env, req, kini) {
    if (req.headers.get("x-pb") !== "1") return galat(403, "kiriman wajib membawa header x-pb: 1");
    const lj = await lajuIP(env, req, "pw.staf.jeda", [[JAM, 20]], kini); if (lj) return lj;
    const pelaku = await adminOK(env, req); if (!pelaku) return galat(403, "hanya admin");
    const b = await badan(req); if (!b || typeof b.nyala !== "boolean") return galat(400, "Isi {nyala: true|false}.");
    /* jeda dan jejaknya satu batch (migrasi 0192). Jeda adalah rem darurat: bila tabel jejak belum ada, jeda TETAP jalan dan jejaknya jatuh ke log Worker. */
    const S = H.pelakuLpStaf, oleh = typeof pelaku === "string" ? pelaku : "admin", set = () => H.pwKendaliStmt(env, S, "jeda", b.nyala ? "1" : "0");
    let tercatat = true;
    try { await H.batchTulis(env, [set(), H.pwJedaLogStmt(env, S, b.nyala, oleh, kini)]); }
    catch (e) {
      if (!belum(e)) throw e;
      if (!/pw_jeda_log/.test(String(e?.message))) return json(503, {...BELUM, galat: BELUM.catatan});
      tercatat = false;
      try { await set().run(); } catch (e2) { if (belum(e2)) return json(503, {...BELUM, galat: BELUM.catatan}); throw e2; }
      console.log("jeda peringatan dini (migrasi 0192 belum diterapkan)", JSON.stringify({pelaku: oleh, nyala: b.nyala, waktu: new Date(kini).toISOString()}));
    }
    return json(200, {ok: true, jeda: b.nyala, tercatat});
  }
  /* rute staf notifikasi resmi (PI-10): admin/moderator atau staf Pusdalops/Koordalops (pola meja lapor, src/staf.js modAtauStaf); akun lembaga pemda tidak */
  async function staf(env, req) { return modAtauStaf(env, req, ["pusdalops", "koordalops"]); }
  async function resmiRingkas(env, req, kini) {
    const oleh = await staf(env, req); if (!oleh) return galat(403, "perlu masuk sebagai admin atau staf Pusdalops/Koordalops");
    const lj = await lajuIP(env, req, "pw.resmi.ringkas", [[JAM, 120]], kini); if (lj) return lj;
    try {
      const S = H.pelakuLpStaf, r = await H.pwrRingkasStaf(env, S), ken = await H.pwKendali(env, S).catch(() => ({}));
      return json(200, {...r, jeda_global: ken.jeda === "1", kunci_vapid: siap(env), mode_uji: env.PW_UJI === "1"});
    } catch (e) { if (/no such table/i.test(String(e?.message))) return galat(503, "migrasi 0196 belum diterapkan"); throw e; }
  }
  async function resmiJeda(env, req, kini) {
    if (req.headers.get("x-pb") !== "1") return galat(403, "kiriman wajib membawa header x-pb: 1");
    const oleh = await staf(env, req); if (!oleh) return galat(403, "perlu masuk sebagai admin atau staf Pusdalops/Koordalops");
    const lj = await lajuIP(env, req, "pw.resmi.jeda", [[JAM, 60]], kini); if (lj) return lj;
    const b = await badan(req); if (!b || !["gempa", "tsunami", "erupsi", "kabar"].includes(b.jenis) || typeof b.jeda !== "boolean") return galat(400, "jenis (gempa, tsunami, erupsi, kabar) dan jeda (true/false) wajib.");
    const S = H.pelakuLpStaf;
    try { await H.pwrJedaStmt(env, S, b.jenis, b.jeda, String(oleh).slice(0, 80), kini).run(); return json(200, {ok: true, jeda: (await H.pwrJeda(env, S)).map(r => r.jenis)}); }
    catch (e) { if (/no such table/i.test(String(e?.message))) return galat(503, "migrasi 0196 belum diterapkan"); throw e; }
  }
  return {
    "GET /api/lapor/peringatan/resmi/ringkas": (env, req) => resmiRingkas(env, req, Date.now()),
    "POST /api/lapor/peringatan/resmi/jeda": (env, req) => resmiJeda(env, req, Date.now()),
    "GET /api/lapor/peringatan/staf/ringkas": (env, req) => ringkas(env, req, Date.now()),
    "POST /api/lapor/peringatan/staf/jeda": (env, req) => jeda(env, req, Date.now()),
    "GET /api/lapor/peringatan/cari": (env, req, url) => cari(env, req, url, Date.now()),
    "GET /api/lapor/peringatan/kunci": async env => json(200, siap(env) ? {tersedia: true, publik: kunciPublik(env)} : {tersedia: false}),
    "POST /api/lapor/peringatan/langganan": (env, req) => langganan(env, req, Date.now()),
    "POST /api/lapor/peringatan/ubah": (env, req) => langganan(env, req, Date.now()),
    "POST /api/lapor/peringatan/status": (env, req) => status(env, req, Date.now()),
    "POST /api/lapor/peringatan/berhenti": (env, req) => berhenti(env, req, Date.now()),
    "GET /api/lapor/peringatan/arah": (env, req, url) => arah(env, req, url, Date.now()),
  };
}

/* ---------------- cron tiap menit (dipanggil scheduled() di src/worker.js) ---------------- */
const bacaStatus = async env => { try { const o = await env.MEDIA?.get("dampak_peringatan/status.json"); return o ? JSON.parse(await o.text()) : null; } catch { return null; } };
const TEMBOLOK = {d: null, t: 0};
export async function jalankanPeringatan(env, kini, muat) {
  if (!siap(env)) return {lewat: "kunci VAPID warga belum terpasang"};
  let ken; try { ken = await H.pwKendali(env, C); } catch (e) { if (/no such table/i.test(String(e?.message))) return {lewat: "migrasi 0163 belum diterapkan"}; throw e; }
  if (ken.jeda === "1") return {lewat: "jeda"};
  const hasil = {};
  if (!TEMBOLOK.d || kini - TEMBOLOK.t > 10 * 60e3) { const d = await muat(env)("/prediksi/data/prediksi.json").catch(() => null); if (d) Object.assign(TEMBOLOK, {d, t: kini}); }   // 200 KB: dibaca ulang tiap 10 menit
  const Pr = TEMBOLOK.d;
  const catat = (hitung, dibuat, penanda) => {
    const {perKab, status, nama} = hitung, stmts = [];
    for (const [kab, kab_ts, tgl, lv] of status) stmts.push(H.pwStatusStmt(env, C, kab, kab_ts, tgl, lv));
    for (const [kab, daftar] of perKab) stmts.push(H.pwPeristiwaStmt(env, C, dibuat, kab, JSON.stringify({nama: nama.get(kab), daftar}), kini, tahanSampai(kini, Math.max(...daftar.map(x => x.lv)))));
    stmts.push(penanda); return {stmts, n: perKab.size};
  };
  let tercatat = null;
  const muatTercatat = async () => tercatat ||= new Map((await H.pwStatusSemua(env, C, tglWib(kini))).map(r => [`${r.kab_kode}|${r.jenis}|${r.tanggal}`, r.level]));
  if (Pr?.dibuat && Pr.dibuat !== ken.dibuat_terakhir) {
    const {stmts, n} = catat(hitungPeristiwa(Pr, await muatTercatat(), kini), Pr.dibuat, H.pwKendaliStmt(env, C, "dibuat_terakhir", Pr.dibuat));
    await H.pwBatch(env, C, stmts); hasil.peristiwa = n;
  }
  // DP-13: pemicu kedua dari status prakiraan (R2 dampak_peringatan/status.json); berkas hilang atau rusak = tanpa push
  const tanda = await H.pwStatusDibuat(env, C).catch(e => /no such table/i.test(String(e?.message)) ? null : Promise.reject(e));   // null = migrasi 0184 belum ada
  const ada0184 = tanda !== null;
  if (!ada0184 && !TEMBOLOK.log) { TEMBOLOK.log = 1; console.error("migrasi 0184 belum diterapkan: pemicu status dan penjaga harian dilewati"); }
  const S = ada0184 ? await bacaStatus(env) : null;
  if (S?.dibuat && S.dibuat !== tanda) {
    const namaKab = new Map((Pr?.kab || []).map(k => [k.id, k.nama]));
    const {stmts, n} = catat(hitungDariStatus(S, await muatTercatat(), kini, namaKab), `status:${S.dibuat}`, H.pwStatusDibuatStmt(env, C, S.dibuat));
    await H.pwBatch(env, C, stmts); hasil.peristiwa_status = n;
  }
  const ev = await H.pwPeristiwaBerikut(env, C, kini); if (!ev) return hasil;
  const {nama, daftar} = JSON.parse(ev.ringkas), berlaku = daftar.filter(x => x.tanggal >= tglWib(kini));
  const baris = berlaku.length ? await H.pwPenerima(env, C, ev.kab_kode, ev.kursor, env.PW_UJI === "1", true)
    .catch(e => /no such table/i.test(String(e?.message)) ? H.pwPenerima(env, C, ev.kab_kode, ev.kursor, env.PW_UJI === "1") : Promise.reject(e)) : [];   // 0196 belum ada: tanpa kolom prakiraan
  const ambil = baris.slice(0, PER_MENIT), sisa = baris.length > PER_MENIT;
  const kirim = penerima(ambil, berlaku), envW = {...env, VAPID_PUBLIK: env.VAPID_PUBLIK_WARGA, VAPID_PRIVAT: env.VAPID_PRIVAT_WARGA};
  let ok = 0, gagal = 0, matiN = 0; const stmts = [], hariIni = tglWib(kini);
  const sudah = new Set((ada0184 ? await H.pwKirimHarian(env, C, ev.kab_kode, hariIni) : []).map(r => `${r.perangkat}|${r.jenis}`));   // penjaga harian lintas kedua pemicu (D30)
  for (const g of kirim) {
    const dev = await idLangganan(g.sub.endpoint, ""), daftarG = g.daftar.filter(x => !sudah.has(`${dev}|${x.jenis}`));
    if (!daftarG.length) continue;
    const [r] = await kirimKe(envW, [g.sub], teksNotif(nama, daftarG, g.kec), `pw${ev.kab_kode}`, kini);
    if (ada0184 && r.status >= 200 && r.status < 300) { for (const j of new Set(daftarG.map(x => x.jenis))) stmts.push(H.pwKirimHarianStmt(env, C, dev, ev.kab_kode, j, hariIni)); }
    if (r.status >= 200 && r.status < 300) ok++; else if (mati(r.status)) { matiN++; for (const b of ambil.filter(x => x.endpoint === g.sub.endpoint)) stmts.push(H.pwHapusIdStmt(env, C, b.id)); } else gagal++;
  }
  stmts.push(H.pwPeristiwaMajuStmt(env, C, ev.id, ambil.at(-1)?.id || ev.kursor, !sisa, ok, gagal, matiN));
  await H.pwBatch(env, C, stmts);
  return {...hasil, kirim: {kab: ev.kab_kode, ok, gagal, mati: matiN, sisa}};
}
const tolerir = e => { if (!/no such table/i.test(String(e?.message))) throw e; };
export const bersihPeringatan = async (env, kini) => {
  await H.pwBersih(env, C, kini, tglWib(kini - 30 * 864e5)).catch(tolerir);
  await H.pwBersihHarian(env, C, tglWib(kini - 30 * 864e5)).catch(tolerir);   // tabel 0184 boleh belum ada
};
