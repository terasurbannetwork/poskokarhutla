"""Rakit data dashboard Bencana Sosial Tanah Papua (/bnpb/konflik-papua) dari angka harian deck Laporan Penanganan.

Masukan: data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/laporan-penanganan/data_harian/<tanggal>.json
(satu berkas per hari, ditulis saat deck harian dibuat). Keluaran: public/bnpb/data/konflik_papua.json.

Yang ikut: angka agregat per kab/kota, status darurat, progres logistik, permohonan tanpa nomor surat, foto kegiatan
Tim BNPB yang dipakai di deck harian (diperkecil ke public/bnpb/data/konflik-papua/foto/), dan deck harian revisi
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


def permohonan(p):
    isi = []
    for nama, daftar in p.get("kelompok", []):
        isi += [[nama, b] for b in daftar]
    for b in p.get("daftar", []):
        isi.append(b if isinstance(b, list) else [b, ""])
    return {"dari": p["dari"], "tanggal": p["tanggal"], "untuk": p.get("untuk", ""), "isi": isi, "catatan": p.get("catatan", "")}


def foto(d, tanggal, tulis):
    """Foto kegiatan Tim BNPB di deck hari itu: [{src, ket}]. Sumber di masukan/<foto_tanggal>/ (gitignore)."""
    k = d.get("kegiatan_tim") or {}
    hasil = []
    for i, (nama, ket) in enumerate(k.get("foto") or [], 1):
        sumber = INSIDEN / "masukan" / (k.get("foto_tanggal") or tanggal) / nama
        tujuan = ASET / "foto" / f"{tanggal}-{i}.jpg"
        if tulis and sumber.exists() and (not tujuan.exists() or tujuan.stat().st_mtime < sumber.stat().st_mtime):
            from PIL import Image, ImageOps
            tujuan.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(sumber) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.thumbnail((SISI_FOTO, SISI_FOTO))
                im.save(tujuan, "JPEG", quality=82, optimize=True, progressive=True)
        if tujuan.exists() or (not tulis and sumber.exists()):
            hasil.append({"src": f"{URL_ASET}/foto/{tujuan.name}", "ket": ket})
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
        tujuan = ASET / "laporan" / b[0].name
        if tulis and (not tujuan.exists() or tujuan.stat().st_size != b[0].stat().st_size or tujuan.stat().st_mtime < b[0].stat().st_mtime):
            tujuan.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(b[0], tujuan)
        hasil[jenis] = {"url": f"{URL_ASET}/laporan/{b[0].name.replace(' ', '%20')}", "nama": b[0].name, "kb": round(b[0].stat().st_size / 1024)}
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
        "permohonan": [permohonan(p) for p in akhir.get("permohonan", [])],
        "sumber": "Kogabwilhan III (5 Desember 2026), SK status darurat provinsi dan kabupaten, surat pemerintah daerah, dan laporan harian Tim BNPB",
        "hari": [hari(d, t, tulis) for t, d in semua],
    }


def main():
    data = json.dumps(rakit(tulis="--cek" not in sys.argv), ensure_ascii=False, separators=(",", ":")) + "\n"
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
