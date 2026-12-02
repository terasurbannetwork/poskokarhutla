/* Pos Komando Digital PO-08: rakit, bekukan, segel, dan baca versi beku ROP dan notulen. Kontrak: data/kajian-bnpb/pos-komando/ALGORITMA.md 7, DESAIN-TEKNIS D8 D9.
   TIDAK menyentuh env.DB: SQL di bagian Pos komando src/hak.js. Pola tulis sekali = src/pb_dokumen.js (R2 onlyIf etagDoesNotMatch "*", sidik SHA-256 dari teks kanonik).
   Nama pemegang jabatan dan penanggung (bawaan sementara Q5: ya) hanya di R2 privat dan cetak staf, di kunci `nama_orang`; Pimpinan membaca salinan tanpa kunci itu.
   Segel jenis `pb` dengan rujukan `po:<jenis>:<id>#<versi>` (bukan `po:<id beku>`: batchBersegel menurunkan `dasar` dari rujukan sebelum `#`, jadi versi baru dapat ditandai "ada versi lebih baru"). */
import {json, gagal} from "./worker.js";
import {batchBersegel} from "./segel.js";
import {PROV} from "./lapor_wilayah.js";
import * as H from "./hak.js";
import {JABATAN} from "./po_konst.js";
import {kanonik, sidikHex, kunciR2, labelWaktuWib} from "./po_hitung.js";

const LABEL = Object.fromEntries(JABATAN.map(j => [j.id, j.label]));
const LABEL_TINGKAT = {pusat: "pusat", provinsi: "provinsi", kabkota: "kab/kota", lapangan: "lapangan"};
const tglWib = ms => new Date(ms + 7 * 36e5).toISOString().slice(0, 10);
const FMT_JSON = "application/json; charset=utf-8";

const pemegang = r => r ? {nama_orang: r.nama ?? null, unit: r.unit_teks ?? null} : null;
const strukturDari = jab => JABATAN.map(j => { const r = jab.find(x => x.jabatan === j.id); return {jabatan: j.id, label: j.label, pemegang: pemegang(r), terisi: !!r}; });

/* isi ROP: periode, rencana, tugas periode itu, jabatan dan pemegang. Angka situasi tidak diketik ulang: hanya penunjuk sitrep beku (D7). */
export async function rakitRop(env, p, pos, periode) {
  const [rencana, tugas, jab] = await Promise.all([H.poRencanaPeriode(env, p, periode.id), H.poTugasDaftar(env, p, pos.id), H.poJabatanTerkini(env, p, pos.id)]);
  return {skema: 1, jenis: "rop", hipotesis_jabatan: true,   // bawaan sementara Q2
    pos: {id: pos.id, tingkat: pos.tingkat, nama: pos.nama, prov: pos.prov, kab4: pos.kab4, kejadian_id: pos.kejadian_id},
    periode: {id: periode.id, nomor: periode.nomor, mulai: periode.mulai, akhir: periode.akhir, sitrep_ref: periode.sitrep_ref},
    rencana: {sasaran: rencana?.sasaran ?? "", strategi: rencana?.strategi ?? "", keselamatan: rencana?.keselamatan ?? "", sumber_daya: rencana?.sumber_daya ?? ""},
    struktur: strukturDari(jab),
    tugas: tugas.filter(t => t.periode_id === periode.id).map(t => ({seksi: t.seksi, judul: t.judul, tenggat: t.tenggat, penanggung: {nama_orang: t.nama ?? null, unit: t.unit_teks ?? null}}))};
}
export async function rakitNotulen(env, p, pos, rapat) {
  const [peserta, butir] = await Promise.all([H.poPesertaDaftar(env, p, rapat.id), H.poNotulenDaftar(env, p, rapat.id)]);
  return {skema: 1, jenis: "notulen",
    pos: {id: pos.id, tingkat: pos.tingkat, nama: pos.nama, prov: pos.prov, kab4: pos.kab4, kejadian_id: pos.kejadian_id},
    rapat: {id: rapat.id, jenis: rapat.jenis, judul: rapat.judul, jadwal: rapat.jadwal, tempat: rapat.tempat},
    peserta: peserta.map(s => ({nama_orang: s.nama ?? null, unit: s.unit_teks ?? null, hadir: s.hadir})),
    butir: butir.map(b => ({no: b.id, jenis: b.jenis, teks: b.teks, mengganti: b.mengganti, tugas_id: b.tugas_id}))};
}

/* sampul segel: tanpa isi dan tanpa nama orang; judul tidak memuat teks bebas; penerbit = lembaga */
const sampul = (jenis, refId, versi, sidik, pos, ket, kini) => ({jenis: "pb", rujukan: `po:${jenis}:${refId}#${versi}`, versi, sidik,
  judul: `${jenis === "rop" ? "Rencana operasi" : "Notulen rapat"} Pos Komando ${LABEL_TINGKAT[pos.tingkat] ?? ""}`.trim().slice(0, 160), wilayah: PROV[pos.prov ?? pos.kab4?.slice(0, 2)] ?? null, periode: ket, penerbit: "BNPB", terbit: kini});

/* Bekukan: versi = max + 1; R2 dulu (pemenang dua pembekuan bersamaan ditentukan R2, yang kalah 409), lalu satu batch po_beku + periode disahkan + jejak + segel.
   ponytail: bila batch D1 gagal sesudah put R2, berkas yatim menahan versi itu dan pembekuan berikutnya 409; pola sama dengan pb_dokumen (perbaikan = hapus yatim manual). */
export async function bekukan(c, p, {jenis, refId, pos, isi, ket, periodeId = null, dummy = 0}) {
  const {env, kini, h} = c;
  if (!env.MEDIA) return gagal(503, "penyimpanan belum tersedia");
  const versi = (await H.poBekuVersiTerakhir(env, p, jenis, refId)) + 1;
  isi.versi = versi; isi.dibekukan = new Date(kini).toISOString();
  const teks = kanonik(isi), sidik = await sidikHex(teks), kunci = kunciR2(jenis, pos.id, refId, versi);
  if (!await env.MEDIA.put(kunci, teks, {onlyIf: {etagDoesNotMatch: "*"}, httpMetadata: {contentType: FMT_JSON}, customMetadata: {dibuat: String(kini)}})) return gagal(409, "versi ini sudah beku dan tidak ditimpa");
  const o = {id: pos.id, oleh: h.oleh, dummy: dummy ? 1 : 0, catatan: `v${versi}`};
  const st = [H.poStmtBeku(env, p, {jenis, refId, versi, sidik, kunci, oleh: h.oleh}, kini)];
  if (periodeId) st.push(H.poStmtPeriodeSah(env, p, periodeId));
  st.push(H.poStmtJejak(env, o, "beku_" + jenis, null, `v${versi}`, kini));
  let kode;
  try { ({kode} = await batchBersegel(env, st, sampul(jenis, refId, versi, sidik, pos, ket, kini), dummy ? 1 : 0, {batch: x => H.poBatchSk(env, x)})); }
  catch (e) {
    if (/UNIQUE|append-only/i.test(String(e?.message))) return gagal(409, "versi ini sudah beku dan tidak ditimpa");
    await env.MEDIA.delete(kunci).catch(() => {});   // best-effort: objek yang baru kita tulis (put tadi non-null) dibuang supaya versi ini tidak tertahan yatim
    throw e;
  }
  return json({jenis, ref_id: refId, versi, sidik12: sidik.slice(0, 12), segel: kode, ukuran: teks.length}, 201);
}
export const ketRop = periode => `P${periode.nomor} ${tglWib(periode.mulai)}`;
export const ketNotulen = rapat => tglWib(rapat.jadwal);

/* ---- baca beku ---- */
const tanpaNama = x => Array.isArray(x) ? x.map(tanpaNama) : x && typeof x === "object" ? Object.fromEntries(Object.entries(x).filter(([k]) => k !== "nama_orang").map(([k, v]) => [k, tanpaNama(v)])) : x;
const esc = s => String(s ?? "").replace(/[&<>"']/g, ch => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[ch]));
const nm = o => esc(o?.nama_orang ?? o?.unit ?? "belum diisi");
/* cetak sederhana dari versi beku; layar cetak A4 berkelas milik PO-12 (public/siklus/posko_cetak.css) */
function html(d, row) {
  const k = `<h1>${d.jenis === "rop" ? "Rencana operasi periode " + esc(d.periode.nomor) : "Notulen rapat: " + esc(d.rapat.judul)}</h1><p>Pos Komando ${esc(LABEL_TINGKAT[d.pos.tingkat])}, versi ${esc(d.versi)}, dibekukan ${esc(d.dibekukan)}, sidik ${esc(row.sidik.slice(0, 12))}</p>`;
  const isi = d.jenis === "rop"
    ? `<p>Periode ${esc(labelWaktuWib(d.periode.mulai))} sampai ${esc(labelWaktuWib(d.periode.akhir))}</p>${["sasaran", "strategi", "keselamatan", "sumber_daya"].map(n => `<h2>${esc(n.replace("_", " "))}</h2><p>${esc(d.rencana[n]) || "belum diisi"}</p>`).join("")}
       <h2>Struktur komando (hipotesis)</h2><ul>${d.struktur.map(s => `<li>${esc(s.label)}: ${s.terisi ? nm(s.pemegang) : "belum diisi"}</li>`).join("")}</ul>
       <h2>Tugas</h2>${d.tugas.length ? `<ul>${d.tugas.map(t => `<li>${esc(LABEL[t.seksi])}: ${esc(t.judul)}, tenggat ${esc(labelWaktuWib(t.tenggat))}, ${nm(t.penanggung)}</li>`).join("")}</ul>` : "<p>belum ada tugas</p>"}`
    : `<p>${esc(labelWaktuWib(d.rapat.jadwal))}${d.rapat.tempat ? ", " + esc(d.rapat.tempat) : ""}</p><h2>Peserta</h2><ul>${d.peserta.map(s => `<li>${nm(s)}${s.hadir === 1 ? ", hadir" : s.hadir === 0 ? ", tidak hadir" : ""}</li>`).join("") || "<li>belum ada peserta</li>"}</ul>
       <h2>Butir</h2><ol>${d.butir.map(b => `<li>[${esc(b.jenis)}] ${esc(b.teks)}</li>`).join("") || "<li>belum ada butir</li>"}</ol>`;
  return `<!doctype html><meta charset="utf-8"><title>${esc(d.jenis)}</title><body>${k}${isi}</body>`;
}
export async function bacaBeku(env, row, fmt, bolehNama) {
  if (!env.MEDIA) return gagal(503, "penyimpanan belum tersedia");
  const o = await env.MEDIA.get(row.kunci_r2); if (!o) return gagal(404, "berkas tidak ada");
  const d = JSON.parse(await o.text()), v = bolehNama ? d : tanpaNama(d);
  const kepala = {"cache-control": "private, no-store", "x-content-type-options": "nosniff", "content-security-policy": "sandbox", "x-robots-tag": "noindex, nofollow"};
  if (fmt === "html") return new Response(html(v, row), {headers: {...kepala, "content-type": "text/html; charset=utf-8"}});
  return new Response(JSON.stringify({id: row.id, jenis: row.jenis, versi: row.versi, sidik: row.sidik, tanpa_nama: !bolehNama, isi: v}), {headers: {...kepala, "content-type": FMT_JSON}});
}
