/* Misi Udara MU-11 dan MU-14 (AGENTS.md 2.18; data/kajian-bnpb/misi-udara/DESAIN-TEKNIS.md 6 sampai 8, KEAMANAN-PRIVASI 3, 4).
   Usulan, bukan perintah terbang. Worker TIDAK menghitung rute dan TIDAK membuka tautan: layar mengirim koordinat angka, mesin (scripts/umum/misi_udara.py) menghitung dan
   menyerahkan keluarannya apa adanya lewat POST /api/pb/misi/selesai (HMAC RENLAP_KUNCI, pola PB-14). Berkas di R2 operasi/misi/<tanggal>/<id>/ (awalan terpisah dari renlap Paritas), tulis sekali.
   Tulis = moderator atau staf pusdalops NASIONAL (flight plan lintas provinsi; Q10 SEMENTARA). Baca = hak baca peta operasi; jenis `kunjungan` hanya moderator/pusdalops.
   Tanpa nama orang dan tanpa koordinat di D1; pengisi dicatat "staf:<id>"/"admin:<hash12>" di pb_misi.oleh (pb_log.tabel CHECK beku tidak memuat pb_misi).
   Belum ada pemicu workflow: mesin Mac membaca permintaan lewat GET berkas fmt=permintaan dengan token admin. ponytail: tambah dispatch bila workflow misi-udara.yml dibuat. */
import {json, gagal, bacaBody, acak, sha, adminOK} from "./worker.js";
import {lajuIP} from "./bnpb.js";
import {modOK} from "./posko.js";
import {stafPeran, wilayahStaf} from "./staf.js";
import {dalamBbox} from "./operasi_udara.js";
import {tolak, Galat} from "./operasi_isian.js";
import {pelakuPbTulis, pelakuPbBaca, tanpaTabelPb, pbMisiMinta, pbMisiById, pbMisiRencana, pbMisiDaftar, pbMisiTerakhir, pbMisiGeser, pbMisiLaju, pbMisiHasil} from "./hak.js";
import {rute, badan, bersih, RE_PRIBADI, samaTetap, hmacHex, izinBaca, hariWib, RE_TGL} from "./pb_isian.js";

const BENCANA = ["karhutla", "banjir", "longsor", "pesisir", "cuaca", "udara", "kekeringan", "gempa", "gunungapi"];
const MISI = ["dropping", "pantau", "evakuasi", "angkut", "cari", "kunjungan"];
const STATUS_ZONA = {"tidak memotong zona yang diketahui": "tidak_memotong", "dibelokkan": "dibelokkan", "perlu diputuskan orang": "perlu_diputuskan", "zona belum diperiksa": "belum_diperiksa"};
const KATA_ORANG = new Set(["nama_pilot", "pilot", "kru", "penumpang", "pejabat", "korban", "nama_orang"]);   // sama dengan scripts/umum/misi_udara.py KATA_ORANG
const FMT = {json: "application/json; charset=utf-8", kml: "application/vnd.google-earth.kml+xml", gpx: "application/gpx+xml", txt: "text/plain; charset=utf-8", permintaan: "application/json; charset=utf-8"};
const MAKS_JSON = 2e6, MAKS_LAIN = 1e6, MAKS_LAJU_JAM = 20, RE_ID = /^[0-9a-f]{16}$/;
const MIGRASI = "fitur misi udara belum diaktifkan (migrasi 0193_pb_misi belum diterapkan)";
const kunciR2 = (tanggal, id, fmt) => `operasi/misi/${tanggal}/${id}/${fmt}`;
const pilih = (v, daftar, nama) => daftar.includes(v) ? v : tolak(`${nama} harus salah satu dari: ${daftar.join(", ")}`);
const angka = (v, lo, hi, nama) => typeof v === "number" && Number.isFinite(v) && v >= lo && v <= hi ? v : tolak(`${nama} harus angka ${lo} sampai ${hi}`);
const RE_ORANG = /\b(pilot|kru|crew|penumpang|pejabat|korban|nama_pilot|nama_orang)\b/i, PERAN_TITIK = ["darat", "orbit"];
const tanpaOrang = (v, nama) => RE_ORANG.test(v) ? tolak(`${nama}: tanpa nama atau peran orang (pilot, kru, penumpang, pejabat, korban)`) : v;
const titikSah = (o, nama) => { if (!o || typeof o !== "object" || !dalamBbox(o.lat, o.lon)) tolak(`${nama}: lat dan lon harus angka di wilayah Indonesia (bukan tautan)`); return {lat: o.lat, lon: o.lon}; };

/* tulis: {oleh} atau Response. Akun gerbang dan instansi tidak menulis. */
async function penulis(env, req) {
  const m = await modOK(env, req); if (m) return {oleh: "admin:" + m};
  const oleh = await stafPeran(env, req, ["pusdalops"]);
  if (!oleh) return gagal(403, "misi udara hanya untuk staf Pusdalops atau moderator");
  return wilayahStaf(req).length ? gagal(403, "flight plan lintas provinsi: hanya staf Pusdalops nasional") : {oleh};
}
const kunjunganBoleh = async (env, req) => !!(await modOK(env, req) || await stafPeran(env, req, ["pusdalops"]));

/* masukan permintaan -> bentuk bersih yang diteruskan ke mesin (koordinat angka saja) */
function permintaan(o) {
  const bencana = pilih(o.bencana, BENCANA, "bencana"), misi = pilih(o.misi, MISI, "misi");
  const tanggal = typeof o.tanggal === "string" && RE_TGL.test(o.tanggal) && !isNaN(Date.parse(o.tanggal)) ? o.tanggal : tolak("tanggal harus YYYY-MM-DD");
  const b = o.base && typeof o.base === "object" ? o.base : tolak("base wajib: {nama, lat, lon}");
  const base = {nama: tanpaOrang(bersih(b.nama, 60) || tolak("nama base wajib"), "nama base"), ...titikSah(b, "base")};
  if (b.kode != null) base.kode = typeof b.kode === "string" && /^[A-Za-z0-9]{2,8}$/.test(b.kode) ? b.kode : tolak("kode base 2 sampai 8 huruf atau angka");
  if (!Array.isArray(o.titik) || !o.titik.length || o.titik.length > 30) tolak("titik harus daftar 1 sampai 30 isi");
  const titik = o.titik.map((t, i) => {
    if (!t || typeof t !== "object") tolak(`titik ${i + 1} harus objek`);
    const x = {nama: tanpaOrang(bersih(t.nama, 80) || tolak(`titik ${i + 1}: nama tempat wajib (tanpa nama orang)`), `titik ${i + 1}`)};
    if (t.menyusul === true) x.menyusul = true; else Object.assign(x, titikSah(t, `titik ${i + 1}`));
    if (t.di_titik_mnt != null) x.di_titik_mnt = angka(t.di_titik_mnt, 0, 600, "di_titik_mnt");
    if (t.peran != null) x.peran = PERAN_TITIK.includes(t.peran) ? t.peran : tolak(`peran harus salah satu dari: ${PERAN_TITIK.join(", ")}`);
    return x;
  });
  const q = {bencana, misi, tanggal, base, titik};
  if (o.tipe != null && o.tipe !== "") q.tipe = tanpaOrang(bersih(o.tipe, 40), "tipe") || null;
  if (o.kecepatan_kmj != null) q.kecepatan_kmj = angka(o.kecepatan_kmj, 50, 400, "kecepatan_kmj");
  if (o.berangkat != null) q.berangkat = typeof o.berangkat === "string" && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?(Z|[+-]\d{2}:\d{2})$/.test(o.berangkat) && !isNaN(Date.parse(o.berangkat)) ? o.berangkat : tolak("berangkat harus ISO 8601 dengan zona waktu");
  if (o.zona_manual != null) {   // Q14: nama, alasan, sumber wajib; lingkaran saja dari layar, poligon lewat berkas mesin
    if (!Array.isArray(o.zona_manual) || o.zona_manual.length > 20) tolak("zona_manual harus daftar paling banyak 20");
    q.zona_manual = o.zona_manual.map((z, i) => {
      if (!z || typeof z !== "object") tolak(`zona manual ${i + 1} harus objek`);
      const alasan = tanpaOrang(bersih(z.alasan, 160), "alasan zona"), sumber = tanpaOrang(bersih(z.sumber, 120), "sumber zona"), nama = tanpaOrang(bersih(z.nama, 80), "nama zona");
      if (!nama || !alasan || !sumber) tolak(`zona manual ${i + 1}: nama, alasan, dan sumber wajib`);
      return {nama, alasan, sumber, tingkat: pilih(z.tingkat ?? "larangan", ["larangan", "perhatian"], "tingkat"), ...titikSah(z, `zona manual ${i + 1}`), radius_km: angka(z.radius_km, 0.1, 500, "radius_km")};
    });
  }
  return q;
}

const minta = rute(async (env, req, url, kini) => {
  const p = await penulis(env, req); if (p instanceof Response) return p;
  const o = await badan(env, req); if (o instanceof Response) return o;
  const q = permintaan(o);
  if (adaKataOrang(o)) tolak("permintaan memuat kunci nama orang");
  if (q.tanggal > hariWib(kini + 14 * 864e5) || q.tanggal < hariWib(kini - 7 * 864e5)) tolak("tanggal paling lama 7 hari ke belakang dan 14 hari ke depan");
  let rencana = acak(8);
  if (o.rencana != null) {   // versi berikut dari flight plan yang sama: bencana dan misi tidak boleh berganti
    if (typeof o.rencana !== "string" || !RE_ID.test(o.rencana)) tolak("rencana harus 16 heks");
    const r = await pbMisiRencana(env, pelakuPbBaca, o.rencana); if (!r) return gagal(404, "rencana tidak ditemukan");
    if (r.bencana !== q.bencana || r.misi !== q.misi) return gagal(400, "bencana dan jenis misi tidak dapat berganti dalam satu rencana");
    rencana = o.rencana;
  }
  if (!env.MEDIA) return gagal(503, "penyimpanan belum tersedia");
  if (await pbMisiLaju(env, pelakuPbBaca, p.oleh, kini - 36e5) >= MAKS_LAJU_JAM) return gagal(429, `permintaan misi maksimal ${MAKS_LAJU_JAM} per jam per pengisi`);
  const id = acak(8);
  let baru;
  try { baru = await pbMisiMinta(env, pelakuPbTulis, {id, rencana, bencana: q.bencana, misi: q.misi, tanggal: q.tanggal, tipe: q.tipe, jml_titik: q.titik.length}, p.oleh, kini).run(); }
  catch (e) { if (/UNIQUE|CHECK/i.test(String(e?.message))) return gagal(409, "versi misi bentrok atau penuh; coba lagi"); throw e; }
  if (!baru.meta.changes) return gagal(409, "rencana sudah mencapai 99 versi");
  const m = await pbMisiById(env, pelakuPbBaca, id);
  try { await env.MEDIA.put(kunciR2(q.tanggal, id, "permintaan"), JSON.stringify({id, rencana, versi: m.versi, ...q}), {onlyIf: {etagDoesNotMatch: "*"}, httpMetadata: {contentType: FMT.json}, customMetadata: {dibuat: String(kini)}}); }
  catch { await pbMisiGeser(env, pelakuPbTulis, id, "diminta", "gagal", {galat: "permintaan tidak tersimpan"}, kini); return gagal(503, "penyimpanan gagal; ulangi"); }
  return json({id, rencana, versi: m.versi, status: "diminta", picu: false, pesan: "mesin menjemput permintaan ini"}, 201);
});

/* ringkas isi berkas untuk pesan HMAC: "fmt:sha256" urut abjad (sama dengan renlap PB-14) */
const ringkasBerkas = async isi => (await Promise.all(Object.keys(isi).sort().map(async f => `${f}:${typeof isi[f] === "string" ? await sha(isi[f]) : "-"}`))).join(",");
const adaKataOrang = x => Array.isArray(x) ? x.some(adaKataOrang) : x && typeof x === "object" ? Object.entries(x).some(([k, v]) => KATA_ORANG.has(k) || adaKataOrang(v)) : false;
const angkaOK = (v, maks) => v == null ? null : typeof v === "number" && Number.isFinite(v) && v >= 0 && v <= maks ? v : tolak("angka total di luar batas");

/* callback mesin: tanpa sesi, hanya HMAC; tanda salah, id tak dikenal, dan waktu basi dijawab sama (403) */
const selesai = async (env, req, url, kini) => {
  try {
    if (!env.RENLAP_KUNCI) return gagal(503, "RENLAP_KUNCI belum dipasang");
    const kh = (req.headers.get("x-renlap-kunci") || "").toLowerCase(), wh = req.headers.get("x-renlap-waktu") || "", pjg = Number(req.headers.get("content-length") || 0);
    if (!/^[0-9a-f]{64}$/.test(kh) || !/^\d{9,12}$/.test(wh) || pjg > 2.3e6) return await lajuIP(env, req, "pb_misi.gagal", [[36e5, 20]], kini) ?? gagal(403, "tanda tangan, waktu, atau id tidak berlaku");   // sebelum badan dibaca
    const b = await bacaBody(req, 2.2e6), o = b.o || {}, isi = o.berkas && typeof o.berkas === "object" && !Array.isArray(o.berkas) ? o.berkas : {};
    const kunci = (req.headers.get("x-renlap-kunci") || "").toLowerCase(), wt = req.headers.get("x-renlap-waktu") || "";
    const waktuOK = /^\d{9,12}$/.test(wt) && Math.abs(kini / 1000 - Number(wt)) <= 300;
    const sah = samaTetap(kunci, await hmacHex(env.RENLAP_KUNCI, `${typeof o.id === "string" ? o.id : ""}|${wt}|${typeof o.status === "string" ? o.status : ""}|${await ringkasBerkas(isi)}`));
    const r = sah && waktuOK && typeof o.id === "string" && RE_ID.test(o.id) ? await pbMisiById(env, pelakuPbBaca, o.id) : null;
    if (!r) return await lajuIP(env, req, "pb_misi.gagal", [[36e5, 20]], kini) ?? gagal(403, "tanda tangan, waktu, atau id tidak berlaku");
    if (b.galat) return gagal(b.status || 400, b.galat);
    if (!["terbit", "gagal"].includes(o.status)) return gagal(400, "status harus terbit atau gagal");
    if (r.status !== "diminta") return gagal(409, "misi sudah diproses; transisi mundur atau ulang ditolak");
    const f = {};
    if (o.status === "gagal") f.galat = bersih(o.galat ?? "gagal tanpa keterangan", 200) || "gagal tanpa keterangan";
    else {
      if (!env.MEDIA) return gagal(503, "penyimpanan belum tersedia");
      if (typeof isi.json !== "string") tolak("berkas json wajib (keluaran misi_udara.py apa adanya)");
      for (const fmt of Object.keys(isi)) {
        if (!["json", "kml", "gpx", "txt"].includes(fmt) || typeof isi[fmt] !== "string") tolak("berkas yang boleh dikirim: json, kml, gpx, txt (teks)");
        if (new TextEncoder().encode(isi[fmt]).length > (fmt === "json" ? MAKS_JSON : MAKS_LAIN)) return gagal(413, `berkas ${fmt} terlalu besar`);
        if (RE_PRIBADI.test(isi[fmt])) return gagal(422, `berkas ${fmt} memuat nomor telepon atau NIK; misi tanpa data pribadi`);
      }
      let j; try { j = JSON.parse(isi.json); } catch { tolak("json bukan JSON sah"); }
      if (!j || typeof j !== "object" || Array.isArray(j)) tolak("json harus objek");
      if (j.bencana !== r.bencana || j.misi !== r.misi) tolak("bencana atau misi di json tidak sama dengan permintaan");
      if (!Array.isArray(j.titik) || !Array.isArray(j.leg) || !Array.isArray(j.zona) || typeof j.dibuat !== "string") tolak("json tidak berbentuk keluaran misi_udara.py (dibuat, titik, leg, zona)");
      f.zona = Object.hasOwn(STATUS_ZONA, j.status) ? STATUS_ZONA[j.status] : tolak("status zona di json tidak dikenal");
      const RE_HASIL = /^(tidak terpotong|dibelokkan|terpotong|perhatian)/;
      for (const z of j.zona) {   // tiap entri zona: hasil dikenal dan selaras dengan status atas
        if (!z || typeof z !== "object" || typeof z.hasil !== "string" || !RE_HASIL.test(z.hasil)) tolak("hasil zona di json tidak dikenal");
        if (f.zona === "tidak_memotong" && /^terpotong/.test(z.hasil)) tolak("status atas 'tidak memotong' bertentangan dengan zona terpotong");
      }
      if (adaKataOrang(j)) return gagal(422, "json memuat kunci nama orang; misi tanpa nama orang");
      f.tipe = typeof j.tipe === "string" && j.tipe.length <= 40 ? j.tipe : null;
      f.km = angkaOK(j.total?.km, 1e5); f.mnt = angkaOK(j.total?.terbang_mnt, 1e5);
      for (const fmt of Object.keys(isi)) {   // kunci disusun server dari baris; tulis SEKALI
        const kunciB = kunciR2(r.tanggal, r.id, fmt);
        if (!await env.MEDIA.put(kunciB, isi[fmt], {onlyIf: {etagDoesNotMatch: "*"}, httpMetadata: {contentType: FMT[fmt]}, customMetadata: {dibuat: String(kini), oleh_kelas: "mesin"}})) {
          const ada = await env.MEDIA.get(kunciB);   // sudah ada: sama persis = percobaan ulang sesudah gagal di tengah (idempoten), beda = 409
          if (!ada || await sha(await ada.text()) !== await sha(isi[fmt])) return gagal(409, `berkas ${fmt} sudah ada dan tidak ditimpa`);
        }
      }
    }
    if (!await pbMisiGeser(env, pelakuPbTulis, r.id, "diminta", o.status, f, kini)) return gagal(409, "misi sudah diproses");
    return json({id: r.id, status: o.status});
  } catch (e) {
    if (e instanceof Galat) return gagal(e.status, e.pesan);
    if (tanpaTabelPb(e)) return gagal(503, MIGRASI);
    throw e;
  }
};

/* baca: hak baca peta operasi (izinBaca); wilayah staf berprovinsi tidak membaca flight plan lintas provinsi. Jenis kunjungan: moderator atau pusdalops saja */
const daftar = rute(async (env, req, url, kini) => {
  const q = url.searchParams, bencana = q.get("bencana") ?? "";
  if (bencana) pilih(bencana, BENCANA, "bencana");
  const sampai = q.get("sampai") ?? hariWib(kini + 14 * 864e5), dari = q.get("dari") ?? hariWib(Date.parse(sampai) - 30 * 864e5);
  if (!RE_TGL.test(dari) || !RE_TGL.test(sampai) || isNaN(Date.parse(dari)) || isNaN(Date.parse(sampai))) tolak("dari dan sampai harus YYYY-MM-DD");
  if (Date.parse(sampai) - Date.parse(dari) > 92 * 864e5) tolak("rentang paling lama 92 hari");
  const t = await izinBaca(env, req, bencana, "00"); if (t) return t;
  try { return json({tersedia: true, misi: await pbMisiDaftar(env, pelakuPbBaca, dari, sampai, bencana, await kunjunganBoleh(env, req))}); }
  catch (e) { if (tanpaTabelPb(e)) return json({tersedia: false, misi: []}); throw e; }
});

const berkas = rute(async (env, req, url) => {
  const q = url.searchParams, id = q.get("id") ?? "", fmt = q.get("fmt") ?? "";
  if (!RE_ID.test(id)) tolak("id harus 16 heks");
  if (!Object.hasOwn(FMT, fmt)) tolak(`fmt harus salah satu dari: ${Object.keys(FMT).join(", ")}`);
  const r = await pbMisiById(env, pelakuPbBaca, id);
  const t = await izinBaca(env, req, r?.bencana ?? "", "00", true); if (t) return t;   // pemirsa hanya daftar (Q31); tamu: 403 seragam, ada atau tidak
  if (!r) return gagal(404, "misi tidak ditemukan");
  if (r.misi === "kunjungan" && !await kunjunganBoleh(env, req)) return gagal(403, "jenis kunjungan hanya untuk staf Pusdalops atau moderator");
  if (fmt === "permintaan" ? !["diminta", "terbit", "gagal"].includes(r.status) : r.status !== "terbit") return gagal(409, "misi belum siap");
  if (fmt === "permintaan" && !await modOK(env, req) && !await stafPeran(env, req, ["pusdalops"])) return gagal(403, "permintaan hanya untuk staf Pusdalops atau moderator");
  if (!env.MEDIA) return gagal(503, "penyimpanan belum tersedia");
  const x = await env.MEDIA.get(kunciR2(r.tanggal, r.id, fmt)); if (!x) return gagal(404, "berkas tidak ada");
  return new Response(x.body, {headers: {"content-type": FMT[fmt], "content-disposition": `attachment; filename="misi-${r.bencana}-${r.misi}-${r.tanggal}-v${r.versi}.${fmt === "permintaan" ? "json" : fmt}"`, "cache-control": "private, no-store", "x-content-type-options": "nosniff", "content-security-policy": "sandbox"}});
});

/* zona yang berlaku untuk pratinjau: zona dari flight plan terbit TERBARU bencana itu (7 hari terakhir), lengkap dengan jam datanya; tidak ada hitungan di Worker */
const zona = rute(async (env, req, url, kini) => {
  const bencana = pilih(url.searchParams.get("bencana") ?? "", BENCANA, "bencana");
  const t = await izinBaca(env, req, bencana, "00"); if (t) return t;
  try {
    const r = await pbMisiTerakhir(env, pelakuPbBaca, bencana, hariWib(kini - 7 * 864e5));
    if (!r) return json({tersedia: true, zona: [], dari: null, pesan: "belum ada flight plan terbit untuk bencana ini dalam 7 hari; zona belum diperiksa"});
    if (!env.MEDIA) return gagal(503, "penyimpanan belum tersedia");
    const x = await env.MEDIA.get(kunciR2(r.tanggal, r.id, "json")); if (!x) return json({tersedia: true, zona: [], dari: null, pesan: "berkas flight plan tidak ada; zona belum diperiksa"});
    let j; try { j = JSON.parse(await x.text()); } catch { return gagal(502, "berkas flight plan rusak"); }
    return json({tersedia: true, zona: Array.isArray(j.zona) ? j.zona : [], tidak_diperiksa: Array.isArray(j.tidak_diperiksa) ? j.tidak_diperiksa : [], dari: {id: r.id, tanggal: r.tanggal, dibuat: j.dibuat ?? null}});
  } catch (e) { if (tanpaTabelPb(e)) return json({tersedia: false, zona: []}); throw e; }
});

/* MU-14 hasil misi (F-15): hanya misi terbit; ulang = ganti isian (upsert); tanpa nama orang, jumlah orang boleh */
const HASIL = ["terlaksana", "sebagian", "batal"];
const hasil = rute(async (env, req, url, kini) => {
  const p = await penulis(env, req); if (p instanceof Response) return p;
  const lm = await lajuIP(env, req, "pb_misi.hasil", [[36e5, 60]], kini); if (lm) return lm;
  const o = await badan(env, req); if (o instanceof Response) return o;
  const id = typeof o.id === "string" && RE_ID.test(o.id) ? o.id : tolak("id harus 16 heks");
  const h = pilih(o.hasil, HASIL, "hasil"), alasan = bersih(o.alasan, 300) || null;
  if (h !== "terlaksana" && (alasan ?? "").length < 5) tolak("alasan wajib (5 sampai 300 karakter) untuk hasil sebagian atau batal");
  const muatan = o.muatan_kg == null ? null : angka(o.muatan_kg, 0, 1e5, "muatan_kg");
  const orang = o.orang == null ? null : Number.isInteger(o.orang) && o.orang >= 0 && o.orang <= 1000 ? o.orang : tolak("orang harus bilangan bulat 0 sampai 1000 (jumlah, bukan nama)");
  const m = await pbMisiById(env, pelakuPbBaca, id); if (!m) return gagal(404, "misi tidak ditemukan");
  if (m.status !== "terbit") return gagal(409, "hasil hanya untuk misi berstatus terbit");
  if (!await pbMisiHasil(env, pelakuPbTulis, id, {hasil: h, alasan, muatan_kg: muatan, orang, catatan: bersih(o.catatan, 200) || null}, p.oleh, kini)) return gagal(409, "hasil hanya untuk misi berstatus terbit");
  return json({ok: true, id, hasil: h});
});

/* digabung ke RUTE di src/worker.js; jalur tanpa garis bawah (gerbang cakupan) */
export const RUTE_PB_MISI = {
  "GET /api/pb/misi": daftar,
  "POST /api/pb/misi": minta,
  "POST /api/pb/misi/selesai": selesai,
  "GET /api/pb/misi/berkas": berkas,
  "GET /api/pb/misi/zona": zona,
  "POST /api/pb/misi/hasil": hasil,
};
