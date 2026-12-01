/* Kartu "Kabar warga" di halaman kejadian (AT-11; data/kajian-bnpb/alun-terpadu/ALUR.md, DESAIN-TEKNIS 3).
   Rute: GET /api/siklus/kejadian/:id/alun -> {kejadian, utas: [{id, jenis, judul, bencana, kab, bantuan, dibuat}]} (hanya utas terpasang yang masih tampil, hak sama dengan detail kejadian).
   Hanya baca. Kiriman warga tidak membuat kejadian dan tidak mengubah fasenya; angka tidak dijumlah dengan sumber lain, jadi kartu hanya mendaftar utas. */
import {h, ik, api, kartu, kead, kosongkan, namaKab, wib} from "./inti.js";

const G = globalThis, nanti = f => (G.nanti ? G.nanti(f) : f());
export const JENIS_UTAS = {butuh_bantuan: "Butuh bantuan", info_lapangan: "Info lapangan", tanya: "Tanya"};
export const STATUS_BANTUAN = {terbuka: "Terbuka", ditangani: "Ditangani", selesai: "Selesai"};

/* ---------- model murni (diuji tanpa DOM) ---------- */
export function modelKabar(d) {
  const u = Array.isArray(d?.utas) ? d.utas : [];
  return {
    baris: u.map(x => ({id: x.id, jenis: JENIS_UTAS[x.jenis] ?? "tidak ada data", judul: String(x.judul ?? "").trim() || "tidak ada data", kab: x.kab || (x.kab4 ? namaKab(x.kab4) : null) || "tidak ada data",
      bantuan: x.jenis === "butuh_bantuan" ? STATUS_BANTUAN[x.bantuan] ?? "tidak ada data" : null, waktu: (x.dibuat == null ? null : wib(x.dibuat)) ?? "tidak ada data"})),
    jumlah: u.length,
  };
}

/* ---------- tampilan ---------- */
export function kartuAlun(id) {
  const isi = h("div", {}, kead("memuat")), dasar = `/api/siklus/kejadian/${id}/alun`;
  const k = kartu({ey: [ik("jiwa", 12), "Alun-alun"], id: "k-alun", judul: [ik("tanya", 16), " Kabar warga"], isi: [isi]});
  async function muat() {
    kosongkan(isi).append(kead("memuat"));
    const r = await api(dasar);
    if (r.status === 503) return isi.replaceChildren(kead("kosong", {teks: "Kabar warga belum diaktifkan."}));
    if (r.status === 404) return isi.replaceChildren(kead("kosong", {teks: "Kejadian ini belum punya kabar warga yang tertaut."}));
    if (!r.ok) return isi.replaceChildren(r.status === 401 ? kead("sesi") : kead("galat", {teks: r.status === 403 ? (r.j?.galat || "Peran kamu belum berhak membuka bagian ini") : undefined, ulang: muat}));
    const m = modelKabar(r.j);
    if (!m.jumlah) return isi.replaceChildren(kead("kosong", {teks: "Belum ada kabar warga yang tertaut ke kejadian ini."}));
    const kep = h("tr", {}, ["Jenis", "Kabar", "Wilayah", "Status", "Waktu"].map(t => h("th", {}, t)));
    const tb = m.baris.map(b => h("tr", {}, h("td", {}, b.jenis), h("td", {}, b.judul), h("td", {}, b.kab), h("td", {}, b.bantuan ?? "tidak ada data"), h("td", {}, b.waktu)));
    isi.replaceChildren(h("div", {class: "ex-tabel"}, h("table", {}, h("thead", {}, kep), h("tbody", {}, tb))),
      h("p", {class: "sk-para"}, "Kabar dari Alun-alun, tidak dijumlah dengan angka sumber lain."));
  }
  nanti(muat);
  return k;
}
