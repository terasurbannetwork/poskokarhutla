import importlib.util, json, sys
akar = sys.argv[1]; keluar = sys.argv[2]
s = importlib.util.spec_from_file_location("kj", akar + "/scripts/banjir/kejadian.py"); K = importlib.util.module_from_spec(s); s.loader.exec_module(K)
D = ["meninggal","hilang","luka_sakit","menderita","mengungsi","rumah_rusak_berat","rumah_rusak_sedang","rumah_rusak_ringan","rumah_terendam"]
met = [("kejadian","SUM(jumlah_kejadian)")] + [(c, f"SUM({c})") for c in D]
h = {}
try:
    h["musim"] = K.superset(["provinsi","jenis_bencana"], met, [{"col":"dt","op":"TEMPORAL_RANGE","val":"2026-11-01 : 2026-12-18"},{"col":"is_bencana","op":"==","val":True}], 5000)
except Exception as e:
    h["galat"] = str(e)[:500]
    h["musim"] = K.superset(["provinsi","jenis_bencana"], met, [{"col":"tahun","op":"==","val":2026},{"col":"bulan","op":"IN","val":[11,12]},{"col":"is_bencana","op":"==","val":True}], 5000)
h["nataru"] = K.superset(["tahun","bulan","jenis_bencana"], met, [{"col":"tahun","op":"IN","val":[2024,2025,2026]},{"col":"bulan","op":"IN","val":[12,1]},{"col":"is_bencana","op":"==","val":True}], 5000)
json.dump(h, open(keluar,"w",encoding="utf-8"), ensure_ascii=False, default=str)
print({k:(len(v) if isinstance(v,list) else v) for k,v in h.items()})
