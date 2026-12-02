/* Pos Komando Digital: fungsi murni (ALGORITMA 1 sampai 10), tanpa D1 dan tanpa impor lain selain konstanta, supaya bisa diuji tanpa database.
   Waktu = ms epoch UTC; hari dan jam tampil WIB. Tidak ada model, skor, atau AI (D14). Kosong tidak pernah menjadi nol. */
import {FASE_BUKA, JAM, HARI, PERIODE_JAM, PERIODE_MULAI_WIB, JAM_INGAT_WIB, MAKS_INGAT_TUGAS, JENIS_WA, SEKSI} from "./po_konst.js";

/* 1. syarat buka pos: fase terverifikasi, tanggap, atau transisi; kejadian digabung atau dibatalkan tidak pernah (fase-nya memang di luar daftar) */
export const bisaBuka = k => !!k && FASE_BUKA.includes(k.fase);
/* kejadian digabung atau dibatalkan: pos tetap terbaca, tidak bisa ditulis lagi (ALUR keadaan salah) */
export const kejadianTertutup = k => !k || k.fase === "digabung" || k.fase === "dibatalkan";

/* 3. periode: mulai 07.00 WIB di hari yang dipilih (bawaan Q6), akhir = mulai + 24 jam */
export const mulaiPeriode = ymd => Date.parse(`${ymd}T${String(PERIODE_MULAI_WIB).padStart(2, "0")}:00:00+07:00`);
export const akhirPeriode = mulai => mulai + PERIODE_JAM * JAM;
export const tumpangTindih = (ada, mulai, akhir) => ada.some(p => p.mulai < akhir && p.akhir > mulai);
export const periodeBerjalan = (periode, kini) => periode.filter(p => p.mulai <= kini && kini < p.akhir).sort((a, b) => b.nomor - a.nomor)[0] ?? null;
/* usulan, tidak disimpan sampai staf menekan simpan; null bila belum ada periode */
export const periodeBerikut = periode => {
  const t = [...periode].sort((a, b) => b.nomor - a.nomor)[0];
  return t ? {nomor: t.nomor + 1, mulai: t.akhir, akhir: akhirPeriode(t.akhir)} : null;
};

/* 2. pemegang jabatan = baris dengan id terbesar per jabatan; tanpa baris = "belum diisi" (null) */
export const pemegangTerkini = baris => {
  const m = {};
  for (const b of baris) if (!m[b.jabatan] || b.id > m[b.jabatan].id) m[b.jabatan] = b;
  return m;
};

/* 4. lewat tenggat dihitung, bukan status; tugas tanpa baris dl_tindak berstatus belum */
export const statusTugas = t => t.status ?? "belum";
export const lewat = (t, kini) => statusTugas(t) !== "selesai" && t.tenggat < kini;
export const sisaJam = (tenggat, kini) => Math.round((tenggat - kini) / JAM);
export const labelSisa = (tenggat, kini) => { const n = sisaJam(tenggat, kini); return n < 0 ? `lewat ${-n} jam` : `${n} jam`; };

/* 5. hitungan papan per seksi dan total; semua = 0 tampil "belum ada tugas", tidak pernah 0 persen. Tanpa angka gabungan lintas pos. */
const hitungSatu = (ts, kini) => {
  const semua = ts.length, selesai = ts.filter(t => statusTugas(t) === "selesai").length, lw = ts.filter(t => lewat(t, kini)).length;
  return {semua, selesai, terbuka: semua - selesai, lewat: lw, ringkas: semua ? `${selesai} dari ${semua} selesai` : "belum ada tugas"};
};
export const hitungPapan = (tugas, jabatan, kini) => {
  const per = {};
  for (const s of SEKSI) per[s] = {...hitungSatu(tugas.filter(t => t.seksi === s), kini), jabatan_belum_diisi: !jabatan?.[s]};
  return {total: hitungSatu(tugas, kini), seksi: per};
};

/* F-11 / 8: tugas terbuka periode N tampil di periode N+1 sebagai tautan; status tetap satu di dl_tindak */
export const tugasDibawa = (periode, tugas) => {
  const urut = [...periode].sort((a, b) => a.nomor - b.nomor), h = {};
  for (let i = 1; i < urut.length; i++) h[urut[i].id] = tugas.filter(t => t.periode_id === urut[i - 1].id && statusTugas(t) !== "selesai").map(t => t.id);
  return h;
};

/* 6. rapat tanpa notulen beku lebih dari 24 jam sesudah jadwal */
export const notulenBelum = (rapat, adaBeku, kini) => ["terjadwal", "berlangsung", "selesai"].includes(rapat.status) && rapat.jadwal + HARI < kini && !adaBeku;

/* 7. serialisasi kanonik: kunci objek diurut leksikografis, tanpa spasi, UTF-8 (JSON.stringify); sidik = sha256 heksadesimal */
export const kanonik = x => JSON.stringify(urut(x));
const urut = x => Array.isArray(x) ? x.map(urut) : x && typeof x === "object" ? Object.fromEntries(Object.keys(x).sort().map(k => [k, urut(x[k])])) : x;
export const sidikHex = async s => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)))].map(b => b.toString(16).padStart(2, "0")).join("");
export const kunciR2 = (jenis, poskoId, refId, versi) => `posko/${jenis}/${poskoId}/${refId}/v${versi}.json`;

/* 9. kunci tugas di dl_tindak */
export const kunciTugas = (kejadianId, tugasId) => `komando|${kejadianId}|${tugasId}`;

/* ---- 10. pengingat tenggat ---- */
const wib = ms => new Date(ms + 7 * JAM);
export const jamWib = ms => wib(ms).getUTCHours();
export const jamIngat = ms => JAM_INGAT_WIB.includes(jamWib(ms));
export const labelWaktuWib = ms => { const d = wib(ms).toISOString(); return `${d.slice(0, 10)} ${d.slice(11, 13)}.${d.slice(14, 16)} WIB`; };
export const rujukanIngat = (tugasId, ms) => { const d = wib(ms).toISOString(); return `${tugasId}.${d.slice(0, 4)}${d.slice(5, 7)}${d.slice(8, 10)}${d.slice(11, 13)}`; };   // 16 + 1 + 10 = 27 karakter (batas 40)
export const potong = (s, n) => s.length > n ? s.slice(0, n - 1).trimEnd() + "." : s;
/* Tanpa nama, nomor, wilayah rinci, atau angka korban. */
export const pesanIngat = (judul, tenggat, lain = 0) => `Pengingat tugas Pos Komando: ${potong(judul, 80)}, tenggat ${labelWaktuWib(tenggat)}.${lain > 0 ? ` Ada ${lain} tugas terbuka lain.` : ""}`;

/* kandidat: [{tugas_id, tujuan, judul, tenggat, ingat_n, ingat_waktu}] sudah disaring SQL (terbuka, pos buka, penanggung orang bersetuju WA, H-1 atau lewat).
   jamLalu: tujuan yang sudah dikirimi posko_tenggat dalam satu jam terakhir (dari wa_antre). Satu pesan per orang per jam; paling banyak 3 per tugas (pencacah ingat_n di po_tugas,
   karena wa_antre dibersihkan 24 jam sesudah terkirim); yang paling jarang diingatkan didahulukan supaya bergilir, lalu yang paling mendesak. Tugas lain milik orang yang sama
   menyusul di jendela berikutnya dan hanya disebut jumlahnya. Idempoten: klaim di SQL menolak pengingat kedua dalam satu jam untuk tugas yang sama. */
export const pilihPengingat = (kandidat, jamLalu, kini) => {
  const per = new Map();
  for (const k of kandidat) {
    if (k.ingat_n >= MAKS_INGAT_TUGAS || (k.ingat_waktu != null && k.ingat_waktu > kini - JAM) || jamLalu.has(k.tujuan)) continue;
    (per.get(k.tujuan) ?? per.set(k.tujuan, []).get(k.tujuan)).push(k);
  }
  return [...per].map(([tujuan, ts]) => {
    ts.sort((a, b) => a.ingat_n - b.ingat_n || a.tenggat - b.tenggat);
    const u = ts[0];
    return {tujuan, jenis: JENIS_WA, rujukan: rujukanIngat(u.tugas_id, kini), tugas_id: u.tugas_id, pesan: pesanIngat(u.judul, u.tenggat, ts.length - 1)};
  });
};
