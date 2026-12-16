"""Format pendataan Bencana Sosial (konflik sosial) Kabupaten Mimika, Papua Tengah.

Permintaan Direktur lewat grup WA, 5 Des 2026: format data yang dibutuhkan untuk desk
bencana non alam Papua. Data utama dari Pusdalops, dilaporkan harian seperti karhutla.
Data pembanding yang rahasia TIDAK diisi di berkas repo (repo publik).

Jalankan: py -3.14 data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/format-pendataan/bangun_format.py
"""
from pathlib import Path

import openpyxl
from openpyxl.drawing.image import Image
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

DI_SINI = Path(__file__).resolve().parent
AKAR = DI_SINI.parents[4]
LOGO_KRIS = AKAR / "data/laporan-bnpb/generator/sampul/media/kris-logo.png"
KELUAR = DI_SINI / "Revisi 3" / "Format Pendataan Bencana Sosial Kabupaten Mimika 051226.xlsx"

NAVY, BIRU_MUDA, KUNING = "1F3864", "DCE6F1", "FFF2CC"
TIPIS = Side(style="thin", color="BFBFBF")
KOTAK = Border(left=TIPIS, right=TIPIS, top=TIPIS, bottom=TIPIS)
F = "Roboto"
BARIS_KEPALA = 5
BARIS_KOSONG = 40

SUMBER_DALOPS = "Pusdalops, laporan BPBD Kab. Mimika 4 Des 2026"
DISTRIK = ["Wania", "Mimika Baru", "Kuala Kencana", "Mimika Timur", "Mimika Barat", "Lainnya"]
VERIF = ["Belum diverifikasi", "Sudah diverifikasi", "Dalam pendataan"]

# Tiap lembar: (nama, judul, keterangan, kolom [(kepala, lebar, catatan)], isian awal, pilihan {kolom: daftar})
LEMBAR = [
    ("1 Rekap Harian", "REKAP HARIAN (UNTUK LAPORAN)",
     "Satu baris per tanggal cut off. Angka kumulatif sejak awal kejadian. Kosong berarti belum ada data, BUKAN nol.",
     [("Tanggal cut off", 14, "dd/mm/yyyy"), ("Jam (WIT)", 9, ""), ("Distrik terdampak", 11, "jumlah"),
      ("Kelurahan/kampung terdampak", 13, "jumlah"), ("Meninggal (jiwa)", 11, ""), ("Luka berat (jiwa)", 11, ""),
      ("Luka ringan (jiwa)", 11, ""), ("Hilang (jiwa)", 10, ""), ("Mengungsi (KK)", 10, ""), ("Mengungsi (jiwa)", 10, ""),
      ("Titik pengungsian", 10, "jumlah"), ("Rumah terbakar (unit)", 11, ""), ("Rumah rusak (unit)", 11, ""),
      ("Ruko/kios terbakar (unit)", 11, ""), ("Fasilitas umum rusak (unit)", 12, "sekolah, ibadah, kantor, faskes"),
      ("Roda 2 terbakar/dirusak (unit)", 12, ""), ("Roda 4 terbakar (unit)", 11, ""), ("Roda 4 dirusak massa (unit)", 12, ""),
      ("Status keadaan", 18, ""), ("Kondisi keamanan", 22, "kondusif / siaga / riuh, ringkas"),
      ("Sumber", 26, ""), ("Catatan", 30, "")],
     [["04/12/2026", "", 2, 2, "", "", "", "", "", "", "", 9, "", 5, "", 7, 4, 11,
       "Tanggap Darurat Bencana Sosial Prov. Papua Tengah (3-9 Des 2026)", "Riuh di Jl. Cenderawasih",
       SUMBER_DALOPS, "Korban jiwa dalam pendataan. Roda 2 di Jl. Cenderawasih belum diperbarui. Perlu verifikasi."]], {}),

    ("2 Kronologi", "KRONOLOGI KEJADIAN",
     "Satu baris per peristiwa (panggilan, bentrok, pembakaran, pengungsian, status).",
     [("Tanggal", 12, ""), ("Jam (WIT)", 9, ""), ("Distrik", 14, ""), ("Kelurahan/kampung", 18, ""),
      ("Lokasi rinci", 40, "nama jalan, km, patokan"), ("Peristiwa", 40, ""), ("Sumber", 26, "")],
     [["02/12/2026", "09.30", "", "", "Kilo 10 Lokalisasi dan Jl. Poros Mapurujaya/Jl. Yos Sudarso Km 10", "Panggilan pertama", SUMBER_DALOPS],
      ["02/12/2026", "14.30", "", "", "Jl. Cenderawasih, SP 2, samping Perumahan Pemda", "Panggilan", SUMBER_DALOPS],
      ["02/12/2026", "22.20", "", "", "Jl. Perjuangan, Timika Indah", "Panggilan", SUMBER_DALOPS]],
     {"C": DISTRIK}),

    ("3 Lokasi Terdampak", "LOKASI TERDAMPAK",
     "Satu baris per kelurahan/kampung. Koordinat desimal (contoh -4,5467 dan 136,8883).",
     [("Distrik", 14, ""), ("Kelurahan/kampung", 18, ""), ("Titik/lokasi rinci", 36, ""), ("Lintang", 10, ""),
      ("Bujur", 10, ""), ("Kondisi keamanan", 18, ""), ("Akses jalan", 16, "terbuka / terbatas / tertutup"),
      ("Status data", 16, ""), ("Sumber", 26, "")],
     [["Wania", "Kadun Jaya", "", "", "", "", "", "Dalam pendataan", SUMBER_DALOPS],
      ["Mimika Baru", "Timika Jaya", "", "", "", "", "", "Dalam pendataan", SUMBER_DALOPS]],
     {"A": DISTRIK, "G": ["Terbuka", "Terbatas", "Tertutup"], "H": VERIF}),

    ("4 Korban Jiwa", "KORBAN JIWA (REKAP PER KELURAHAN)",
     "Angka saja, TANPA nama. Daftar nama korban hanya di BPBD/Dinkes dan tidak disebar.",
     [("Tanggal cut off", 13, ""), ("Distrik", 14, ""), ("Kelurahan/kampung", 18, ""),
      ("Meninggal L", 9, ""), ("Meninggal P", 9, ""), ("Luka berat L", 9, ""), ("Luka berat P", 9, ""),
      ("Luka ringan L", 9, ""), ("Luka ringan P", 9, ""), ("Hilang L", 8, ""), ("Hilang P", 8, ""),
      ("Di antaranya anak (<18)", 11, ""), ("Di antaranya lansia (60+)", 11, ""), ("Dirawat di faskes", 18, "nama RS/puskesmas"),
      ("Status data", 16, ""), ("Sumber", 26, "")],
     [], {"B": DISTRIK, "O": VERIF}),

    ("5 Pengungsian", "TITIK PENGUNGSIAN DAN PENGUNGSI",
     "Satu baris per titik pengungsian per tanggal. Kelompok rentan untuk hitungan kebutuhan logistik.",
     [("Tanggal cut off", 13, ""), ("Nama titik pengungsian", 26, ""), ("Jenis tempat", 16, ""), ("Distrik", 14, ""),
      ("Kelurahan/kampung", 18, ""), ("Lintang", 10, ""), ("Bujur", 10, ""), ("KK", 7, ""), ("Jiwa", 7, ""),
      ("Laki-laki", 9, ""), ("Perempuan", 9, ""), ("Bayi (<1)", 8, ""), ("Balita (1-5)", 8, ""), ("Ibu hamil", 8, ""),
      ("Ibu menyusui", 9, ""), ("Lansia (60+)", 8, ""), ("Disabilitas", 9, ""), ("Pengelola/instansi", 20, "tanpa nama orang"),
      ("Kebutuhan mendesak", 30, ""), ("Sumber", 26, "")],
     [], {"C": ["Gereja", "Masjid", "Sekolah", "Kantor pemerintah", "Markas TNI/Polri", "Tenda", "Rumah keluarga", "Lainnya"], "D": DISTRIK}),

    ("6 Kerusakan", "KERUSAKAN DAN KERUGIAN MATERIIL",
     "Satu baris per jenis objek per lokasi. Nilai kerugian diisi bila sudah ada taksiran resmi.",
     [("Tanggal cut off", 13, ""), ("Jenis objek", 20, ""), ("Kondisi", 18, ""), ("Jumlah (unit)", 10, ""),
      ("Distrik", 14, ""), ("Kelurahan/kampung", 18, ""), ("Lokasi rinci", 34, ""), ("Taksiran kerugian (Rp)", 16, ""),
      ("Status data", 16, ""), ("Sumber", 26, "")],
     [["04/12/2026", "Rumah", "Terbakar", 9, "", "", "", "", "Belum diverifikasi", SUMBER_DALOPS],
      ["04/12/2026", "Ruko/kios", "Terbakar", 5, "", "", "", "", "Belum diverifikasi", SUMBER_DALOPS],
      ["04/12/2026", "Sepeda motor (roda 2)", "Terbakar", 7, "", "", "", "", "Belum diverifikasi", SUMBER_DALOPS],
      ["04/12/2026", "Mobil (roda 4)", "Terbakar", 4, "", "", "", "", "Belum diverifikasi", SUMBER_DALOPS],
      ["04/12/2026", "Mobil (roda 4)", "Dirusak massa", 11, "", "", "", "", "Belum diverifikasi", SUMBER_DALOPS]],
     {"B": ["Rumah", "Ruko/kios", "Kantor pemerintah", "Sekolah", "Rumah ibadah", "Fasilitas kesehatan", "Pasar",
            "Sepeda motor (roda 2)", "Mobil (roda 4)", "Jalan/jembatan", "Lainnya"],
      "C": ["Terbakar", "Rusak berat", "Rusak sedang", "Rusak ringan", "Dirusak massa"], "E": DISTRIK, "I": VERIF}),

    ("7 Kebutuhan Logpal", "KEBUTUHAN LOGISTIK DAN PERALATAN",
     "Kebutuhan dihitung dari jiwa di lembar 5. Kekurangan = kebutuhan - tersedia - sudah diterima (terisi otomatis).",
     [("Tanggal cut off", 13, ""), ("Kelompok kebutuhan", 26, ""), ("Butir", 26, ""), ("Satuan", 9, ""),
      ("Kebutuhan", 10, ""), ("Tersedia (stok BPBD/Pemda)", 13, ""), ("Sudah diterima", 10, ""), ("Kekurangan", 11, "otomatis"),
      ("Titik tujuan", 22, ""), ("Prioritas", 10, ""), ("Sumber", 26, "")],
     [["", "Bahan makanan dan air bersih", "Beras", "kg"], ["", "Bahan makanan dan air bersih", "Makanan siap saji", "paket"],
      ["", "Bahan makanan dan air bersih", "Air minum", "liter"], ["", "Selimut dan alas tidur", "Selimut", "lembar"],
      ["", "Selimut dan alas tidur", "Tikar/matras", "lembar"], ["", "Pakaian layak pakai", "Paket sandang", "paket"],
      ["", "Obat-obatan dan layanan kesehatan", "Obat dan alat kesehatan", "paket"],
      ["", "Kebutuhan bayi dan balita", "Makanan pendamping/susu dan popok", "paket"],
      ["", "Kebutuhan ibu hamil dan lansia", "Paket khusus", "paket"], ["", "Tenda/tempat pengungsian sementara", "Tenda", "unit"],
      ["", "Sanitasi dan kebersihan", "Hygiene kit", "paket"], ["", "Sanitasi dan kebersihan", "Toilet portabel", "unit"]],
     {"B": ["Bahan makanan dan air bersih", "Selimut dan alas tidur", "Pakaian layak pakai", "Obat-obatan dan layanan kesehatan",
            "Kebutuhan bayi dan balita", "Kebutuhan ibu hamil dan lansia", "Tenda/tempat pengungsian sementara",
            "Sanitasi dan kebersihan", "Lainnya"], "J": ["Mendesak", "Tinggi", "Sedang"]}),

    ("8 Bantuan Tersalur", "BANTUAN TERSALUR",
     "Satu baris per pengiriman bantuan. Asal: BNPB, BPBD Prov, BPBD Kab, Kemensos, TNI/Polri, swasta, lainnya.",
     [("Tanggal", 12, ""), ("Asal bantuan", 20, ""), ("Butir", 26, ""), ("Jumlah", 9, ""), ("Satuan", 9, ""),
      ("Titik tujuan", 24, ""), ("Bukti/nomor BAST", 20, ""), ("Sumber", 26, "")],
     [], {"B": ["BNPB", "BPBD Prov. Papua Tengah", "BPBD Kab. Mimika", "Kemensos", "Dinsos", "TNI", "Polri", "Swasta", "Lainnya"]}),

    ("9 Penanganan", "UPAYA PENANGANAN DAN PIHAK TERLIBAT",
     "Satu baris per kegiatan per instansi per hari.",
     [("Tanggal", 12, ""), ("Instansi", 24, ""), ("Kegiatan", 40, ""), ("Personel (orang)", 10, ""),
      ("Armada/peralatan", 24, ""), ("Lokasi", 24, ""), ("Sumber", 26, "")],
     [["02/12/2026", "BPBD Kab. Mimika", "Pendataan", "", "", "", SUMBER_DALOPS],
      ["02/12/2026", "Pemadam Kebakaran (Pos SP 2 dan Pos Kota)", "Pemadaman", "", "7 unit armada", "", SUMBER_DALOPS],
      ["02/12/2026", "TNI", "", "", "", "", SUMBER_DALOPS], ["02/12/2026", "Polri", "", "", "", "", SUMBER_DALOPS]], {}),

    ("10 Status", "STATUS KEADAAN DAN DOKUMEN",
     "Satu baris per penetapan atau perpanjangan status.",
     [("Tingkat", 12, ""), ("Jenis status", 26, ""), ("Nomor keputusan", 30, ""), ("Tanggal mulai", 13, ""),
      ("Tanggal selesai", 13, ""), ("Perpanjangan ke-", 11, ""), ("Sumber", 26, "")],
     [["Provinsi", "Tanggap Darurat Bencana Sosial", "Kepgub Papua Tengah 100.3.3.1/315 Tahun 2026", "03/12/2026", "09/12/2026", "", SUMBER_DALOPS]],
     {"A": ["Kabupaten", "Provinsi", "Nasional"], "B": ["Siaga Darurat", "Tanggap Darurat Bencana Sosial", "Transisi Darurat ke Pemulihan"]}),

    ("11 Pembanding", "PEMBANDING DATA UTAMA (TERBATAS)",
     "Kolom sumber pembanding diisi PIC di salinan lokal saja. JANGAN diisi di berkas yang dibagikan atau disimpan di repo.",
     [("Tanggal cut off", 13, ""), ("Indikator", 30, ""), ("Data utama (Pusdalops)", 14, ""),
      ("Sumber pembanding", 14, "terbatas"), ("Selisih", 10, "otomatis"), ("Catatan", 40, "")],
     [["", "Meninggal (jiwa)"], ["", "Luka-luka (jiwa)"], ["", "Hilang (jiwa)"], ["", "Mengungsi (jiwa)"],
      ["", "Rumah terbakar/rusak (unit)"], ["", "Ruko/kios terbakar (unit)"], ["", "Kendaraan terbakar/dirusak (unit)"],
      ["", "Titik pengungsian"]], {}),
]

PETUNJUK = [
    "Format pendataan Bencana Sosial (konflik sosial) Kabupaten Mimika, Provinsi Papua Tengah.",
    "Data utama dari Pusdalops BNPB. Laporan disusun harian dari lembar 1 Rekap Harian.",
    "",
    "Cara mengisi:",
    "1. Tiap lembar satu jenis data. Isi mulai baris di bawah kepala tabel; kolom berpilihan memakai daftar tarik-turun.",
    "2. Kosong berarti belum ada data. Tulis 0 hanya bila sudah dihitung dan memang nol.",
    "3. Tiap baris wajib berisi Sumber (instansi dan tanggal laporan) supaya bisa ditelusuri.",
    "4. Angka di lembar 1 Rekap Harian kumulatif sejak awal kejadian, satu baris per tanggal cut off.",
    "5. Tanggal ditulis dd/mm/yyyy, jam dalam WIT.",
    "6. Baris berwarna kuning sudah terisi dari laporan BPBD Kab. Mimika 4 Des 2026 dan belum diverifikasi.",
    "",
    "Kerahasiaan:",
    "- Tidak ada nama orang, NIK, atau nomor telepon di berkas ini.",
    "- Lembar 11 Pembanding: kolom sumber pembanding hanya diisi PIC di salinan lokal, tidak disebar.",
    "",
    "Yang perlu dikonfirmasi:",
    "- Laporan BPBD menulis kejadian Rabu 02 September 2026, sedangkan status TD berlaku 3-9 Desember 2026."
    " Kemungkinan maksudnya 02 Desember 2026 (juga hari Rabu). Lembar ini memakai 02/12/2026.",
    "- Pembagian lokasi panggilan ke Distrik Wania/Kel. Kadun Jaya dan Distrik Mimika Baru/Kel. Timika Jaya belum dirinci.",
]


def kepala(ws, judul, ket, lebar_kolom):
    akhir = get_column_letter(max(lebar_kolom, 6))
    ws["A1"] = judul; ws["A1"].font = Font(name=F, bold=True, size=13, color=NAVY)
    ws["A2"] = "Bencana Sosial (Konflik Sosial) Kabupaten Mimika, Provinsi Papua Tengah"
    ws["A2"].font = Font(name=F, size=10, color="404040")
    ws["A3"] = ket; ws["A3"].font = Font(name=F, italic=True, size=9, color="595959")
    for r in (1, 2, 3):
        ws.merge_cells(f"A{r}:{akhir}{r}")
    g = Image(str(LOGO_KRIS)); r = g.width / g.height; g.height = 34; g.width = int(34 * r)
    ws.add_image(g, f"{get_column_letter(max(lebar_kolom, 6) + 1)}1")


def bangun():
    wb = openpyxl.Workbook()
    ws = wb.active; ws.title = "Petunjuk"
    ws["A1"] = "FORMAT PENDATAAN BENCANA SOSIAL KABUPATEN MIMIKA"; ws["A1"].font = Font(name=F, bold=True, size=14, color=NAVY)
    for i, t in enumerate(PETUNJUK, start=3):
        c = ws.cell(i, 1, t); c.font = Font(name=F, size=10, bold=t.endswith(":")); c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 120
    g = Image(str(LOGO_KRIS)); r = g.width / g.height; g.height = 40; g.width = int(40 * r); ws.add_image(g, "B1")

    for nama, judul, ket, kolom, isi, pilihan in LEMBAR:
        ws = wb.create_sheet(nama)
        kepala(ws, judul, ket, len(kolom))
        for j, (k, lebar, catatan) in enumerate(kolom, start=1):
            c = ws.cell(BARIS_KEPALA, j, k)
            c.font = Font(name=F, bold=True, color="FFFFFF", size=10)
            c.fill = PatternFill("solid", fgColor=NAVY)
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = KOTAK
            ws.column_dimensions[get_column_letter(j)].width = lebar
            if catatan:
                ws.cell(BARIS_KEPALA + 1, j, catatan)  # baris petunjuk kolom
            ws.cell(BARIS_KEPALA + 1, j).font = Font(name=F, italic=True, size=8, color="7F7F7F")
            ws.cell(BARIS_KEPALA + 1, j).fill = PatternFill("solid", fgColor=BIRU_MUDA)
            ws.cell(BARIS_KEPALA + 1, j).alignment = Alignment(horizontal="center", wrap_text=True)
        ws.row_dimensions[BARIS_KEPALA].height = 42
        awal = BARIS_KEPALA + 2
        akhir = awal + max(BARIS_KOSONG, len(isi) + 20) - 1
        for r in range(awal, akhir + 1):
            for j in range(1, len(kolom) + 1):
                c = ws.cell(r, j); c.border = KOTAK; c.font = Font(name=F, size=10)
                c.alignment = Alignment(vertical="top", wrap_text=True)
        for i, baris in enumerate(isi):
            r = awal + i
            ada_angka = any(isinstance(v, (int, float)) for v in baris) or nama.startswith(("1 ", "2 ", "3 ", "9 ", "10 "))
            for j, v in enumerate(baris, start=1):
                if v != "":
                    ws.cell(r, j, v)
            if ada_angka:
                for j in range(1, len(kolom) + 1):
                    ws.cell(r, j).fill = PatternFill("solid", fgColor=KUNING)
        # Rumus otomatis
        if nama.startswith("7 "):
            for r in range(awal, akhir + 1):
                ws.cell(r, 8, f'=IF(E{r}="","",E{r}-N(F{r})-N(G{r}))')
        if nama.startswith("11 "):
            for r in range(awal, akhir + 1):
                ws.cell(r, 5, f'=IF(OR(C{r}="",D{r}=""),"",D{r}-C{r})')
        for kol, daftar in pilihan.items():
            dv = DataValidation(type="list", formula1='"' + ",".join(daftar) + '"', allow_blank=True)
            dv.error = "Pilih dari daftar"; dv.showErrorMessage = False
            ws.add_data_validation(dv); dv.add(f"{kol}{awal}:{kol}{akhir}")
        ws.freeze_panes = ws.cell(awal, 1)
        ws.auto_filter.ref = f"A{BARIS_KEPALA}:{get_column_letter(len(kolom))}{akhir}"
        ws.sheet_view.zoomScale = 90
        ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True

    wb.properties.title = "Format Pendataan Bencana Sosial Kabupaten Mimika"
    wb.properties.creator = "BNPB"
    wb.save(KELUAR)
    return KELUAR


if __name__ == "__main__":
    print(bangun())
