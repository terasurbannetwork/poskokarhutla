/* DATA REKAAN untuk uji F-A Risiko di Lokasi Saya (tests/lapor/prabencana_*.test.mjs). Bukan data nyata, tidak tampil di layar.
   Satu provinsi "14" (kotak lon 100-101, lat 0-1), satu kab "14.06", tiga desa persegi berjajar di lat 0,5-0,6:
   A 14.06.01.1001 lon 100,00-100,02 (berbaris kelas), B 14.06.01.2002 lon 100,02-100,10 (baseline semua 0), C 14.06.02.2003 lon 100,10-100,20 (tanpa baris kelas). */
const kotak = (x0, y0, x1, y1) => ({type: "Polygon", coordinates: [[[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]]});
export const DESA_A = "14.06.01.1001", DESA_B = "14.06.01.2002", DESA_C = "14.06.02.2003";
export const DATA = {
  "/geo/provinsi.json": {features: [{properties: {kode: "14"}, geometry: kotak(100, 0, 101, 1)}]},
  "/geo/desa/14.06.json": {features: [
    {properties: {kd: DESA_A}, geometry: kotak(100.0, 0.5, 100.02, 0.6)},
    {properties: {kd: DESA_B}, geometry: kotak(100.02, 0.5, 100.1, 0.6)},
    {properties: {kd: DESA_C}, geometry: kotak(100.1, 0.5, 100.2, 0.6)}]},
  "/data/desa_cari.json": {kab: {"14.06": "Kabupaten Rekaan"}, baris: [[DESA_A, "Desa Rekaan A", "Kec Rekaan"], [DESA_B, "Desa Rekaan B", "Kec Rekaan"], [DESA_C, "Desa Rekaan C", "Kec Rekaan Dua"]]},
  // baseline A "302010": BNJ tinggi, BDG 0, LSR sedang, GEL 0, KHT rendah, KEK 0
  "/data/kelas_desa/14.json": {prov: "14", bahaya: ["BNJ", "BDG", "LSR", "GEL", "KHT", "KEK"], kab: {"1406": [[DESA_A, "Desa Rekaan A", "Kec Rekaan", "302010", "333333"], [DESA_B, "Desa Rekaan B", "Kec Rekaan", "000000", "111111"]]}},
  "/data/inarisk/irbi.json": {tahun: [2024, 2025], kolom: ["total", "gempabumi", "tsunami", "banjir", "longsor", "gunungapi", "karlahut", "kekeringan", "cuaca_ekstrem", "abrasi"], dibuat: "2026-11-24",
    nilai: {"1406": {"2024": [100, 20, 20, 20, 20, 20, 20, 20, 20, 20], "2025": [150, 8.4, null, 30, 10, 3.5, 12, 16, 24, 28]}}},
  "/banjir/data/gunungapi_status.json": {gunung: [{nama: "Rekaan Dekat", lat: 0.6, lon: 100.2, radius_km: null}, {nama: "Rekaan Jauh", lat: 3, lon: 100.05, radius_km: 5}]},
  "/lapor/edukasi.json": {catatan: "rekaan", topik: [
    {id: "banjir", judul: "Banjir", sebelum: ["Butir banjir satu.", "Butir banjir dua."], sumber: [{lembaga: "BNPB", judul: "Buku rekaan banjir", url: "https://contoh.invalid/b"}]},
    {id: "longsor", judul: "Tanah longsor", sebelum: ["Butir longsor satu."], sumber: [{lembaga: "BNPB", judul: "Buku rekaan longsor", url: "https://contoh.invalid/l"}]},
    {id: "karhutla", judul: "Karhutla", sebelum: ["Butir karhutla."], sumber: [{lembaga: "BNPB", judul: "Buku rekaan karhutla", url: ""}]}]},
};
/* pemuat berkas rekaan; dibaca dicatat supaya uji bisa memeriksa berkas yang tidak boleh dimuat */
export function muatRekaan(ubah = {}) {
  const dibaca = [];
  const muat = async p => { dibaca.push(p); const d = p in ubah ? ubah[p] : DATA[p]; if (d == null) throw new Error(`aset ${p} 404`); return structuredClone(d); };
  return Object.assign(muat, {dibaca});
}
export const KINI = Date.parse("2026-12-02T03:00:00Z");
export const LEVEL_SEGAR = {dibuat: KINI - 10 * 60e3, gunung: [{nama: "Rekaan Dekat", level: 3}, {nama: "Rekaan Jauh", level: 2}]};
export const LEVEL_BASI = {dibuat: KINI - 120 * 60e3, gunung: [{nama: "Rekaan Dekat", level: 3}]};
