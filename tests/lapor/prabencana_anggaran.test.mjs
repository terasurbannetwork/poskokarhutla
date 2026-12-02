/* PI-10 (paket data/kajian-bnpb/lapor-prabencana, RENCANA-UJI U9a): simulasi satu invokasi cron "* * * * *" utuh di workerd (Miniflare, src/worker.js scheduled())
   dengan katalog gempa, gunung api (menit 37), peringatan, email EWS tiruan, dan kiriman resmi. Layanan luar dijawab tiruan dan TIAP permintaan keluar dihitung:
   jumlahnya tidak boleh melewati 50 (batas subrequest akun Workers Free), dan kiriman resmi menyusut bila email EWS sudah memakai anggaran.
   Jalan: node --test tests/lapor/prabencana_anggaran.test.mjs */
import assert from "node:assert/strict";
import {generateKeyPairSync, randomBytes} from "node:crypto";
import {siapkan, berantai} from "../warga/_bnpb.mjs";
import {idLangganan} from "../../src/pw_inti.js";

const uji = berantai();
const MENIT = 60e3, JAM = 3600e3;
const raw = jwk => Buffer.concat([Buffer.from([4]), Buffer.from(jwk.x, "base64url"), Buffer.from(jwk.y, "base64url")]).toString("base64url");
const kunciEc = () => generateKeyPairSync("ec", {namedCurve: "P-256"}).privateKey.export({format: "jwk"});
const V = kunciEc(), P256 = raw(kunciEc()), AUTH = randomBytes(16).toString("base64url");
const T = Date.UTC(2026, 11, 2, 1, 37), TGEMPA = T - 3 * MENIT;   // 08.37 WIB, menit 37 = giliran gunung api (MAGMA); jam 1 UTC: tanpa tugas 3-jam
const AUTOGEMPA = {Infogempa: {gempa: {Tanggal: "02 Des 2026", Jam: "08:34:00 WIB", DateTime: new Date(TGEMPA).toISOString().replace(".000Z", "+00:00"), Coordinates: "-7.05,110.40",
  Lintang: "7.05 LS", Bujur: "110.40 BT", Magnitude: "5.6", Kedalaman: "10 km", Wilayah: "Pusat gempa berada di darat 12 km barat daya Kota Semarang", Potensi: "Gempa tidak berpotensi tsunami", Dirasakan: "III Semarang", Shakemap: "x.mmi.jpg"}}};

async function invokasi(nama, maksEmail, nLangganan, nEws) {
  const keluar = {semua: 0, push: 0, email: 0, lain: []};
  const luar = async req => {
    keluar.semua++; const u = new URL(req.url);
    if (/fcm\.googleapis\.com/.test(u.hostname)) { keluar.push++; return new Response(null, {status: 201}); }
    if (u.hostname === "api.resend.com") { keluar.email++; return Response.json({id: "uji"}); }
    keluar.lain.push(u.hostname + u.pathname);
    if (u.pathname.endsWith("/autogempa.json")) return Response.json(AUTOGEMPA);
    return new Response("diblok di uji", {status: 599});
  };
  const U = await siapkan(nama, {luar, ikat: {VAPID_PUBLIK_WARGA: raw(V), VAPID_PRIVAT_WARGA: V.d, VAPID_SUBJEK: "mailto:uji@contoh.id", EMAIL_API_KEY: "re_uji", EMAIL_FROM: "Uji <uji@centurisk97.id>", EWS_MAKS_EMAIL: String(maksEmail)}});
  const {DB} = U, st = [];
  for (let i = 0; i < nLangganan; i++) {
    const ep = `https://fcm.googleapis.com/fcm/send/anggaran${i}`, kec = `33.74.${String(10 + i).padStart(2, "0")}`, id = await idLangganan(ep, kec);
    st.push(DB.prepare(`INSERT INTO pw_langganan (id, endpoint, p256dh, auth, kec_kode, kab_kode, kec_nama, jenis, ambang, bahasa, uji, dibuat, terakhir_aktif) VALUES (?, ?, ?, ?, ?, '3374', 'Uji', 15, 1, 'id', 0, 1, 1)`).bind(id, ep, P256, AUTH, kec),
      DB.prepare("INSERT INTO pw_langganan_resmi (langganan_id, jenis_resmi, prakiraan, lat, lon) VALUES (?, 1, 1, ?, 110.42)").bind(id, -6.98 - i * 0.002));
  }
  for (let i = 0; i < nEws; i++) st.push(DB.prepare(`INSERT INTO ews_langganan (id, email, email_kunci, lat, lon, bencana, status, dibuat) VALUES (?, ?, ?, -7.0, 110.4, '["gempa"]', 'aktif', 1)`)
    .bind(i.toString(16).padStart(16, "0"), `w${i}@contoh.id`, `w${i}@contoh.id`));
  st.push(DB.prepare(`INSERT INTO peringatan (kunci, jenis, tingkat, prov, kab, lat, lon, judul, teks, sumber, sumber_url, dibuat, berlaku_hingga)
    VALUES ('gempa:uji:waspada', 'gempa', 'Waspada', '33', 'Kota Semarang', -7.05, 110.4, 'Gempa M5,6', 'Pusat gempa di darat 12 km barat daya Kota Semarang. Kedalaman 10 km.', 'BMKG', NULL, ?, ?)`).bind(T - MENIT, TGEMPA + 6 * JAM));
  await DB.batch(st);
  await (await U.mf.getWorker()).scheduled({cron: "* * * * *", scheduledTime: T});
  return {keluar, DB};
}

uji("U9a: satu invokasi cron utuh (gempa, gunung api, peringatan, email EWS, kiriman resmi) tidak melewati 50 subrequest", async () => {
  const {keluar, DB} = await invokasi("uji-anggaran-a", 10, 60, 10);
  assert.ok(keluar.semua <= 50, `${keluar.semua} permintaan keluar: ${JSON.stringify(keluar)}`);
  assert.equal(keluar.email, 10, "email EWS tiruan terkirim (bagian dari simulasi)");
  assert.ok(keluar.push > 0 && keluar.push <= 20, `kiriman resmi ${keluar.push}`);
  assert.ok(keluar.lain.some(x => x.includes("magma.esdm.go.id")), "menit 37 menarik MAGMA");
  assert.ok((await DB.prepare("SELECT count(*) n FROM pw_resmi_kirim").first()).n === keluar.push);
  assert.equal(keluar.push, Math.min(20, 50 - 5 - (keluar.semua - keluar.push)), "anggaran = min(20, 50 - terpakai - 5)");
});

uji("U9a: email EWS memakai hampir seluruh anggaran, kiriman resmi menyusut dan total tetap paling banyak 50", async () => {
  const {keluar} = await invokasi("uji-anggaran-b", 40, 60, 40);
  assert.ok(keluar.semua <= 50, `${keluar.semua} permintaan keluar: ${JSON.stringify(keluar)}`);
  assert.equal(keluar.email, 40);
  assert.ok(keluar.push <= Math.max(0, 50 - 5 - (keluar.semua - keluar.push)), `kiriman resmi ${keluar.push}`);
});
