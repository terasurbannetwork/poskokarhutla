/* Data CONTOH untuk prototipe dashboard Pantau Kabar (/bnpb/pantau-kabar), paket data/kajian-bnpb/pantau-kabar (KEPUTUSAN K8, D13).
   Semua isi rekaan: tidak ada nama orang, nama akun, atau judul berita nyata; nama media ditulis umum ("Portal berita daerah").
   Kode kejadian berakhiran CONTOH. Diganti GET /api/pmk/* pada tiket KB-05 dan sesudahnya. */
window.PantauKabarContoh = (() => {
  "use strict";
  const hari = "2026-11-26", jamPutaran = "14.35";
  /* status: baru (kandidat kejadian baru, perlu dicek segera), pantau, pendukung (cocok Buku Besar), benar, terkonfirmasi, salah, ganda */
  const sinyal = [
    {id: "S-0412", jenis: "banjir", kab: "Kab. Bekasi", prov: "Jawa Barat", lon: 107.15, lat: -6.24, status: "baru", awal: "14.20", akhir: "14.31", n_sumber: 4, n_kabar: 9, langsung: 2, berita: 1,
      alam: ["Hujan lebat menurut BMKG, 14.00 WIB", "Peringatan dini cuaca BMKG berlaku sampai 17.00 WIB"], kejadian: null, notif: "Akan dikirim ke piket (penerima belum ditetapkan)",
      ringkas: "Empat sumber berdiri sendiri sejak 14.20 WIB, dua di antaranya video dari lokasi. Data alam: hujan lebat menurut BMKG. Belum ada di Buku Besar Kejadian.",
      kabar: [
        ["tiktok", "Akun warga", "14.20", "Video genangan setinggi lutut di jalan perumahan, air masih naik.", true],
        ["instagram", "Akun warga", "14.24", "Foto air masuk ke rumah warga, tagar banjir dan nama kecamatan.", true],
        ["facebook", "Halaman info kota (contoh)", "14.27", "Info genangan di tiga titik jalan utama, pengendara diminta memutar.", false],
        ["berita", "Portal berita daerah (contoh)", "14.31", "Hujan deras sejak siang, sejumlah permukiman tergenang.", false]]},
    {id: "S-0411", jenis: "longsor", kab: "Kab. Garut", prov: "Jawa Barat", lon: 107.90, lat: -7.22, status: "baru", awal: "13.55", akhir: "14.10", n_sumber: 3, n_kabar: 5, langsung: 1, berita: 1,
      alam: ["Curah hujan tinggi tiga hari terakhir menurut BMKG"], kejadian: null, notif: "Akan dikirim ke piket (penerima belum ditetapkan)",
      ringkas: "Tiga sumber berdiri sendiri sejak 13.55 WIB, satu video dari lokasi dan satu portal daerah. Data alam: curah hujan tinggi tiga hari terakhir. Belum ada di Buku Besar Kejadian.",
      kabar: [
        ["threads", "Akun warga", "13.55", "Tebing di pinggir jalan desa runtuh, akses kendaraan tertutup.", true],
        ["berita", "Portal berita daerah (contoh)", "14.02", "Longsor menutup jalan penghubung antardesa.", false],
        ["facebook", "Halaman media lokal (contoh)", "14.10", "Warga bergotong royong membuka akses jalan.", false]]},
    {id: "S-0409", jenis: "cuaca", kab: "Kab. Sidoarjo", prov: "Jawa Timur", lon: 112.70, lat: -7.45, status: "baru", awal: "12.50", akhir: "13.40", n_sumber: 3, n_kabar: 6, langsung: 2, berita: 0,
      alam: ["Angin kencang menurut BMKG, 12.00 WIB"], kejadian: null, notif: "Akan dikirim ke piket (penerima belum ditetapkan)",
      ringkas: "Tiga sumber berdiri sendiri sejak 12.50 WIB, dua video dari lokasi. Data alam: angin kencang menurut BMKG. Belum ada di Buku Besar Kejadian.",
      kabar: [
        ["tiktok", "Akun warga", "12.50", "Atap rumah terangkat angin, pohon tumbang di depan sekolah.", true],
        ["instagram", "Akun warga", "13.05", "Puting beliung melintas permukiman, beberapa atap rusak.", true],
        ["facebook", "Halaman info kota (contoh)", "13.40", "Info pohon tumbang dan jalan tertutup sementara.", false]]},
    {id: "S-0405", jenis: "gempabumi", kab: "Kab. Nias Selatan", prov: "Sumatera Utara", lon: 97.80, lat: 0.65, status: "pendukung", awal: "11.12", akhir: "13.20", n_sumber: 6, n_kabar: 14, langsung: 3, berita: 2,
      alam: ["Gempa M5,2 menurut BMKG, 11.08 WIB, 32 km barat daya"], kejadian: "KJ-2026-CONTOH01", notif: "Tidak dikirim (kejadian sudah tercatat)",
      ringkas: "Enam sumber berdiri sendiri sejak 11.12 WIB untuk kejadian yang sudah tercatat. Tidak ada kabar korban jiwa atau pengungsian baru.",
      kabar: [
        ["berita", "Kantor berita (contoh)", "11.40", "Gempa dirasakan kuat, warga sempat keluar rumah.", false],
        ["instagram", "Akun warga", "11.15", "Dinding retak di beberapa rumah.", true]]},
    {id: "S-0403", jenis: "karhutla", kab: "Kab. Pulang Pisau", prov: "Kalimantan Tengah", lon: 114.00, lat: -2.75, status: "pantau", awal: "10.40", akhir: "10.40", n_sumber: 1, n_kabar: 1, langsung: 1, berita: 0,
      alam: ["3 titik panas VIIRS sejak pagi"], kejadian: null, notif: "Tidak dikirim (di bawah ambang)",
      ringkas: "Satu sumber sejak 10.40 WIB. Data alam: 3 titik panas VIIRS. Belum memenuhi ambang perlu dicek segera.",
      kabar: [["tiktok", "Akun warga", "10.40", "Asap terlihat dari lahan di pinggir kanal.", true]]},
    {id: "S-0401", jenis: "banjir", kab: "Kota Semarang", prov: "Jawa Tengah", lon: 110.42, lat: -6.99, status: "pendukung", awal: "09.30", akhir: "13.05", n_sumber: 5, n_kabar: 11, langsung: 2, berita: 3,
      alam: ["Rob menurut BMKG Maritim"], kejadian: "KJ-2026-CONTOH02", notif: "Dikirim 10.05 WIB (pengecualian: kabar pengungsian baru)",
      ringkas: "Lima sumber berdiri sendiri untuk kejadian yang sudah tercatat. Satu kabar menyebut pengungsian baru di dua kelurahan.",
      kabar: [["berita", "Portal berita daerah (contoh)", "09.55", "Warga di dua kelurahan mulai mengungsi ke balai warga.", false]]},
    {id: "S-0398", jenis: "banjir", kab: "Kab. Cianjur", prov: "Jawa Barat", lon: 107.14, lat: -6.82, status: "terkonfirmasi", awal: "07.10", akhir: "08.30", n_sumber: 4, n_kabar: 8, langsung: 2, berita: 1,
      alam: ["Hujan lebat menurut BMKG, 06.00 WIB"], kejadian: "KJ-2026-CONTOH03", notif: "Dikirim 07.25 WIB",
      ringkas: "Dikonfirmasi BPBD 08.40 WIB dan dicatat di Buku Besar Kejadian.",
      kabar: [["facebook", "Halaman media lokal (contoh)", "07.10", "Luapan sungai merendam jalan desa.", false]]},
    {id: "S-0396", jenis: "longsor", kab: "Kab. Agam", prov: "Sumatera Barat", lon: 100.15, lat: -0.25, status: "pantau", awal: "08.20", akhir: "09.10", n_sumber: 2, n_kabar: 3, langsung: 1, berita: 0,
      alam: [], kejadian: null, notif: "Tidak dikirim (di bawah ambang)", ringkas: "Dua sumber sejak 08.20 WIB. Belum ada data alam yang cocok.",
      kabar: [["threads", "Akun warga", "08.20", "Material tanah menutup separuh jalan.", true]]},
    {id: "S-0394", jenis: "gelombang_pasang", kab: "Kab. Indramayu", prov: "Jawa Barat", lon: 108.32, lat: -6.33, status: "pantau", awal: "07.45", akhir: "07.45", n_sumber: 1, n_kabar: 2, langsung: 0, berita: 1,
      alam: ["Gelombang 2,5 sampai 4 m menurut BMKG Maritim"], kejadian: null, notif: "Tidak dikirim (di bawah ambang)", ringkas: "Satu media berita sejak 07.45 WIB. Data alam: gelombang tinggi menurut BMKG Maritim.",
      kabar: [["berita", "Radio daerah (contoh)", "07.45", "Air laut naik ke jalan kampung nelayan.", false]]},
    {id: "S-0390", jenis: "banjir", kab: "Kab. Aceh Utara", prov: "Aceh", lon: 97.30, lat: 5.05, status: "salah", awal: "06.30", akhir: "06.50", n_sumber: 3, n_kabar: 4, langsung: 2, berita: 0,
      alam: [], kejadian: null, notif: "Dikirim 06.55 WIB", ringkas: "Diputuskan salah oleh piket 07.20 WIB: video lama tahun lalu yang diunggah ulang.",
      kabar: [["tiktok", "Akun warga", "06.30", "Video banjir besar di jalan raya.", true]]},
    {id: "S-0388", jenis: "cuaca", kab: "Kota Makassar", prov: "Sulawesi Selatan", lon: 119.43, lat: -5.14, status: "pendukung", awal: "06.05", akhir: "08.15", n_sumber: 3, n_kabar: 5, langsung: 1, berita: 2,
      alam: ["Angin kencang menurut BMKG"], kejadian: "KJ-2026-CONTOH04", notif: "Tidak dikirim (kejadian sudah tercatat)", ringkas: "Tiga sumber untuk kejadian yang sudah tercatat.",
      kabar: [["berita", "Portal berita daerah (contoh)", "08.15", "Pohon tumbang menimpa kendaraan.", false]]},
    {id: "S-0385", jenis: "banjir", kab: "Kab. Konawe", prov: "Sulawesi Tenggara", lon: 122.00, lat: -3.90, status: "ganda", awal: "05.40", akhir: "05.40", n_sumber: 2, n_kabar: 2, langsung: 1, berita: 0,
      alam: [], kejadian: "KJ-2026-CONTOH05", notif: "Tidak dikirim", ringkas: "Diputuskan ganda: sama dengan sinyal S-0381.",
      kabar: [["instagram", "Akun warga", "05.40", "Air sungai meluap ke kebun warga.", true]]}];

  /* sumber dan statusnya; angka 24 jam rekaan. status: hidup, gagal, menunggu (izin Meta), ditunda */
  const sumber = [
    {k: "rss", nama: "RSS portal", jalur: "RSS resmi tiap portal", status: "hidup", terakhir: "14.30", kabar: 3120, lolos: 512, sinyal: 18, benar: 0.71},
    {k: "gnews", nama: "Google News RSS", jalur: "Kueri per jenis bencana dan wilayah", status: "hidup", terakhir: "14.30", kabar: 4880, lolos: 690, sinyal: 21, benar: 0.68},
    {k: "gdelt", nama: "GDELT", jalur: "Kueri per jenis bencana", status: "hidup", terakhir: "14.30", kabar: 1460, lolos: 140, sinyal: 6, benar: 0.62},
    {k: "instagram", nama: "Instagram dan Reels", jalur: "Pencarian tagar, 30 tagar per 7 hari", status: "hidup", terakhir: "14.31", kabar: 2950, lolos: 610, sinyal: 15, benar: 0.55},
    {k: "threads", nama: "Threads", jalur: "Pencarian kata kunci", status: "gagal", terakhir: "13.45", kabar: 1780, lolos: 260, sinyal: 7, benar: 0.49, galat: "Kuota kueri mingguan habis; pulih Senin"},
    {k: "facebook", nama: "Halaman Facebook", jalur: "Daftar halaman media lokal dan info daerah", status: "menunggu", terakhir: null, kabar: null, lolos: null, sinyal: null, benar: null, galat: "Menunggu izin Meta (Page Public Content Access)"},
    {k: "tiktok", nama: "TikTok", jalur: "Halaman tagar publik, tanpa login", status: "hidup", terakhir: "14.15", kabar: 2410, lolos: 540, sinyal: 12, benar: 0.51},
    {k: "x", nama: "X", jalur: "Ditunda sampai sistem stabil", status: "ditunda", terakhir: null, kabar: null, lolos: null, sinyal: null, benar: null}];

  /* lapis penggolongan dan saldo; nama model sesuai KEPUTUSAN D5 */
  const model = {
    lapis: [["Model utama", "DeepSeek V4.1 Flash", "aktif", "2.840 kabar hari ini"], ["Model kedua", "Qwen3.7 Flash", "siaga", "60 kabar saat model utama lambat"],
      ["Model lokal di Mac mini", "Bobot terbuka 8 miliar parameter", "siaga", "0 kabar hari ini"], ["Penyaring kata saja", "Tanpa model", "siaga", "0 kabar belum digolongkan"]],
    saldo: {isi: 150000, pakai: 41200, sisaHari: 25},
    uji: [["DeepSeek V4.1 Flash", 0.74, 95000], ["Qwen3.7 Flash", 0.71, 24000], ["Gemma 4 26B", 0.69, 54000], ["gpt-oss-120b", 0.66, 43000], ["GLM-5.3 Flash", 0.65, 106000]]};

  const jeda = {kabarKePiket: 22, piketKeKeputusan: 14};   // menit, rata-rata 7 hari (rekaan)
  return {hari, jamPutaran, sinyal, sumber, model, jeda};
})();
