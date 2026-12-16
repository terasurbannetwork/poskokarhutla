/* Fungsi murni Pantau Dalops v2 (public/bnpb/dalops_v2_hitung.js, data/kajian-bnpb/dalops-v2/ALGORITMA.md, RENCANA-UJI U1-U8).
   Hitungan lama dipanggil dari DalopsHitung dan DalopsKarhutla yang asli, tidak dipalsukan, supaya v2 tidak bisa menyimpang diam-diam.
   Jalan: node --test tests/bnpb/dalops_v2.test.mjs */
import {test} from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import "../../public/bnpb/dalops_hitung.js";
import "../../public/bnpb/dalops_karhutla.js";
import "../../public/bnpb/dalops_v2_hitung.js";
const H = globalThis.DalopsHitung, KH = globalThis.DalopsKarhutla, V = globalThis.DalopsV2Hitung, HARI = "2026-12-10";
const PROV = {"11": "Aceh", "33": "Jawa Tengah", "62": "Kalimantan Tengah"};
const K = (id, prov_kode, kab, mulai, terakhir, surut, x = {}) => ({id, prov: PROV[prov_kode], prov_kode, kab: ["Kab. " + kab], kab_kode: [prov_kode + "|" + kab], mulai, pertama: mulai, terakhir,
  kk: null, jiwa: null, mengungsi: null, rumah_terendam: null, tinggi_cm: null, surut, kondisi: "", ...x});

test("U1 periode: aturan sama dengan v1 (n hari terakhir, atau rentang hidup kejadian bersinggungan)", () => {
  const x = {mulai: "2026-12-01", terakhir: "2026-12-04"};
  assert.equal(V.dalamPeriode(H, x, HARI, {hari: 7}), true, "6 hari lalu masuk 7 hari");
  assert.equal(V.dalamPeriode(H, x, HARI, {hari: 3}), false);
  assert.equal(V.dalamPeriode(H, x, HARI, {dari: "2026-12-03", sampai: "2026-12-05"}), true, "bersinggungan di ujung");
  assert.equal(V.dalamPeriode(H, x, HARI, {dari: "2026-12-05", sampai: "2026-12-09"}), false);
  assert.equal(V.dalamPeriode(H, x, HARI, {}), false, "periode kosong tidak meloloskan apa pun");
});

test("U2 baris logbook: null bila data belum termuat, berlangsung = belum surut, jenis dan sumber tercatat", () => {
  assert.equal(V.barisLogbook(H, "banjir", null, {hari: 7}), null, "belum termuat bukan kosong");
  assert.deepEqual(V.barisLogbook(H, "banjir", {hari: HARI, kejadian: []}, {hari: 7}), []);
  const d = {hari: HARI, kejadian: [K("a", "33", "Demak", "2026-12-08", "2026-12-10", false, {jiwa: 1200}), K("b", "33", "Kudus", "2026-12-01", "2026-12-02", true)]};
  const xs = V.barisLogbook(H, "banjir", d, {hari: 7});
  assert.deepEqual(xs.map(x => [x.nama, x.jn, x.sumber, x.berlangsung]), [["Demak", "banjir", "logbook", true]], "Kudus surut 8 hari lalu di luar periode");
});

test("U3 baris karhutla dari rakit asli: berlangsung = belum padam, provinsi dinamai, kabar BPBD jadi tanggal terakhir", () => {
  const kab = {hari: ["2026-12-08", "2026-12-09", "2026-12-10"], kab: {"62|Pulang Pisau": {nama: "Pulang Pisau", prov: "62", d: [[1, 40, 12], [2, 55, 20]]}, "62|Kapuas": {nama: "Kapuas", prov: "62", d: [[2, 10, 0]]}}};
  const xs = V.barisKarhutla(KH, kab, {kejadian: [{kab_kode: ["62|Kapuas"], terakhir: "2026-12-09"}]}, {hari: 7}, PROV);
  const pp = xs.find(x => x.nama === "Pulang Pisau"), kp = xs.find(x => x.nama === "Kapuas");
  assert.deepEqual([pp.berlangsung, pp.belum, pp.lama, pp.prov, pp.terakhir], [true, 20, 2, "Kalimantan Tengah", null]);
  assert.deepEqual([kp.berlangsung, kp.terakhir, kp.sumber], [false, "2026-12-09", "satelit"]);
  assert.equal(V.barisKarhutla(KH, null, {}, {hari: 7}), null);
});

test("U4 gunung api: hanya level Waspada sampai Awas, kode provinsi dari nama PVMBG, kata status apa adanya", () => {
  const xs = V.barisGunung({gunung: [{nama: "Merapi", prov: "Jawa Tengah", level: 3, kode: "MER"}, {nama: "Kerinci", prov: "Jambi", level: 1}, {nama: "Seulawah", prov: "aceh", level: 2}]}, PROV);
  assert.deepEqual(xs.map(x => [x.nama, x.prov_kode, x.status, x.berlangsung]), [["Gunung Merapi", "33", "Siaga", true], ["Gunung Seulawah", "11", "Waspada", true]]);
  assert.equal(V.barisGunung(null, PROV), null);
});

test("kunci baris unik lintas jenis di kab yang sama", () => {
  const d = {hari: HARI, kejadian: [K("a", "33", "Demak", "2026-12-08", "2026-12-10", false)]};
  const k = [...V.barisLogbook(H, "banjir", d, {hari: 7}), ...V.barisLogbook(H, "longsor", d, {hari: 7})].map(V.kunciBaris);
  assert.equal(new Set(k).size, 2, k.join(" , "));
  assert.equal(V.kunciBaris({jn: "gunungapi", kunci: "ga|MER"}), "gunungapi|ga|MER");
});

test("U5 urut kegentingan: berlangsung, korban, darurat atau level 3+, mengungsi, jiwa, lama, lalu nama", () => {
  const xs = [{nama: "B", berlangsung: false, jiwa: 9e9}, {nama: "C", berlangsung: true, jiwa: 10}, {nama: "D", berlangsung: true, md: 1, jiwa: 1}, {nama: "A", berlangsung: true, jiwa: 10},
    {nama: "E", berlangsung: true, level: 3}, {nama: "F", berlangsung: true, mengungsi: 5}];
  assert.deepEqual(xs.sort(V.urutGenting).map(x => x.nama), ["D", "E", "F", "A", "C", "B"]);
});

test("U6 ubin: logbook dijumlah lintas jenis, satelit terpisah, kosong = null bukan 0, baris provinsi tidak dihitung kab", () => {
  const xs = [
    {jn: "banjir", sumber: "logbook", berlangsung: true, kab_kode: "33|Demak", jiwa: 100, mengungsi: null, md: 1, hilang: null},
    {jn: "longsor", sumber: "logbook", berlangsung: true, kab_kode: "33|Demak", jiwa: 20, mengungsi: null, md: null, hilang: null},
    {jn: "gempa", sumber: "logbook", berlangsung: true, kab_kode: "33|(provinsi)", jiwa: null, mengungsi: null, md: null, hilang: null},
    {jn: "banjir", sumber: "logbook", berlangsung: false, kab_kode: "33|Kudus", jiwa: 5, mengungsi: null},
    {jn: "karhutla", sumber: "satelit", berlangsung: true, kab_kode: "62|Kapuas", belum: 12.5}, {jn: "karhutla", sumber: "satelit", berlangsung: false, kab_kode: "62|Katingan", belum: 0}];
  const u = V.ubin(xs, 4);
  assert.deepEqual(u, {kab: 1, jiwa: 125, mengungsi: null, korban: 1, khtKab: 1, khtHa: 12.5, tanya: 4});
  assert.deepEqual(V.ubin([], 0), {kab: 0, jiwa: null, mengungsi: null, korban: null, khtKab: 0, khtHa: null, tanya: 0});
  assert.equal(V.kabSah("33|(provinsi)"), false); assert.equal(V.kabSah(""), false); assert.equal(V.kabSah("33|Demak"), true);
});

test("U7 antrean Perlu ditanya: logbook lewat H.perluDitanya, karhutla lewat KH.perluDitanya, kemungkinan selesai paling atas", () => {
  const banjir = V.barisLogbook(H, "banjir", {hari: HARI, kejadian: [
    K("a", "33", "Demak", "2026-12-05", "2026-12-07", false, {kk: 1, jiwa: 2, tinggi_cm: 30}),
    K("b", "33", "Pati", "2026-12-09", "2026-12-10", false, {kk: 1, jiwa: 2, tinggi_cm: 30, luar: {label: "mungkin_selesai", bukti: []}}),
    K("c", "33", "Kudus", "2026-12-10", "2026-12-10", false, {kk: 3, jiwa: 4, tinggi_cm: 10})]}, {hari: 7});
  const kh = [{jn: "karhutla", nama: "Kapuas", padam: false, belum: 3, kabar: null}];
  const q = V.antrean(H, KH, {banjir, karhutla: kh});
  /* Kudus berkabar hari ini dan angkanya lengkap: tidak ditanya. Kapuas belum pernah berkabar (umur kosong = paling lama) di atas Demak (3 hari) */
  assert.deepEqual(q.map(x => [x.nama, x.jn]), [["Pati", "banjir"], ["Kapuas", "karhutla"], ["Demak", "banjir"]]);
  assert.ok(q.find(x => x.nama === "Kapuas").umur === null, "karhutla tanpa kabar BPBD: umur null");
  assert.deepEqual(V.alasan(q.find(x => x.nama === "Kapuas")), [["Belum ada kabar BPBD", "bad"]]);
  const aD = V.alasan(q.find(x => x.nama === "Demak"));
  assert.ok(aD.some(([t]) => t === "Kabar 3 hari lalu"));
  const kd = aD.find(([t]) => /data belum ada$/.test(t));
  assert.ok(kd && /KK pengungsi/.test(kd[2]), "data yang belum ada diringkas jadi satu chip, rinciannya di title");
});

test("U8 pesan WA gabungan: hanya baris logbook, lewat H.pesanKurang, kondisi terkini selalu diminta", () => {
  const xs = [{jn: "banjir", nama: "Demak", prov: "Jawa Tengah", mulai: "2026-12-05", terakhir: "2026-12-07", kurangData: ["kk", "upaya"]},
    {jn: "karhutla", nama: "Kapuas", prov: "Kalimantan Tengah", terakhir: null}];
  const t = V.pesanTanya(H, xs, null);
  assert.match(t, /\*Jawa Tengah\*/); assert.match(t, /Demak, banjir sejak 5 Des \(kabar terakhir 7 Des\): kondisi terkini, KK terdampak, upaya penanganan/);
  assert.doesNotMatch(t, /Kapuas/, "karhutla dikirim per baris dengan angka satelit");
  assert.equal(V.pesanTanya(H, [xs[1]], null), "", "tanpa baris logbook tidak ada pesan");
});

test("prakiraan: Siaga ke atas bawaan, Waspada bila diminta, tanda sudah ada kejadian", () => {
  const st = {hari: ["2026-12-11", "2026-12-12", "2026-12-13"], kec: {"33|Demak|Wedung": {b: [1, 2, null], l: [0, 0, 0]}, "33|Kudus|Jati": {b: [1, 1, 0], l: [0, 0, 0]}}};
  const xs = V.prakiraan(H, st, {banjir: [{kab_kode: "33|Demak"}]});
  assert.deepEqual(xs.map(x => [x.nama, x.jn, x.maks, x.sudah]), [["Demak", "banjir", 2, true]]);
  assert.equal(V.prakiraan(H, st, {}, 1).filter(x => x.jn === "banjir").length, 2);
  assert.equal(V.prakiraan(H, null, {}), null, "prakiraan belum termuat bukan kosong");
});

test("saring dan alamat: jenis, provinsi, cari tanpa aksen; alamat dibaca ulang sama dan nilai asing ditolak", () => {
  const xs = [{jn: "banjir", prov_kode: "33", nama: "Demak", prov: "Jawa Tengah"}, {jn: "longsor", prov_kode: "11", nama: "Gayo Lues", prov: "Aceh"}];
  assert.deepEqual(V.saring(xs, {jenis: ["banjir"]}).map(x => x.nama), ["Demak"]);
  assert.deepEqual(V.saring(xs, {prov: "11"}).map(x => x.nama), ["Gayo Lues"]);
  assert.deepEqual(V.saring(xs, {cari: "gayó"}).map(x => x.nama), ["Gayo Lues"]);
  const s = {per: 0, dari: "2026-12-01", sampai: "2026-12-10", jenis: ["banjir", "longsor"], prov: "33", cari: "demak", tab: "tanya"};
  assert.deepEqual(V.bacaAlamat("#" + V.tulisAlamat(s)), s);
  assert.deepEqual(V.bacaAlamat("#p=99&j=bom,banjir&prov=<x>&tab=hapus"), {per: 7, dari: null, sampai: null, jenis: ["banjir"], prov: "", cari: "", tab: "berlangsung"});
  assert.deepEqual(V.bacaAlamat("#p=0&dari=2026-12-10&sampai=2026-12-01").per, 7, "rentang terbalik kembali ke 7 hari");
});

test("kontak: Pusdalops kab dulu, lalu provinsi; nomor dinormalkan ke 62", () => {
  const daftar = [{prov: "33", kab: "Demak", nama: "BPBD Kab. Demak", pusdalops: "0812-3456-7890"}, {prov: "33", kab: "", nama: "BPBD Provinsi Jawa Tengah", pusdalops: "+62 811 222 333"}];
  assert.deepEqual(V.kontak(daftar, {kab_kode: "33|Demak", nama: "Demak"}, PROV), {nama: "Pusdalops BPBD Demak", no: "6281234567890"});
  assert.deepEqual(V.kontak(daftar, {kab_kode: "33|Kudus", nama: "Kudus"}, PROV), {nama: "Pusdalops BPBD Provinsi Jawa Tengah", no: "62811222333"});
  assert.equal(V.kontak(daftar, {kab_kode: "11|Aceh Besar", nama: "Aceh Besar"}, PROV), null);
});

test("U9 Dalops lama tidak tersentuh (pemilik 11 Des 2026: Pantau Dalops tidak diubah lagi); v2 tidak menulis aman", () => {
  assert.equal(KH.pesanWA, undefined, "dalops_karhutla.js tetap tanpa ekspor tambahan");
  const v2 = readFileSync(new URL("../../public/bnpb/dalops_v2_hitung.js", import.meta.url), "utf8");
  for (const kata of ["aman", "Aman"]) assert.doesNotMatch(v2.replace(/\/\*[\s\S]*?\*\//g, ""), new RegExp(`["'\`][^"'\`]*\\b${kata}\\b`), "tidak pernah menulis aman");
});
