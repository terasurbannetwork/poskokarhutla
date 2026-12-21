/* Pilih profil + PIN akun TNI AD (paket data/kajian-bnpb/akun-tniad; API src/pemirsa_profil.js). Kartu dan dialog memakai komponen profil BPBD (instansi_profil.css).
   Urutan: Kasad lalu staf (dari Worker). Profil terkunci tampil redup dengan jam buka. PIN tidak pernah disimpan di peramban. */
const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const jam = ms => new Date(ms).toLocaleTimeString("id-ID", {hour: "2-digit", minute: "2-digit", timeZone: "Asia/Jakarta"}).replace(":", ".");
const LABEL = {kasad: "Kasad", staf: "Staf"};
const awal = n => String(n || "").split(/\s+/).filter(Boolean).slice(0, 2).map(x => x[0]).join("").toUpperCase();
const foto = (p, uk) => p.foto ? `<img class="pf-foto ${uk}" src="/api/pemirsa/profil/foto/${esc(p.id)}" alt="" width="96" height="96" decoding="async">` : `<span class="pf-foto ${uk}" aria-hidden="true">${esc(awal(p.nama))}</span>`;
async function api(metode, url, badan) {
  try {
    const r = await fetch(url, {method: metode, credentials: "same-origin", headers: badan ? {"content-type": "application/json"} : {}, body: badan ? JSON.stringify(badan) : undefined, signal: AbortSignal.timeout(15000)});
    let j = null; try { j = await r.json(); } catch {}
    return {ok: r.ok, status: r.status, j};
  } catch { return {ok: false, status: 0, j: {galat: "Sambungan terputus. Coba lagi."}}; }
}

/* ---- dialog PIN: enam kotak ---- */
const dlg = $("ppDlg"), kotakWadah = $("ppPin"), ok = $("ppOk"), pesanDlg = $("ppDlgPesan");
kotakWadah.innerHTML = [...Array(6)].map((_, i) => `<input type="password" inputmode="numeric" pattern="[0-9]*" maxlength="1" autocomplete="off" aria-label="PIN angka ke ${i + 1}">`).join("");
const kotak = [...kotakWadah.querySelectorAll("input")];
const nilai = () => kotak.map(k => k.value).join("");
const cek = () => { ok.disabled = nilai().length !== 6; };
const kosongkan = () => { for (const k of kotak) k.value = ""; cek(); kotak[0].focus(); };
/* galat diumumkan tegas (role alert), pesan biasa sopan (role status) */
const tulis = (el, teks, galat) => { el.setAttribute("role", galat ? "alert" : "status"); el.className = galat ? "pf-pesan galat" : "pf-pesan"; el.textContent = teks; };
const tandai = salah => { for (const k of kotak) salah ? k.setAttribute("aria-invalid", "true") : k.removeAttribute("aria-invalid"); };
kotak.forEach((k, i) => {
  k.addEventListener("input", () => { k.value = k.value.replace(/\D/g, "").slice(-1); if (k.value && kotak[i + 1]) kotak[i + 1].focus(); cek(); tandai(false); if (i === 5 && nilai().length === 6) dlg.querySelector("form").requestSubmit(); });
  k.addEventListener("keydown", e => {
    if (e.key === "Backspace" && !k.value && kotak[i - 1]) { kotak[i - 1].focus(); kotak[i - 1].value = ""; cek(); }
    else if (e.key === "ArrowLeft" && kotak[i - 1]) { e.preventDefault(); kotak[i - 1].focus(); }
    else if (e.key === "ArrowRight" && kotak[i + 1]) { e.preventDefault(); kotak[i + 1].focus(); }
  });
  k.addEventListener("paste", e => { const d = (e.clipboardData?.getData("text") || "").replace(/\D/g, "").slice(0, 6); if (!d) return; e.preventDefault(); kotak.forEach((x, j) => { x.value = d[j] || ""; }); kotak[Math.min(d.length, 5)].focus(); cek(); });
});
$("ppMata").addEventListener("click", e => {
  const b = e.currentTarget, buka = b.getAttribute("aria-pressed") !== "true";
  b.setAttribute("aria-pressed", String(buka));   // teks tetap "Tampilkan PIN"; keadaan dari aria-pressed
  for (const k of kotak) k.type = buka ? "text" : "password";
});
$("ppBatal").addEventListener("click", () => dlg.close());
dlg.addEventListener("close", () => { for (const k of kotak) { k.value = ""; k.type = "password"; } tandai(false); tulis(pesanDlg, "", false);
  $("ppMata").setAttribute("aria-pressed", "false"); });
let dipilih = null;
dlg.querySelector("form").addEventListener("submit", async e => {
  e.preventDefault(); if (ok.disabled || !dipilih) return;
  ok.disabled = true; ok.setAttribute("aria-busy", "true"); tulis(pesanDlg, "Memeriksa…", false);
  const h = await api("POST", `/api/pemirsa/profil/pin/${dipilih.id}`, {pin: nilai()});
  ok.removeAttribute("aria-busy");
  if (h.ok) { tulis(pesanDlg, "PIN cocok. Membuka peta…", false); location.replace(h.j?.ke || "/"); return; }
  const g = h.j?.galat || "Belum berhasil. Coba lagi.";
  if (h.j?.terkunci) {   // tutup dialog, gambar ulang kisi, fokus kembali ke kartu profil yang sama
    const id = dipilih.id; dlg.close(); await muat();
    tulis($("ppPesan"), g, true); $("ppKisi").querySelector(`[data-id="${CSS.escape(id)}"]`)?.focus(); return;
  }
  tulis(pesanDlg, g, true); kosongkan(); tandai(true);
});

/* ---- kisi profil ---- */
async function muat() {
  const kisi = $("ppKisi"), pesan = $("ppPesan");
  const r = await api("GET", "/api/pemirsa/profil");
  kisi.removeAttribute("aria-busy");
  if (r.status === 401) { location.replace("/masuk?ke=%2Fpemirsa%2Fprofil"); return; }
  if (!r.ok) { kisi.innerHTML = ""; tulis(pesan, r.j?.galat || "Daftar profil belum bisa dimuat.", true); return; }
  if (r.j.akun?.nama) $("ppAkun").textContent = `${r.j.akun.nama}. Pilih profil Anda, lalu masukkan PIN 6 angka.`;
  const ps = r.j.profil || [];
  if (!ps.length) { kisi.innerHTML = `<p class="pf-kecil pp-tengah">Belum ada profil di akun ini. Hubungi admin BNPB.</p>`; return; }
  kisi.innerHTML = ps.map(p => {
    const t = p.terkunci_sampai ? `terkunci sampai pukul ${jam(p.terkunci_sampai)}` : "";
    return `<button type="button" class="pf-sel" data-id="${esc(p.id)}"${t ? ' aria-disabled="true"' : ""} aria-label="Pilih profil ${esc(p.pangkat)} ${esc(p.nama)}, ${esc(p.jabatan)}${t ? ", " + esc(t) : ""}">`
      + `${foto(p, "b")}<span class="pf-pil">${esc(LABEL[p.golongan] || p.golongan)}</span><span class="pf-nama" title="${esc(p.pangkat)} ${esc(p.nama)}">${esc(p.nama)}</span>`
      + `<span class="pf-jabatan" title="${esc(p.pangkat)}, ${esc(p.jabatan)}">${esc(p.pangkat)}</span><span class="pf-jabatan" title="${esc(p.jabatan)}">${esc(p.jabatan)}</span>${t ? `<span class="pf-kunci">${esc(t)}</span>` : ""}</button>`;
  }).join("");
  kisi.onclick = e => {
    const b = e.target.closest(".pf-sel"); if (!b) return; const p = ps.find(x => x.id === b.dataset.id); if (!p) return;
    if (b.getAttribute("aria-disabled") === "true") { tulis(pesan, `Profil ini dikunci sementara. Bisa dicoba lagi pukul ${jam(p.terkunci_sampai)}.`, true); return; }
    tulis(pesan, "", false); dipilih = p;
    $("ppDlgFoto").innerHTML = foto(p, "m"); $("ppDlgNama").textContent = `${p.pangkat} ${p.nama}`; $("ppDlgJab").textContent = p.jabatan;
    ok.disabled = true; if (!dlg.open) dlg.showModal(); kotak[0].focus();
  };
}
muat();
