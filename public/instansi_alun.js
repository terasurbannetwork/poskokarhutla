/* Tab Alun-alun di /instansi (AT-04 sampai AT-07; data/kajian-bnpb/alun-terpadu/). Kotak masuk utas warga di wilayah akun, balas atas nama lembaga, ubah status dengan alasan baku,
   tandai tidak valid. Rute /api/instansi/alun* (src/alun_instansi.js); nama lembaga diisi server. Memakai esc dan jamWIB dari /inti/format.js; api = api() milik instansi.js. */
(() => {
  "use strict";
  const API = "/api/instansi/alun", KOSONG = "tidak ada data";
  const JENIS = {butuh_bantuan: "Butuh bantuan", info_lapangan: "Info lapangan", tanya: "Pertanyaan", pengumuman: "Pengumuman"};
  const STATUS = {terbuka: "Terbuka", ditangani: "Ditangani", selesai: "Selesai"};
  const ALASAN = {bantuan_tiba: "Bantuan sudah tiba", instansi_lain: "Ditangani instansi lain", tidak_ditemukan: "Tidak ditemukan di lokasi", ganda: "Kiriman ganda", lainnya: "Lainnya", belum_selesai: "Pelapor menyatakan belum selesai"};
  const TANDA = {bukan_kebutuhan: "Bukan kebutuhan", ganda: "Kiriman ganda", luar_wilayah: "Di luar wilayah", lainnya: "Lainnya"};
  const PELAKU = {instansi: "Lembaga", admin: "Moderator", pelapor: "Pelapor", teruskan: "Diteruskan"};
  const TUTUP = ["bantuan_tiba", "instansi_lain", "tidak_ditemukan", "ganda", "lainnya"];
  const GALAT = {503: "Kotak masuk alun-alun belum diaktifkan.", 404: "Utas tidak ditemukan di wilayah ini.", 429: "Terlalu banyak tindakan dalam waktu singkat. Coba lagi nanti."};
  const bagian = (ey, judul, isi) => {
    const nama = esc(judul);
    return `<section class="ex ex-std"><header class="ex-hd"><span class="ex-ey">${esc(ey)}</span><div class="ex-jd"><h3>${nama}</h3></div></header><div class="ex-bd">${isi}</div></section>`;
  };
  const opsi = (peta, pilih) => Object.entries(peta).map(([k, v]) => `<option value="${esc(k)}"${k === pilih ? " selected" : ""}>${esc(v)}</option>`).join("");
  const pesanGagal = r => GALAT[r.status] || r.j?.galat || "Belum bisa dimuat. Coba lagi sebentar lagi.";
  const pil = (t, k = "") => `<span class="in-pil ${k}">${esc(t)}</span>`;

  /* keadaan (saringan, halaman, utas terbuka) hidup di luar tampil(): pindah tab tidak mengosongkan wadah dan tidak membuang isian */
  const S = {saring: {jenis: "", status: "", belum: false}, kursor: 0, dipilih: null, mintaKotak: 0, mintaRinci: 0, wadah: null};
  async function tampil(w, api) {
    if (S.wadah === w && w.dataset.dimuat === "1") return;   // sudah dimuat: tab dipakai ulang apa adanya; "Segarkan" memuat ulang daftar
    S.wadah = w; w.dataset.dimuat = "1";
    w.innerHTML = bagian("Kotak masuk", "Kotak masuk alun-alun", `<div class="in-filter">
        <label>Jenis <select data-saring="jenis"><option value="">Semua</option>${opsi(JENIS, S.saring.jenis)}</select></label>
        <label>Status <select data-saring="status"><option value="">Semua</option>${opsi(STATUS, S.saring.status)}</select></label>
        <label><input type="checkbox" data-saring="belum"${S.saring.belum ? " checked" : ""}> Belum dijawab resmi</label>
        <button type="button" class="lp-tombol" data-segarkan>Segarkan</button></div><div id="alDaftar" aria-live="polite"></div><div id="alHal" class="in-filter"></div>`) + `<div id="alRinci" hidden></div>`;
    const daftar = w.querySelector("#alDaftar"), hal = w.querySelector("#alHal"), rinci = w.querySelector("#alRinci");
    async function muatKotak() {
      const n = ++S.mintaKotak;
      daftar.setAttribute("aria-busy", "true"); daftar.innerHTML = `<p class="lp-kecil">Memuat…</p>`;   // umpan balik segera; filter dan paginasi tidak diganti
      const q = new URLSearchParams({kursor: String(S.kursor)}); if (S.saring.jenis) q.set("jenis", S.saring.jenis); if (S.saring.status) q.set("status", S.saring.status); if (S.saring.belum) q.set("belum_dijawab", "1");
      const r = await api("GET", `${API}?${q}`);
      if (n !== S.mintaKotak) return;   // saringan lain menyusul: jawaban lama dibuang (penghitung rincian terpisah)
      daftar.removeAttribute("aria-busy");
      if (!r.ok) { daftar.innerHTML = `<p class="lp-kecil">${esc(pesanGagal(r))}</p>`; hal.innerHTML = ""; return; }
      daftar.innerHTML = r.j.utas.length ? `<ul class="in-daftar">${r.j.utas.map(u => `<li><button type="button" class="lp-tombol" data-utas="${esc(u.id)}" aria-expanded="${u.id === S.dipilih}">${esc(u.judul)}</button>
        <span class="lp-kecil">${esc(JENIS[u.jenis] || u.jenis)}, ${esc(u.kab || u.prov_nama || KOSONG)}, ${esc(jamWIB(u.dibuat))}</span>
        ${u.bantuan ? pil(STATUS[u.bantuan]) : ""}${u.dijawab_resmi ? pil("Sudah dijawab resmi") : ""}${u.tidak_valid ? pil("Ditandai tidak valid", "merah") : ""}</li>`).join("")}</ul>` : `<p class="lp-kecil">Belum ada utas untuk wilayah ini.</p>`;
      hal.innerHTML = `${S.kursor ? `<button type="button" class="lp-tombol" data-hal="-20">Sebelumnya</button>` : ""}${r.j.berikut ? `<button type="button" class="lp-tombol" data-hal="20">Berikutnya</button>` : ""}`;
    }
    w.addEventListener("change", e => {
      const s = e.target.dataset?.saring; if (!s) return;
      S.saring = {...S.saring, [s]: s === "belum" ? e.target.checked : e.target.value}; S.kursor = 0; muatKotak();
    });
    w.addEventListener("click", e => {
      if (e.target.closest("[data-segarkan]")) { muatKotak(); return; }
      const h = e.target.closest("[data-hal]"); if (h) { S.kursor = Math.max(0, S.kursor + Number(h.dataset.hal)); muatKotak(); return; }
      const b = e.target.closest("[data-utas]"); if (!b) return;
      S.dipilih = b.dataset.utas;
      for (const x of daftar.querySelectorAll("[data-utas]")) x.setAttribute("aria-expanded", String(x === b));   // chrome urgent, isi menyusul
      rinci.hidden = false; rinci.innerHTML = bagian("Rincian", "Rincian utas", `<p class="lp-kecil">Memuat…</p>`); muatRinci();
    });
    async function muatRinci(pesan) {
      const id = S.dipilih, n = ++S.mintaRinci, r = await api("GET", `${API}/${encodeURIComponent(id)}`);
      if (n !== S.mintaRinci) return;   // klik utas lain menyusul
      if (!r.ok) { rinci.innerHTML = bagian("Rincian", "Rincian utas", `<p class="lp-kecil">${esc(pesanGagal(r))}</p>`); return; }
      const u = r.j.utas, ubah = r.j.bisa_ubah_status;
      const balasan = r.j.balasan.length ? `<ul class="in-daftar">${r.j.balasan.map(b => `<li>${b.lembaga ? pil(b.lembaga) : b.petugas ? pil("Petugas pusat") : ""} ${esc(b.teks)} <span class="lp-kecil">${esc(jamWIB(b.dibuat))}</span></li>`).join("")}</ul>` : `<p class="lp-kecil">Belum ada balasan.</p>`;
      const riwayat = r.j.riwayat.length ? `<table class="op-tabel"><thead><tr><th>Waktu</th><th>Dari</th><th>Ke</th><th>Oleh</th><th>Alasan</th><th title="Hanya terlihat staf dan lembaga">Catatan</th></tr></thead><tbody>${r.j.riwayat.map(x =>
        `<tr><td>${esc(jamWIB(x.waktu))}</td><td>${esc(STATUS[x.dari])}</td><td>${esc(STATUS[x.ke])}</td><td>${esc(x.lembaga || PELAKU[x.pelaku] || x.pelaku)}</td><td>${esc(ALASAN[x.alasan] || "")}</td><td>${esc(x.catatan_staf || "")}</td></tr>`).join("")}</tbody></table>` : `<p class="lp-kecil">Belum ada perubahan status.</p>`;
      rinci.innerHTML = bagian("Rincian", "Rincian utas", `${pesan ? `<p class="lp-kecil" role="status">${esc(pesan)}</p>` : ""}
        <h4 class="in-sub">${esc(u.judul)}</h4><p>${esc(u.teks)}</p>
        <p class="lp-kecil">${esc(JENIS[u.jenis] || u.jenis)}, ${esc(u.kab || u.prov_nama || KOSONG)}, ${esc(jamWIB(u.dibuat))}${u.bantuan ? ", status " + esc(STATUS[u.bantuan]) : ""}${r.j.tanda ? ", ditandai tidak valid (" + esc(TANDA[r.j.tanda]) + ")" : ""}</p>
        <h4 class="in-sub">Balasan</h4>${balasan}
        <form data-aksi="balas"><label>Balas atas nama lembaga<textarea name="teks" maxlength="280" rows="3" required></textarea></label><button type="submit" class="lp-tombol utama">Kirim balasan</button></form>
        ${ubah ? `<h4 class="in-sub">Status kebutuhan</h4><form data-aksi="status"><label>Status baru <select name="status">${opsi(STATUS, u.bantuan)}</select></label>
          <label>Alasan menutup <select name="alasan">${opsi(Object.fromEntries(TUTUP.map(k => [k, ALASAN[k]])))}</select></label>
          <label>Catatan untuk staf, tidak tampil publik <input name="catatan" maxlength="280"></label><button type="submit" class="lp-tombol utama">Simpan status</button></form>` : ""}
        <h4 class="in-sub">Riwayat status</h4>${riwayat}
        ${r.j.tanda ? "" : `<h4 class="in-sub">Tandai tidak valid</h4><form data-aksi="tanda"><label>Alasan <select name="alasan">${opsi(TANDA)}</select></label>
          <p class="lp-kecil">Utas tetap tampil, tetapi keluar dari rekap dan pencocokan kejadian, lalu masuk antrean moderator.</p><button type="submit" class="lp-tombol">Tandai</button></form>`}`);
    }
    rinci.addEventListener("submit", async e => {
      e.preventDefault();
      const f = e.target, aksi = f.dataset.aksi, tombol = f.querySelector("button[type=submit]"), v = Object.fromEntries(new FormData(f));
      if (aksi === "status" && v.status !== "selesai") delete v.alasan;
      const teksAsal = tombol.textContent; tombol.disabled = true; tombol.textContent = "Memproses…";
      const r = await api("POST", `${API}/${aksi}/${encodeURIComponent(S.dipilih)}`, v);
      if (!r.ok) { tombol.disabled = false; tombol.textContent = teksAsal; f.querySelector("[role=alert]")?.remove(); f.insertAdjacentHTML("afterbegin", `<p class="lp-kecil" role="alert">${esc(pesanGagal(r))}</p>`); return; }
      muatRinci({balas: "Balasan terkirim.", status: "Status disimpan.", tanda: "Utas ditandai tidak valid."}[aksi]); muatKotak();
    });
    muatKotak();
  }
  window.AlunInstansi = {tampil};
})();
