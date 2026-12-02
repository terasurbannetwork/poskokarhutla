/* Pembantu lintas platform untuk gerbang: cara MEMBACA, bukan aturannya.
   Mesin pemilik Windows (core.autocrlf=true, core.symlinks=false) membuat tiga beda dari CI Linux dan Mac:
   1. teks ter-checkout CRLF, sehingga pola "\n" di gerbang meleset;  -> baca() menormalkan ke LF.
   2. symlink git (mode 120000) ter-checkout sebagai berkas teks berisi jalur tujuannya;  -> nyata() mengikutinya lewat indeks git.
   3. python3 bisa bernama lain dan stdout Windows bukan UTF-8;  -> PYTHON dan envPy().
   Isi berkas di indeks git tetap LF, jadi normalisasi ini membuat Windows melihat isi yang sama dengan CI. */
import {readFileSync, lstatSync, existsSync} from "node:fs";
import {execFileSync, spawnSync} from "node:child_process";
import {join, posix} from "node:path";

export const lf = s => s.replace(/\r\n/g, "\n");
export const baca = (p, enc = "utf8") => lf(readFileSync(p, enc));

/* Python yang benar-benar jalan: env PYTHON, lalu python3, lalu python (Windows). */
export const PYTHON = process.env.PYTHON || ["python3", "python"].find(p => spawnSync(p, ["-c", "import sys; assert sys.version_info >= (3, 10)"], {stdio: "ignore"}).status === 0) || "python3";
export const envPy = (tambah = {}) => ({...process.env, PYTHONUTF8: "1", PYTHONIOENCODING: "utf-8", ...tambah});

const modeGit = (akar, rel) => {
  try { return execFileSync("git", ["ls-files", "-s", "--", rel], {cwd: akar, encoding: "utf8"}).split(" ")[0]; } catch { return ""; }
};

/* Jalur nyata rel (garis miring maju, relatif akar): tiap komponen yang di indeks git adalah symlink (120000)
   tetapi di disk berupa berkas biasa diikuti ke tujuannya. Symlink sungguhan di disk dibiarkan untuk realpathSync.
   Hasil null bila salah satu komponen hilang. */
export function nyata(akar, rel) {
  let cur = "";
  for (const bag of rel.split("/").filter(Boolean)) {
    const cand = cur ? cur + "/" + bag : bag, abs = join(akar, cand);
    if (!existsSync(abs)) return null;
    if (!lstatSync(abs).isSymbolicLink() && lstatSync(abs).isFile() && modeGit(akar, cand) === "120000") {
      cur = posix.normalize(posix.join(posix.dirname(cand), readFileSync(abs, "utf8").trim()));
    } else cur = cand;
  }
  return join(akar, cur);
}
