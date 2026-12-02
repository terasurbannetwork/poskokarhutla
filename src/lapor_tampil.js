/* Bentuk jawaban Pantau Bencana BNPB (murni, tanpa D1 dan tanpa fetch): isian untuk layar, jawaban lacak, rincian meja, bahan dokumen PDF/Word, baris alun-alun.
   Port dari scripts/lapor/lokal.mjs (acuan perilaku yang disetujui pemilik 19 Nov 2026); src/lapor_ai.js memuat sesi lalu memanggil fungsi di sini.
   Objek sesi yang masuk = sesi mesin (isian, foto, transkrip) + s.tiket {status, riwayat}, s.balasan [{teks, waktu, oleh}], s.token (tautan lacak) bila perlu. */
import {lengkap, nilaiTampil, waktuLapor, KELOMPOK} from "./lapor_mesin.js";
import {berlakuSesi, JENIS, ISIAN, KG_ARAH} from "./lapor_spek.js";
import {BAHASA} from "./lapor_bahasa.js";

/* alamat berkas foto atau video: video memuat ekstensi (D77), foto dan sampul video tanpa ekstensi */
export const urlMedia = (f, q) => f.jenis === "video" ? `/api/lapor/foto/${f.id}.${f.eks}${q}` : `/api/lapor/foto/${f.id}${q}`;

export const PERAN = {warga: "Warga", bpbd_klaim: "Petugas BPBD (belum dikonfirmasi)", bpbd: "Petugas BPBD"};
/* status tiket (pemilik 19 Nov 2026: "bisa tau laporan lu sudah dilihat atau sudah ditanggapi, persis kaya tiket") */
export const STATUS = {baru: "Laporan diterima", dilihat: "Sudah dilihat petugas", ditelaah: "Sedang ditelaah", diteruskan: "Diteruskan ke BPBD setempat",
  ditindaklanjuti: "Ditindaklanjuti", selesai: "Selesai ditangani", tidak_valid: "Tidak dapat ditindaklanjuti"};
export const URUTAN = ["baru", "dilihat", "ditelaah", "diteruskan", "ditindaklanjuti", "selesai"];
export const PINDAH = {baru: ["dilihat"], dilihat: ["ditelaah", "tidak_valid"], ditelaah: ["diteruskan", "ditindaklanjuti", "tidak_valid"], diteruskan: ["ditindaklanjuti", "tidak_valid"],
  ditindaklanjuti: ["selesai", "tidak_valid"], selesai: ["ditelaah"], tidak_valid: ["ditelaah"]}; // ALGORITMA A8 + "dilihat" otomatis saat petugas membuka
/* susulan (F-28, Q26): 72 jam sejak terkirim, tiket belum selesai/tidak_valid, kurang dari 10 versi; s.jumlahVersi dipasang pemuat */
export const JENDELA_SUSULAN = 72 * 3600e3, KUNCI_SUSULAN = ["jenis", "subjenis", "lokasi", "waktu", "rtrw"];
export const bolehSusulan = (s, kini = Date.now()) => !!s?.nomor && kini - s.terkirim <= JENDELA_SUSULAN && !["selesai", "tidak_valid"].includes(s.tiket?.status) && (s.jumlahVersi || 1) < 10;
export const TAMPIL_ALUN = new Set(["ditindaklanjuti", "selesai"]);

export const nomorWa = s => { const d = String(s || "").replace(/\D/g, ""); const n = d.startsWith("0") ? "62" + d.slice(1) : d; return /^628\d{7,12}$/.test(n) ? n : null; };
export const tglWib = t => new Date(t + 7 * 3600e3).toISOString().slice(0, 10);
export const waSamar = wa => `0${wa.slice(2, 5)}****${wa.slice(-4)}`;
export const km = (a, b, c, d) => { const r = Math.PI / 180, x = (d - b) * r * Math.cos((a + c) / 2 * r), y = (c - a) * r; return 6371 * Math.hypot(x, y); };
export const labelJenis = id => JENIS.find(j => j.id === id)?.label || null;

/* panel Isian laporan untuk lapor orang hilang: isian orang dicari, bukan isian kejadian (pemilik 26 Nov 2026: "kenapa Isian laporan disamping masih kejadian?").
   null = sudah ditanya dan dijawab tidak tahu; tidak ada kuncinya = belum ditanya. Hanya untuk pelapor sendiri, tidak publik. */
const CARI_ISIAN = [["nama", "Nama lengkap", "Orang yang dicari", true], ["panggilan", "Nama panggilan", "Orang yang dicari", true], ["hubungan", "Hubungan dengan Anda", "Orang yang dicari", true],
  ["kelamin", "Jenis kelamin", "Ciri-ciri", false, "cr"], ["umur", "Umur", "Ciri-ciri", false, "cr", " tahun"], ["tinggi", "Tinggi badan", "Ciri-ciri", false, "cr", " cm"], ["berat", "Berat badan", "Ciri-ciri", false, "cr", " kg"],
  ["pakaian", "Pakaian terakhir", "Ciri-ciri", true, "cr"], ["tanda", "Tanda lain", "Ciri-ciri", false, "cr"],
  ["lokasi", "Lokasi terakhir terlihat", "Terakhir terlihat", true], ["waktu", "Waktu terakhir terlihat", "Terakhir terlihat", true], ["foto", "Foto", "Terakhir terlihat", false],
  ["nomor", "Nomor WhatsApp orang itu", "Kontak", false], ["kontak", "Nomor yang dihubungi", "Kontak", true], ["tempat", "Tempat menunggu", "Kontak", true]];
const isianCari = sesi => { const c = sesi.cari || {}, cr = c.cr || {};
  return CARI_ISIAN.map(([nama, label, kelompok, wajib, dari, satuan = ""]) => {
    let ada, v;
    if (nama === "lokasi") { const l = sesi.isian.lokasi?.nilai?.wilayah; ada = !!l; v = l ? `Desa/Kel. ${l.desa}, Kec. ${l.kec}, ${l.kab}` : null; }
    else if (nama === "foto") { const n = c.fotoIds?.length || (c.foto ? 1 : 0); ada = "foto" in c || n > 0; v = n ? `${n} foto` : null; }
    else { const o = dari ? cr : c; ada = nama in o; v = o[nama]; }
    return {nama: `cari_${nama}`, label, kelompok, wajib, status: !ada ? "kosong" : v == null || v === "" ? "tidaktahu" : "isi", tampil: v == null || v === "" ? (ada ? "Tidak tahu" : "") : `${v}${satuan}`, asal: null}; }); };
/* panel Isian laporan untuk Lapor Kegiatan (lapor-prabencana F-C): isian kegiatan, bukan isian kejadian; nama berawalan kg_ (layar memakainya untuk label jalur) */
const KG_ISIAN = [["arah", "Arah risiko", "Kegiatan", true], ["kategori", "Kategori", "Kegiatan", true], ["lokasi", "Lokasi", "Lokasi", true], ["waktu", "Mulai terlihat", "Kegiatan", true],
  ["uraian", "Uraian", "Kegiatan", true], ["foto", "Foto", "Bukti", false], ["dihubungi", "Sudah melapor ke", "Kegiatan", false]];
const isianKegiatan = sesi => { const k = sesi.kegiatan || {};
  if (sesi.status === "kg_terkirim") return [];   // rincian sudah dihapus dari sesi sesudah terkirim (hanya di lapor_kegiatan untuk petugas); panel tidak menampilkan isian kosong lagi
  return KG_ISIAN.map(([nama, label, kelompok, wajib]) => {
    let v = null;
    if (nama === "lokasi") { const l = sesi.isian.lokasi?.nilai; v = l?.wilayah ? `Desa/Kel. ${l.wilayah.desa}, Kec. ${l.wilayah.kec}, ${l.wilayah.kab}` : l?.lat != null ? "Titik lokasi tercatat" : null; }
    else if (nama === "foto") { const n = (sesi.foto || []).length; v = n ? `${n} foto` : k.fotoSelesai ? "Tidak ada" : null; }
    else if (nama === "arah") v = KG_ARAH.find(a => a[0] === k.arah)?.[1] || null;
    else v = k[nama] || null;
    return {nama: `kg_${nama}`, label, kelompok, wajib, status: v == null ? "kosong" : "isi", tampil: v ?? "", asal: null}; }); };
/* panel Isian laporan untuk lapor darurat yang belum terkirim: hanya yang ditanya jalur pendek (lokasi, jenis, korban, penyelamatan bila ada korban, foto),
   bukan 26 isian laporan biasa (pemilik 26 Nov 2026: "Isian laporan ini menyesuaikan ya yang dipilih"). Sesudah terkirim, Tambah kabar memakai isian lengkap. */
const DARURAT_ISIAN = ["lokasi", "jenis", "waktu"], DARURAT_KORBAN = {ya: "Ada orang terluka, hilang, atau terjebak", tidak: "Tidak ada", belum_tahu: "Belum tahu"};
const modeDarurat = s => !!s.darurat && !s.terkirim && !s.cari;
const isianDarurat = sesi => { const biasa = new Map(ISIAN.map(i => [i.nama, barisIsian(sesi, i)])), k = sesi.darurat.korban;   // dari spek penuh: darurat menanyakan medis walau berlakuSesi menyaringnya
  const isi = [...DARURAT_ISIAN.map(n => biasa.get(n)).filter(Boolean),
    {nama: "darurat_korban", label: "Ada korban", kelompok: "Korban", wajib: true, status: k ? "isi" : "kosong", tampil: DARURAT_KORBAN[k] || "", asal: null}];
  if (k === "ya") isi.push(...["butuh_penyelamatan", "butuh_medis"].map(n => biasa.get(n)).filter(Boolean));
  const f = (sesi.foto || []).length;
  isi.push({nama: "darurat_foto", label: "Foto atau video", kelompok: "Kejadian", wajib: false, status: f ? "isi" : sesi.status === "ringkasan" ? "tidaktahu" : "kosong", tampil: f ? `${f} berkas` : "", asal: null});
  return isi; };
const persen = d => Math.round(100 * d.filter(x => x.status !== "kosong").length / d.length);
export const lengkapTampil = s => s.kegiatan ? persen(isianKegiatan(s)) : s.cari ? persen(isianCari(s)) : modeDarurat(s) ? persen(isianDarurat(s)) : lengkap(s);
export function isianTampil(sesi) {
  if (sesi.kegiatan) return isianKegiatan(sesi);
  if (sesi.cari) return isianCari(sesi);
  return isianBiasa(sesi);
}
export const isianPanel = sesi => sesi.kegiatan ? isianKegiatan(sesi) : sesi.cari ? isianCari(sesi) : modeDarurat(sesi) ? isianDarurat(sesi) : isianBiasa(sesi);
const barisIsian = (sesi, i) => { const x = sesi.isian[i.nama];
  return {nama: i.nama, label: i.label, kelompok: KELOMPOK.find(k => k.id === i.kelompok).label, wajib: !!i.wajib,
    status: !x ? "kosong" : x.nihil ? "nihil" : x.belum ? (x.tidakTahu ? "tidaktahu" : "belum") : "isi", tampil: x ? nilaiTampil(i, x) : "", asal: x?.asal?.sumber || null}; };
const isianBiasa = sesi => berlakuSesi(sesi).map(i => barisIsian(sesi, i));
export const keluaran = (h, sesi) => ({balasan: h.inti, pilihan: h.pilihan, ket: h.pilihanKet || null, minta: h.minta || null, satuan: h.satuan || sesi.satuan || null, isiAwal: h.isiAwal || null, form: h.form || null,
  banyak: !!h.banyak, grup: h.grup || null, kunci: h.kunci || null, saran: h.saran || 0, sudah: h.sudah || null, status: sesi.status, lengkap: lengkapTampil(sesi), isian: isianPanel(sesi), foto: (sesi.foto || []).length, bisaKembali: !!sesi.jejak?.length, kembali: !!h.kembali});
/* bagian jawaban yang sama untuk sesi yang sedang berjalan (cek status, GET /sesi) */
export const lanjutan = lanjut => ({pilihan: lanjut.pilihan, ket: lanjut.pilihanKet, minta: lanjut.minta, satuan: lanjut.satuan || null, form: lanjut.form, banyak: lanjut.banyak, grup: lanjut.grup, kunci: lanjut.kunci, saran: lanjut.saran, isiAwal: lanjut.isiAwal,
  lengkap: lengkapTampil(lanjut), isian: isianPanel(lanjut)});
export function sesiTampil(s) {
  if (!s) return {transkrip: []};
  return {transkrip: s.transkrip, nomor: s.nomor || null, pilihan: s.pilihan || null, ket: s.pilihanKet || null, minta: s.minta || null, satuan: s.satuan || null, isiAwal: s.isiAwal || null,
    form: s.form || null, banyak: !!s.banyak, grup: s.grup || null, kunci: s.kunci || null, saran: s.saran || 0, status: s.status, lengkap: lengkapTampil(s), isian: isianPanel(s), foto: (s.foto || []).length,
    balasan: s.akhir?.inti || [...(s.transkrip || [])].reverse().find(t => t.dari === "bot")?.teks || null, bisaKembali: !!s.jejak?.length};
}

/* jawaban perintah "status": laporan milik nomor ini; milik = [{nomor, token, jenisLabel, terkirim, provKode, status}] */
export function jawabStatus(milik) {
  const balasan = milik.length ? `*Status laporan Anda*${milik.map(s => `\n\n*${s.nomor}*\n${s.jenisLabel || "Kejadian"}, dilaporkan ${waktuLapor(s.terkirim, s.provKode)}\nStatus: ${STATUS[s.status]}`).join("")}`
    : "*Belum ada laporan*\nNomor ini belum pernah mengirim laporan.";
  return {balasan, unduhan: milik.map(s => ({label: `Lacak ${s.nomor}`, url: `/lapor/lacak.html?t=${s.token}`, lacak: true}))};
}

/* ---------- dokumen PDF dan Word (KEPUTUSAN K8, D21): masukan scripts/lapor/dokumen.py ---------- */
export function bahanDokumen(s, p, fotoUrl) {
  const prov = s.isian.lokasi?.nilai?.wilayah?.provKode;
  const kelompok = KELOMPOK.map(k => ({judul: k.label, baris: berlakuSesi(s).filter(i => i.kelompok === k.id && i.nama !== "kronologi")
    .map(i => [i.label, nilaiTampil(i, s.isian[i.nama])])})).filter(g => g.baris.length);
  kelompok.push({judul: "Foto dan video", baris: (s.foto || []).length ? s.foto.map((f, n) => [`${f.jenis === "video" ? "Video" : "Foto"} ${n + 1}`, `${f.lencanaTeks}${f.lat != null ? `, ${f.lat.toFixed(5)}, ${f.lon.toFixed(5)}` : ""}${f.waktuAmbil ? `, diambil ${waktuLapor(f.waktuAmbil, prov)}` : ""}`]) : [["Foto", "Tidak ada"]]});
  // narasi gaya laporan pemantauan Koordalops (public/laporan_koordalops.js): judul, waktu, kronologis, dampak bernomor, kebutuhan
  const v = n => s.isian[n], ada = n => v(n) && !v(n).belum && !v(n).nihil, angka = n => ada(n) ? v(n).nilai : 0;
  const w = s.isian.lokasi?.nilai?.wilayah, jenis = labelJenis(v("jenis")?.nilai) || "Kejadian";
  const tempat = w ? `Desa/Kel. ${w.desa}${s.isian.lokasi.nilai.rt ? ` RT ${s.isian.lokasi.nilai.rt} RW ${s.isian.lokasi.nilai.rw}` : ""}, Kec. ${w.kec}, ${w.kab}, Prov. ${w.prov}` : "lokasi belum terbaca";
  const korban = [["meninggal", "meninggal dunia"], ["hilang", "hilang"], ["luka", "luka-luka"]].filter(([n]) => angka(n)).map(([n, t]) => `${angka(n).toLocaleString("id-ID")} orang ${t}`);
  const rumah = [["rumah_berat", "rusak berat"], ["rumah_sedang", "rusak sedang"], ["rumah_ringan", "rusak ringan"], ["rumah_terendam", "terendam"]].filter(([n]) => angka(n)).map(([n, t]) => `${angka(n).toLocaleString("id-ID")} unit ${t}`);
  const fas = [["fasilitas_sekolah", "sekolah", "nama_sekolah"], ["fasilitas_kesehatan", "fasilitas kesehatan", "nama_faskes"], ["fasilitas_ibadah", "tempat ibadah", "nama_ibadah"], ["jalan_jembatan", "titik jalan atau jembatan", "nama_jalan"]]
    .filter(([n]) => angka(n)).map(([n, t, nm]) => `${angka(n).toLocaleString("id-ID")} ${t}${ada(nm) ? ` (${v(nm).nilai})` : ""}`);
  const khusus = berlakuSesi(s).filter(i => i.kelompok === "khusus" && ada(i.nama)).map(i => `${i.label}: ${nilaiTampil(i, v(i.nama))}`);
  const narasi = {judul: `Bencana Alam ${jenis}${ada("subjenis") && v("subjenis").nilai !== "Belum diketahui" ? ` (${v("subjenis").nilai.toLowerCase()})` : ""} di ${w ? `${w.kab}, Prov. ${w.prov}` : "lokasi belum terbaca"}`,
    butir: [["Lokasi", tempat], ["Waktu kejadian", v("waktu")?.nilai || "belum didata"], ["Kronologis", v("kronologi")?.nilai || "belum didata"],
      ["Dampak", [`Korban jiwa: ${korban.length ? korban.join(", ") : v("meninggal")?.nihil ? "nihil" : "belum didata"}${angka("luka_inap") ? `, ${angka("luka_inap")} orang dirawat inap` : ""}.`,
        `Pengungsi: ${angka("mengungsi_jiwa") ? `${angka("mengungsi_jiwa").toLocaleString("id-ID")} jiwa${angka("mengungsi_kk") ? ` (${angka("mengungsi_kk").toLocaleString("id-ID")} KK)` : ""}${ada("titik_pengungsian") ? ` di ${v("titik_pengungsian").nilai}` : ""}` : v("mengungsi_jiwa")?.nihil ? "nihil" : "belum didata"}.`,
        `Kerusakan rumah: ${rumah.length ? rumah.join(", ") : "belum didata atau nihil"}.`, `Fasilitas umum: ${fas.length ? fas.join("; ") : "belum didata atau nihil"}.`, ...khusus.map(k => `${k}.`)]],
      ["Kebutuhan mendesak", ada("kebutuhan") ? v("kebutuhan").nilai : "belum didata"],
      ["Sumber", `Laporan ${s.tingkat === "bpbd" ? "petugas BPBD" : "warga"} melalui Pantau Bencana BNPB, ${waktuLapor(s.terkirim, prov)}${s.tingkat === "bpbd" ? "" : ", belum terverifikasi"}${ketLuring(s, prov)}.`]]};
  // foto: url bertoken (mesin mengunduh sendiri), bukan berkas lokal
  const foto = (s.foto || []).map(f => ({url: fotoUrl(f), ket: `${f.jenis === "video" ? `Video ${f.durasi ?? "?"} detik, ` : ""}${f.lencanaTeks}${f.waktuAmbil ? `, ${waktuLapor(f.waktuAmbil, prov)}` : ""}`}));
  return {narasi, foto, nomor: s.nomor, tingkat_label: s.tingkat === "bpbd" ? "" : "Laporan warga, belum terverifikasi",
    pelapor: {nama: p.nama || "Belum dikenal", peran: PERAN[p.peran] || "Warga", instansi: p.kab ? `BPBD ${p.kab}${p.jabatan ? `, ${p.jabatan}` : ""}` : null, wa_samar: waSamar(s.wa)},
    waktu_kejadian: s.isian.waktu?.nilai || "belum didata", waktu_lapor: waktuLapor(s.terkirim, prov),
    kelompok, kronologi: s.isian.kronologi?.nilai || ""};
}

/* ---------- lacak tanpa login: tanpa nomor WA, nama depan saja ---------- */
export function lacakTampil(s, p, t) {
  const w = s.isian.lokasi?.nilai?.wilayah, prov = w?.provKode;
  const sudah = new Map(s.tiket.riwayat.map(r => [r.ke, r]));
  return {nomor: s.nomor, status: s.tiket.status, statusLabel: STATUS[s.tiket.status], jenis: labelJenis(s.isian.jenis?.nilai) || "Kejadian",
    subjenis: s.isian.subjenis?.nilai || null, lokasi: w ? `Desa/Kel. ${w.desa}, Kec. ${w.kec}, ${w.kab}` : null, waktuKejadian: s.isian.waktu?.nilai || null,
    waktuLapor: waktuLapor(s.terkirim, prov), pelapor: (p?.nama || "").split(" ")[0], foto: (s.foto || []).length, terkirimMs: s.terkirim || null, bisaSusulan: bolehSusulan(s), versi: s.jumlahVersi || 1, fotoPertama: s.foto?.[0] ? `/api/lapor/foto/${s.foto[0].id}?t=${t}` : null,
    tahap: s.tiket.status === "tidak_valid" ? [...URUTAN.filter(k => sudah.has(k)), "tidak_valid"].map(k => ({kunci: k, label: STATUS[k], selesai: true, waktu: waktuLapor(sudah.get(k)?.waktu, prov), catatan: sudah.get(k)?.catatan || null}))
      : URUTAN.filter(k => k !== "diteruskan" || sudah.has(k)).map(k => ({kunci: k, label: STATUS[k], selesai: sudah.has(k), waktu: sudah.has(k) ? waktuLapor(sudah.get(k).waktu, prov) : null, catatan: sudah.get(k)?.catatan || null})),
    balasan: (s.balasan || []).map(b => ({teks: b.teks, waktu: waktuLapor(b.waktu, prov)})),
    bukti: (s.bukti || []).map(b => ({url: `/api/lapor/bukti/${b.id}?t=${t}`, waktu: waktuLapor(b.waktu, prov)})),   // foto penanganan petugas (K60, D88)
    ...tandaLuringLacak(s),
    unduhan: [{label: "Unduh PDF", url: `/api/lapor/unduh/${s.nomor}.pdf?t=${t}`}, {label: "Unduh Word", url: `/api/lapor/unduh/${s.nomor}.docx?t=${t}`}]};
}

/* angka dampak ringkas untuk peta dan kepala rincian; null = belum didata (kosong tidak pernah jadi nol); sama dengan lokal.mjs */
export const dampakRingkas = s => { const a = n => { const x = s.isian[n]; return !x || x.belum ? null : x.nihil ? 0 : x.nilai != null && x.nilai !== "" && Number.isFinite(Number(x.nilai)) ? Number(x.nilai) : null; };   // isian tanpa angka = kosong, bukan 0
  const rumah = ["rumah_berat", "rumah_sedang", "rumah_ringan"].map(a), adaRumah = rumah.some(v => v != null);
  return {meninggal: a("meninggal"), hilang: a("hilang"), luka: a("luka"), mengungsi: a("mengungsi_jiwa"), rumah: adaRumah ? rumah.reduce((t, v) => t + (v || 0), 0) : null}; };

/* nama tempat rusak dan titik pengungsian per jenis, untuk ditandai di peta meja (pemilik 21 Nov 2026: "sekolah mana yang rusak, tempat mengungsi, jalan rusak, langsung ditandai") */
const NAMA_TEMPAT = {sekolah: "nama_sekolah", faskes: "nama_faskes", ibadah: "nama_ibadah", jalan: "nama_jalan", pengungsian: "titik_pengungsian"};
export const tempatRusak = s => { const o = {};
  for (const [k, n] of Object.entries(NAMA_TEMPAT)) { const x = s.isian[n]; if (!x || x.belum || x.nihil || typeof x.nilai !== "string") continue;
    const d = x.nilai.split(/\n|[,;]\s*/).map(t => t.replace(/^\s*\d+[.)]\s*/, "").replace(/^[^:]{0,40}:\s*$/, "").trim()).filter(t => t.length >= 3 && t.length <= 80).slice(0, 10);
    if (d.length) o[k] = d; }
  return Object.keys(o).length ? o : null; };

/* tanda darurat untuk meja (K68, K90). luring: Lapor tanpa sinyal, simpan = jam simpan di HP atau null bila jam HP tidak sah; terlambat = tiba > 2 jam sesudah disimpan, tanpa pita (LR-09, Q3) */
export const daruratRingkas = d => d ? {korban: d.korban || null, ...(d.cara ? {cara: d.cara} : {}), ...(d.tertunda ? {tertunda: true} : {}),
  ...(d.luring ? {luring: {simpan: Number.isFinite(d.luring.simpan) ? d.luring.simpan : null}} : {}), ...(d.terlambat ? {terlambat: true} : {})} : null;
/* penanda luring untuk halaman lacak dan dokumen: bentuk sama dengan meja (daruratRingkas), hanya penanda dan jam simpan, tanpa data perangkat (KEAMANAN-PRIVASI) */
export const tandaLuringLacak = s => { const d = daruratRingkas(s.darurat) || {}; return {...(d.luring ? {luring: d.luring} : {}), ...(d.terlambat ? {terlambat: true} : {})}; };
export const ketLuring = (s, prov) => { const t = tandaLuringLacak(s); if (!t.luring) return "";
  return `, dikirim dari luring${t.luring.simpan != null ? ` (disimpan di HP ${waktuLapor(t.luring.simpan, prov)})` : ""}${t.terlambat ? ", terlambat" : ""}`; };
/* ---------- ringkasan beku saat terkirim (kolom lapor_sesi.ringkas): meja dan alun-alun tidak perlu mengurai sesi utuh ---------- */
export function ringkasSesi(s) {
  const w = s.isian.lokasi?.nilai?.wilayah, angka = n => { const x = s.isian[n]; return x && !x.belum && !x.nihil ? x.nilai : 0; };
  return {waktuKejadian: s.isian.waktu?.nilai || null, waktuMs: s.isian.waktu?.ms || null, subjenis: s.isian.subjenis?.nilai || null,
    wilayah: w ? {kode: w.kode, desa: w.desa, kec: w.kec, kab: w.kab, kabKode: w.kabKode, prov: w.prov, provKode: w.provKode} : null,
    lengkap: lengkap(s), foto: (s.foto || []).length, dampakMeja: dampakRingkas(s), tempat: tempatRusak(s), darurat: daruratRingkas(s.darurat), bahasa: s.bahasa && s.bahasa !== "id" ? s.bahasa : null,   // K68; bahasa pelapor untuk petugas meja
    dampak: {meninggal: angka("meninggal"), hilang: angka("hilang"), luka: angka("luka"), mengungsi: angka("mengungsi_jiwa"),
      rumah: ["rumah_berat", "rumah_sedang", "rumah_ringan"].reduce((t, n) => t + angka(n), 0), terendam: angka("rumah_terendam")}};
}
/* waktu tanggap (D68), sama dengan tanggap() di scripts/lapor/lokal.mjs: menit dari terkirim, null = belum terjadi (bukan 0), tidak pernah negatif */
const menitTanggap = (w, t) => Number.isFinite(w) && Number.isFinite(t) ? Math.max(0, Math.round((w - t) / 6e4)) : null;
export function barisMeja(r) {
  const k = r.ringkas ? JSON.parse(r.ringkas) : {}, prov = k.wilayah?.provKode;
  return {nomor: r.nomor, status: r.status, statusLabel: STATUS[r.status], waktuLapor: waktuLapor(r.terkirim, prov), terkirim: r.terkirim,
    waktuKejadian: k.waktuKejadian || null, wa: r.wa, nama: r.nama || null, peran: PERAN[r.peran] || null, instansi: r.pkab ? `BPBD ${r.pkab}` : null,
    jenis: labelJenis(r.jenis), jenisId: r.jenis || null, subjenis: k.subjenis || null, lat: r.lat ?? null, lon: r.lon ?? null, wilayah: k.wilayah || null,
    lengkap: k.lengkap ?? 0, foto: k.foto || 0, darurat: k.darurat || null, balasan: r.balasan || 0, versi: r.versi || 1, adaSusulan: !!r.ada_susulan, dampak: k.dampakMeja || null, tempat: k.tempat || null,
    bahasa: k.bahasa ? BAHASA.find(([kd]) => kd === k.bahasa)?.[1] || null : null,
    tanggap: {dibuka: menitTanggap(r.t_dibuka, r.terkirim), tindak: menitTanggap(r.t_tindak, r.terkirim)}};
}
/* pembentuk bersama kartu publik (Alun-alun dan halaman hari ini, lapor-kejadian LK-04): jenis, subjenis, dan nama wilayah dari ringkasan
   yang sudah di-parse (k), dibangun dari nol supaya kolom baru di ringkas tidak ikut keluar. Tidak mengembalikan k. */
export function dasarPublik(r, k) {
  const w = k.wilayah || {};
  return {jenisId: r.jenis || null, jenis: labelJenis(r.jenis) || "Kejadian", subjenis: k.subjenis && k.subjenis !== "Belum diketahui" ? k.subjenis : null,
    lokasi: {desa: w.desa || null, kec: w.kec || null, kab: w.kab || null, prov: w.prov || null, provKode: w.provKode || null}};
}
export function barisAlun(r) {
  const k = r.ringkas ? JSON.parse(r.ringkas) : {}, {jenisId, jenis, subjenis, lokasi} = dasarPublik(r, k);
  return {ms: k.waktuMs || r.terkirim, id: r.id, jenisId, jenis, subjenis, waktu: k.waktuKejadian || null, lokasi, dampak: k.dampak || {},
    status: r.status, statusLabel: STATUS[r.status], tingkat: r.tingkat === "bpbd" ? "Petugas BPBD" : "Warga"};
}

/* rincian meja untuk staf; foto dan unduhan membawa token lacak t */
export function mejaRinciTampil(s, p, t) {
  const prov = s.isian.lokasi?.nilai?.wilayah?.provKode, nomor = s.nomor;
  return {nomor, token: t, status: s.tiket.status, pindah: PINDAH[s.tiket.status], statusLabel: STATUS,
    pelapor: {nama: p?.nama, wa: s.wa, peran: PERAN[p?.peran], kab: p?.kab || null, jabatan: p?.jabatan || null}, nomorTerverifikasi: s.verifikasi !== "ketik",   // D101: nomor ketikan tanpa kode belum terbukti milik pelapor
    waktuLapor: waktuLapor(s.terkirim, prov), waktuKejadian: s.isian.waktu?.nilai || null, isian: isianTampil(s), lengkap: lengkap(s), dampak: dampakRingkas(s), versi: s.jumlahVersi || 1, adaSusulan: !!s.adaSusulan, jenisId: s.isian.jenis?.nilai || null, wilayah: s.isian.lokasi?.nilai?.wilayah || null,
    lat: s.isian.lokasi?.nilai?.lat ?? null, lon: s.isian.lokasi?.nilai?.lon ?? null,
    foto: (s.foto || []).map(f => ({url: urlMedia(f, `?t=${t}`), sampul: `/api/lapor/foto/${f.id}?t=${t}`, jenis: f.jenis || "foto", durasi: f.durasi ?? null, lencana: f.lencanaTeks, waktu: f.waktuAmbil ? waktuLapor(f.waktuAmbil, prov) : null})),
    bukti: (s.bukti || []).map(b => ({id: b.id, url: `/api/lapor/bukti/${b.id}?t=${t}`, publik: !!b.publik, waktu: waktuLapor(b.waktu, prov), lokasi: b.lat != null})),
    riwayat: s.tiket.riwayat.map(r => ({...r, pelaku: pelakuLabel(r.pelaku), label: STATUS[r.ke], waktu: waktuLapor(r.waktu, prov)})), balasan: (s.balasan || []).map(b => ({teks: b.teks, oleh: pelakuLabel(b.oleh), waktu: waktuLapor(b.waktu, prov)})),
    unduhan: [{label: "PDF", url: `/api/lapor/unduh/${nomor}.pdf?t=${t}`}, {label: "Word", url: `/api/lapor/unduh/${nomor}.docx?t=${t}`}],
    bahasa: BAHASA.find(([k]) => k === (s.bahasa || "id"))?.[1] || null,
    transkrip: s.transkrip.map(x => ({dari: x.dari, teks: x.teks || (x.lokasi ? "Lokasi dibagikan" : ""), asli: x.asli || null, waktu: waktuLapor(x.waktu, prov)}))};
}
/* kode pelaku di D1 ("admin:<awalan>", "staf:<id>", "Sistem") tidak ditampilkan ke layar */
export const pelakuLabel = k => String(k || "").startsWith("staf:") ? "Staf BNPB" : String(k || "").startsWith("admin:") ? "Admin BNPB" : k || "Sistem";

/* ---------- Lapor Kegiatan di meja (lapor-prabencana D26, D28): baris daftar dan rincian dari baris lapor_kegiatan (Worker) atau salinan lokal yang sama bentuknya ----------
   r = {nomor, status, arah, kategori, desa_kode, kab_kode (4 angka), kab_nama, lokasi_teks, lat, lon, waktu, uraian, dihubungi, foto (JSON atau larik id), dibuat, wa?, nama?, peran?}.
   Tidak publik: dipakai hanya rute meja. Tanpa kalimat "pelaku" atau "penyebab"; laporan warga belum terverifikasi. */
export const RE_NOMOR_KG = /^KG-\d{6}-\d{2,3}$/;
/* tahap sama dengan tiket laporan kejadian, tanpa syarat tindakan dan foto penanganan (keduanya khusus kejadian) */
export const PINDAH_KG = PINDAH;
export const arahLabel = a => KG_ARAH.find(x => x[0] === a)?.[1] || null;
const fotoKg = f => { try { const a = Array.isArray(f) ? f : JSON.parse(f || "[]"); return Array.isArray(a) ? a.filter(x => /^[0-9a-f]{16}$/.test(x)) : []; } catch { return []; } };
export function wilayahKegiatan(r) {
  const kab4 = /^\d{4}$/.test(r.kab_kode || "") ? r.kab_kode : null, m = /^Desa\/Kel\. (.*?), Kec\. (.*?), (.*?), (.*)$/.exec(r.lokasi_teks || "");
  if (!kab4 && !r.desa_kode) return null;
  return {kode: r.desa_kode || null, desa: m?.[1] || null, kec: m?.[2] || null, kab: r.kab_nama || m?.[3] || null, prov: m?.[4] || null,
    kabKode: kab4 ? `${kab4.slice(0, 2)}.${kab4.slice(2)}` : null, provKode: (kab4 || r.desa_kode || "").slice(0, 2) || null};
}
export function barisMejaKegiatan(r) {
  const w = wilayahKegiatan(r), foto = fotoKg(r.foto);
  return {nomor: r.nomor, status: r.status, statusLabel: STATUS[r.status], waktuLapor: waktuLapor(r.dibuat, w?.provKode), terkirim: r.dibuat, waktuKejadian: r.waktu || null,
    wa: r.wa || null, nama: r.nama || null, peran: PERAN[r.peran] || null, instansi: null, jenis: "Kegiatan", jenisId: "kegiatan", subjenis: [arahLabel(r.arah), r.kategori].filter(Boolean).join(", ") || null,
    lat: r.lat ?? null, lon: r.lon ?? null, wilayah: w, lengkap: null, foto: foto.length, darurat: null, balasan: 0, versi: 1, adaSusulan: false, dampak: null, tempat: null,
    kegiatan: {arah: r.arah, kategori: r.kategori}};
}
/* rincian: fotoUrl(id) dari pemanggil (rute meja ber-hak, bukan token lacak); riwayat = baris lapor_kegiatan_riwayat */
export function mejaRinciKegiatan(r, {riwayat = [], fotoUrl = id => id, pindah = PINDAH_KG[r.status] || []} = {}) {
  const w = wilayahKegiatan(r), prov = w?.provKode;
  return {nomor: r.nomor, jenisId: "kegiatan", status: r.status, statusLabel: STATUS, pindah, waktuLapor: waktuLapor(r.dibuat, prov), wilayah: w, lat: r.lat ?? null, lon: r.lon ?? null,
    lokasiTeks: r.lokasi_teks || null, kegiatan: {arah: r.arah, arahLabel: arahLabel(r.arah), kategori: r.kategori, waktu: r.waktu || null, uraian: r.uraian || null, dihubungi: r.dihubungi || null},
    foto: fotoKg(r.foto).map(id => ({id, url: fotoUrl(id)})), pelapor: {nama: r.nama || null, wa: r.wa || null, peran: PERAN[r.peran] || null},
    riwayat: riwayat.map(x => ({dari: x.dari ?? null, ke: x.ke, label: STATUS[x.ke], catatan: x.catatan || null, pelaku: pelakuLabel(x.pelaku), waktu: waktuLapor(x.waktu, prov)})),
    catatan: "Laporan warga belum terverifikasi. Tidak tampil publik dan tidak membuat kejadian."};
}

/* PDF dibuat mesin di Mac mini, biasanya dalam 3 menit (antrean diambil tiap menit); halaman ini memuat ulang tiap 10 detik sampai berkasnya ada */
export const HALAMAN_TUNGGU_DOK = `<!doctype html><html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="10"><title>Dokumen sedang dibuat</title>
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:radial-gradient(70% 60% at 50% 35%,#1f4f93,#0b1f3a 78%);color:#0b1f3a;font:16px/1.55 Inter,system-ui,sans-serif}
main{width:min(460px,calc(100vw - 32px));padding:32px 28px 26px;background:#fff;border-radius:24px;text-align:center;box-shadow:0 24px 60px rgba(0,0,0,.3)}
.merek{display:flex;align-items:center;justify-content:center;gap:10px;margin-bottom:20px;font:800 15px system-ui;letter-spacing:.12em}.merek img{width:40px;height:40px}
.ikon{width:72px;height:72px;margin:0 auto 16px;display:grid;place-items:center;border-radius:20px;background:#e8eef8;color:#1f4f93}
.ikon svg{width:36px;height:36px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
h1{font-size:22px;margin:0 0 6px;letter-spacing:-.01em}p{margin:0}
.muat{height:6px;margin:20px 0 18px;border-radius:99px;background:#e8eef8;overflow:hidden}.muat i{display:block;width:35%;height:100%;border-radius:inherit;background:#e2803b;animation:jalan 1.6s ease-in-out infinite}
@keyframes jalan{0%{translate:-100% 0}100%{translate:300% 0}}@media (prefers-reduced-motion:reduce){.muat i{animation:none;width:100%;opacity:.5}}
ol{list-style:none;margin:0 0 18px;padding:0;display:grid;gap:8px;text-align:left}
li{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:12px;background:#f3f6fb;font-size:14px}li b{display:grid;place-items:center;width:24px;height:24px;flex:none;border-radius:50%;background:#1f4f93;color:#fff;font-size:12px}
.kecil{color:#4a5b75;font-size:13px}
</style>
<body><main><div class="merek"><img src="/lapor/lambang-bnpb.png" alt="">BNPB</div>
<div class="ikon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8Z"/><path d="M14 3v5h5M9 13h6M9 17h4"/></svg></div>
<h1>Dokumen laporan sedang dibuat</h1><p>Biasanya selesai dalam 3 menit.</p>
<div class="muat" role="progressbar" aria-label="Sedang membuat dokumen"><i></i></div>
<ol><li><b>1</b>Laporan Anda sudah diterima.</li><li><b>2</b>Dokumen disusun dari isian laporan.</li><li><b>3</b>Halaman ini mengunduh berkasnya sendiri begitu siap.</li></ol>
<p class="kecil">Boleh ditutup. PDF juga dikirim ke nomor WhatsApp pelapor begitu jadi.</p></main>`;
