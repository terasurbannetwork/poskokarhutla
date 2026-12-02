/* Hulu ke hilir per kejadian di Kaji Cepat (HH-10; data/kajian-bnpb/hulu-hilir). Berkas rincian R2 `hulu_hilir/1` dibaca apa adanya dari d.hasil.
   Aturan: hutan hilang selalu bersama label waktunya (sebelum, tahun kejadian, sesudah; tidak pernah digabung); porsi hilang di kelas selalu bersama porsi hutan awalnya;
   tanpa data = teks alasan, bukan 0; di bawah 10 ha tampil "~"; antarsumber tidak dijumlah; keadaan, bukan sebab. Kalimat templat (ALGORITMA 9) hanya di lipatan Metode dan lampiran cetak.
   Kartu tanpa kalimat kesimpulan (AGENTS 3.5): kepala = nama seksi. Fungsi murni diekspor untuk uji Node; bagian DOM memakai kartu() dari inti.js. */
import {h, ik, kartu, wadah, para, pil, seg, tombol, kead} from "./inti.js";

const G = globalThis, SVG = "http://www.w3.org/2000/svg";
const bil = x => typeof x === "number" && Number.isFinite(x);
const N0 = new Intl.NumberFormat("id-ID", {maximumFractionDigits: 0}), N1 = new Intl.NumberFormat("id-ID", {maximumFractionDigits: 1}), N2 = new Intl.NumberFormat("id-ID", {maximumFractionDigits: 2});
export const DERAU_HA = 10;
export const KELAS = ["<25", "25-40", ">40"], ZONA = ["hulu", "tengah", "hilir"];
export const NAMA_KELAS = {"<25": "kurang dari 25 persen", "25-40": "25 sampai 40 persen", ">40": "lebih dari 40 persen", tak: "tidak terukur"};
export const NAMA_ZONA = {hulu: "hulu (di atas 500 m)", tengah: "tengah (50 sampai 500 m)", hilir: "hilir (di bawah 50 m)", tak: "tidak terukur", luar: "di luar DAS"};
export const NAMA_SEMPADAN = {berhutan: "Masih berhutan", dibuka_tahun_kejadian: "Dibuka pada tahun kejadian", dibuka_sesudah: "Dibuka sesudah tahun kejadian", kritis: "Kritis (bukan hutan sejak 2000 atau hilang sebelum kejadian; pulih tidak diukur)"};

/* ha: 0 hanya bila memang 0; di bawah 10 ha tampil "~"; bukan angka = null (pemanggil menulis alasan) */
export const fmtHa = n => !bil(n) ? null : n === 0 ? "0" : n < DERAU_HA ? `~${N1.format(n)}` : Math.abs(n) >= 1e4 ? `${N1.format(n / 1e3)} rb` : N0.format(n);
export const fmtPersen = n => bil(n) ? `${N1.format(n)} persen` : null;
export const fmtSelisih = n => !bil(n) ? null : `${n > 0 ? "+" : n < 0 ? "-" : ""}${N1.format(Math.abs(n))} poin`;
export const fmtMm = n => bil(n) ? `${N0.format(n)} mm` : null;
const BLN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"];
export const fmtWib = t => /^\d{4}-\d\d-\d\dT\d\d:\d\d/.test(t ?? "") ? `${Number(t.slice(8, 10))} ${BLN[Number(t.slice(5, 7)) - 1]} ${t.slice(11, 13)}:${t.slice(14, 16)} WIB` : null;   // jam dinding WIB dari pipeline, tanpa formatter angka kedua

/* nama label waktu dengan rentang tahunnya; Y di luar rilis Hansen = tahun kejadian dan sesudahnya belum tercakup (bukan 0) */
export function namaLabel(doc) {
  const k = doc?.kejadian ?? {}, Y = k.tahun, A = k.tahun_akhir_hansen;
  if (!bil(Y) || !bil(A)) return {};
  return Y > A ? {sebelum: `Sampai ${A} (rilis terakhir)`, tahun_kejadian: `Tahun kejadian ${Y}: belum tercakup rilis Hansen`, sesudah: "Belum tercakup rilis Hansen"}
    : {sebelum: `Sebelum ${Y} (2001 sampai ${Y - 1})`, tahun_kejadian: `Tahun kejadian ${Y}`, sesudah: Y < A ? `Sesudah ${Y} (${Y + 1} sampai ${A})` : `Sesudah ${Y}: belum ada tahun`};
}
export const labelAda = (das, nama = "lereng") => ["sebelum", "tahun_kejadian", "sesudah"].filter(l => das?.[nama]?.label?.[l] != null);

/* baris tabel kelas: hilang selalu bersama porsi hutan awal dan selisihnya. Kelas tanpa hutan awal = alasan, tanpa laju */
export function barisKelas(das, nama, label, kelas) {
  const t = das?.[nama]?.turunan?.[label];
  if (!t) return [];
  return kelas.map(c => {
    const r = t[c] ?? {}, tanpaHutan = bil(r.hutan_awal_ha) && r.hutan_awal_ha <= 0;
    return {kelas: c, hutanAwal: r.hutan_awal_ha, porsiHutan: r.porsi_hutan, hilang: r.hilang_ha, porsiHilang: r.porsi_hilang, laju: tanpaHutan ? null : r.laju, selisih: r.selisih_porsi,
      alasan: tanpaHutan ? "tidak ada hutan di kelas ini" : null};
  });
}
export const hilangTak = (das, nama, label) => das?.[nama]?.turunan?.[label]?.tak?.hilang_ha ?? null;

/* kartu utama ditutup bila DEM tidak cukup: angka kelas tidak tampil sama sekali */
export const demCukup = das => das?.status === "ok";
export const alasanDem = das => das?.alasan ?? "DEM tidak cukup untuk DAS ini";

/* enam angka ringkas D1: satu sumber tiap angka, tidak dijumlah; tanpa nilai = alasan */
export function enamAngka(ringkas) {
  const a = ringkas?.angka ?? {};
  return [["Luas DAS", bil(a.luas_das_km2) ? `${N0.format(a.luas_das_km2)} km2` : null], ["Hutan awal 2000", bil(a.hutan_awal_ha) ? `${fmtHa(a.hutan_awal_ha)} ha` : null],
    ["Hilang sebelum kejadian di lereng curam", fmtPersen(a.porsi_hilang_lereng_curam)], ["Hutan awal di lereng curam", fmtPersen(a.porsi_hutan_lereng_curam)],
    ["Genangan di hilir", fmtPersen(a.porsi_genangan_hilir)], ["Puncak hujan", bil(a.hujan_puncak_mm_jam) ? `${N1.format(a.hujan_puncak_mm_jam)} mm per jam` : null]]
    .map(([nama, nilai]) => ({nama, nilai, alasan: nilai ? null : "belum dihitung"}));
}

/* sempadan: empat kelas saling lepas; persen terhadap luas koridor; kelas tahun kejadian dan sesudah null bila Y di luar rilis */
export function barisSempadan(s) {
  if (!s || !bil(s.luas_ha) || s.luas_ha <= 0) return [];
  return [["berhutan", s.berhutan], ["dibuka_tahun_kejadian", s.dibuka_tahun_kejadian], ["dibuka_sesudah", s.dibuka_sesudah], ["kritis", s.kritis]]
    .map(([k, v]) => ({kelas: k, nama: NAMA_SEMPADAN[k], ha: v, persen: bil(v) ? v / s.luas_ha * 100 : null, alasan: bil(v) ? null : "belum tercakup rilis Hansen"}));
}

/* hujan: dua produk berdampingan; tak tersedia = alasan, bukan 0 */
export function barisHujan(hj) {
  const im = hj?.imerg ?? {}, ch = hj?.chirps ?? {}, ok = x => x?.status === "ok";
  return [{produk: "IMERG, per 30 menit", ok: ok(im), alasan: ok(im) ? null : (im.alasan ?? "tidak dibaca"),
      puncak: ok(im) ? im.puncak_mm_jam : null, puncakWib: ok(im) ? fmtWib(im.puncak_wib) : null, mulaiNaik: ok(im) ? fmtWib(im.mulai_naik_wib) : null,
      curah: ok(im) ? im.curah_jendela_mm : null, catatanCurah: ok(im) ? (im.catatan_curah ?? null) : null},
    {produk: "CHIRPS, per hari", ok: ok(ch), alasan: ok(ch) ? null : (ch.alasan ?? "tidak dibaca"), t3: ok(ch) ? ch.t3_mm : null, t3Awal: ok(ch) ? ch.t3_awal : null,
      peringkat: ok(ch) ? (ch.peringkat_3hari?.teks ?? null) : null, peringkatBulan: ok(ch) ? (ch.peringkat_bulan?.teks ?? null) : null,
      peringkatAlasan: ok(ch) && !ch.peringkat_3hari?.teks ? (ch.peringkat_3hari?.alasan ?? "belum dihitung") : null}];
}

/* genangan per zona: zona tanpa area = null (bukan 0); luar DAS dan tidak terukur terpisah */
export function barisZonaGenangan(zg) {
  if (!zg) return [];
  return ZONA.map(z => ({zona: z, nama: NAMA_ZONA[z], ha: zg.ha?.[z] ?? null, porsi: zg.porsi?.[z] ?? null}));
}

/* ---------- kalimat templat (ALGORITMA 9): hanya di Metode dan lampiran ---------- */
export function templat(doc, das, label) {
  const out = [], nl = namaLabel(doc), t = das?.lereng?.turunan?.[label]?.[">40"], sebelum = das?.lereng?.turunan?.sebelum?.[">40"];
  if (demCukup(das) && t && bil(t.porsi_hutan) && bil(t.porsi_hilang)) out.push(`Di DAS ini ${fmtPersen(t.porsi_hutan)} hutan awal berada di lereng lebih dari 40 persen. Dari hutan yang hilang pada ${nl[label]?.toLowerCase() ?? label}, ${fmtPersen(t.porsi_hilang)} berada di lereng itu.`);
  const s = das?.sempadan;
  if (s && bil(s.luas_ha) && s.luas_ha > 0 && bil(s.lebar_m)) out.push(`Dalam ${N0.format(s.lebar_m)} m kiri kanan sungai, ${fmtPersen(s.berhutan / s.luas_ha * 100)} koridor masih berhutan, ${fmtPersen(s.kritis / s.luas_ha * 100)} kritis${bil(s.dibuka_tahun_kejadian) ? `, ${fmtPersen(s.dibuka_tahun_kejadian / s.luas_ha * 100)} dibuka pada ${doc.kejadian.tahun}` : ""}.`);
  const hilir = das?.zona_genangan?.porsi?.hilir;
  if (bil(hilir)) out.push(`${fmtPersen(hilir)} genangan teramati radar berada di zona hilir (di bawah 50 mdpl).`);
  const [im, ch] = barisHujan(doc.hujan);
  if (ch.ok && bil(ch.t3)) out.push(`Rata-rata DAS menerima ${fmtMm(ch.t3)} dalam tiga hari menurut CHIRPS${im.ok && bil(im.puncak) ? `; puncak ${N1.format(im.puncak)} mm per jam pukul ${im.puncakWib}` : ""}.${ch.peringkat ? ` ${ch.peringkat[0].toUpperCase()}${ch.peringkat.slice(1)}.` : ""}`);
  out.push(doc.kejadian.tahun > doc.kejadian.tahun_akhir_hansen ? "Hutan hilang pada tahun kejadian belum tercakup rilis Hansen." : "Dari hutan yang hilang pada tahun kejadian, tanggalnya belum dapat dipisahkan.");
  return out;
}

/* ---------- DOM ---------- */
const muatCss = () => { if (typeof document === "undefined" || document.querySelector('link[href="/siklus/hulu_hilir.css"]')) return; document.head.append(h("link", {rel: "stylesheet", href: "/siklus/hulu_hilir.css"})); };
const th = (a, d) => h("th", {title: d}, a);
const teks = (v, alasan = "belum dihitung") => v ?? alasan;

/* batang berpasangan SVG: porsi hutan awal (abu) lawan porsi hilang (aksen), tanpa style inline (CSP). Tiap batang punya <title>; bukan angka = tidak digambar, <title> "tidak ada" */
function batang(a, b, label) {
  const s = document.createElementNS(SVG, "svg"), pos = (y, v, kelas, nama) => {
    const r = document.createElementNS(SVG, "rect"), t = document.createElementNS(SVG, "title");
    r.setAttribute("x", "0"); r.setAttribute("y", String(y)); r.setAttribute("height", "6"); r.setAttribute("class", kelas);
    r.setAttribute("width", bil(v) ? String(Math.max(0, Math.min(100, v))) : "0");
    t.textContent = bil(v) ? `${nama} ${N1.format(v)} persen` : `${nama}: tidak ada`;
    r.append(t); return r;
  };
  s.setAttribute("viewBox", "0 0 100 14"); s.setAttribute("class", "hh-batang"); s.setAttribute("role", "img"); s.setAttribute("aria-label", label); s.setAttribute("preserveAspectRatio", "none");
  s.append(pos(0, a, "hh-b-hutan", "Porsi hutan awal"), pos(8, b, "hh-b-hilang", "Porsi hilang"));
  return s;
}

function tabelKelas(das, nama, label, kelas, namaKelas) {
  const baris = barisKelas(das, nama, label, kelas);
  if (!baris.length) return kead("kosong", {teks: "Label waktu ini belum tercakup rilis Hansen: tidak ada angka, bukan 0."});
  const tak = hilangTak(das, nama, label);
  const kepala = h("thead", {}, h("tr", {}, th("Kelas", "Kelas lereng atau zona ketinggian"), th("Hutan awal (ha)", "Hutan awal 2000 dengan tutupan paling sedikit 30 persen"), th("Porsi hutan awal", "Bagian hutan awal DAS yang berada di kelas ini"),
    th("Hilang (ha)", "Hutan awal yang hilang pada label waktu terpilih"), th("Porsi hilang", "Bagian hutan hilang yang berada di kelas ini"), th("Laju", "Hilang dibagi hutan awal kelas, persen; hutan yang pulih tidak dikurangi"),
    th("Selisih porsi", "Porsi hilang dikurangi porsi hutan awal, poin persen"), th("", "Perbandingan porsi")));
  const isi = h("tbody", {}, baris.map(r => h("tr", {}, h("td", {}, namaKelas[r.kelas] ?? r.kelas), h("td", {class: "n"}, teks(fmtHa(r.hutanAwal), "tidak ada")), h("td", {class: "n"}, teks(fmtPersen(r.porsiHutan), "tidak ada")),
    h("td", {class: "n"}, teks(fmtHa(r.hilang), "tidak ada")), h("td", {class: "n"}, teks(fmtPersen(r.porsiHilang), "tidak ada")), h("td", {class: "n"}, r.laju == null ? (r.alasan ?? "belum dihitung") : `${N2.format(r.laju)} persen`),
    h("td", {class: "n"}, teks(fmtSelisih(r.selisih), "tidak ada")), h("td", {}, batang(r.porsiHutan, r.porsiHilang, `Porsi hutan awal ${fmtPersen(r.porsiHutan) ?? "tidak ada"}, porsi hilang ${fmtPersen(r.porsiHilang) ?? "tidak ada"}`)))));
  return h("div", {class: "tw kecil ex-tabel"}, h("table", {}, tak != null ? h("caption", {}, `Hilang di area tanpa data ketinggian: ${fmtHa(tak)} ha (di luar penyebut)`) : null, kepala, isi));
}

function bagianDas(doc, das, S, ulang) {
  const nl = namaLabel(doc), ada = labelAda(das, "lereng");
  const pilihLabel = ada.length > 1 ? seg(ada.map(l => [l, l === "tahun_kejadian" ? "Tahun kejadian" : l === "sebelum" ? "Sebelum" : "Sesudah", l === "sebelum" ? "mundur" : "panah"]), S.label, v => { S.label = v; ulang(); }, "Label waktu hutan hilang") : null;
  const ket = h("p", {class: "sk-para"}, nl[S.label] ?? "");
  const ring = [];
  if (!demCukup(das)) return [kartu({ey: [ik("peta", 12), "Lereng"], id: "hh-lereng", judul: "Lereng dan hutan hilang", isi: [kead("kosong", {teks: `${alasanDem(das)}. Tabel disimpan untuk audit, angka kelas tidak tampil.`}), pil("hipotesis", {}, "Cakupan DEM di bawah batas (hipotesis)")]})];
  ring.push(kartu({ey: [ik("peta", 12), "Lereng"], id: "hh-lereng", judul: "Lereng dan hutan hilang", isi: [pilihLabel, ket, tabelKelas(das, "lereng", S.label, KELAS, NAMA_KELAS),
    para(`Cakupan DEM ${bil(das.cakupan_dem) ? fmtPersen(das.cakupan_dem * 100) : "belum dihitung"} dari hutan awal. Porsi hilang dibaca bersama porsi hutan awalnya, tidak berdiri sendiri.`), pil("hipotesis", {}, "Batas kelas lereng dan zona belum teruji")]}));
  ring.push(kartu({ey: [ik("gunung", 12), "Zona"], id: "hh-zona", judul: "Zona ketinggian", isi: [ket.cloneNode(true), tabelKelas(das, "zona", S.label, ZONA, NAMA_ZONA)]}));
  return ring;
}

function kartuSempadan(das) {
  const b = barisSempadan(das.sempadan);
  const isi = !b.length ? kead("kosong", {teks: "Garis sungai belum dibaca untuk DAS ini: tidak ada angka sempadan, bukan 0."}) : h("div", {class: "tw kecil ex-tabel"}, h("table", {}, h("thead", {}, h("tr", {}, th("Kelas koridor", "Empat kelas saling lepas"), th("Luas (ha)", "Hasil cuplikan koridor"), th("Persen koridor", "Terhadap luas koridor tercuplik"))),
    h("tbody", {}, b.map(r => h("tr", {}, h("td", {}, r.nama), h("td", {class: "n"}, teks(fmtHa(r.ha), r.alasan)), h("td", {class: "n"}, teks(fmtPersen(r.persen), r.alasan)))))));
  const s = das.sempadan, p = s && bil(s.porsi_hutan) && bil(s.porsi_luas) ? para(`Koridor memuat ${fmtPersen(s.porsi_hutan * 100)} hutan awal DAS dan ${fmtPersen(s.porsi_luas * 100)} luasnya; keduanya dibaca berdampingan.`) : null;
  return kartu({ey: [ik("banjir", 12), "Sungai"], id: "hh-sempadan", judul: "Sempadan sungai", isi: [isi, p, pil("hipotesis", {}, "Lebar koridor 100 m adalah bawaan sementara")]});
}

function kartuHujan(doc) {
  const [im, ch] = barisHujan(doc.hujan), r = doc.hujan?.rasio;
  const kol = (j, baris) => wadah(j, ...baris.map(([a, b]) => h("div", {class: "hh-kv"}, h("small", {}, a), h("b", {}, b))));
  const kiri = im.ok ? kol(im.produk, [["Puncak", im.puncak != null ? `${N1.format(im.puncak)} mm per jam, ${im.puncakWib ?? "waktu tidak tertulis"}` : "belum dihitung"], ["Mulai naik", im.mulaiNaik ?? "tidak terdeteksi"], ["Curah jendela", fmtMm(im.curah) ?? im.catatanCurah ?? "belum dihitung"]])
    : wadah(im.produk, para(`Belum dibaca: ${im.alasan}.`));
  const kanan = ch.ok ? kol(ch.produk, [["Tiga hari terbesar", `${fmtMm(ch.t3) ?? "belum dihitung"}${ch.t3Awal ? `, mulai ${ch.t3Awal}` : ""}`], ["Peringkat tiga hari", ch.peringkat ?? ch.peringkatAlasan ?? "belum dihitung"], ["Peringkat bulan", ch.peringkatBulan ?? "belum dihitung"]])
    : wadah(ch.produk, para(`Belum dibaca: ${ch.alasan}.`));
  return kartu({ey: [ik("cuaca", 12), "Hujan"], id: "hh-hujan", judul: "Hujan di DAS", isi: [h("div", {class: "sk-ber hh-dua"}, kiri, kanan),
    r ? para(`Rasio dua produk ${N2.format(r.nilai)}: ${r.catatan}.`) : para("Dua produk ditampilkan berdampingan dan tidak dirata-rata."), pil("hipotesis", {}, "Definisi puncak dan mulai naik belum teruji")]});
}

function kartuGenangan(doc, das) {
  const g = doc.genangan?.gfm ?? {};
  let isi;
  if (g.status === "belum_ada") isi = kead("kosong", {teks: `${g.alasan ?? "Genangan radar belum dihitung"}. Bagian lain tetap jalan.`});
  else {
    const baris = barisZonaGenangan(das.zona_genangan);
    isi = [baris.length ? h("div", {class: "tw kecil ex-tabel"}, h("table", {}, h("thead", {}, h("tr", {}, th("Zona", "Zona ketinggian titik genangan"), th("Genangan baru (ha)", "Dari Copernicus GFM, kabupaten bercakupan sah saja"), th("Porsi", "Bagian genangan di DAS; luar DAS dan tidak terukur di luar penyebut"))),
      h("tbody", {}, baris.map(r => h("tr", {}, h("td", {}, r.nama), h("td", {class: "n"}, teks(fmtHa(r.ha), "tidak ada area di zona ini")), h("td", {class: "n"}, teks(fmtPersen(r.porsi), "tidak ada area di zona ini")))))))
      : para("Titik genangan belum dipetakan ke zona untuk DAS ini."),
      das.zona_genangan ? para(`Di luar DAS ${fmtHa(das.zona_genangan.luar_das_ha) ?? "tidak ada"} ha dan tanpa data ketinggian ${fmtHa(das.zona_genangan.tak_ha) ?? "tidak ada"} ha, tidak masuk porsi.`) : null,
      para(`Kabupaten sah ${bil(g.kab_sah) ? g.kab_sah : "belum dihitung"} dari ${bil(g.kab_semua) ? g.kab_semua : "belum dihitung"}.${(g.kab_dikeluarkan ?? []).length ? ` Dikeluarkan: ${g.kab_dikeluarkan.map(k => `${k.kab4} (${k.alasan})`).join(", ")}.` : ""}`)];
  }
  const resmi = doc.genangan?.resmi ?? [];
  return kartu({ey: [ik("banjir", 12), "Genangan"], id: "hh-genangan", judul: "Genangan per zona", isi: [isi, resmi.length ? wadah("Produk resmi, berdampingan", ...resmi.map(x => para(`${x.sumber}: ${fmtHa(x.luas_ha) ?? "belum dihitung"} ha, lisensi ${x.lisensi ?? "tidak tertulis"}.`))) : para("Produk resmi (UNOSAT, Charter) belum tersedia sebagai data; tidak dijumlah dengan radar."),
    pil("estimasi-model", {}, "Perkiraan radar Copernicus GFM, bukan angka resmi")]});
}

function kartuMetode(doc, das, S) {
  const m = doc.metode ?? {}, kal = templat(doc, das, S.label);
  return kartu({ey: [ik("tanya", 12), "Cara hitung"], id: "hh-metode", judul: "Metode", isi: h("details", {class: "sk-lipat"}, h("summary", {}, "Cara menghitung dan kalimat templat"),
    wadah("Sumber", ...Object.entries(m.sumber ?? {}).map(([k, v]) => para(`${k}: ${v}`))),
    wadah("Ambang", para(`Cakupan DEM paling sedikit ${bil(m.ambang?.cakupan_dem_min) ? fmtPersen(m.ambang.cakupan_dem_min * 100) : "belum dihitung"}; DAS bertangkapan ${bil(m.ambang?.das_min_km2) ? N0.format(m.ambang.das_min_km2) : "belum dihitung"} sampai ${bil(m.ambang?.das_plafon_km2) ? N0.format(m.ambang.das_plafon_km2) : "belum dihitung"} km2; ${m.ambang?.status ?? "hipotesis"}.`)),
    wadah("Kalimat templat", ...kal.map(para)),
    para(`Versi ${m.versi ?? "tidak tertulis"}; sidik kriteria ${m.sidik_kriteria ? m.sidik_kriteria.slice(0, 12) : "belum dikunci"}. Uji bahaya: ${doc.bahaya?.status ?? "belum dinilai"}.`))});
}

/* lembar cetak A4: tabel dan kalimat templat, dengan nomor versi dan sumber */
export function lembarCetak(doc, das, S) {
  const nl = namaLabel(doc), m = doc.metode ?? {};
  return h("div", {class: "hh-lembar"}, h("header", {}, h("h1", {}, "Hulu ke hilir per kejadian"), h("p", {}, `${doc.kejadian.id}, mulai ${doc.kejadian.mulai?.slice(0, 10) ?? "tidak tertulis"}. Versi ${m.versi ?? "tidak tertulis"}. Perkiraan, belum teruji balik.`)),
    h("h3", {}, `Lereng, ${nl[S.label] ?? ""}`), demCukup(das) ? tabelKelas(das, "lereng", S.label, KELAS, NAMA_KELAS) : para(alasanDem(das)),
    h("h3", {}, "Zona ketinggian"), demCukup(das) ? tabelKelas(das, "zona", S.label, ZONA, NAMA_ZONA) : para(alasanDem(das)),
    h("h3", {}, "Uraian"), ...templat(doc, das, S.label).map(t => h("p", {}, t)),
    h("footer", {}, `Data dari ${Object.values(m.sumber ?? {}).join("; ")}.`));
}

export function detailHuluHilir(d) {
  muatCss();
  const doc = d?.hasil;
  const ring = d?.kaji?.ringkas;
  if (!doc || doc.skema !== "hulu_hilir/1") return [kartu({ey: [ik("peta", 12), "Hulu ke hilir"], id: "hh-kepala", judul: "Hulu ke hilir", isi: [kead("kosong", {teks: "Rincian hulu ke hilir belum terbaca untuk kaji ini."})]})];
  const S = {das: 0, label: labelAda(doc.das[0], "lereng").includes("sebelum") ? "sebelum" : (labelAda(doc.das[0], "lereng")[0] ?? "sebelum")};
  const kiri = h("div", {id: "hh-isi"});
  const gambar = () => {
    const das = doc.das[S.das] ?? doc.das[0];
    kiri.replaceChildren(...bagianDas(doc, das, S, gambar), kartuSempadan(das), kartuHujan(doc), kartuGenangan(doc, das), kartuMetode(doc, das, S));
  };
  const pilihDas = doc.das.length > 1 ? seg(doc.das.map((x, i) => [String(i), `DAS ${x.hybas_id}`, "peta"]), "0", v => { S.das = Number(v); S.label = "sebelum"; gambar(); }, "DAS yang dipilih") : null;
  /* lembar dibangun hanya saat Cetak ditekan, dipindah ke body, dilepas di afterprint (pola kaji_ulang.js) */
  const cetak = tombol("Cetak lampiran", "biasa", () => {
    const lembar = lembarCetak(doc, doc.das[S.das] ?? doc.das[0], S);
    document.body.classList.add("hh-mencetak"); document.body.append(lembar);
    const bersih = () => { document.body.classList.remove("hh-mencetak"); lembar.remove(); G.removeEventListener("afterprint", bersih); };
    G.addEventListener("afterprint", bersih); G.print?.();
  }, "terbit", "Cetak lampiran satu lembar A4");
  const kepala = kartu({ey: [ik("peta", 12), "Hulu ke hilir"], id: "hh-kepala", judul: "Hulu ke hilir", kanan: cetak,
    isi: [pilihDas, h("div", {class: "sk-ber"}, enamAngka(ring).map(a => h("div", {}, h("small", {}, a.nama), h("b", {}, a.nilai ?? a.alasan)))),
      pil("hipotesis", {}, "Angka hulu ke hilir belum punya uji balik"), ...((doc.kosong ?? []).length ? [h("details", {class: "sk-lipat"}, h("summary", {}, "Bagian yang belum ada"), (doc.kosong).map(k => para(`${k.bagian}: ${k.alasan}`)))] : [])]});
  gambar();
  return [kepala, kiri];
}
