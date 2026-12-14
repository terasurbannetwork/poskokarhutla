// Gerbang: deck BNPB selalu lewat skill ppt-konsultan dan diingatkan tiap kali slide diminta (pemilik 3 dan 4 Nov 2026).
// Kasus 4 Nov: brief narasi karhutla dibangun ulang dengan skill deck-bnpb (mesin lama) sehingga sampul tanpa penyaji,
// tanpa daftar isi, tanpa pembatas seksi. deck-bnpb dan ppt-format-bnpb kini pensiun dan diumumkan pensiun di frontmatter.
// Kasus asal: deck brief narasi karhutla dibuat dari HTML tanpa logo/footer BNPB karena skill-nya
// hanya ada di data/kajian-bnpb/skill dan docs/pedoman-deck, tidak terlihat di daftar skill agent.
import {test} from "node:test";
import assert from "node:assert/strict";
import {readFileSync, existsSync, realpathSync} from "node:fs";
import {spawnSync} from "node:child_process";
import {POLA, PESAN} from "../../scripts/agents/pengingat-deck.mjs";
import {ikut, namaSah} from "../../scripts/agents/deck.mjs";
import {fileURLToPath} from "node:url";
import {baca, nyata} from "./fixtures/lintas.mjs";

const AKAR = fileURLToPath(new URL("../../", import.meta.url));

test("skill deck-bnpb dan ppt-format-bnpb terdaftar di .claude/skills dan menunjuk berkas asli", () => {
  for (const [jalur, asli, nama] of [
    [".claude/skills/deck-bnpb/SKILL.md", "data/kajian-bnpb/skill/deck-bnpb/SKILL.md", "deck-bnpb"],
    [".claude/skills/ppt-format-bnpb/SKILL.md", "docs/pedoman-deck/ppt-format-bnpb.md", "ppt-format-bnpb"],
  ]) {
    const p = nyata(AKAR, jalur);   // symlink git diikuti juga di checkout Windows tanpa core.symlinks
    assert.ok(p && existsSync(p), `${jalur} tidak ada: skill tak terlihat agent`);
    assert.equal(realpathSync(p), realpathSync(AKAR + asli), `${jalur} harus symlink ke ${asli}, bukan salinan yang bisa basi`);
    assert.match(baca(p), new RegExp(`^---\\nname: ${nama}\\n`), `${jalur} tanpa frontmatter name: ${nama}`);
  }
});

test("hook pengingat-deck terpasang di UserPromptSubmit", () => {
  const s = JSON.parse(readFileSync(AKAR + ".claude/settings.json", "utf8"));
  const cmd = (s.hooks?.UserPromptSubmit || []).flatMap(g => g.hooks || []).map(h => h.command);
  assert.ok(cmd.some(c => c.includes("scripts/agents/pengingat-deck.mjs")), "hook pengingat-deck.mjs tidak terdaftar");
});

test("pola menangkap permintaan slide pemilik, dan tidak menangkap prompt lain", () => {
  for (const p of ["buatkan dalam slide presentasi juga ya", "format ppt tapi langsung pdf", "bikin deck BNPB", "paparan Jambi besok", "Yang ppt agar lengkapi chart"])
    assert.ok(POLA.test(p), `tidak terpicu: "${p}"`);
  for (const p of ["hitung firespot dulu", "buatkan narasi publik", "fix bug peta"])
    assert.ok(!POLA.test(p), `salah picu: "${p}"`);
  assert.match(PESAN, /Skill ppt-konsultan/);
  assert.match(PESAN, /daftar-isi/);
  assert.match(PESAN, /Kristomei/);
  assert.match(PESAN, /S\.Sos\., M\.Si\. \(Han\)/, "gelar Kepala BNPB: M.Si. sekali, yang ber-(Han) (pemilik 4 Nov 2026)");
  assert.doesNotMatch(PESAN, /M\.Si\., M\.Si\./);
  assert.match(PESAN, /KRIS/, "logo KRIS wajib di sampul dan penutup (pemilik 4 Nov 2026)");
  assert.match(PESAN, /KRIS wajib di TIAP slide/, "logo KRIS di tiap slide, termasuk deck sunting langsung (pemilik 9 Nov 2026)");
  assert.match(PESAN, /tanpa catatan/, "baris Sumber tanpa catatan keraguan (pemilik 9 Nov 2026)");
  assert.match(PESAN, /aturan_slide\.py/, "deck apa pun wajib lolos pemeriksa keluaran (pemilik 9 Nov 2026)");
  assert.match(PESAN, /deck-bnpb dan ppt-format-bnpb .*PENSIUN/);
  assert.match(PESAN, /Dilarang membangun deck dari HTML/);
});

test("router AGENTS.md mengarahkan slide ke skill ppt-konsultan, bukan deck-bnpb", () => {
  const baris = baca(AKAR + "AGENTS.md").split("\n").find(l => l.startsWith("| Slide, PPT, deck, paparan, presentasi"));
  assert.ok(baris, "baris router slide hilang dari AGENTS.md");
  assert.match(baris, /Skill `ppt-konsultan`/);
  assert.match(baris, /`deck-bnpb` dan `ppt-format-bnpb` PENSIUN/);
});

test("skill lama deck-bnpb dan ppt-format-bnpb mengumumkan pensiun di description, supaya tidak dipilih agent", () => {
  for (const jalur of [".claude/skills/deck-bnpb/SKILL.md", ".claude/skills/ppt-format-bnpb/SKILL.md"]) {
    const desc = (baca(nyata(AKAR, jalur)).match(/^description: (.*)$/m) || [])[1] || "";
    assert.match(desc, /^PENSIUN .*JANGAN DIPAKAI.*ppt-konsultan/, `${jalur} description harus diawali PENSIUN dan menunjuk ppt-konsultan`);
  }
});

// Pemilik 14 Des 2026: "harness apapun yang dipakai, outputnya sama". Hook ini diam di Windows sejak dipasang karena pola `file://` + argv[1].
test("hook pengingat-deck benar-benar bersuara saat dijalankan sebagai proses", () => {
  const jalan = prompt => spawnSync(process.execPath, [AKAR + "scripts/agents/pengingat-deck.mjs"], {input: JSON.stringify({prompt}), encoding: "utf8"}).stdout;
  assert.match(jalan("Sekarang coba update paparan ini"), /RESEP-DECK\.md/);
  assert.equal(jalan("hitung firespot"), "");
});

test("resep deck bersama ditunjuk router dan npm run deck menjalankan pintunya", () => {
  const baris = baca(AKAR + "AGENTS.md").split("\n").find(l => l.startsWith("| Slide, PPT, deck, paparan, presentasi"));
  assert.match(baris, /docs\/pedoman-deck\/RESEP-DECK\.md/);
  assert.equal(JSON.parse(baca(AKAR + "package.json")).scripts.deck, "node scripts/agents/deck.mjs");
  const resep = baca(AKAR + "docs/pedoman-deck/RESEP-DECK.md");
  for (const aksi of ["mulai", "bangun", "serah", "periksa"]) assert.ok(resep.includes(`npm run deck -- ${aksi}`), `resep tanpa perintah ${aksi}`);
  for (const [, p] of resep.matchAll(/`(data\/[^`<*]+)`/g)) assert.ok(existsSync(AKAR + p), `resep menunjuk berkas yang tidak ada: ${p}`);
});

test("salinan proyek acuan membawa pola, bukan hasil bangunnya", () => {
  const html = '<div class="fig" id="g-titik"></div>';
  for (const rel of ["", "spek/bangun_spek.py", "foto/g-kris.png", "foto/foto-asap.jpg", "gambar/gambar.mjs"]) assert.ok(ikut(rel, html), rel);
  for (const rel of ["keluaran", "keluaran/x.pptx", "naskah/ss", "foto/g-titik.png", "spek/a.py.bak-v1", "gambar\\__pycache__"]) assert.ok(!ikut(rel, html), rel);
  assert.ok(namaSah("respon-bencana-151226"));
  for (const n of ["", "../x", "A b"]) assert.ok(!namaSah(n), n);
});
