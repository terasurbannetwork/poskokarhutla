/* Kemitraan Kampus: rekomendasi pakar per kab/kota, status pakar per masalah, rincian masalah + jejak (KM-C08).
   Rancangan: data/kajian-bnpb/kampus/DESAIN-TEKNIS.md 4.3 dan 5.2, KEAMANAN-PRIVASI.md 1 (baris Rekomendasi pakar, Masalah), ALGORITMA.md 4.
   - Data pakar TIDAK dikarang dan TIDAK disalin ke D1 selain akademisi_id: daftar = dokumen R2 `kemitraan/cocok/<kab4>.json` (ditulis scripts/kemitraan/cocok_pakar.py); kontak pakar tidak ada di dokumen itu.
   - Hak baca pakar: ST, PM, KK, SA, dan BP hanya kab kodenya. Ubah status pakar: ST/SA saja. Rincian masalah + jejak: ST, PM, KK, SA (BP tidak membaca masalah, KP 1).
   - km_masalah_pakar diisi saat status pertama diubah (peringkat = urutan di dokumen R2); masalah `tervalidasi` ikut menjadi `dicocokkan` (alur km_masalah_alur) dalam satu batch.
   - Masalah tanpa auto_id (diajukan BPBD) belum punya daftar: jawaban `antre` (pencocokan BM25 per masalah menunggu pipeline cocok_baru.py, DT 5.2).
   ponytail: dokumen cocok sebuah kab di-parse tiap permintaan (CPU Free 10 ms); beri memo isolat bila kab besar mulai lambat. */
import {json, gagal, bacaBody, acak} from "./worker.js";
import {laju} from "./bnpb.js";
import {hakKm} from "./kemitraan.js";
import {kodeKab, izin} from "./kemitraan_akun.js";
import {kmMasalahBaris, kmPakarStatusKab, kmPakarLama, kmPakarMasalah, kmMasalahJejak, kmPakarTulis} from "./hak.js";
import {KOLOM_M, bentukM} from "./kemitraan_masalah.js";

const JAM = 3600e3, RE_ID = /^[0-9a-f]{16}$/, RE_AID = /^A\d{4,12}$/;
const STATUS_PAKAR = ["disarankan", "dihubungi", "bersedia", "tidak", "tanpa_jawaban"];
const MASALAH_BOLEH = ["tervalidasi", "dicocokkan", "diambil", "berjalan"];   // pakar baru dihubungi sesudah masalah tervalidasi
const staf = h => h.peran === "ST" || h.peran === "SA";
const lj = (env, h, aksi, maks, kini) => laju(env, h.oleh, aksi, [[JAM, maks]], kini);
const urai = s => { try { return JSON.parse(s); } catch (e) { return null; } };

async function dokCocok(env, kab4) {
  const o = await env.MEDIA.get(`kemitraan/cocok/${kab4}.json`); if (!o) return null;
  try { const d = await o.json(); return d && Array.isArray(d.masalah) ? d : null; } catch (e) { return null; }
}
async function kelasProfil(env, url, kab4) {   // auto_id -> kelas (P1..P3) dari profil daerah publik; dokumen cocok tidak memuat kelas
  const r = env.ASSETS ? await env.ASSETS.fetch(new Request(new URL(`/data/kemitraan/daerah/${kab4}.json`, url))) : null;
  if (!r?.ok) { r?.body?.cancel(); return {}; }
  try { return Object.fromEntries(((await r.json()).masalah || []).map(m => [m.auto_id, m.kelas ?? null])); } catch (e) { return {}; }
}
const bentukPakar = (p, st) => ({id: p.id, nama: p.nama, kampus: p.kampus, h: p.h, skor: p.skor, pecahan: p.pecahan, km: p.km, status: st ?? "disarankan",
  paper: (p.paper || []).slice(0, 3).map(x => ({judul: x.judul, tahun: x.tahun ?? null, doi: x.doi ?? null, terbitan: x.terbitan ?? null, kutipan: Array.isArray(x.kutipan) ? x.kutipan : [], label: x.label ?? null, catatan: x.catatan ?? null}))});

/* GET /api/kemitraan/daerah/:kab4/pakar[?masalah=<id>] */
async function pakarDaerah(env, req, url, kini, ctx, p) {
  const h = await hakKm(env, req, kini), x = izin(h, ["SA", "ST", "PM", "KK", "BP"]); if (x) return x;
  if (h.peran === "BP" && h.kab4 !== p.kab4) return gagal(403, "kode ini hanya berlaku untuk kabupaten/kota sendiri");
  const qm = url.searchParams.get("masalah");
  if (qm !== null && !RE_ID.test(qm)) return gagal(400, "masalah harus 16 heks");
  const l = await lj(env, h, "kemitraan.baca", 300, kini); if (l) return l;
  const kode = await kodeKab(env, url);
  if (kode && !kode[p.kab4]) return gagal(404, "kab/kota tidak dikenal");
  if (!env.MEDIA) return gagal(503, "penyimpanan belum tersedia");
  let auto = null;
  if (qm !== null) {
    const m = await kmMasalahBaris(env, qm, "kab4, auto_id");
    if (!m || m.kab4 !== p.kab4) return gagal(404, "masalah tidak ditemukan di kab/kota ini");
    if (!m.auto_id) return json({kab: p.kab4, tersedia: false, status: "antre", masalah: [], pesan: "masalah ini belum punya daftar pakar; menunggu pencocokan"});
    auto = m.auto_id;
  }
  const dok = await dokCocok(env, p.kab4);
  if (!dok) return json({kab: p.kab4, tersedia: false, masalah: [], pesan: "belum ada pencocokan pakar untuk kab/kota ini"});
  const [kelas, st] = await Promise.all([kelasProfil(env, url, p.kab4), kmPakarStatusKab(env, p.kab4)]);
  const status = new Map(st.map(r => [`${r.auto_id}|${r.akademisi_id}`, r.status]));
  const masalah = dok.masalah.filter(m => auto === null || m.auto_id === auto).map(m => ({
    auto_id: m.auto_id ?? null, bahaya: m.B, aspek: m.A, judul: m.judul, kelas: kelas[m.auto_id] ?? null, ...(m.sumber ? {sumber: m.sumber, label: m.label ?? null} : {}),
    pakar: (m.pakar || []).slice(0, 10).map(k => bentukPakar(k, status.get(`${m.auto_id}|${k.id}`)))}));
  return json({kab: p.kab4, tersedia: true, dibangun: dok.dibangun ?? null, label_kutipan: dok.label_kutipan ?? null, status: dok.status ?? null, masalah});
}

/* POST /api/kemitraan/masalah/:id/pakar/:aid  {status} */
async function ubahPakar(env, req, url, kini, ctx, p) {
  const h = await hakKm(env, req, kini), x = izin(h, ["SA", "ST"]); if (x) return x;
  const l = await lj(env, h, "kemitraan.pakar", 300, kini); if (l) return l;
  const b = await bacaBody(req, 1024); if (b.galat) return gagal(b.status || 400, b.galat);
  const ke = b.o.status;
  if (typeof ke !== "string" || !STATUS_PAKAR.includes(ke)) return gagal(400, `status harus salah satu dari ${STATUS_PAKAR.join(", ")}`);
  if (!RE_AID.test(p.aid)) return gagal(400, "id pakar tidak sah");
  const m = await kmMasalahBaris(env, p.id, "id, kab4, auto_id, status");
  if (!m) return gagal(404, "masalah tidak ditemukan");
  if (!m.auto_id) return gagal(409, "masalah ini belum punya daftar pakar otomatis");
  if (!MASALAH_BOLEH.includes(m.status)) return gagal(409, `masalah berstatus ${m.status}; pakar baru bisa dihubungi sesudah tervalidasi`);
  if (!env.MEDIA) return gagal(503, "penyimpanan belum tersedia");
  const dok = await dokCocok(env, m.kab4), dm = dok?.masalah.find(z => z.auto_id === m.auto_id);
  const urut = dm ? (dm.pakar || []).slice(0, 10).findIndex(k => k.id === p.aid) : -1;
  if (urut < 0) return gagal(404, "pakar tidak ada di daftar masalah ini");
  const k = dm.pakar[urut], lama = await kmPakarLama(env, m.id, p.aid);
  if (typeof k.skor !== "number" || k.skor < 0 || k.skor > 1) return gagal(409, "skor pakar di dokumen pencocokan tidak sah");
  await kmPakarTulis(env, {id: acak(8), masalah: m.id, aid: p.aid, peringkat: urut + 1, skor: k.skor, pecah: JSON.stringify(k.pecahan && typeof k.pecahan === "object" && !Array.isArray(k.pecahan) ? k.pecahan : {}),
    ke, dari: lama?.status ?? null, dihitung: Date.parse(dok.dibangun) || kini, kini, oleh: h.oleh.slice(0, 80), naik: m.status === "tervalidasi"});
  return json({ok: true, id: m.id, akademisi_id: p.aid, status: ke, peringkat: urut + 1, masalah_status: m.status === "tervalidasi" ? "dicocokkan" : m.status});
}

/* GET /api/kemitraan/masalah/:id: satu masalah + jejak (km_jejak, tertua dulu) + status pakar. oleh dan catatan jejak hanya untuk staf */
async function satuMasalah(env, req, url, kini, ctx, p) {
  const h = await hakKm(env, req, kini), x = izin(h, ["SA", "ST", "PM", "KK"]); if (x) return x;
  const l = await lj(env, h, "kemitraan.baca", 300, kini); if (l) return l;
  const m = await kmMasalahBaris(env, p.id, KOLOM_M);
  if (!m) return gagal(404, "masalah tidak ditemukan");
  const [jj, pk] = await Promise.all([kmMasalahJejak(env, m.id), kmPakarMasalah(env, m.id)]);
  const s = staf(h);
  return json({masalah: bentukM(m, h), pakar: pk, jejak: jj.map(r => s ? r : {tabel: r.tabel, dari: r.dari, ke: r.ke, aksi: r.aksi, waktu: r.waktu})});
}

export function rutePakar() {
  return {
    "GET /api/kemitraan/daerah/:kab4/pakar": pakarDaerah,
    "POST /api/kemitraan/masalah/:id/pakar/:aid": ubahPakar,
    "GET /api/kemitraan/masalah/:id": satuMasalah,
  };
}
