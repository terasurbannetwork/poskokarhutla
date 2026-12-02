/* Pos Komando Digital: konstanta (paket data/kajian-bnpb/pos-komando/, DESAIN-TEKNIS). Enum HARUS sama dengan CHECK di migrations/0194_pos_komando.sql
   (dijaga tests/warga/pos_komando_skema.test.mjs). Murni, tanpa impor. */
/* Katalog jabatan SKPDB (D4). HIPOTESIS sampai pemilik menjawab Q2: teks Perka 3/2016 dan Juklak 10/2023 belum ada di repo (bawaan sementara Q2). */
export const JABATAN = [
  {id: "komandan", label: "Komandan", kelompok: "komando"},
  {id: "humas", label: "Humas", kelompok: "staf_komando"},
  {id: "penghubung", label: "Penghubung", kelompok: "staf_komando"},
  {id: "keselamatan", label: "Keselamatan", kelompok: "staf_komando"},
  {id: "operasi", label: "Operasi", kelompok: "staf_umum"},
  {id: "perencanaan", label: "Perencanaan", kelompok: "staf_umum"},
  {id: "logistik", label: "Logistik", kelompok: "staf_umum"},
  {id: "administrasi_keuangan", label: "Administrasi dan keuangan", kelompok: "staf_umum"},
];
export const JABATAN_ID = JABATAN.map(j => j.id);
export const SEKSI = JABATAN_ID;   // seksi = jabatan yang memikul tugas (GLOSARIUM)
export const HIPOTESIS_JABATAN = true;   // bawaan sementara Q2; layar menampilkan pil "hipotesis" selama true
export const TINGKAT = ["pusat", "provinsi", "kabkota", "lapangan"];
export const FASE_BUKA = ["terverifikasi", "tanggap", "transisi"];   // ALGORITMA 1
export const JENIS_RAPAT = ["pengarahan", "koordinasi", "perencanaan", "evaluasi", "lain"];
export const STATUS_RAPAT = ["terjadwal", "berlangsung", "selesai", "batal"];
export const GESER_RAPAT = {terjadwal: ["berlangsung", "selesai", "batal"], berlangsung: ["selesai", "batal"], selesai: [], batal: []};
export const JENIS_NOTULEN = ["bahasan", "keputusan", "tugas", "koreksi"];
export const STATUS_TUGAS = ["belum", "proses", "selesai"];   // bawaan sementara Q8: tiga status; "lewat tenggat" dihitung
export const STATUS_PERIODE = ["draf", "disahkan", "ditutup"];
export const JENIS_BEKU = ["rop", "notulen", "struktur"];
export const KOLOM_ROP = ["sasaran", "strategi", "keselamatan", "sumber_daya"];
export const JAM = 36e5, HARI = 24 * JAM;
export const PERIODE_JAM = 24, PERIODE_MULAI_WIB = 7;   // bawaan sementara Q6: 24 jam, mulai 07.00 WIB
export const JAM_INGAT_WIB = [7, 15];   // bawaan sementara Q7: 07.00 dan 15.00 WIB
export const MAKS_INGAT_TUGAS = 3;   // bawaan sementara Q7: paling banyak 3 pengingat per tugas
export const BATAS = {laju: 120, lajuJendela: 10 * 60e3, posKejadian: 20, periode: 99, tugas: 500, peserta: 100, notulen: 200, rapat: 200, rop: 1500, hari_tenggat_maks: 365};
export const JENIS_WA = "posko_tenggat";
export const RE_KUNCI_TUGAS = /^komando\|KJ-\d{4}-[0-9A-HJKMNP-TV-Z]{8}\|[0-9a-f]{16}$/;
export const AWALAN_KUNCI = "komando|";
