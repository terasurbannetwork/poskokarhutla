"""Rakit data dashboard Bencana Sosial Tanah Papua (/bnpb/konflik-papua) dari angka harian deck Laporan Penanganan.

Masukan: data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/laporan-penanganan/data_harian/<tanggal>.json
(satu berkas per hari, ditulis saat deck harian dibuat). Keluaran: public/bnpb/data/konflik_papua.json.

Yang ikut: angka agregat per kab/kota, status darurat, progres logistik, permohonan tanpa nomor surat, foto kegiatan
Tim BNPB kiriman pemilik, kolase dipecah jadi foto satuan (diperkecil ke public/bnpb/data/konflik-papua/foto/), dan deck harian revisi
terakhir per tanggal (PPTX dan PDF, disalin ke public/bnpb/data/konflik-papua/laporan/; permintaan pemilik 18 Des 2026).
Catatan kerja (_catatan), kronologi kejadian per kab, dan rincian korban aparat per kejadian tidak disalin.
null tetap null (tidak tercantum di sumber), tidak pernah ditulis 0.

Pakai: python3 scripts/bnpb/konflik_papua.py [--cek]   (tanpa -I: foto diperkecil dengan Pillow dari site-packages pengguna)
"""
import json
import pathlib
import re
import shutil
import sys

AKAR = pathlib.Path(__file__).resolve().parents[2]
MASUK = AKAR / "data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/laporan-penanganan/data_harian"
KELUAR = AKAR / "public/bnpb/data/konflik_papua.json"
INSIDEN = AKAR / "data/laporan-bnpb/insidental/konflik-mimika-2026-12-05"
ASET = AKAR / "public/bnpb/data/konflik-papua"
URL_ASET = "/bnpb/data/konflik-papua"
SISI_FOTO = 1600   # sisi terpanjang foto di dashboard, piksel
KODE_PROV = {"Papua": "91", "Papua Barat": "92", "Papua Selatan": "93", "Papua Tengah": "94", "Papua Pegunungan": "95", "Papua Barat Daya": "96"}


def wilayah(w):
    r = w.get("rinci", {})
    per = r.get("per_kab") or {}
    return {
        "prov": w["prov"], "nama": w["nama"], "kab": w["kab"],
        "md": w.get("md"), "luka": w.get("luka"), "pengungsi": w.get("pengungsi"),
        "bangunan": w.get("bangunan"), "kendaraan": w.get("kendaraan"),
        "penampungan": r.get("penampungan") or "",
        "rusak": [{"kab": x[0], "bangunan": x[1], "mobil": x[2], "motor": x[3], "ket": x[4]} for x in r.get("rusak", [])],
        "per_kab": {k: {"pengungsi": v.get("pengungsi"), "penampungan": v.get("penampungan", "")} for k, v in per.items()},
        "penanganan": r.get("penanganan") or "",
    }


# Surat permohonan di masukan/ yang belum tercatat di data deck (pemilik 18 Des 2026: "masukin semuanya"); dibaca dari surat aslinya,
# tanpa nomor surat dan tanpa nama atau nomor telepon narahubung. Barang tanpa jumlah di surat ditulis tanpa jumlah.
PERMOHONAN_TAMBAH = [
    {"dari": "Bupati Jayawijaya", "tanggal": "3 Desember 2026", "urut": "2026-12-03",
     "untuk": "sekitar 15.000 pengungsi di Polres Jayawijaya, Kodim 1702, Gereja Betlehem Wamena, Gereja Efata, Muai, dan titik lain",
     "kelompok": [["Logistik", [["Tenda pengungsi", ""], ["Selimut", ""], ["Matras", ""], ["Makanan siap saji", ""], ["Paket sembako", ""], ["Hygiene kit", ""],
                                ["Pakaian dewasa pria dan wanita", ""], ["Pakaian anak", ""], ["Makanan tambahan bayi, balita, ibu hamil, dan ibu menyusui", ""], ["Velbed", ""]]],
                  ["Peralatan", [["Perahu motor untuk evakuasi dan distribusi bantuan lewat Sungai Baliem", ""]]],
                  ["Dana", [["Dana Siap Pakai bila memungkinkan", ""]]]]},
    {"dari": "Gubernur Papua Barat Daya", "tanggal": "7 Desember 2026", "urut": "2026-12-07",
     "untuk": "Kota Sorong, Kabupaten Sorong, Sorong Selatan, dan Maybrat (Distrik Kumurkek)",
     "kelompok": [["Dana", [["Dana Siap Pakai untuk Pos Komando, evakuasi, kebutuhan dasar pengungsi, dan pemulihan dini", "Rp1 miliar", "(RAB Pos Komando)"]]],
                  ["Logistik dan peralatan darurat", [["Makanan siap saji", ""], ["Paket sembako", ""], ["Air bersih", ""], ["Tenda pengungsi", ""], ["Selimut", ""],
                                                     ["Matras", ""], ["Perlengkapan bayi dan kelompok rentan", ""], ["Obat-obatan", ""]]],
                  ["Pendampingan", [["Tim Reaksi Cepat (TRC)", ""], ["Dukungan psikososial (trauma healing) bagi warga dan anak-anak", ""]]]]},
    {"dari": "Bupati Pegunungan Bintang", "tanggal": "8 Desember 2026", "urut": "2026-12-08",
     "untuk": "korban kebakaran di Oksibil (776 pengungsi, 136 bangunan terbakar)",
     "daftar": [["Dana Siap Pakai untuk operasional penanganan darurat dan kebutuhan dasar pengungsi", ""], ["Logistik dan peralatan", ""],
                ["Permakanan pengungsi selama masa tanggap darurat", ""]]},
    {"dari": "Sekretariat Daerah Provinsi Papua Barat Daya", "tanggal": "9 Desember 2026", "urut": "2026-12-09",
     "untuk": "mobilisasi TRC BPBD Provinsi Papua Barat Daya",
     "daftar": [["Kendaraan rescue", 1, "unit"]]},
    {"dari": "Gubernur Papua", "tanggal": "Desember 2026, diterima 11 Desember", "urut": "2026-12-11",
     "untuk": "pengungsi di posko Tabitha, Auri, Tongkonan, Dok IX, GOR Waringin, dan Waliwangko",
     "daftar": [["Tenda pengungsi", 15, "buah"], ["Kasur lipat", 4000, "buah"], ["Selimut", 4000, "buah"], ["Matras gulung", 4000, "buah"], ["Velbed", 2000, "buah"],
                ["Biaya operasional", "Rp2,5 miliar"]]},
]
URUT_DECK = {"7 Desember 2026": "2026-12-07", "4 Desember 2026": "2026-12-04"}


def permohonan(p):
    isi = []
    for nama, daftar in p.get("kelompok", []):
        isi += [[nama, b] for b in daftar]
    for b in p.get("daftar", []):
        isi.append(b if isinstance(b, list) else [b, ""])
    return {"dari": p["dari"], "tanggal": p["tanggal"], "untuk": p.get("untuk", ""), "isi": isi, "catatan": p.get("catatan", "")}


# Semua foto kiriman pemilik per tanggal (permintaan 18 Des 2026: "dokumentasi ada banyak, masukin semua").
# Kolase WA dipecah jadi foto satuan lewat celah putih; potongan deck (-tl, -br, foto-*.jpg kecil) dan tangkapan layar WA
# tidak ikut karena isinya sudah ada di kolase. foto-151226 dan foto-161226 kiriman ulang kolase 11 dan 9 Des, tidak ikut.
FOTO = {
    "2026-12-06": [("22.webp", "Penyiapan logistik dan peralatan di gudang BNPB"), ("23.webp", "Penyiapan logistik dan peralatan di gudang BNPB"),
                   ("24.webp", "Pemuatan logistik untuk Tanah Papua")],
    "2026-12-08": [("foto-serah-simbolis-gubernur.webp", "Penyerahan simbolis bantuan kepada Gubernur Papua Pegunungan"),
                   ("foto-kunjungan-pengungsian-mandiri.webp", "Kunjungan ke tempat pengungsian mandiri"),
                   ("foto-tinjau-rumah-terbakar.webp", "Peninjauan rumah warga yang terbakar"),
                   ("foto-logistik-tiba-jayapura.webp", "Dukungan logistik dan peralatan tiba di Jayapura")],
    "2026-12-09": [("foto-pos-auri.webp", "Pos pengungsian Auri di Sentani"), ("foto-pos-tabita.webp", "Pos pengungsian Tabita di Sentani")],
    "2026-12-10": [("foto-serah-bupati-jayawijaya.webp", "Penyerahan simbolis bantuan kepada Bupati Jayawijaya"),
                   ("foto-pengungsian-mandiri.webp", "Tempat pengungsian mandiri di Wamena"),
                   ("foto-pendampingan-pengungsi.webp", "Pendampingan pengungsi dari Wamena ke Posko Auri Sentani")],
    "2026-12-11": [("foto-serah-papua-tengah.webp", "Penyerahan simbolis bantuan kepada Pemprov Papua Tengah"),
                   ("foto-posko-polres-nabire.webp", "Posko pengungsian di Polres Nabire")],
    "2026-12-12": [("foto-serah-papua-barat-daya.webp", "Pendampingan penanganan darurat dan penyerahan simbolis bantuan di Papua Barat Daya"),
                   ("foto-terima-kota-sorong.webp", "Penerimaan logistik di Kota Sorong")],
    "2026-12-13": [("foto-serah-papua-barat.webp", "Penyerahan simbolis bantuan kepada Pemprov Papua Barat"),
                   ("foto-cek-papua-barat.webp", "Pengecekan logistik di gudang Papua Barat")],
    "2026-12-14": [("foto-rakor-papua-barat.jpg", "Rapat koordinasi penanganan dampak konflik sosial di Kantor Gubernur Papua Barat")],
    "2026-12-15": [("foto-kunjungan-tabita.png", "Tim BNPB di posko pengungsi Gedung Tabita Sentani")],
    "2026-12-16": [("foto-kedatangan-kepala-bnpb.png", "Kedatangan Kepala BNPB dan Kasad di Lanud Silas Papare Sentani")],
    "2026-12-17": [("foto-kunjungan-posko-lanud.png", "Kunjungan ke Posko Pengungsian Lanud Silas Papare Sentani"),
                   ("foto-kunjungan-papua-barat-daya.png", "Kunjungan kerja Kepala BNPB ke Papua Barat Daya")],
}
DAFTAR_FOTO = ASET / "foto" / "daftar.json"   # nama berkas -> keterangan, supaya --cek jalan tanpa berkas masukan


def pecah_kolase(im):
    """Kotak foto satuan dalam kolase: belah berulang di baris/kolom yang hampir putih penuh. Satu foto -> satu kotak."""
    import numpy as np
    putih = np.asarray(im).min(axis=2) > 235
    hasil = []

    def belah(y0, y1, x0, x1):
        sub = putih[y0:y1, x0:x1]
        for sumbu in (0, 1):
            garis = sub.mean(axis=1 - sumbu) > 0.97
            seg, s = [], 0
            for i, g in enumerate(list(garis) + [True]):
                if g:
                    if i - s >= 40:
                        seg.append((s, i))
                    s = i + 1
            if not seg:
                return
            if len(seg) > 1 or seg[0][1] - seg[0][0] < len(garis) - 6:
                for p, q in seg:
                    belah(y0 + p, y0 + q, x0, x1) if sumbu == 0 else belah(y0, y1, x0 + p, x0 + q)
                return
        if y1 - y0 >= 180 and x1 - x0 >= 180 and sub.mean() < 0.35:
            hasil.append((x0, y0, x1, y1))

    belah(0, putih.shape[0], 0, putih.shape[1])
    # potongan tinggi-sempit (kolase bertulisan di tengah) tidak terbaca utuh: pakai kolase apa adanya
    if not hasil or any((b[3] - b[1]) > 1.6 * (b[2] - b[0]) for b in hasil):
        return [(0, 0, im.width, im.height)]
    return hasil


def foto(d, tanggal, tulis):
    """Semua foto kegiatan Tim BNPB hari itu: {judul, foto:[{src, ket}]}. Sumber di masukan/<tanggal>/ (gitignore)."""
    daftar = json.loads(DAFTAR_FOTO.read_text(encoding="utf-8")) if DAFTAR_FOTO.exists() else {}
    if tulis and tanggal in FOTO:
        from PIL import Image, ImageOps
        for lama in (ASET / "foto").glob(f"{tanggal}-*.jpg"):
            lama.unlink()
            daftar.pop(lama.name, None)
        k = 0
        for nama, ket in FOTO[tanggal]:
            sumber = INSIDEN / "masukan" / tanggal / nama
            if not sumber.exists():
                continue
            with Image.open(sumber) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                for kotak in pecah_kolase(im):
                    k += 1
                    c = im.crop(kotak)
                    c.thumbnail((SISI_FOTO, SISI_FOTO))
                    tujuan = ASET / "foto" / f"{tanggal}-{k:02d}.jpg"
                    tujuan.parent.mkdir(parents=True, exist_ok=True)
                    c.save(tujuan, "JPEG", quality=82, optimize=True, progressive=True)
                    daftar[tujuan.name] = ket
        DAFTAR_FOTO.write_text(json.dumps(dict(sorted(daftar.items())), ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    hasil = [{"src": f"{URL_ASET}/foto/{n}", "ket": ket} for n, ket in sorted(daftar.items()) if n.startswith(tanggal + "-")]
    k = d.get("kegiatan_tim") or {}
    return {"judul": k.get("judul") or "Kegiatan Tim BNPB", "foto": hasil} if hasil else None


def laporan(tanggal, tulis):
    """Deck harian revisi terakhir: {pptx, pdf, revisi}. Revisi tertinggi = yang terakhir dikirim ke pemilik."""
    akar = INSIDEN / "laporan-penanganan" / tanggal
    rev = sorted((p for p in akar.glob("Revisi *") if p.is_dir()), key=lambda p: int(re.sub(r"\D", "", p.name) or 0))
    if not rev:
        return None
    hasil = {"revisi": int(re.sub(r"\D", "", rev[-1].name))}
    for jenis in ("pptx", "pdf"):
        b = sorted(rev[-1].glob(f"*.{jenis}"))
        if not b:
            continue
        # nama berkas di public/ tanpa spasi (gerbang-terbit); nama asli deck tetap dipakai saat diunduh (atribut download)
        tujuan = ASET / "laporan" / (re.sub(r"[^a-z0-9.]+", "-", b[0].stem.lower()).strip("-") + b[0].suffix.lower())
        if tulis and (not tujuan.exists() or tujuan.stat().st_size != b[0].stat().st_size or tujuan.stat().st_mtime < b[0].stat().st_mtime):
            tujuan.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(b[0], tujuan)
        hasil[jenis] = {"url": f"{URL_ASET}/laporan/{tujuan.name}", "nama": b[0].name, "kb": round(b[0].stat().st_size / 1024)}
    return hasil


def hari(d, tanggal, tulis=False):
    g = d.get("logistik", {})
    pr = g.get("progres") or {}
    return {
        "tanggal": tanggal,
        "wilayah": [wilayah(w) for w in d["wilayah"]],
        "nihil": d.get("nihil_ket", {}),
        "status": [{"wilayah": s[0], "tingkat": s[1], "status": s[2], "periode": s[3], "dasar": s[4]} for s in d.get("status_td", [])],
        "tonase": {k: v for k, v in (d.get("tonase") or {}).items() if not k.startswith("_")} or None,
        "progres": [{"tahap": b[0], "tujuan": b[1], "prov": b[2], "barang": b[3]} for b in pr.get("baris", [])],
        "progres_label": pr.get("label", {}),
        "progres_catatan": pr.get("belum", ""),
        "layanan": [{"judul": l[1], "isi": l[2]} for l in d.get("layanan", [])],
        "personel_tni": d.get("personel_tni"),
        "catatan": d.get("catatan_tambah", []),
        "dokumentasi": foto(d, tanggal, tulis),
        "laporan": laporan(tanggal, tulis),
    }


def rakit(tulis=False):
    berkas = sorted(MASUK.glob("2026-12-*.json"))
    if not berkas:
        sys.exit(f"tidak ada data harian di {MASUK}")
    semua = [(b.stem, json.loads(b.read_text(encoding="utf-8"))) for b in berkas]
    akhir = semua[-1][1]
    g = akhir.get("logistik", {})
    return {
        "judul": "Bencana Sosial Tanah Papua",
        "mulai": "2026-12-02",
        "kode_prov": KODE_PROV,
        "korban_aparat": akhir.get("korban_aparat"),
        "sebab_md": akhir.get("sebab_md", ""),
        "evakuasi": akhir.get("evakuasi", []),
        "rencana": {"padang": g.get("padang"), "jatiasih": g.get("jatiasih")},
        "permohonan": [permohonan(p) for p in sorted(akhir.get("permohonan", []) + PERMOHONAN_TAMBAH,
                                                     key=lambda p: p.get("urut") or URUT_DECK.get(p["tanggal"], ""), reverse=True)],
        "sumber": "Kogabwilhan III (5 Desember 2026), SK status darurat provinsi dan kabupaten, surat pemerintah daerah, dan laporan harian Tim BNPB",
        "hari": [hari(d, t, tulis) for t, d in semua],
    }


def bersih(o, kunci=""):
    """Teks tampil tanpa "nihil" (pemilik 18 Des 2026: pakai "tidak ada") dan tanpa "aman". Kode status tetap."""
    if isinstance(o, dict):
        return {k: bersih(v, k) for k, v in o.items()}
    if isinstance(o, list):
        return [bersih(v, kunci) for v in o]
    if isinstance(o, str) and kunci != "status":
        o = re.sub(r"^Aman dan kondusif\b", "Kondusif", o)
        o = re.sub(r"\bnihil\b", "tidak ada", o)
        return re.sub(r"\bNihil\b", "Tidak ada", o) if o != "tidak ada" else "Tidak ada"
    return o


def main():
    data = json.dumps(bersih(rakit(tulis="--cek" not in sys.argv)), ensure_ascii=False, separators=(",", ":")) + "\n"
    if "--cek" in sys.argv:
        lama = KELUAR.read_text(encoding="utf-8") if KELUAR.exists() else ""
        if lama != data:
            sys.exit(f"{KELUAR.relative_to(AKAR)} basi: jalankan python3 scripts/bnpb/konflik_papua.py")
        print("segar")
        return
    KELUAR.write_text(data, encoding="utf-8", newline="\n")
    d = json.loads(data)
    print(KELUAR.relative_to(AKAR), len(data) // 1024, "KB,", len(d["hari"]), "hari, terakhir", d["hari"][-1]["tanggal"])


if __name__ == "__main__":
    main()
