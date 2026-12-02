/* Kemitraan Kampus KM-C08 (src/kemitraan_pakar.js, src/hak.js km*Pakar*) di atas worker utuh (Miniflare), D1 lokal, R2 dan aset public/ sungguhan.
   Dijaga: GET daerah/:kab4/pakar (hak per peran: BP kab lain 403, tamu 401, KK dan PM boleh; data dari R2 cocok apa adanya, tanpa karangan, tanpa kontak; kelas dari profil daerah; ?masalah= menyaring;
   masalah tanpa auto_id = antre; R2 kosong = tersedia false); POST masalah/:id/pakar/:aid (hanya ST, status sah, pakar harus ada di daftar, masalah wajib tervalidasi ke atas, tervalidasi menjadi dicocokkan
   bersama jejak, ulang tidak menggandakan baris); GET masalah/:id (hak, jejak, oleh disembunyikan dari non-staf); GET saya untuk BP memuat kab4 dan kode_id.
   Jalankan: node --test tests/warga/kemitraan_pakar.test.mjs */
import assert from "node:assert/strict";
import {siapkan, berantai, ADMIN, MOD2} from "./_bnpb.mjs";
import {badanPanjang} from "./_bantu.mjs";
import "../../src/worker.js";

const U = await siapkan("uji-km-pakar", {r2: true}), uji = berantai();
const SAMA = {origin: "http://bnpb.lokal"}, PB = {"x-pb": "1"}, ST = {...MOD2, ...SAMA};
let ipN = 0; const ip = () => ({"cf-connecting-ip": `10.9.${Math.floor(++ipN / 250)}.${ipN % 250}`});
const A = (m, j, b, h = {}) => U.api(m, j, b, {...ip(), ...h});
const n = (t, w) => U.n(t, w);
const R2 = await U.mf.getR2Bucket("MEDIA");
const PDF = new Uint8Array([...new TextEncoder().encode("%PDF-1.4\n1 0 obj<<>>endobj\n"), ...Array(300).fill(65)]);
const pakar = (id, nama, kampus, skor) => ({id, nama, kampus, h: 12, skor, pecahan: {teks: 0.9, R: 1, L: 1, Q: 0.5, J: 0.5, E: 0}, bm25_mentah: 3.1, km: 12.5,
  paper: [{judul: "Banjir sungai uji", tahun: 2022, doi: "10.1234/uji", terbitan: "Jurnal Uji", kutipan: ["Normalisasi sungai menurunkan genangan."], label: "Kutipan dari abstrak, bukan rekomendasi BNPB", catatan: null}]});
const DOK = {v: 1, kab: "6211", dibangun: "2026-11-05", label_kutipan: "Kutipan dari abstrak, bukan rekomendasi BNPB", status: "Belum diuji", rekam_dimuat: false,
  masalah: [{auto_id: "auto-6211-banjir-A1", B: "banjir", A: "A1", judul: "Kejadian banjir meningkat", bm25_maks: 3.1, pakar: [pakar("A5000001", "Dr. Uji Satu", "UA", 0.81), pakar("A5000002", "Dr. Uji Dua", "UB", 0.7)]}]};
await R2.put("kemitraan/cocok/6211.json", JSON.stringify(DOK));

async function kodeBP(kab4) {
  const r = await A("POST", "/api/kemitraan/bpbd-kode", {kab4, nama: "Petugas BPBD Uji", berlaku_hari: 30}, ST); assert.equal(r.s, 201, r.t);
  return {"x-kode": r.j.kode, ...SAMA};
}
let nStaf = 0;
async function stafBaru(peran) {
  const r = await A("POST", "/api/staf/admin/buat", {nama: "Staf Uji", nip: `1984${++nStaf}0012005`, unit: "Direktorat Uji", email: `pk${nStaf}@bnpb.go.id`, wa: "081234567890", peran, wilayah: []}, {...ADMIN, ...SAMA});
  assert.equal(r.s, 201, r.t);
  const m = await A("POST", "/api/staf/masuk", {username: r.j.username, sandi: r.j.sandi}), cookie = m.h.get("set-cookie").split(";")[0];
  assert.equal((await A("POST", "/api/staf/gantisandi", {}, {cookie, ...PB})).s, 200);
  return {cookie, ...PB, ...SAMA};
}
async function kunciKK() {
  const d = {nama: "Universitas Pakar Uji Raya", singkatan: "UPU", jenis: "ptn", prov: "62", pic_nama: "Koordinator", pic_jabatan: "Dosen", pic_email: "kk-pakar@kampus.ac.id", pic_wa: "081270018888", setuju: true};
  const f = new FormData(); f.append("data", JSON.stringify(d)); f.append("surat", new File([PDF], "surat.pdf", {type: "application/pdf"}));
  const {body, headers} = await badanPanjang(f);
  assert.equal((await U.mf.dispatchFetch("http://bnpb.lokal/api/kemitraan/daftar/kampus", {method: "POST", headers: {...headers, ...ip()}, body})).status, 201);
  const id = (await U.DB.prepare("SELECT id FROM institusi WHERE nama = ?").bind(d.nama).first()).id;
  const s = await A("POST", `/api/kemitraan/kampus/${id}`, {aksi: "setujui", peran: "mitra"}, ST); assert.equal(s.s, 200, s.t);
  assert.equal((await A("POST", "/api/kemitraan/atur-sandi", {token: s.j.token, sandi: "sandi-pakar-uji"}, SAMA)).s, 200);
  const m = await A("POST", "/api/kemitraan/masuk", {email: d.pic_email, sandi: "sandi-pakar-uji"}, SAMA); assert.equal(m.s, 200, m.t);
  return {cookie: m.h.get("set-cookie").split(";")[0], "x-km": "1", ...SAMA};
}
let BP, BP_LAIN, PM, KK, M_OTO, M_MANUAL;
const PAKAR = (kab, q = "") => `/api/kemitraan/daerah/${kab}/pakar${q}`;

uji("siapkan akun; masalah otomatis diambil, masalah manual dibuat; GET saya BP memuat kab4 dan kode_id", async () => {
  BP = await kodeBP("6211"); BP_LAIN = await kodeBP("6210"); PM = await stafBaru(["pimpinan"]); KK = await kunciKK();
  const r = await A("POST", "/api/kemitraan/masalah/ambil", {auto_id: "auto-6211-banjir-A1"}, ST); assert.equal(r.s, 201, r.t); M_OTO = r.j.id;
  const o = await A("POST", "/api/kemitraan/masalah", {bahaya: "banjir", aspek: "A1", judul: "Banjir manual BPBD uji", uraian: "Genangan banjir sungai berulang tiap musim hujan dan merendam permukiman, penyebab lokalnya belum pernah dipetakan oleh siapa pun.", kab4: "6211"}, ST);
  assert.equal(o.s, 201, o.t); M_MANUAL = o.j.id;
  const s = await A("GET", "/api/kemitraan/saya", undefined, BP); assert.equal(s.s, 200, s.t);
  assert.equal(s.j.profil.kab4, "6211"); assert.equal(s.j.profil.kode_id, (await U.DB.prepare("SELECT id FROM km_bpbd_kode WHERE kab4 = '6211' ORDER BY dibuat DESC LIMIT 1").first()).id);
  assert.ok(!JSON.stringify(s.j).includes(BP["x-kode"]), "kode mentah tidak dikembalikan");
});

uji("GET pakar daerah: hak per peran dan isi dari R2 apa adanya (tanpa kontak), kelas dari profil daerah", async () => {
  assert.equal((await A("GET", PAKAR("6211"), undefined, SAMA)).s, 401, "tamu");
  assert.equal((await A("GET", PAKAR("6211"), undefined, BP_LAIN)).s, 403, "BP kab lain");
  for (const [nama, h] of [["ST", ST], ["PM", PM], ["KK", KK], ["BP", BP]]) {
    const r = await A("GET", PAKAR("6211"), undefined, h); assert.equal(r.s, 200, nama + r.t);
    assert.equal(r.j.tersedia, true); assert.equal(r.j.masalah.length, 1);
    const m = r.j.masalah[0]; assert.equal(m.kelas, "P2"); assert.equal(m.pakar.length, 2);
    assert.deepEqual([m.pakar[0].id, m.pakar[0].nama, m.pakar[0].kampus, m.pakar[0].status], ["A5000001", "Dr. Uji Satu", "UA", "disarankan"]);
    assert.equal(m.pakar[0].paper[0].doi, "10.1234/uji"); assert.deepEqual(m.pakar[0].paper[0].kutipan, ["Normalisasi sungai menurunkan genangan."]);
    assert.ok(!/email|wa\b|kontak|bm25_mentah/i.test(JSON.stringify(r.j)), "tanpa kontak dan tanpa angka mentah");
  }
  const kosong = await A("GET", PAKAR("6210"), undefined, ST); assert.equal(kosong.s, 200); assert.equal(kosong.j.tersedia, false); assert.deepEqual(kosong.j.masalah, []);
  assert.equal((await A("GET", PAKAR("9999"), undefined, ST)).s, 404, "kab tak dikenal");
  assert.equal((await A("GET", PAKAR("62"), undefined, ST)).s, 404, "pola kab4 salah");
  assert.equal((await A("GET", PAKAR("6211", "?masalah=xyz"), undefined, ST)).s, 400);
  assert.equal((await A("GET", PAKAR("6211", `?masalah=${"0".repeat(16)}`), undefined, ST)).s, 404);
  assert.equal((await A("GET", PAKAR("6211", `?masalah=${M_MANUAL}`), undefined, ST)).j.status, "antre", "masalah tanpa auto_id");
  const oto = await A("GET", PAKAR("6211", `?masalah=${M_OTO}`), undefined, ST); assert.equal(oto.j.masalah.length, 1);
  assert.equal((await A("GET", PAKAR("6211", `?masalah=${M_OTO}`), undefined, BP_LAIN)).s, 403);
});

uji("POST status pakar: hanya ST/SA; masukan liar 400; pakar di luar daftar 404; masalah ditelaah 409", async () => {
  const P = (id, aid, b, h = ST) => A("POST", `/api/kemitraan/masalah/${id}/pakar/${aid}`, b, h);
  for (const [nama, h, s] of [["BP", BP, 403], ["PM", PM, 403], ["KK", KK, 403], ["tamu", SAMA, 401]]) assert.equal((await P(M_OTO, "A5000001", {status: "dihubungi"}, h)).s, s, nama);
  for (const b of [{}, {status: "lulus"}, {status: 3}]) assert.equal((await P(M_OTO, "A5000001", b)).s, 400, JSON.stringify(b));
  assert.equal((await P("0".repeat(16), "A5000001", {status: "dihubungi"})).s, 404, "masalah tak ada");
  assert.equal((await P(M_MANUAL, "A5000001", {status: "dihubungi"})).s, 409, "tanpa auto_id");
  assert.equal((await P(M_OTO, "A5000001", {status: "dihubungi"})).s, 409, "masalah masih ditelaah");
  const v = await A("POST", `/api/kemitraan/masalah/${M_OTO}/status`, {ke: "tervalidasi", nilai: {U: 3, C: 2, R: 1, J: 2}}, ST); assert.equal(v.s, 200, v.t);
  assert.equal((await P(M_OTO, "A5999999", {status: "dihubungi"})).s, 404, "pakar tidak ada di daftar");
  assert.equal(await n("km_masalah_pakar"), 0);
});

uji("POST status pakar sah: baris dibuat dengan peringkat dan skor dari R2, masalah menjadi dicocokkan bersama jejak, ulang mengganti tanpa menggandakan", async () => {
  const P = (aid, b) => A("POST", `/api/kemitraan/masalah/${M_OTO}/pakar/${aid}`, b, ST);
  const r = await P("A5000002", {status: "dihubungi"}); assert.equal(r.s, 200, r.t); assert.equal(r.j.peringkat, 2); assert.equal(r.j.masalah_status, "dicocokkan");
  const b = await U.DB.prepare("SELECT peringkat, skor, status, pecah FROM km_masalah_pakar WHERE masalah_id = ? AND akademisi_id = 'A5000002'").bind(M_OTO).first();
  assert.deepEqual([b.peringkat, b.skor, b.status], [2, 0.7, "dihubungi"]); assert.equal(JSON.parse(b.pecah).teks, 0.9);
  assert.equal((await U.DB.prepare("SELECT status FROM km_masalah WHERE id = ?").bind(M_OTO).first()).status, "dicocokkan");
  assert.equal(await n("km_jejak", `baris = '${M_OTO}' AND aksi = 'cocok'`), 1);
  assert.equal(await n("km_jejak", `baris = '${M_OTO}:A5000002' AND aksi = 'status'`), 1);
  assert.equal((await P("A5000002", {status: "bersedia"})).s, 200);
  assert.equal(await n("km_masalah_pakar", `masalah_id = '${M_OTO}'`), 1, "upsert, bukan baris ganda");
  assert.equal(await n("km_jejak", `baris = '${M_OTO}' AND aksi = 'cocok'`), 1, "dicocokkan hanya sekali");
  const j = await U.DB.prepare("SELECT dari, ke FROM km_jejak WHERE baris = ? AND aksi = 'status' ORDER BY id DESC").bind(`${M_OTO}:A5000002`).first();
  assert.deepEqual({...j}, {dari: "dihubungi", ke: "bersedia"});
  const g = await A("GET", PAKAR("6211", `?masalah=${M_OTO}`), undefined, KK);
  assert.equal(g.j.masalah[0].pakar.find(p => p.id === "A5000002").status, "bersedia"); assert.equal(g.j.masalah[0].pakar.find(p => p.id === "A5000001").status, "disarankan");
});

uji("GET masalah/:id: ST, PM, KK, SA membaca; BP dan tamu ditolak; jejak berurutan; oleh dan catatan hanya untuk staf", async () => {
  const G = (id, h) => A("GET", `/api/kemitraan/masalah/${id}`, undefined, h);
  for (const [nama, h, s] of [["BP", BP, 403], ["tamu", SAMA, 401]]) assert.equal((await G(M_OTO, h)).s, s, nama);
  assert.equal((await G("0".repeat(16), ST)).s, 404);
  const st = await G(M_OTO, ST); assert.equal(st.s, 200, st.t);
  assert.equal(st.j.masalah.id, M_OTO); assert.equal(st.j.masalah.status, "dicocokkan"); assert.equal(st.j.pakar.length, 1);
  const aksi = st.j.jejak.map(x => x.aksi); assert.ok(aksi.includes("ambil") && aksi.includes("cocok") && aksi.includes("status"), aksi.join());
  assert.ok(st.j.jejak.every((x, i, a) => !i || a[i - 1].waktu <= x.waktu), "urut waktu");
  assert.ok(st.j.jejak.every(x => typeof x.oleh === "string"));
  for (const [nama, h] of [["PM", PM], ["KK", KK]]) {
    const r = await G(M_OTO, h); assert.equal(r.s, 200, nama);
    assert.ok(r.j.jejak.length && r.j.jejak.every(x => !("oleh" in x) && !("catatan" in x)), nama + ": jejak tanpa pelaku");
    assert.ok(!("pengaju" in r.j.masalah), nama + ": tanpa pengaju");
  }
  assert.equal((await G(M_OTO, {...ADMIN, ...SAMA})).s, 200, "SA");
});
