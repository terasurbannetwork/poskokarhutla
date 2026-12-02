/* Pos Komando Digital PO-09: pengingat tenggat tugas lewat antrean wa_antre (jenis posko_tenggat), satu langkah di cron yang ada (worker.js, menit 10; tanpa jadwal baru).
   Kontrak: data/kajian-bnpb/pos-komando/ALGORITMA.md 10, KEAMANAN-PRIVASI. Tanpa router WA bersama, tanpa membaca WA masuk. TIDAK menyentuh env.DB: SQL di src/hak.js.
   Bawaan sementara Q7: 07.00 dan 15.00 WIB, H-1 dan sesudah lewat, paling banyak 3 per tugas. Jam di luar itu: kembali tanpa satu pun kueri (kuota baca D1 Free).
   Hemat anggaran: tiga kueri tetap + dua batch, paling banyak 100 pesan per putaran; kandidat terindeks (po_posko_buka, po_tugas_tenggat) dan berbatas LIMIT 300, lewat tenggat maksimal 14 hari. */
import {acak} from "./worker.js";
import * as H from "./hak.js";
import {jamIngat, pilihPengingat} from "./po_hitung.js";
import {HARI, JAM} from "./po_konst.js";

const MAKS_PESAN = 100, LEWAT_MAKS = 14 * HARI;
export async function pengingatPosko(env, kini = Date.now()) {
  if (!jamIngat(kini)) return {lewat: true};
  const kandidat = await H.poIngatKandidat(env, kini, kini - LEWAT_MAKS);
  if (!kandidat.length) return {kandidat: 0, kirim: 0};
  const pesan = pilihPengingat(kandidat, await H.poIngatJamLalu(env, kini - JAM), kini).slice(0, MAKS_PESAN);
  const klaim = await H.poIngatKlaim(env, pesan.map(m => m.tugas_id), kini);
  const kirim = pesan.filter(m => klaim.has(m.tugas_id)).map(m => ({...m, id: acak(8)}));
  await H.poIngatAntre(env, kirim, kini);
  return {kandidat: kandidat.length, kirim: kirim.length};
}
