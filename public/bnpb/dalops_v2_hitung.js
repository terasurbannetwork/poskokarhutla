/* Fungsi murni Pantau Dalops v2 (/bnpb/dalops-v2, data/kajian-bnpb/dalops-v2/ALGORITMA.md). Tanpa DOM dan tanpa fetch.
   Aturan yang sudah ada TIDAK disalin: kelompok, periode, perlu ditanya, prakiraan, dan pesan WA dipanggil dari DalopsHitung (H)
   dan DalopsKarhutla (KH) yang dilewatkan sebagai argumen. Di sini hanya gabungan lintas jenis, urut kegentingan, ubin, saring, dan alamat.
   Dimuat peramban (window.DalopsV2Hitung) dan node (tests/bnpb/dalops_v2.test.mjs). */
((g) => {
  "use strict";
  /* jenis dan kata statusnya (sama dengan JN di dalops.js); kat = token warna --kat-* di public/inti/tema.css; pendek = label chip bilah (nama lengkap di title) */
  const JENIS = [
    {k: "banjir", nama: "Banjir", ik: "banjir", kat: "--kat-banjir", ya: "Sudah surut", tidak: "Belum surut"},
    {k: "longsor", nama: "Longsor", ik: "longsor", kat: "--kat-longsor", ya: "Tertangani", tidak: "Masih ditangani"},
    {k: "karhutla", nama: "Karhutla", ik: "karhutla", kat: "--kat-karhutla", ya: "Padam", tidak: "Belum padam", sumber: "satelit"},
    {k: "gempa", nama: "Gempa bumi", pendek: "Gempa", ik: "gempabumi", kat: "--kat-gempa", ya: "Selesai", tidak: "Masih ditangani"},
    {k: "gunungapi", nama: "Gunung api", ik: "gunungapi", kat: "--kat-erupsi", sumber: "pvmbg"},
    {k: "cuaca", nama: "Cuaca ekstrem", pendek: "Cuaca", ik: "cuaca", kat: "--kat-cuaca", ya: "Selesai", tidak: "Masih ditangani"},
    {k: "kekeringan", nama: "Kekeringan", ik: "kekeringan", kat: "--kat-kering", ya: "Selesai", tidak: "Masih berlangsung"},
    {k: "gelombang", nama: "Gelombang pasang", pendek: "Gelombang", ik: "gelombang_pasang", kat: "--kat-gelombang", ya: "Sudah surut", tidak: "Belum surut"},
    {k: "permukiman", nama: "Kebakaran permukiman", pendek: "Permukiman", ik: "kebakaran_permukiman", kat: "--kat-lain", ya: "Padam", tidak: "Masih ditangani"},
    {k: "udara", nama: "Kualitas udara", pendek: "Udara", ik: "angin", kat: "--kat-lain", ya: "Selesai", tidak: "Masih berlangsung"}];
  const J = Object.fromEntries(JENIS.map(j => [j.k, j]));
  const LOGBOOK = ["banjir", "longsor", "gempa", "cuaca", "kekeringan", "gelombang", "permukiman", "udara"];
  const LEVEL_GA = ["", "Normal", "Waspada", "Siaga", "Awas"];   // level PVMBG I sampai IV, kata apa adanya
  const PERIODE = [1, 3, 7, 30, 0];   // 0 = pilih tanggal (rentang)

  /* periode: {hari: n} atau {dari, sampai}; aturan sama dengan dalamPeriode di dalops.js (rentang hidup kejadian bersinggungan dengan jendela) */
  const dalamPeriode = (H, x, hari, per) => per?.hari ? H.selisih(hari, x.terakhir) < per.hari
    : !!per?.dari && x.terakhir >= per.dari && (x.mulai || x.terakhir) <= per.sampai;

  function barisLogbook(H, j, d, per) {
    if (!Array.isArray(d?.kejadian)) return null;   // belum diunggah atau gagal: jenis "belum termuat", bukan kosong
    return H.kelompok(d.kejadian, d.hari).filter(x => dalamPeriode(H, x, d.hari, per))
      .map(x => ({...x, jn: j, sumber: "logbook", hari: d.hari, berlangsung: !x.surut}));
  }
  /* karhutla dari satelit (DalopsKarhutla.rakit): berlangsung = belum padam > 0 ha pada hari data terakhir; kabar BPBD dari logbook karhutla */
  function barisKarhutla(KH, kab, d, per, PROV = {}) {
    if (!kab?.hari?.length || !kab?.kab) return null;
    const rk = KH.rakit(kab, d?.kejadian || [], per || {});
    return rk.baris.map(x => ({...x, jn: "karhutla", sumber: "satelit", prov: PROV[x.prov_kode] || "", hari: rk.hari, berlangsung: !x.padam, terakhir: x.kabar?.terakhir || null}));
  }
  /* gunung api level Waspada ke atas (KEPUTUSAN D11); kode provinsi dicari dari nama provinsi PVMBG */
  function barisGunung(ga, PROV) {
    if (!Array.isArray(ga?.gunung)) return null;
    const kodeProv = nama => Object.keys(PROV).find(k => PROV[k].toLowerCase() === String(nama || "").toLowerCase()) || "";
    return ga.gunung.filter(x => x.level >= 2 && x.level <= 4).map(x => ({jn: "gunungapi", sumber: "pvmbg", berlangsung: true, kunci: "ga|" + (x.kode || x.nama),
      nama: "Gunung " + x.nama, prov: x.prov, prov_kode: kodeProv(x.prov), kab_kode: null, level: x.level, status: LEVEL_GA[x.level],
      lat: x.lat, lon: x.lon, radius_km: x.radius_km ?? null, rekomendasi: x.rekomendasi || "", periode_ga: x.periode || ""}));
  }

  /* kode kab yang sah untuk peta dan ubin: H.kelompok memakai kode PERTAMA kejadian (kejadian multi-kab terhitung di kab pertamanya, sama dengan v1);
     baris tingkat provinsi ("<p>|(provinsi)") dan baris tanpa kode tetap tampil di daftar, tidak dihitung kab dan tidak mewarnai peta (ALGORITMA 1) */
  const kabSah = k => !!k && /^\d{2}\|/.test(k) && !k.endsWith("|(provinsi)");
  const jumlah = xs => { const ada = xs.filter(v => v != null && v !== ""); return ada.length ? ada.reduce((a, v) => a + Number(v), 0) : null; };
  const korban = x => jumlah([x.md, x.hilang]);
  /* kunci baris unik lintas jenis: baris H.kelompok sudah membawa kunci "<kode>|<surut>|<senyap>" yang sama untuk banjir dan longsor di kab yang sama */
  const kunciBaris = x => `${x.jn}|${x.kunci || x.kab_kode || x.nama}`;

  /* urut kegentingan (ALGORITMA 2): menurun per langkah; nilai kosong paling kecil */
  const nilai = v => v == null ? -1 : Number(v);
  function urutGenting(a, b) {
    const t = x => [x.berlangsung ? 1 : 0, nilai(korban(x)), x.status_darurat || x.level >= 3 ? 1 : 0, nilai(x.mengungsi), nilai(x.jiwa), nilai(x.lama)];
    const ta = t(a), tb = t(b);
    for (let i = 0; i < ta.length; i++) if (ta[i] !== tb[i]) return tb[i] - ta[i];
    return String(a.nama).localeCompare(String(b.nama), "id");
  }
  /* lama dalam hari untuk logbook (H.lama), karhutla sudah membawa x.lama */
  const pasangLama = (H, xs) => xs.map(x => x.sumber === "logbook" ? {...x, lama: H.lama(x, x.hari)} : x);

  /* ubin (ALGORITMA 3): logbook dijumlah lintas jenis (satu sumber); karhutla satelit terpisah; kosong = null ("belum dilaporkan") */
  function ubin(baris, nTanya) {
    const lb = baris.filter(x => x.sumber === "logbook"), kh = baris.filter(x => x.sumber === "satelit" && x.berlangsung);
    return {kab: new Set(lb.filter(x => x.berlangsung && kabSah(x.kab_kode)).map(x => x.kab_kode)).size,
      jiwa: jumlah(lb.map(x => x.jiwa)), mengungsi: jumlah(lb.map(x => x.mengungsi)), korban: jumlah(lb.flatMap(x => [x.md, x.hilang])),
      khtKab: kh.length, khtHa: kh.length ? kh.reduce((a, x) => a + (x.belum || 0), 0) : null, tanya: nTanya};
  }

  /* angka yang belum ada untuk satu baris logbook: aturan sama dengan kurangBaris di dalops.js (dipindah ke sini saat DV-10) */
  const URUT_KURANG = ["kk", "jiwa", "kk_u", "mengungsi", "tinggi", "kec", "desa", "upaya"];
  const NAMA_KURANG = {kk: "KK terdampak", jiwa: "Jiwa terdampak", kk_u: "KK pengungsi", mengungsi: "Jiwa pengungsi", tinggi: "Tinggi air", kec: "Kecamatan", desa: "Desa/kel.", upaya: "Upaya penanganan"};
  const upayaKini = (H, x) => !!x.upaya_tgl && H.selisih(x.hari, x.upaya_tgl) < 1;
  const kurangData = (H, x) => [...(x.kurang || []).filter(k => k !== "kabar"), ...["kk_u", "mengungsi"].filter(f => x[f] == null),
    ...((x.kec || []).length || (x.desa || []).some(d => d.kec) ? [] : ["kec"]), ...((x.desa || []).length ? [] : ["desa"]), ...(upayaKini(H, x) ? [] : ["upaya"])]
    .filter((k, i, a) => a.indexOf(k) === i).sort((a, b) => URUT_KURANG.indexOf(a) - URUT_KURANG.indexOf(b));

  /* antrean Perlu ditanya (ALGORITMA 4) dari baris dalam periode per jenis: {jenis: [baris]} */
  const RANK_LUAR = {mungkin_selesai: 0, belum_ada: 1, masih: 2};
  function antrean(H, KH, perJenis) {
    const out = [];
    for (const j of LOGBOOK) {
      const xs = perJenis[j]; if (!xs?.length) continue;
      for (const x of H.perluDitanya(xs, xs[0].hari, H.KATA[j])) out.push({...x, jn: j, kurangData: kurangData(H, x)});
    }
    const kh = perJenis.karhutla;
    if (kh?.length) for (const x of KH.perluDitanya(kh, kh[0].hari)) out.push({...x, jn: "karhutla", umur: x.umur, kurangData: []});
    const umur = x => x.umur == null ? 9999 : x.umur;
    return out.sort((a, b) => (RANK_LUAR[a.luar?.label] ?? 1) - (RANK_LUAR[b.luar?.label] ?? 1) || umur(b) - umur(a) || String(a.nama).localeCompare(String(b.nama), "id"));
  }
  /* alasan per baris antrean, sebagai label chip: [teks, nada, rincian]; data yang belum ada diringkas jadi satu chip (rinciannya di title) */
  function alasan(x) {
    if (x.jn === "karhutla") return [[x.umur == null ? "Belum ada kabar BPBD" : `Kabar BPBD ${x.umur} hari lalu`, "bad"]];
    const a = [], kd = x.kurangData || [];
    if (x.luar?.label === "mungkin_selesai") a.push(["Kabar luar: kemungkinan selesai", "info"]);
    else if (x.luar?.label === "masih") a.push(["Kabar luar: masih berlangsung", "bad"]);
    if (x.umur >= 1) a.push([`Kabar ${x.umur} hari lalu`, x.umur >= 3 ? "bad" : "warn"]);
    if (kd.length) a.push([kd.length === 1 ? NAMA_KURANG[kd[0]] + " belum ada" : `${kd.length} data belum ada`, "warn", kd.map(k => NAMA_KURANG[k]).join(", ")]);
    return a;
  }

  /* pesan WA gabungan antrean (ALGORITMA 4): adapter ke H.pesanKurang({nama, prov, jenis, mulai, terakhir, minta[]}); hanya baris logbook,
     baris karhutla tetap dikirim per baris lewat DalopsKarhutla.pesanWA(x, hari, tgl) karena isinya angka satelit */
  const kecil = t => /^[A-Z]{2}/.test(t) ? t : t[0].toLowerCase() + t.slice(1);   // "KK terdampak" tetap, "Upaya penanganan" jadi kecil di tengah kalimat
  const pesanTanya = (H, xs, sapa) => H.pesanKurang(xs.filter(x => x.jn !== "karhutla").map(x => ({nama: x.nama, prov: x.prov || "", jenis: H.KATA[x.jn].kata,
    mulai: x.mulai || x.terakhir, terakhir: x.terakhir, minta: ["kondisi terkini", ...(x.kurangData || []).map(k => kecil(NAMA_KURANG[k]))]})), sapa);

  /* prakiraan (ALGORITMA 5): st dari H.statusDariPrediksi; min 2 = Siaga ke atas, 1 = Waspada ke atas */
  function prakiraan(H, st, perJenis, min = 2) {
    if (!st?.kec) return null;
    const out = [];
    for (const [j, f] of Object.entries(H.PRAK)) {
      const sudah = new Set((perJenis[j] || []).map(x => x.kab_kode).filter(Boolean));
      for (const x of H.siaga(H.statusKab(st, f), sudah, min)) out.push({...x, jn: j});
    }
    return out.sort((a, b) => b.maks - a.maks || b.sudah - a.sudah || String(a.nama).localeCompare(String(b.nama), "id"));
  }

  /* saring: {jenis: [] (kosong = semua), prov: "", cari: ""} */
  const rata = s => String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").trim();
  function saring(xs, s = {}) {
    const jn = new Set(s.jenis || []), q = rata(s.cari);
    return xs.filter(x => (!jn.size || jn.has(x.jn)) && (!s.prov || x.prov_kode === s.prov) && (!q || rata(x.nama).includes(q) || rata(x.prov).includes(q)));
  }

  /* alamat halaman (#p=7&j=banjir,longsor&prov=33&q=...): hanya pilihan saringan, divalidasi saat dibaca */
  const TGL = /^\d{4}-\d{2}-\d{2}$/;
  function tulisAlamat(s) {
    const q = new URLSearchParams();
    if (s.per !== 7) q.set("p", String(s.per));
    if (s.per === 0 && s.dari && s.sampai) { q.set("dari", s.dari); q.set("sampai", s.sampai); }
    if (s.jenis?.length) q.set("j", s.jenis.join(","));
    if (s.prov) q.set("prov", s.prov);
    if (s.cari) q.set("q", s.cari);
    if (s.tab && s.tab !== "berlangsung") q.set("tab", s.tab);
    return q.toString();
  }
  function bacaAlamat(hash) {
    const q = new URLSearchParams(String(hash || "").replace(/^#/, "")), p = Number(q.get("p") ?? 7);
    const s = {per: PERIODE.includes(p) ? p : 7, dari: null, sampai: null, jenis: (q.get("j") || "").split(",").filter(k => J[k]),
      prov: /^\d{2}$/.test(q.get("prov") || "") ? q.get("prov") : "", cari: (q.get("q") || "").slice(0, 40), tab: ["berlangsung", "tanya", "prakiraan"].includes(q.get("tab")) ? q.get("tab") : "berlangsung"};
    const dari = q.get("dari"), sampai = q.get("sampai");
    if (s.per === 0) { if (TGL.test(dari || "") && TGL.test(sampai || "") && dari <= sampai) { s.dari = dari; s.sampai = sampai; } else s.per = 7; }
    return s;
  }
  const jendela = s => s.per ? {hari: s.per} : {dari: s.dari, sampai: s.sampai};

  /* kontak Pusdalops BPBD dari /data/bpbd.json: aturan sama dengan kontak() di dalops.js (kab dulu, lalu provinsi) */
  const nomor = s => { const d = String(s || "").replace(/\D/g, ""); return /^0\d{8,12}$/.test(d) ? "62" + d.slice(1) : /^62\d{8,12}$/.test(d) ? d : ""; };
  function kontak(daftar, x, PROV) {
    const [p, n] = (x.kab_kode || ((x.prov_kode || "") + "|")).split("|"), sama = (a, b) => String(a || "").toLowerCase().replace(/^(kab\.|kabupaten)\s*/, "") === String(b || "").toLowerCase();
    const kab = n && (daftar || []).find(k => k.prov === p && sama(k.kab, n) && !/provinsi/i.test(k.nama) && nomor(k.pusdalops));
    if (kab) return {nama: "Pusdalops BPBD " + x.nama, no: nomor(kab.pusdalops)};
    const prov = (daftar || []).find(k => k.prov === p && /provinsi/i.test(k.nama) && nomor(k.pusdalops));
    return prov ? {nama: "Pusdalops BPBD Provinsi " + (PROV[p] || p), no: nomor(prov.pusdalops)} : null;
  }

  const X = {JENIS, J, LOGBOOK, LEVEL_GA, PERIODE, NAMA_KURANG, dalamPeriode, barisLogbook, barisKarhutla, barisGunung, kabSah, korban, kunciBaris, urutGenting, pasangLama, ubin,
    kurangData, antrean, alasan, pesanTanya, prakiraan, saring, tulisAlamat, bacaAlamat, jendela, kontak, nomor};
  g.DalopsV2Hitung = X;
})(globalThis);
