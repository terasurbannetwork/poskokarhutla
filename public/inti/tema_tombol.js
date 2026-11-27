/* Tombol ganti tema terang/gelap bersama. Dimuat TANPA defer di <head> supaya tema tersimpan dipasang sebelum layar tercat (tanpa kedip).
   Kunci simpan sama dengan layar laporan (public/inti/laporan.js, public/inti/konsep_alat.js): localStorage "pk-tema" berisi JSON "light" atau "dark".
   Tombol: elemen apa pun bertanda [data-tema-tombol]; ikon bulan tampil di mode terang, ikon matahari di mode gelap (CSS di halaman pemakai). */
(() => {
  "use strict";
  const akar = document.documentElement;
  try { const t = JSON.parse(localStorage.getItem("pk-tema")); if (t === "light" || t === "dark") akar.dataset.theme = t; } catch (e) {}
  const gelap = () => akar.dataset.theme ? akar.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  const label = b => { const g = gelap(); b.setAttribute("aria-label", g ? "Pakai tema terang" : "Pakai tema gelap"); b.title = b.getAttribute("aria-label"); b.setAttribute("aria-pressed", String(g)); };
  const pasang = () => {
    for (const b of document.querySelectorAll("[data-tema-tombol]")) {
      label(b);
      b.addEventListener("click", () => {
        const t = gelap() ? "light" : "dark"; akar.dataset.theme = t;
        try { localStorage.setItem("pk-tema", JSON.stringify(t)); } catch (e) {}
        for (const x of document.querySelectorAll("[data-tema-tombol]")) label(x);
      });
    }
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", pasang, {once: true}); else pasang();
})();
