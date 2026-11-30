/* Mode pratinjau /instansi untuk akun BPBD (pemilik 26 Nov 2026: "Mode pratinjau lokal"). Hanya hidup di localhost, 127.0.0.1, atau [::1] DAN dengan ?pratinjau=bpbd
   (pilih profil, layar kerja) atau ?pratinjau=bpbd-daftar (pendaftaran PIC). Di centurisk97.id skrip ini langsung berhenti.
   Cara kerja: window.fetch dibungkus SEBELUM skrip halaman jalan (dimuat tanpa defer di <head>), rute /api/instansi/*, /api/ops/*, /api/masuk/* dijawab data contoh dari
   memori peramban (sessionStorage "pratinjau-bpbd"). Tidak ada kiriman ke Worker produksi, tidak ada akun, tidak ada D1. PIN apa saja 6 angka diterima; foto disimpan
   sebagai data URL di sessionStorage dan dipasang ke <img> lewat pengamat DOM (img-src CSP /instansi mengizinkan data:). Data contoh tanpa nama orang nyata atau nomor asli. */
(() => {
  "use strict";
  const lokal = ["localhost", "127.0.0.1", "[::1]", "::1"].includes(location.hostname);
  const mode = new URLSearchParams(location.search).get("pratinjau");
  if (!lokal || (mode !== "bpbd" && mode !== "bpbd-daftar")) return;

  const KUNCI = "pratinjau-bpbd:" + mode, JAM = 36e5, kini = Date.now();
  const awal = () => ({
    akun: mode === "bpbd-daftar" ? "belum_klaim" : "aktif", sesi: null, log: [],
    profil: mode === "bpbd-daftar"
      ? [{id: "pc1", nama: "Contoh PIC Satu", jabatan: "Kepala Pelaksana BPBD", nip: "000000000000000001", email: "pic1@contoh.invalid", wa: "080000000001", status: "draf", pin_ada: false, foto: null, diubah: kini}]
      : [{id: "pc1", nama: "Contoh PIC Satu", jabatan: "Kepala Pelaksana BPBD", status: "aktif", foto: null, diubah: kini},
         {id: "pc2", nama: "Contoh PIC Dua", jabatan: "Kabid Kedaruratan dan Logistik", status: "aktif", foto: null, diubah: kini},
         {id: "pc3", nama: "Contoh PIC Tiga", jabatan: "Staf Pusdalops", status: "aktif", foto: null, diubah: kini, terkunci: kini + 15 * 60e3}]});
  let S; try { S = JSON.parse(sessionStorage.getItem(KUNCI)) || awal(); } catch (e) { S = awal(); }
  const simpan = () => { try { sessionStorage.setItem(KUNCI, JSON.stringify(S)); } catch (e) {} };
  const catat = (jenis, profil) => { S.log.unshift({waktu: Date.now(), profil: profil?.nama || null, jenis}); simpan(); };
  const J = (o, s = 200) => new Response(JSON.stringify(o), {status: s, headers: {"content-type": "application/json"}});
  const tolak = (t = "Mode pratinjau: tidak tersedia, tidak ada yang disimpan.") => J({galat: t}, 501);
  const lengkap = p => ["nama", "jabatan", "nip", "email", "wa"].every(k => String(p[k] || "").trim()) && !!p.foto && p.pin_ada;
  const kurang = p => [!p.foto && "foto", !p.pin_ada && "PIN", !["nama", "jabatan", "nip", "email", "wa"].every(k => String(p[k] || "").trim()) && "data"].filter(Boolean);
  const keluarProfil = p => ({...p, foto: !!p.foto, lengkap: lengkap(p), kurang: kurang(p)});
  const sesiProfil = () => S.profil.find(p => p.id === S.sesi) || null;

  /* tugas contoh: dua karhutla di wilayah akun, satu terlambat konfirmasi */
  const tugas = [
    {id: "tc1", prov: "62", kab: "Pulang Pisau", kec: "Kahayan Hilir", lat: -2.86, lon: 114.26, level: 3, n24: 14, luas_ha: 12, dibuat: kini - 9 * JAM, terakhir_terdeteksi: kini - 2 * JAM, status: "buka", terlambat: true, tenggat: kini - 3 * JAM, langkah: "konfirmasi"},
    {id: "tc2", prov: "62", kab: "Pulang Pisau", kec: "Jabiren Raya", lat: -2.52, lon: 114.18, level: 2, n24: 5, luas_ha: 4, dibuat: kini - 2 * JAM, terakhir_terdeteksi: kini - JAM, status: "buka", terlambat: false, tenggat: kini + 4 * JAM, langkah: "konfirmasi"},
  ].map(t => ({...t, bencana: "karhutla", bencana_nama: "Kebakaran hutan dan lahan", jenis: "api", rekomendasi: null, akses: null, kartu: null, padam: null, ciri: null, sekarang: null, kurang: null, dokumentasi: {}, dummy: 1}));

  const saya = () => ({akun: {id: "pratinjau-bpbd", username: "pratinjau", jenis: "bpbd", tingkat: "kab", wilayah: "BPBD Kabupaten Pulang Pisau (contoh)", status: S.akun, wajib_ganti: false, alasan: null,
    verifikasi: {surat: !!S.surat, kartu: !!S.kartu}, dummy: 1}, profil_mode: true, profil: S.akun === "aktif" ? sesiProfil() && {id: S.sesi, nama: sesiProfil().nama, jabatan: sesiProfil().jabatan} : null,
    cakupan: ["62"], kab: "Pulang Pisau", wilayah_bpbd: {prov: "62", kab: "Pulang Pisau"}});

  const bacaJSON = async o => { try { return typeof o.body === "string" ? JSON.parse(o.body) : {}; } catch (e) { return {}; } };
  const keBlob = u => { const [kepala, isi] = u.split(","), b = atob(isi), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return new Blob([a], {type: kepala.slice(5).split(";")[0]}); };   // connect-src CSP menolak fetch(data:)
  const keDataURL = b => new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.onerror = () => r(null); f.readAsDataURL(b); });

  async function jawab(metode, jalur, o) {
    if (jalur === "/api/instansi/saya") return J(saya());
    if (jalur === "/api/instansi/peta-situs") return J([]);
    if (jalur === "/api/masuk/saya") return J({masuk: false});
    if (jalur === "/api/instansi/keluar") { sessionStorage.removeItem(KUNCI); return J({ok: true}); }
    if (jalur === "/api/instansi/profil" && metode === "GET")
      return J({akun: {status: S.akun}, profil: S.profil.map(keluarProfil), maks: 4, wajib: 3, profil_aktif: S.sesi, pin_wajib_ganti: false});
    if (jalur === "/api/instansi/profil" && metode === "POST") {
      const b = await bacaJSON(o); if (!b.setuju) return J({galat: "Centang persetujuan pemberitahuan data pribadi dulu."}, 400);
      if (!String(b.nama || "").trim() || !String(b.jabatan || "").trim()) return J({galat: "Nama dan jabatan wajib diisi."}, 400);
      const p = {id: "pc" + Math.random().toString(36).slice(2, 7), nama: b.nama, jabatan: b.jabatan, nip: b.nip, email: b.email, wa: b.wa, status: "draf", pin_ada: false, foto: null, diubah: Date.now()};
      S.profil.push(p); catat("profil_buat", p); return J({ok: true, id: p.id});
    }
    let m;
    if ((m = jalur.match(/^\/api\/instansi\/profil\/foto\/(\w+)$/))) {
      const p = S.profil.find(x => x.id === m[1]); if (!p) return J({galat: "profil tidak ada"}, 404);
      if (metode === "GET") return p.foto ? new Response(keBlob(p.foto), {headers: {"content-type": "image/jpeg"}}) : J({galat: "belum ada foto"}, 404);
      const url = await keDataURL(o.body); if (!url) return J({galat: "foto tidak terbaca"}, 400);
      p.foto = url; p.diubah = Date.now(); catat("foto", p); return J({ok: true});
    }
    if ((m = jalur.match(/^\/api\/instansi\/profil\/pin\/(\w+)$/))) {
      const p = S.profil.find(x => x.id === m[1]), {pin} = await bacaJSON(o); if (!p) return J({galat: "profil tidak ada"}, 404);
      if (!/^\d{6}$/.test(pin || "")) return J({galat: "PIN harus 6 angka."}, 400);
      if (p.terkunci && p.terkunci > Date.now()) return J({galat: "Profil ini dikunci sementara."}, 423);
      if (!p.pin_ada && p.status === "draf") { p.pin_ada = true; catat("pin_atur", p); return J({ok: true}); }
      S.sesi = p.id; catat("pin_ok", p); return J({ok: true});
    }
    if ((m = jalur.match(/^\/api\/instansi\/profil\/gantipin\/(\w+)$/))) { catat("pin_ganti", S.profil.find(x => x.id === m[1])); return J({ok: true}); }
    if ((m = jalur.match(/^\/api\/instansi\/profil\/ajukan\/(\w+)$/))) { const p = S.profil.find(x => x.id === m[1]); if (p) p.status = "menunggu"; catat("kirim", p); return J({ok: true}); }
    if (jalur === "/api/instansi/profil/keluar") { catat("ganti_profil", sesiProfil()); S.sesi = null; simpan(); return J({ok: true}); }
    if (jalur === "/api/instansi/profil/log") return J({log: S.log.slice(0, 50), berikut: null});
    if ((m = jalur.match(/^\/api\/instansi\/profil\/(\w+)$/)) && metode === "POST") {
      const p = S.profil.find(x => x.id === m[1]), b = await bacaJSON(o); if (!p) return J({galat: "profil tidak ada"}, 404);
      Object.assign(p, Object.fromEntries(["nama", "jabatan", "nip", "email", "wa"].map(k => [k, b[k]])), {diubah: Date.now()}); catat("profil_ubah", p); return J({ok: true});
    }
    if (jalur === "/api/instansi/surat" || jalur === "/api/instansi/kartu") { S[jalur.split("/").pop()] = 1; simpan(); return J({ok: true}); }
    if (jalur === "/api/instansi/kirim") {
      if (S.profil.filter(p => p.status !== "dicabut" && lengkap(p)).length < 3) return J({galat: "Daftarkan 3 PIC lengkap (data, foto, PIN) sebelum mengirim."}, 400);
      S.akun = "menunggu"; catat("kirim"); return J({ok: true});
    }
    /* layar kerja: hanya baca; sesi profil wajib seperti di Worker */
    if (S.akun === "aktif" && !S.sesi && /^\/api\/(instansi|ops)\//.test(jalur)) return J({galat: "Pilih profil dan isi PIN dulu.", profil_perlu: true}, 401);
    if (jalur === "/api/instansi/tugas") return J({kini: Date.now(), tugas, batas: {konfirmasi_jam: 6, kabar_jam: 24}, pic_kab: {}});
    if ((m = jalur.match(/^\/api\/instansi\/tugas\/(\w+)$/)) && metode === "GET") { const t = tugas.find(x => x.id === m[1]); return t ? J({tugas: t, isian: [], media: [], usulan: []}) : J({galat: "tugas tidak ada"}, 404); }
    if (jalur === "/api/instansi/kontak") return J({kontak: [], usulan: []});
    if (metode === "GET") return J({galat: "Mode pratinjau: bagian ini belum punya data contoh."}, 404);
    return tolak();
  }

  const asli = window.fetch.bind(window);
  window.fetch = async (masukan, o = {}) => {
    const u = new URL(typeof masukan === "string" ? masukan : masukan.url, location.href), metode = (o.method || (typeof masukan === "string" ? "GET" : masukan.method) || "GET").toUpperCase();
    if (u.origin !== location.origin || !/^\/api\/(instansi|ops|masuk)(\/|$)/.test(u.pathname)) return asli(masukan, o);
    try { const r = await jawab(metode, u.pathname, o); simpan(); return r; } catch (e) { return J({galat: "Mode pratinjau: " + e.message}, 500); }
  };

  /* <img> foto profil tidak lewat fetch: pasang data URL tersimpan, atau inisial bila belum ada foto */
  const inisial = p => { const t = String(p?.nama || "?").trim().split(/\s+/).slice(0, 2).map(x => x[0]).join("").toUpperCase();
    return "data:image/svg+xml," + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96"><rect width="96" height="96" fill="#e6ebf3"/><text x="48" y="58" font-family="sans-serif" font-size="32" font-weight="700" text-anchor="middle" fill="#4a5a78">${t}</text></svg>`); };
  const pasangFoto = img => { const m = (img.getAttribute("src") || "").match(/\/api\/instansi\/profil\/foto\/(\w+)/); if (!m) return; const p = S.profil.find(x => x.id === m[1]); img.src = p?.foto || inisial(p); };
  new MutationObserver(ms => { for (const x of ms) for (const n of x.addedNodes) if (n.nodeType === 1) { if (n.tagName === "IMG") pasangFoto(n); else n.querySelectorAll?.("img").forEach(pasangFoto); } })
    .observe(document.documentElement, {childList: true, subtree: true});

  /* penanda di layar: jelas bahwa ini contoh; tombol ulang mengembalikan data awal */
  document.addEventListener("DOMContentLoaded", () => {
    const b = document.createElement("div"); b.className = "in-pratinjau"; b.setAttribute("role", "note");
    b.innerHTML = `<span><b>Mode pratinjau.</b> Data contoh di peramban ini, tidak terkirim ke server. PIN apa saja 6 angka diterima.</span>
      <a href="?pratinjau=bpbd">Pilih profil</a><a href="?pratinjau=bpbd-daftar">Daftar PIC</a><button type="button">Ulang data</button>`;
    b.querySelector("button").addEventListener("click", () => { sessionStorage.removeItem(KUNCI); location.reload(); });
    document.querySelector("main")?.prepend(b);
  });
})();
