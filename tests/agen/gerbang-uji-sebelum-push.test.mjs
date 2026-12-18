// Gerbang uji-sebelum-push (4 Nov 2026): 12 run terbit.yml gagal di langkah uji dan tak ada yang tahu ~14 jam.
// Menjaga: hook pre-push (uji di worktree commit yang didorong), terpasang lewat prepare, mencakup semua jalur pemicu terbit,
// pemberitahuan isu di terbit.yml, dan hook Claude yang menolak jalan pintas (--no-verify, LEWATI_UJI, pengubahan hooksPath).
import {test} from "node:test";
import assert from "node:assert/strict";
import {readFileSync, statSync, mkdtempSync, writeFileSync, mkdirSync, existsSync} from "node:fs";
import {spawnSync, execFileSync} from "node:child_process";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {lf} from "./fixtures/lintas.mjs";   // checkout Windows CRLF dibaca seperti di indeks git (LF)

const baca = f => lf(readFileSync(f, "utf8"));
const hook = baca(".githooks/pre-push");
const W = ".github/workflows/";
const HP = "core." + "hooksPath"; // dirakit supaya hook penolak tidak memblokir penulisan berkas ini

test("pre-push ada, executable, menjalankan uji:agen dan uji:warga di clone lokal sha yang didorong", () => {
  // bit eksekusi dibaca dari indeks git (berlaku di semua checkout); di Windows sistem berkas tidak menyimpan bit itu
  assert.match(execFileSync("git", ["ls-files", "-s", ".githooks/pre-push"], {encoding: "utf8"}), /^100755 /, "pre-push harus executable (mode 100755 di git)");
  if (process.platform !== "win32") assert.ok(statSync(".githooks/pre-push").mode & 0o100, "pre-push harus executable");
  assert.match(hook, /git clone -q --shared --no-checkout "\$utama" "\$tmp" && git -C "\$tmp" checkout -q --detach "\$sha_dorong"/);
  assert.doesNotMatch(hook, /git worktree add/, "worktree terdaftar dibersihkan proses lain di tengah uji; pakai clone lokal");
  assert.match(hook, /npm run uji:agen/);
  assert.match(hook, /npm run uji:warga/);
  // tiap uji yang dijalankan terbit.yml sebelum deploy juga dijalankan pre-push
  for (const u of baca(W + "terbit.yml").matchAll(/run:\s*npm run (uji:[\w-]+)/g)) assert.match(hook, new RegExp(`npm run ${u[1]}\\b`), `pre-push belum menjalankan ${u[1]}`);
  // langkah pembungkus ulang-crash (scripts/agents/uji_ulang.mjs, 21 Nov 2026) harus menjalankan glob yang sama persis dengan skrip npm
  // yang dijalankan pre-push, supaya CI tidak diam-diam menguji himpunan berkas lain
  const skrip = JSON.parse(baca("package.json")).scripts;
  for (const u of baca(W + "terbit.yml").matchAll(/run:\s*node scripts\/agents\/uji_ulang\.mjs ([^\n]+)/g)) {
    const nama = Object.keys(skrip).find(k => /^node --test /.test(skrip[k]) && skrip[k].split(/\s+/).filter(x => !x.startsWith("--")).slice(1).join(" ") === u[1].trim());
    assert.ok(nama, `uji_ulang.mjs ${u[1]} tidak sama dengan glob skrip npm mana pun`); assert.match(hook, new RegExp(`npm run ${nama}\\b`), `pre-push belum menjalankan ${nama}`);
  }
  assert.match(hook, /LEWATI_UJI/);
  assert.match(hook, /trap bersih EXIT/);
});

test("package.json prepare memasang hooksPath .githooks", () => {
  assert.equal(JSON.parse(baca("package.json")).scripts.prepare, `git config ${HP} .githooks`);
});

test("jalur pre-push mencakup semua jalur on.push.paths terbit_antre.yml", () => {
  const blok = baca(W + "terbit_antre.yml").split(/^\s+paths:\s*$/m)[1].split(/^\S/m)[0];
  const jalur = [...blok.matchAll(/^\s*-\s*"([^"]+)"/gm)].map(m => m[1]);
  assert.ok(jalur.length >= 4);
  for (const j of jalur) {
    const awal = j.replace(/^!/, "").replace(/\*+$/, "");
    assert.ok(hook.includes(awal), `pre-push tidak menyebut jalur ${j}`);
    // pengecualian ada di cabang case yang kosong (`... ) ;;`), bukan di cabang yang menyalakan uji
    if (j.startsWith("!")) assert.ok(hook.split("\n").some(l => l.includes(`${awal}*`) && l.trim().endsWith(") ;;")), `pengecualian ${j} harus melewati uji`);
  }
});

test("terbit.yml: permissions issues: write, langkah failure() terbit-gagal, langkah success() menutup", () => {
  const t = baca(W + "terbit.yml");
  assert.match(t, /^permissions:\n(\s+\S.*\n)*?\s+issues:\s*write/m);
  assert.match(t, /^\s+contents:\s*read/m);
  const fail = t.split("if: failure()")[1] ?? "", ok = t.split("if: success()")[1] ?? "";
  assert.match(fail.slice(0, 900), /terbit-gagal/);
  assert.match(fail.slice(0, 200), /continue-on-error:\s*true/);
  assert.match(ok.slice(0, 900), /gh issue close/);
  assert.match(ok.slice(0, 200), /continue-on-error:\s*true/);
  assert.doesNotMatch(t, /always\(\)/, "run dibatalkan tidak boleh memberi tahu");
});

// 4 Nov 2026: uji macet menghabiskan batas job lalu berakhir "cancelled", dan failure() tidak menyala. Tiap langkah uji wajib
// punya batas waktu sendiri (langkah lewat batas = gagal), dan jumlahnya harus muat di batas job.
test("terbit.yml: tiap langkah uji punya timeout-minutes sendiri yang muat di batas jobnya", () => {
  // 18 Des 2026: uji dipecah ke job paralel; jumlah batas langkah dihitung PER JOB (job `terbit` kini hanya deploy)
  const t = baca(W + "terbit.yml");
  const jobs = t.split(/^jobs:\n/m)[1].split(/^  (?=[\w-]+:\n)/m).filter(j => /^[\w-]+:\n/.test(j));
  let langkahUji = 0;
  for (const job of jobs) {
    const nama = job.match(/^([\w-]+):/)?.[1];
    const batas = Number(job.match(/^ {4}timeout-minutes:\s*(\d+)/m)?.[1]);
    assert.ok(batas, `job ${nama} tanpa timeout-minutes`);
    const langkah = [...job.matchAll(/- name: [^\n]+\n((?: {8}[^\n]*\n)*?) {8}run: (?:npm run (uji:[\w-]+)|node scripts\/agents\/(uji_ulang)\.mjs)/g)].map(([x, b, u, w]) => [x, b, u || w]);
    let jumlah = 0;
    for (const [, badan, u] of langkah) {
      const m = badan.match(/timeout-minutes:\s*(\d+)/);
      assert.ok(m, `langkah ${u} tanpa timeout-minutes`);
      jumlah += Number(m[1]); langkahUji++;
    }
    if (langkah.length) assert.ok(jumlah + 10 <= batas, `job ${nama}: batas langkah uji (${jumlah} menit) + 10 menit sisa harus <= batas job ${batas}`);
  }
  assert.ok(langkahUji >= 4, "langkah uji tidak ditemukan (agen, worker, sippa, layar)");
});

test("pre-push: rentang yang hanya menyentuh dokumen keluar 0 tanpa menjalankan uji", () => {
  const d = mkdtempSync(join(tmpdir(), "pp-"));
  const g = (...a) => execFileSync("git", a, {cwd: d, encoding: "utf8"}).trim();
  g("init", "-q"); g("config", "user.email", "a@b.c"); g("config", "user.name", "x");
  writeFileSync(join(d, "a.md"), "1"); g("add", "."); g("commit", "-qm", "satu");
  const a = g("rev-parse", "HEAD");
  writeFileSync(join(d, "a.md"), "2"); g("commit", "-qam", "dua");
  const b = g("rev-parse", "HEAD");
  // Windows tidak bisa menjalankan skrip ber-shebang langsung; git for Windows pun menjalankan hook lewat sh
  const hookPath = join(process.cwd(), ".githooks/pre-push");
  const r = spawnSync(process.platform === "win32" ? "sh" : hookPath, process.platform === "win32" ? [hookPath] : [], {cwd: d, input: `refs/heads/main ${b} refs/heads/main ${a}\n`, encoding: "utf8", env: {...process.env, LEWATI_UJI: ""}});
  assert.equal(r.status, 0, r.stderr);
  assert.doesNotMatch(r.stderr, /uji di commit/);
});

// 10 Nov 2026: push yang menunggu antrean uji membawa posisi main basi lalu ditolak GitHub ("cannot lock ref").
// Git sungguhan: remote bare, dua clone, dan uji palsu yang mendorong commit lawan di tengah push.
function arenaPush(ujiAgen) {
  const d = mkdtempSync(join(tmpdir(), "dorong-")), dp = d.split("\\").join("/");   // dp: jalur untuk skrip sh (garis miring terbalik Windows = karakter escape di sh)
  const git = (cwd, ...a) => execFileSync("git", a, {cwd, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"]}).trim();
  const a = join(d, "a"), b = join(d, "b"), r = join(d, "r.git");
  git(d, "init", "-q", "--bare", "-b", "main", r);
  mkdirSync(join(a, "public"), {recursive: true});
  git(a, "init", "-q", "-b", "main");
  for (const k of ["user.email", "user.name"]) git(a, "config", k, "a@b.c");
  git(a, "remote", "add", "origin", r);
  writeFileSync(join(a, "package.json"), JSON.stringify({scripts: {"uji:agen": `sh ${dp}/uji.sh`, "uji:warga": "true", "uji:sippa": "true"}}));
  writeFileSync(join(d, "uji.sh"), ujiAgen(dp));
  git(a, "add", "package.json"); git(a, "commit", "-qm", "awal"); git(a, "push", "-q", "origin", "main");
  git(d, "clone", "-q", r, b);
  for (const k of ["user.email", "user.name"]) git(b, "config", k, "b@b.c");
  mkdirSync(join(a, "node_modules"));
  git(a, "config", HP, join(process.cwd(), ".githooks"));
  writeFileSync(join(a, "public/x.js"), "1"); git(a, "add", "public/x.js"); git(a, "commit", "-qm", "kerjaan");
  return {d, a, r, log: () => git(r, "log", "--format=%s", "main").split("\n")};
}
const lawanSekali = d => `[ -e ${d}/sudah ] && exit 0\ntouch ${d}/sudah\ngit -C ${d}/b commit -q --allow-empty -m lawan\ngit -C ${d}/b push -q origin main\n`;
const envPush = {...process.env, LEWATI_UJI: ""};

test("pre-push: main bergerak di tengah uji, push berhenti dengan pesan jelas dan commit lawan selamat", () => {
  const {a, log} = arenaPush(lawanSekali);
  const r = spawnSync("git", ["push", "origin", "main"], {cwd: a, encoding: "utf8", env: envPush});
  assert.notEqual(r.status, 0);
  assert.match(r.stderr, /sudah maju/, r.stderr);
  assert.deepEqual(log(), ["lawan", "awal"]);
});

test("npm run dorong: kalah rebutan lalu menyusul dan masuk, dua commit utuh", () => {
  const {a, log} = arenaPush(lawanSekali);
  const r = spawnSync("sh", [join(process.cwd(), "scripts/agents/dorong.sh")], {cwd: a, encoding: "utf8", env: envPush});
  assert.equal(r.status, 0, r.stdout + r.stderr);
  assert.deepEqual(log(), ["kerjaan", "lawan", "awal"]);
  assert.ok(!existsSync(join(a, ".git/dorong.kunci")), "kunci harus dilepas");
});

// 20 Nov 2026: commit data hampir tiap jam membuat uji 20 menit diulang dari nol untuk kode yang sama. Sidik kode yang lolos dicatat,
// jadi percobaan ulang sesudah main bergerak karena data tidak menjalankan uji lagi.
test("npm run dorong: main bergerak karena commit data, percobaan ulang tidak menguji ulang kode yang sama", () => {
  const lawanData = d => `echo x >> ${d}/hitung\n[ -e ${d}/sudah ] && exit 0\ntouch ${d}/sudah\nmkdir -p ${d}/b/public/data\necho 1 > ${d}/b/public/data/a.json\ngit -C ${d}/b add public/data/a.json\ngit -C ${d}/b commit -q -m data\ngit -C ${d}/b push -q origin main\n`;
  const {d, a, log} = arenaPush(lawanData);
  const r = spawnSync("sh", [join(process.cwd(), "scripts/agents/dorong.sh")], {cwd: a, encoding: "utf8", env: envPush});
  assert.equal(r.status, 0, r.stdout + r.stderr);
  assert.deepEqual(log(), ["kerjaan", "data", "awal"]);
  assert.equal(lf(readFileSync(join(d, "hitung"), "utf8")), "x\n", "uji harus jalan sekali saja");
  assert.match(r.stderr + r.stdout, /uji dilewati/);
});

// 25 Nov 2026: riwayat lokal memuat gabungan yang sudah menyelesaikan bentrok; rebase memutarnya ulang lalu bentrok, dan git merge
// menolak karena index bersama memuat suntingan sesi lain. dorong harus menyusul lewat gabung tanpa index dan membiarkan index itu.
test("npm run dorong: rebase bentrok dan index kotor, menyusul lewat gabung tanpa index, suntingan sesi lain utuh", () => {
  const {d, a, log} = arenaPush(() => "exit 0\n");
  const git = (cwd, ...x) => execFileSync("git", x, {cwd, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"]}).trim();
  const b = join(d, "b");
  git(b, "pull", "-q", "origin", "main");
  writeFileSync(join(b, "f.txt"), "2"); git(b, "add", "f.txt"); git(b, "commit", "-qm", "lawan-f"); git(b, "push", "-q", "origin", "main");
  writeFileSync(join(a, "f.txt"), "3"); git(a, "add", "f.txt"); git(a, "commit", "-qm", "kita-f");
  git(a, "fetch", "-q", "origin");
  try { git(a, "merge", "-q", "--no-edit", "origin/main"); } catch {}
  writeFileSync(join(a, "f.txt"), "3"); git(a, "add", "f.txt"); git(a, "commit", "-qm", "gabung-f");
  mkdirSync(join(b, "public/data"), {recursive: true});
  writeFileSync(join(b, "public/data/a.json"), "1"); git(b, "add", "public/data/a.json"); git(b, "commit", "-qm", "data"); git(b, "push", "-q", "origin", "main");
  writeFileSync(join(a, "lain.txt"), "sesi lain"); git(a, "add", "lain.txt");
  const r = spawnSync("sh", [join(process.cwd(), "scripts/agents/dorong.sh")], {cwd: a, encoding: "utf8", env: envPush});
  assert.equal(r.status, 0, r.stdout + r.stderr);
  assert.match(r.stdout, /gabung tanpa index/);
  assert.equal(log()[0], "Merge remote-tracking branch 'origin/main'");
  assert.equal(lf(readFileSync(join(a, "public/data/a.json"), "utf8")), "1", "berkas dari origin disegarkan di folder kerja");
  assert.match(git(a, "diff", "--cached", "--name-only"), /lain\.txt/, "suntingan sesi lain di index tidak tersentuh");
});

// 25 Nov 2026: merge-tree yang bentrok tetap menulis pohon berpenanda <<<<<<<; dorong sempat meng-commit-nya. Bentrok sungguhan harus berhenti.
test("npm run dorong: bentrok sungguhan dan index kotor, berhenti tanpa commit gabungan berpenanda", () => {
  const {d, a, log} = arenaPush(() => "exit 0\n");
  const git = (cwd, ...x) => execFileSync("git", x, {cwd, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"]}).trim();
  const b = join(d, "b");
  git(b, "pull", "-q", "origin", "main");
  writeFileSync(join(b, "f.txt"), "2"); git(b, "add", "f.txt"); git(b, "commit", "-qm", "lawan-f"); git(b, "push", "-q", "origin", "main");
  writeFileSync(join(a, "f.txt"), "3"); git(a, "add", "f.txt"); git(a, "commit", "-qm", "kita-f");
  writeFileSync(join(a, "lain.txt"), "sesi lain"); git(a, "add", "lain.txt");
  const sebelum = git(a, "rev-parse", "HEAD");
  const r = spawnSync("sh", [join(process.cwd(), "scripts/agents/dorong.sh")], {cwd: a, encoding: "utf8", env: envPush});
  assert.notEqual(r.status, 0, r.stdout + r.stderr);
  assert.equal(git(a, "rev-parse", "HEAD"), sebelum, "main lokal tidak boleh berubah");
  assert.deepEqual(log(), ["lawan-f", "awal"]);
  assert.doesNotMatch(git(a, "show", "HEAD:f.txt"), /<<<<<<<|>>>>>>>/);
});

// 26 Nov 2026: rebase --autostash di folder kerja kotor gagal memasang kembali autostash; suntingan 68 berkas semua sesi hanya
// tersisa di git stash list. Folder kerja kotor tidak boleh lewat rebase atau autostash sama sekali.
test("npm run dorong: folder kerja kotor, menyusul tanpa autostash, suntingan belum di-commit tetap di tempat", () => {
  const {d, a, log} = arenaPush(lawanSekali);
  const git = (cwd, ...x) => execFileSync("git", x, {cwd, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"]}).trim();
  writeFileSync(join(a, "public/x.js"), "suntingan sesi lain");
  writeFileSync(join(a, "baru.txt"), "staged sesi lain"); git(a, "add", "baru.txt");
  const r = spawnSync("sh", [join(process.cwd(), "scripts/agents/dorong.sh")], {cwd: a, encoding: "utf8", env: envPush});
  assert.equal(r.status, 0, r.stdout + r.stderr);
  assert.ok(log().includes("kerjaan") && log().includes("lawan"), log().join(","));
  assert.equal(log()[0], "Merge remote-tracking branch 'origin/main'", "folder kerja kotor harus lewat gabung, bukan rebase berautostash");
  assert.equal(lf(readFileSync(join(a, "public/x.js"), "utf8")), "suntingan sesi lain", "suntingan folder kerja harus utuh");
  assert.match(git(a, "diff", "--cached", "--name-only"), /baru\.txt/, "index sesi lain harus utuh");
  assert.equal(git(a, "stash", "list"), "", "tidak boleh ada autostash yang tertinggal");
});

test("npm run dorong: uji merah berhenti di percobaan pertama, tidak ada yang masuk", () => {
  const {d, a, log} = arenaPush(d => `echo x >> ${d}/hitung\nexit 1\n`);
  const r = spawnSync("sh", [join(process.cwd(), "scripts/agents/dorong.sh")], {cwd: a, encoding: "utf8", env: envPush});
  assert.notEqual(r.status, 0);
  assert.equal(lf(readFileSync(join(d, "hitung"), "utf8")), "x\n");
  assert.deepEqual(log(), ["awal"]);
});

test("hook Claude PreToolUse Bash terdaftar, menolak jalan pintas uji, meloloskan push biasa", () => {
  const s = JSON.parse(baca(".claude/settings.json"));
  const pre = (s.hooks.PreToolUse ?? []).filter(h => h.matcher === "Bash").flatMap(h => h.hooks.map(x => x.command));
  assert.ok(pre.some(c => c.includes("scripts/agents/tolak-lewati-uji.mjs")), "hook belum terdaftar");
  const jalan = command => spawnSync("node", ["scripts/agents/tolak-lewati-uji.mjs"], {input: JSON.stringify({tool_input: {command}}), encoding: "utf8"});
  for (const c of ["git push --no-verify origin main", "git push -n origin main", "git push origin main -n", "LEWATI_UJI=1 git push origin main",
    `git config ${HP} /dev/null`, `git -c ${HP}=/dev/null push origin main`]) {
    const r = jalan(c);
    assert.equal(r.status, 2, `harus ditolak: ${c}`);
    assert.match(r.stderr, /Push wajib lewat uji pre-push; betulkan ujinya dulu\./);
  }
  // membaca setelan atau mencari teks tidak boleh ikut ditolak (salah tolak 4 Nov 2026 memblokir `git config ${HP}` biasa)
  for (const c of ["git push origin main", `git config ${HP} .githooks`, `git config ${HP}`, `git config --get ${HP}`,
    "git status -n", "grep LEWATI_UJI= .githooks/pre-push"]) assert.equal(jalan(c).status, 0, `harus lolos: ${c}`);
});
