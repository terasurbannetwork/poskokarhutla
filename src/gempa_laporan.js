/* Laporan Khusus Gempa otomatis dari cloud (pemilik 1 Des 2026: "ketika ada gempa, langsung generate laporan gempa", tanpa Mac mini atau laptop).
   1. picuLaporanGempa: gempa BMKG M5 ke atas ATAU dirasakan apa pun, umur paling lama 6 jam, yang belum dipicu -> workflow_dispatch
      laporan-gempa.yml {waktu, id}. Dipanggil perbaruiGempa (src/gempa.js) HANYA bila katalog berubah (baris baru/berubah; tanpa baca D1
      tambahan di menit yang diam, gerbang-anggaran-cf), plus cadangan sejam sekali di scheduled() untuk picu yang gagal.
      Workflow menunggu sampai 5 menit sesudah gempa supaya daftar dirasakan BMKG sempat masuk. D1 lewat hak.js (gempaLayakLapor).
      Penanda yang sudah dipicu disimpan di R2 mesin/laporan_gempa.json (bukan D1: kuota tulis); dibersihkan sesudah 2 hari.
      Penanda belum ada (pemasangan pertama) = hanya diisi, tanpa memicu, supaya gempa lama tidak membanjiri laporan. Paling banyak 3 picu per panggilan.
   2. POST /api/gempa/laporan-siap (Bearer PIPA_TOKEN) dari workflow sesudah PDF dan PPTX ter-commit dan terunggah ke Drive, atau sesudah gagal:
      email ke LAPORAN_GEMPA_EMAIL (secret Worker, beberapa alamat dipisah koma; alamat tidak pernah di repo karena repo publik).
      Tautan hanya berkas https drive.google.com/file/d/.../view dan halaman github.com repo ini. */
import {json, gagal, bacaBody} from "./worker.js";
import {periksaToken} from "./pipa.js";
import {kirimEmail} from "./keluar.js";
import {gempaLayakLapor, pelakuSistem} from "./hak.js";

const MENIT = 60e3, JAM = 60 * MENIT, HARI = 24 * JAM;
const PENANDA = "mesin/laporan_gempa.json", WORKFLOW = "laporan-gempa.yml", REPO = "terasurbannetwork/poskokarhutla";
export const UMUR_MAKS = 6 * JAM, MAKS_PICU = 3;

/* baris D1 -> layak dilaporkan: BMKG (bukan USGS saja), M5 ke atas atau ada daftar dirasakan */
export const layak = r => r.sumber !== "usgs" && (r.m >= 5 || !!(r.dirasakan && String(r.dirasakan).trim()));

export async function picuLaporanGempa(env, kini = Date.now(), f = fetch) {
  if (!env.GITHUB_TOKEN) return {lewat: "tanpa GITHUB_TOKEN"};
  const baris = (await gempaLayakLapor(env, pelakuSistem, kini - UMUR_MAKS, kini + 5 * MENIT)).filter(layak);
  const obj = await env.MEDIA.get(PENANDA);
  let dipicu = null;
  if (obj) try { const o = JSON.parse(await obj.text()); dipicu = o && o.dipicu && typeof o.dipicu === "object" ? o.dipicu : null; } catch { dipicu = null; }   // rusak = isi ulang tanpa memicu, bukan memicu ulang 6 jam
  const simpanPenanda = d => env.MEDIA.put(PENANDA, JSON.stringify({dipicu: d, diperbarui: kini}), {httpMetadata: {contentType: "application/json"}});
  if (dipicu === null) {   // pemasangan pertama atau penanda rusak: gempa yang sudah ada dianggap lewat
    await simpanPenanda(Object.fromEntries(baris.map(r => [r.id, kini])));
    return {awal: baris.length};
  }
  const hasil = {dipicu: 0, gagal: 0};
  let berubah = false;
  for (const [id, w] of Object.entries(dipicu)) if (!(w > kini - 2 * HARI)) { delete dipicu[id]; berubah = true; }
  for (const r of baris) {
    if (dipicu[r.id]) continue;
    if (hasil.dipicu + hasil.gagal >= MAKS_PICU) break;
    let res;
    try {
      res = await f(`https://api.github.com/repos/${REPO}/actions/workflows/${WORKFLOW}/dispatches`, {method: "POST", signal: AbortSignal.timeout(8000),
        headers: {authorization: `Bearer ${env.GITHUB_TOKEN}`, accept: "application/vnd.github+json", "x-github-api-version": "2022-11-28", "user-agent": "laporan-gempa", "content-type": "application/json"},
        body: JSON.stringify({ref: "main", inputs: {waktu: new Date(r.t).toISOString(), id: r.id.slice(0, 120)}})});
    } catch (e) { res = {status: "galat " + (e?.name || "jaringan")}; }   // galat jaringan/timeout tidak boleh membuang penanda gempa yang sudah dipicu di putaran ini
    res.body?.cancel().catch(() => {});
    if (res.status === 204) { dipicu[r.id] = kini; berubah = true; hasil.dipicu++; }
    else { hasil.gagal++; console.error("laporan gempa picu", r.id, res.status); }   // dicoba lagi menit berikutnya selama umur <= 6 jam
  }
  if (berubah) await simpanPenanda(dipicu);
  return hasil;
}

const TAUTAN_SAH = /^(https:\/\/drive\.google\.com\/file\/d\/[\w-]{1,200}\/view|https:\/\/github\.com\/terasurbannetwork\/poskokarhutla\/[^\s<>"']{1,400})$/;   // hanya bentuk yang dibuat workflow: berkas Drive dan halaman repo ini
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const teks = (v, maks) => typeof v === "string" && v.trim() && v.length <= maks ? v.replace(/[\r\n\t]+/g, " ").trim() : null;   // satu baris: masuk subject email

/* body -> {judul, waktu, tautan: [{label, url}], gagal} atau {galat} */
export function uraiSiap(o) {
  const judul = teks(o?.judul, 200), waktu = teks(o?.waktu, 80), salah = o?.gagal == null ? null : teks(o.gagal, 500);
  if (!judul) return {galat: "judul wajib, paling panjang 200 huruf"};
  if (o?.gagal != null && !salah) return {galat: "gagal harus teks paling panjang 500 huruf"};
  const t = Array.isArray(o?.tautan) ? o.tautan : [];
  if (t.length > 6) return {galat: "tautan paling banyak 6"};
  const tautan = [];
  for (const x of t) {
    const label = teks(x?.label, 60), url = typeof x?.url === "string" && TAUTAN_SAH.test(x.url) ? x.url : null;
    if (!label || !url) return {galat: "tiap tautan butuh label (<= 60 huruf) dan url berkas drive.google.com atau halaman github.com repo ini"};
    tautan.push({label, url});
  }
  return {judul, waktu, tautan, gagal: salah};
}

export function emailSiap({judul, waktu, tautan, gagal}) {
  const subject = gagal ? `Gagal: ${judul}` : judul;
  const diDrive = tautan.some(x => x.url.startsWith("https://drive.google.com/"));
  const baris = gagal ? [`Laporan gempa otomatis gagal: ${gagal}`]
    : [diDrive ? "Laporan gempa otomatis sudah jadi dan terunggah ke Drive." : "Laporan gempa otomatis sudah jadi, tetapi belum terunggah ke Drive."];
  if (waktu) baris.push(`Waktu gempa: ${waktu}`);
  const text = [...baris, "", ...tautan.map(x => `${x.label}: ${x.url}`)].join("\n");
  const html = `<p>${baris.map(esc).join("<br>")}</p>` + (tautan.length ? `<ul>${tautan.map(x => `<li><a href="${esc(x.url)}">${esc(x.label)}</a></li>`).join("")}</ul>` : "");
  return {subject, text, html};
}

async function laporanSiap(env, req) {
  const tolak = await periksaToken(env, req); if (tolak) return tolak;
  const b = await bacaBody(req, 8192); if (b.galat) return gagal(b.status || 400, b.galat);
  const u = uraiSiap(b.o); if (u.galat) return gagal(400, u.galat);
  const ke = String(env.LAPORAN_GEMPA_EMAIL || "").split(",").map(s => s.trim()).filter(s => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s)).slice(0, 5);
  if (!ke.length) return json({ok: true, lewat: "LAPORAN_GEMPA_EMAIL belum dipasang"});
  if (!env.EMAIL_API_KEY) return json({ok: true, lewat: "EMAIL_API_KEY belum dipasang"});
  try { await kirimEmail(env, ke, emailSiap(u)); } catch (e) { console.error("laporan gempa email", e.message); return gagal(502, "email gagal dikirim"); }
  return json({ok: true, terkirim: ke.length});
}

export const RUTE_GEMPA_LAPORAN = {
  "POST /api/gempa/laporan-siap": (env, req) => laporanSiap(env, req),
};
