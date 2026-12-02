/* Alun-alun Terpadu: semua ambang paket di satu tempat (data/kajian-bnpb/alun-terpadu/ALGORITMA.md). Kembaran Python: kepala scripts/siklus/alun_rekap.py
   (uji P-7 memastikan keduanya sama). Murni: tanpa D1, tanpa impor. */
export const JAM = 36e5, HARI = 24 * JAM;
export const ALASAN_TUTUP = ["bantuan_tiba", "instansi_lain", "tidak_ditemukan", "ganda", "lainnya"];   // alasan baku menutup kebutuhan (CHECK alun_riwayat.alasan; 'belum_selesai' hanya dari pelapor)
export const ALASAN_TANDA = ["bukan_kebutuhan", "ganda", "luar_wilayah", "lainnya"];                    // CHECK alun_tanda.alasan
export const JENIS_UBAH_STATUS = ["pemprov", "pemkab", "pemkot"];                                       // Q8: TNI dan Polri menjawab, tidak mengubah status
export const BUKA_LAGI_HARI = 14;                    // pelapor membuka lagi kebutuhan yang ditutup (D10)
export const TANDA_PER_AKUN_HARI = 30;               // ALGORITMA 7
export const KABAR_PER_KAB_JAM = 3, KABAR_PER_AKUN_JAM = 20;   // ALGORITMA 8
export const BALAS_LEMBAGA_JAM = 30, STATUS_JAM = 60;          // batas laju per akun instansi (usulan agent)
export const LAMA_TAK_TERJAWAB_JAM = 24;             // Q4 bawaan
export const REKAP_HARI = 90, REKAP_PEKAN = 7, MIN_MEDIAN = 5, MIN_PECAHAN = 5, REKAP_LAMA_JAM = 36;   // ALGORITMA 9 dan 10
export const MAKS_CATATAN = 280;
/* sebutan resmi yang tidak boleh dipakai nama tampil bebas (D6, KEAMANAN-PRIVASI 2): tambahan atas daftar lama di alun.js */
export const NAMA_RESMI_TAMBAHAN = /dinsos|damkar|pemadam|satpol|kodim|kodam|korem|polres|polda|polsek|polri|kepolisian|dinas|\bsar\b|\bpmi\b|kemensos|kementerian|\bbmkg\b|\bpvmbg\b|pemkab|pemkot|pemprov|\bpusdalops\b|\bkoramil\b/i;
export const BATAS_KAB = 4;   // panjang kode kabupaten
/* transisi status bantuan yang sah (ALGORITMA 6); siapa yang boleh tiap transisi dijaga rutenya */
export const TRANSISI = {terbuka: ["ditangani", "selesai"], ditangani: ["selesai", "terbuka"], selesai: ["terbuka"]};
export const transisiSah = (dari, ke) => !!TRANSISI[dari]?.includes(ke);
