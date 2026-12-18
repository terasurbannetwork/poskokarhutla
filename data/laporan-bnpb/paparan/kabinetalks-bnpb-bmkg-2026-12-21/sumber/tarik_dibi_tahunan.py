import importlib.util, json, sys
akar = sys.argv[1]; keluar = sys.argv[2]
s = importlib.util.spec_from_file_location("kj", akar + "/scripts/banjir/kejadian.py"); K = importlib.util.module_from_spec(s); s.loader.exec_module(K)
D = ["meninggal","hilang","luka_sakit","menderita","mengungsi","rumah_rusak_berat","rumah_rusak_sedang","rumah_rusak_ringan","rumah_terendam","pendidikan_rusak","rumah_ibadat_rusak","fasyankes_rusak","jembatan_rusak"]
met = [("kejadian","SUM(jumlah_kejadian)")] + [(c, f"SUM({c})") for c in D] + [("tgl_maks","MAX(dt)")]
F = [{"col":"tahun","op":"IN","val":[2024,2025,2026]},{"col":"is_bencana","op":"==","val":True}]
hasil = {}
hasil["tahun_jenis"] = K.superset(["tahun","jenis_bencana"], met, F, 5000)
hasil["prov_2026"] = K.superset(["provinsi"], met, [{"col":"tahun","op":"==","val":2026},{"col":"is_bencana","op":"==","val":True}], 5000)
try:
    hasil["bulan"] = K.superset(["tahun","bulan"], met, F, 5000)
except Exception as e:
    hasil["bulan_galat"] = str(e)
json.dump(hasil, open(keluar,"w",encoding="utf-8"), ensure_ascii=False, default=str)
print({k: len(v) if isinstance(v,list) else v for k,v in hasil.items()})
