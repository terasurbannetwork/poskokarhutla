/* Profil dan PIN akun pemirsa bertab 'tniad' (paket data/kajian-bnpb/akun-tniad, K6-K13; migrasi 0198). Satu akun lembaga TNI AD, dua profil (kasad, staf).
   Sesudah sandi, pemirsa tniad belum boleh membuka apa pun (pemirsaSesi = null) sampai memilih profil dan PIN-nya benar; sesi profil menempel pada sesi pemirsa.
   Aturan yang dijaga di sini:
   - PIN 6 angka, hanya HMAC-SHA256 bergaram berkunci PROFIL_KUNCI (mesin yang sama dengan profil BPBD, src/profil.js). PIN, hash, token sesi tidak pernah ke log atau galat.
   - Percobaan dihitung DULU (UPDATE ... RETURNING atomik), baru dibandingkan: tebakan serentak tidak lolos batas. Salah 5 kali = profil terkunci 15 menit.
   - id akun selalu dari sesi; "profil tidak ada" dan "bukan milik akun ini" dijawab sama.
   - Profil hanya dibuat Super Admin (K8); data profil hanya nama, pangkat, jabatan, foto (K13). Foto JPEG, EXIF dibuang, disajikan tersandbox. */
import {json, gagal, acak, bacaBody, bacaBytes, ipHash} from "./worker.js";
import {tx, superOK} from "./posko.js";
import {bersihMedia} from "./media_bersih.js";
import {jenisBerkas} from "./media_berkas.js";
import {pinSah, pinSementara} from "./profil.js";
import {K} from "./profil_konst.js";
import {pemirsaAkun, GOLONGAN} from "./pemirsa.js";
import * as H from "./hak.js";   // semua SQL profil di hak.js (fungsi pp*, gerbang d1)

const MENIT = 60e3, JAM = 36e5;
export const PK = {SALAH_MAKS: 5, KUNCI: 15 * MENIT, SESI: K.SESI_PROFIL, LAJU_PIN_IP: [[JAM, 60]], LAJU_PIN_AKUN: [[JAM, 30]], FOTO_MAKS: 2 * 1048576, LOG: 50};
const GALAT_MILIK = "profil itu tidak ada atau bukan milik akun ini";
const SANDBOX = "sandbox; default-src 'none'";
const kunciFoto = id => `pemirsa/profil/${id}`;
const kunciSah = env => typeof env.PROFIL_KUNCI === "string" && env.PROFIL_KUNCI.length >= 32;
const tanpaTabel = e => /no such table: pemirsa_(profil|sesi_profil|profil_log)/i.test(String(e?.message || e));
const belumAktif = () => gagal(503, "profil TNI AD belum diaktifkan (migrasi 0198_pemirsa_tniad belum diterapkan)");
const jamWib = ms => { const d = new Date(ms + 7 * JAM); return `${String(d.getUTCHours()).padStart(2, "0")}.${String(d.getUTCMinutes()).padStart(2, "0")}`; };
const samaPanjang = (a, b) => { if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false; let x = 0; for (let i = 0; i < a.length; i++) x |= a.charCodeAt(i) ^ b.charCodeAt(i); return x === 0; };
async function hmacPin(env, profilId, garam, pin) {
  const enc = new TextEncoder(), k = await crypto.subtle.importKey("raw", enc.encode(env.PROFIL_KUNCI), {name: "HMAC", hash: "SHA-256"}, false, ["sign"]);
  return [...new Uint8Array(await crypto.subtle.sign("HMAC", k, enc.encode(`pin|${profilId}|${garam}|${pin}`)))].map(b => b.toString(16).padStart(2, "0")).join("");
}
const ipPendek = async (env, req) => (await ipHash(env, req)).slice(0, 12);
const tampil = (p, kini) => ({id: p.id, golongan: p.golongan, nama: p.nama, pangkat: p.pangkat, jabatan: p.jabatan, foto: p.foto === 1,
  terkunci_sampai: p.kunci_sampai && p.kunci_sampai > kini ? p.kunci_sampai : null, ...(p.status !== "aktif" ? {status: p.status} : {})});
const urut = (a, b) => GOLONGAN.indexOf(a.golongan) - GOLONGAN.indexOf(b.golongan);

/* murni: isian profil dari admin -> {v} atau {g} */
export function bacaIsian(o, baru) {
  const t = (v, min, maks, nama) => { const s = tx(v, maks * 2); const n = s ? Array.from(s).length : 0; return s === undefined || n > maks ? {g: `${nama} maksimal ${maks} karakter`} : !s ? {g: `${nama} wajib diisi`} : n < min ? {g: `${nama} minimal ${min} karakter`} : {s}; };
  const nama = t(o?.nama, 2, 100, "nama"), pangkat = t(o?.pangkat, 2, 60, "pangkat"), jabatan = t(o?.jabatan, 2, 100, "jabatan");
  for (const x of [nama, pangkat, jabatan]) if (x.g) return {g: x.g};
  const v = {nama: nama.s, pangkat: pangkat.s, jabatan: jabatan.s};
  if (baru) { if (!GOLONGAN.includes(o?.golongan)) return {g: "golongan harus kasad atau staf"}; v.golongan = o.golongan; }
  return {v};
}

/* akun tniad dari sesi pemirsa (belum tentu sudah memilih profil) atau Response */
async function akunTni(env, req, kini) {
  const a = await pemirsaAkun(env, req, kini);
  if (!a) return gagal(401, "perlu masuk");
  return a.tab.includes("tniad") ? a : gagal(403, "profil hanya untuk akun TNI AD");
}
const idSah = id => /^[0-9a-f]{16}$/.test(id || "");
const profilMilik = (env, akunId, id) => idSah(id) ? H.ppMilik(env, akunId, id) : null;
function kirimFoto(o) {
  return o ? new Response(o.body, {headers: {"content-type": "image/jpeg", "cache-control": "private, no-store", "x-content-type-options": "nosniff", "content-security-policy": SANDBOX, "content-disposition": "inline"}}) : gagal(404, "foto belum ada");
}

/* ================================================================ rute pemakai (sesi pemirsa tniad) */
async function daftar(env, req, url, kini) {
  const a = await akunTni(env, req, kini); if (a instanceof Response) return a;
  const ps = (await H.ppAktif(env, a.id)).sort(urut);
  return json({akun: {nama: a.nama}, profil: ps.map(p => tampil(p, kini)), aktif: a.profil?.id ?? null}, 200, {"cache-control": "private, no-store"});
}
async function foto(env, req, url, kini, ctx, id) {
  const a = await akunTni(env, req, kini); if (a instanceof Response) return a;
  const p = await profilMilik(env, a.id, id); if (!p) return gagal(403, GALAT_MILIK);
  return p.foto === 1 && env.MEDIA ? kirimFoto(await env.MEDIA.get(kunciFoto(id))) : gagal(404, "foto belum ada");
}
async function pin(env, req, url, kini, ctx, id) {
  const a = await akunTni(env, req, kini); if (a instanceof Response) return a;
  if (!kunciSah(env)) return gagal(503, "profil belum dikonfigurasi");
  const b = await bacaBody(req, 256); if (b.galat) return gagal(b.status || 400, b.galat);
  const isi = b.o.pin;
  if (typeof isi !== "string" || !new RegExp(`^\\d{${K.PIN_DIGIT}}$`).test(isi)) return gagal(400, `PIN harus ${K.PIN_DIGIT} angka`);
  if (!await profilMilik(env, a.id, id)) return gagal(403, GALAT_MILIK);
  const ip = await ipHash(env, req), ipp = ip.slice(0, 12);
  /* reservasi atomik: laju akun, laju IP, dan hitungan salah dalam satu batch; percobaan ke-5 sudah menulis kunci sebelum PIN dibandingkan */
  const [[jA, mA]] = PK.LAJU_PIN_AKUN, [[jI, mI]] = PK.LAJU_PIN_IP;
  const r = await H.ppReservasi(env, a.id, id, kini, {akun: [a.id, "pemirsa.pin_akun", jA, mA], ip: [ip, "pemirsa.pin_ip", jI, mI], maks: PK.SALAH_MAKS, kunci: PK.KUNCI});
  if (!r.ok && r.sebab === "laju") return gagal(429, "Terlalu banyak percobaan PIN. Coba lagi nanti.", {"retry-after": String(Math.ceil(jI / 1000))});
  if (!r.ok) {
    const k = await H.ppKunciSampai(env, a.id, id);
    const buka = k > kini ? k : kini + PK.KUNCI;
    return json({galat: `Profil ini dikunci sementara. Bisa dicoba lagi pukul ${jamWib(buka)}.`, terkunci: true, buka}, 423, {"retry-after": String(Math.max(1, Math.ceil((buka - kini) / 1000)))});
  }
  if (!samaPanjang(await hmacPin(env, id, r.pin_garam, isi), r.pin_sha)) {
    if (r.salah >= PK.SALAH_MAKS) {
      await H.ppLog(env, {akun: a.id, profil: id, jenis: "terkunci", ip: ipp}, kini);
      return json({galat: `PIN salah ${PK.SALAH_MAKS} kali. Profil ini dikunci sampai pukul ${jamWib(kini + PK.KUNCI)}.`, terkunci: true, buka: kini + PK.KUNCI}, 423);
    }
    await H.ppLog(env, {akun: a.id, profil: id, jenis: "pin_salah", ip: ipp}, kini);
    return gagal(401, `PIN belum cocok. Sisa ${PK.SALAH_MAKS - r.salah} kali sebelum profil dikunci.`);
  }
  const sampai = Math.min(kini + PK.SESI, a.sesi_kedaluwarsa);
  await H.ppPinOk(env, a.id, id, a.sesi, kini, sampai, ipp, r.laju);
  return json({ok: true, ke: "/"});
}
async function keluarProfil(env, req, url, kini) {
  const a = await akunTni(env, req, kini); if (a instanceof Response) return a;
  await H.ppKeluar(env, a.sesi);
  if (a.profil) await H.ppLog(env, {akun: a.id, profil: a.profil.id, jenis: "keluar", ip: await ipPendek(env, req)}, kini);
  return json({ok: true});
}

/* ================================================================ rute Super Admin (/admin/akun) */
const tolakSuper = () => gagal(403, "profil akun TNI AD hanya dikelola Super Admin");
async function akunTniAdmin(env, id) {
  const p = idSah(id) ? await H.ppAkun(env, id) : null;
  if (!p) return gagal(404, "akun pemirsa tidak ada");
  if (!String(p.tab).includes('"tniad"')) return gagal(409, "profil hanya untuk akun pemirsa bertab TNI AD");
  return p.status === "aktif" ? p : gagal(409, "akun pemirsa sudah dicabut");
}
async function adminDaftar(env, req, url, kini, ctx, id) {
  if (!await superOK(env, req)) return tolakSuper();
  const p = await akunTniAdmin(env, id); if (p instanceof Response) return p;
  const r = await H.ppSemua(env, id, PK.LOG);
  return json({profil: r.profil.map(x => tampil(x, kini)), log: r.log, golongan: GOLONGAN});
}
/* PIN dari Super Admin (opsional; kosong = acak). Tampil sekali di jawaban. */
const pinAdmin = v => v == null || v === "" ? {v: pinSementara()} : pinSah(String(v)) ? {v: String(v)} : {g: `PIN ${K.PIN_DIGIT} angka, bukan angka sama semua, deret, atau pola berulang`};
async function adminBuat(env, req, url, kini, ctx, id) {
  const oleh = await superOK(env, req); if (!oleh) return tolakSuper();
  if (!kunciSah(env)) return gagal(503, "profil belum dikonfigurasi");
  const p = await akunTniAdmin(env, id); if (p instanceof Response) return p;
  const b = await bacaBody(req, 1024); if (b.galat) return gagal(b.status || 400, b.galat);
  const v = bacaIsian(b.o, true); if (v.g) return gagal(400, v.g);
  const pa = pinAdmin(b.o.pin); if (pa.g) return gagal(400, pa.g);
  const pid = acak(8), garam = acak(8), pinSha = await hmacPin(env, pid, garam, pa.v);
  try {
    await H.ppBuat(env, {id: pid, akun: id, ...v.v, garam, pin_sha: pinSha}, oleh, kini);
  } catch (e) { if (/UNIQUE constraint failed/i.test(String(e?.message))) return gagal(409, `profil ${v.v.golongan} sudah ada; cabut dulu yang lama`); throw e; }
  return json({profil: {id: pid, ...v.v, foto: false}, pin: pa.v}, 201);   // PIN tampil sekali
}
async function adminUbah(env, req, url, kini, ctx, pid) {
  const oleh = await superOK(env, req); if (!oleh) return tolakSuper();
  const x = idSah(pid) ? await H.ppBaris(env, pid) : null;
  if (!x) return gagal(404, "profil tidak ada");
  if (x.status !== "aktif") return gagal(409, "profil sudah dicabut");
  const b = await bacaBody(req, 1024); if (b.galat) return gagal(b.status || 400, b.galat);
  if (b.o.aksi === "ubah") {
    const v = bacaIsian(b.o, false); if (v.g) return gagal(400, v.g);
    await H.ppUbahData(env, x, v.v, oleh, kini);
    return json({id: pid, ...v.v});
  }
  if (b.o.aksi === "reset_pin") {
    if (!kunciSah(env)) return gagal(503, "profil belum dikonfigurasi");
    const pa = pinAdmin(b.o.pin); if (pa.g) return gagal(400, pa.g);
    const garam = acak(8);
    await H.ppResetPin(env, x, garam, await hmacPin(env, pid, garam, pa.v), oleh, kini);
    return json({id: pid, pin: pa.v});   // tampil sekali
  }
  if (b.o.aksi === "buka") {
    await H.ppBuka(env, x, oleh, kini);
    return json({id: pid, terkunci_sampai: null});
  }
  if (b.o.aksi === "cabut") {
    await H.ppCabut(env, x, oleh, kini);
    if (env.MEDIA) await env.MEDIA.delete(kunciFoto(pid));
    return json({id: pid, status: "dicabut"});
  }
  return gagal(400, "aksi harus ubah, reset_pin, buka, atau cabut");
}
async function adminFoto(env, req, url, kini, ctx, pid) {
  const oleh = await superOK(env, req); if (!oleh) return tolakSuper();
  if (!env.MEDIA) return gagal(503, "penyimpanan berkas belum aktif (R2 MEDIA)");
  const x = idSah(pid) ? await H.ppBaris(env, pid) : null;
  if (!x || x.status !== "aktif") return gagal(404, "profil tidak ada");
  const u = await bacaBytes(req, PK.FOTO_MAKS); if (u.galat) return gagal(u.status || 400, u.galat);
  if (jenisBerkas(u.b) !== "image/jpeg") return gagal(400, "foto harus JPEG");
  const bersih = bersihMedia("image/jpeg", u.b); if (!bersih) return gagal(400, "struktur JPEG tidak sah atau tidak lengkap");   // EXIF dibuang
  await env.MEDIA.put(kunciFoto(pid), bersih, {httpMetadata: {contentType: "image/jpeg"}});
  await H.ppSetFoto(env, x, oleh, kini);
  return json({id: pid, foto: true});
}
async function adminLihatFoto(env, req, url, kini, ctx, pid) {
  if (!await superOK(env, req)) return tolakSuper();
  return idSah(pid) && env.MEDIA ? kirimFoto(await env.MEDIA.get(kunciFoto(pid))) : gagal(404, "foto belum ada");
}

/* retensi (cron menit 17): sesi profil kedaluwarsa; log disimpan 730 hari seperti log profil BPBD */
export async function bersihkanProfilPemirsa(env, kini = Date.now()) {
  try {
    return await H.ppBersih(env, kini, kini - K.LOG_RETENSI_HARI * 864e5);
  } catch (e) { if (tanpaTabel(e)) return {lewat: "migrasi 0198 belum diterapkan"}; throw e; }
}
const bungkus = f => async (...a) => { try { return await f(...a); } catch (e) { if (tanpaTabel(e)) return belumAktif(); throw e; } };
export const RUTE_PEMIRSA_PROFIL = Object.fromEntries(Object.entries({
  "GET /api/pemirsa/profil": daftar,
  "GET /api/pemirsa/profil/foto/:id": foto,
  "POST /api/pemirsa/profil/pin/:id": pin,
  "POST /api/pemirsa/profil/keluar": keluarProfil,
  "GET /api/pemirsa/admin/profil/:id": adminDaftar,          // :id = akun pemirsa
  "POST /api/pemirsa/admin/profil-buat/:id": adminBuat,      // :id = akun pemirsa
  "POST /api/pemirsa/admin/profil-ubah/:id": adminUbah,      // :id = profil
  "POST /api/pemirsa/admin/profil-foto/:id": adminFoto,      // :id = profil, badan = JPEG
  "GET /api/pemirsa/admin/profil-foto/:id": adminLihatFoto,  // :id = profil
}).map(([k, f]) => [k, bungkus(f)]));
