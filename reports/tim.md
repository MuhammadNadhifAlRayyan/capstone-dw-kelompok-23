# Laporan tim — Kelompok 23, Kasus 23: Kerusakan dan kerugian akibat bencana

Status: draf revisi Sprint 1. Setiap angka utama dilengkapi dengan tautan ke baris data, keputusan, metrik, atau query yang dapat diulang. Silver Parquet tidak memiliki nomor baris tetap; untuk angka Silver, query di bawah memberi cara pemeriksaan yang deterministik.

### Ringkasan

Kasus 23 memuat 14 seri BNPB dan 1 seri pembanding WDI ([seluruh 15 seri di katalog](../docs/seri.csv#L2-L16)). Dua seri luas lahan BNPB tersedia pada tingkat nasional, bukan provinsi ([katalog seri, baris 12–13](../docs/seri.csv#L12-L13)). Silver berisi 18.187 baris untuk 15 seri, 40 nilai rincian, dan 39 wilayah. Temuan Sprint 1 mencakup kekosongan pada sebagian sel panel, rincian rumah rusak yang berbeda antarsumber, nilai ekstrem yang tidak otomatis dihapus, serta selisih pada sebagian pemeriksaan agregasi kabupaten/kota dengan provinsi.

### Data, lineage, dan pemeriksaan Silver

Manifest berisi 58 berkas: 39 JSON BNPB, 15 XLSX BNPB, dan 4 JSON WDI ([daftar berkas](../data/raw/MANIFEST.csv#L2-L59)). Metrik ekstraksi mencatat 58 berkas dibaca dan 15.058 baris mentah ([metrics NIM 124450044](../results/124450044/metrics.json#L2-L7); [metrics NIM 124450071](../results/124450071/metrics.json#L2-L13)).

Untuk memeriksa ringkasan Silver dari akar repositori, jalankan query DuckDB berikut pada [data/silver/silver.parquet](../data/silver/silver.parquet):

```sql
SELECT COUNT(*) AS baris_silver,
       COUNT(DISTINCT seri_kode) AS seri,
       COUNT(DISTINCT rincian) AS rincian,
       COUNT(DISTINCT wilayah_kode) AS wilayah
FROM read_parquet('data/silver/silver.parquet');
```

Hasil yang terverifikasi: **18.187 baris, 15 seri, 40 rincian, dan 39 wilayah**. Skema menyimpan `_berkas_raw` dan `_sha256_raw` untuk lineage setiap observasi ([data dictionary—skema dan lineage](../docs/data-dictionary.md#L5-L25)).

#### Penyimpanan Basis Data SQL dan Alasan Pemilihan (Tahap 5)

Data Silver dan Gold dimuat ke basis data DuckDB (`data/gold/gudang.duckdb`, 9,4 MB) secara otomatis melalui `src/gold/muat_sql.py` dengan skema DDL berkunci primer dan batasan integritas ([DDL Silver](../src/gold/silver.sql); [DDL Gold](../src/gold/gold.sql); [laporan basis data](basis-data.md)).

- **Struktur tabel dan baris terverifikasi (hitung ulang SQL vs Parquet dari satu eksekusi `python pipeline.py`)**:
  - `seri`: SQL **15** baris = `docs/seri.csv` **15** baris (selisih **0**).
  - `silver`: SQL **18.187** baris = `data/silver/silver.parquet` **18.187** baris (selisih **0**; PK: `sumber, seri_kode, wilayah_kode, periode, rincian, _berkas_raw`; FK ke `seri`).
  - `gold_panel`: SQL **5.244** baris = `data/gold/panel.parquet` **5.244** baris (selisih **0**; PK: `indikator, wilayah_kode, periode`; CHECK `status_sel`).
  - `gold_nasional`: SQL **28** baris = `data/gold/nasional.parquet` **28** baris (selisih **0**; PK: `seri_kode, rincian, periode`; CHECK `asal`).
  - `rekonsiliasi`: SQL **33** baris = `data/gold/rekonsiliasi.parquet` **33** baris (selisih **0**; PK: `pasangan_id, seri_pembanding, rincian_pembanding, periode`; CHECK `kategori`).
  - `dokumen_mentah`: SQL **43** berkas JSON mentah BNPB disimpan utuh dari `data/raw/`.
- **Penjelasan selisih hitungan Gold yang dilaporkan**:
  - **`baris_gold` (5.244) vs `baris_sql_gold` (5.305) — selisih 61 baris**: Metrik `baris_gold` (`5.244`) hanya menghitung tabel `gold_panel` (`panel.parquet`: `1.688` sel terisi + `3.556` sel kosong berkategori). Sedangkan `baris_sql_gold` (`5.305`) di `src/gold/muat_sql.py` menjumlahkan seluruh 3 tabel Gold di DuckDB: `5.244 (gold_panel) + 28 (gold_nasional) + 33 (rekonsiliasi) = 5.305` baris.
  - **`panel.parquet` (5.244) vs `panel_lebar.parquet` (608)**: `panel_lebar.parquet` (`608` baris × `16` kolom) adalah bentuk pivot lebar dari sel terisi saja (`1.688` nilai disebar ke 12 kolom indikator), sehingga tidak dimuat sebagai tabel SQL terpisah karena datanya sudah tercakup penuh di `gold_panel`.
  - **Penurunan `silver` (18.187) ke sel terisi `gold_panel` (1.688)**: Tabel `silver` terdiri atas `16.676` baris provinsi dan `1.511` baris nasional (`wilayah_kode = 9999`). Dari baris provinsi, aturan satu nilai per sel memilih `1.688` baris deret utama (`terisi`), sedangkan `14.988` baris provinsi lainnya (`silver_tidak_terpilih`) tetap di Silver (`1.688 + 14.988 + 1.511 = 18.187`).
- **Alasan pemilihan DuckDB**: Berkas tunggal tanpa dependensi server (serverless), membaca Parquet secara langsung dengan performa analitis tinggi, dan mendukung penegakan relasi kunci primer (PRIMARY KEY) serta batasan CHECK yang menolak duplikasi data secara ketat (uji coba memasukkan ulang sel panel yang sama menghasilkan penolakan `ConstraintException`).
- **Perbandingan tabel vs dokumen**: Lapis Silver dan Gold disimpan sebagai tabel relasional terstruktur karena kebutuhan analisis selalu per seri × wilayah × periode yang memerlukan validitas kunci dan batasan. Sebaliknya, 43 berkas JSON mentah disimpan sebagai dokumen (`dokumen_mentah`) untuk menjaga bentuk asli sumber data guna kebutuhan audit lineage lapis Bronze.

### Masalah data dan penanganannya

| Masalah | Bukti dan cara membaca angkanya | Penanganan | Keputusan |
|---|---|---|---|
| Bentuk berkas berbeda | XLSX memiliki header bertingkat dan sel wilayah gabungan. Log K-003 mencatat metode pembacaan dan `dampak_baris=0` ([baris K-003](../log-keputusan.csv#L4)). | Header dibaca bertingkat dan identitas wilayah diteruskan ke baris terkait; nilai mentah tidak dikoreksi. | [K-003](../log-keputusan.csv#L4) |
| Grid panel dan sel kosong | Grid memiliki **8.512 baris data**: 14 seri × 16 tahun (2010–2025) × 38 provinsi ([seluruh baris grid](grid-provinsi-tahap-3.csv#L2-L8513); [K-006](../log-keputusan.csv#L7)). Untuk `fasyankes_rusak`, kolom `sel_kosong_grid` bernilai 1 pada 2021 dan 5 pada 2022 ([rekap 2021–2022](kelengkapan-panel-per-tahun.csv#L13-L14); [K-010–K-011](../log-keputusan.csv#L11-L12)). | Tahun tanpa sumber provinsi dibedakan dari nilai kosong; nilai kosong tidak diisi nol. | [K-006](../log-keputusan.csv#L7), [K-010–K-011](../log-keputusan.csv#L11-L12) |
| Provinsi belum terbentuk | Pada grid, filter `status=wilayah_belum_terbentuk` menghasilkan **514 baris**; dari baris itu, **62** memiliki `nilai_sumber_asli` terisi ([baris grid](grid-provinsi-tahap-3.csv#L2-L8513)). | Nilai historis tetap tersedia untuk audit, tetapi nilai analisis provinsi tidak dipakai sebelum wilayah terbentuk. | [K-001](../log-keputusan.csv#L2), [K-007](../log-keputusan.csv#L8) |
| Rincian rumah rusak berbeda | Tabel harmonisasi saat ini berisi **14.392 baris data** ([baris 2–14.393](rincian-rumah-rusak-harmonisasi.csv#L2-L14393)); jumlah itu dihasilkan oleh `build_house_detail()` dan ditulis ke laporan melalui `len(house_detail)` ([fungsi pembentuk](../src/panel_kelengkapan.py#L547), [penulisan laporan](../src/panel_kelengkapan.py#L949)). K-008 masih menyimpan angka lama 14.401; K-049 mencatat koreksinya ([K-008](../log-keputusan.csv#L9), [K-049](../log-keputusan.csv#L50)). | Alias jenis bencana disatukan. Total dibedakan dari tingkat berat/sedang/ringan; rincian yang tidak tersedia tidak dianggap nol. | [kamus rincian](kamus-rincian-rumah-rusak.csv), [K-008](../log-keputusan.csv#L9), [K-049](../log-keputusan.csv#L50) |
| Angka ekstrem dan perubahan tahunan | [Calon-anomali.csv baris 2–202](calon-anomali.csv#L2-L202) berisi **201 calon anomali**. Untuk `rumah_rusak` 2021–2022, [baris 37 uji patahan](uji-patahan-seri.csv#L37) mencatat 33 provinsi berpasangan, 25 turun, median 677 menjadi 530 (turun 21,7%); ambang 50% tidak terpenuhi. Kolom `ambang_patahan_terpenuhi` pada seluruh hasil uji bernilai False ([hasil uji](uji-patahan-seri.csv#L2-L40)). | Tidak ada nilai yang dinyatakan salah hanya karena ekstrem; tidak ada koreksi nilai tanpa bukti sumber. | [K-005](../log-keputusan.csv#L6) |
| Salinan dan revisi antarberkas | [Audit snapshot baris 2–267](audit-snapshot-2024.csv#L2-L267) berisi 266 pasangan 2024; seluruh statusnya “identik; satu nilai dipakai”. K-004 mencatat 228 salinan lintas snapshot tidak dihitung ulang ([baris K-004](../log-keputusan.csv#L5)). | Salinan identik dihitung sekali. Nilai berbeda harus ditelusuri sebelum diputuskan sebagai revisi. | [K-004](../log-keputusan.csv#L5) |
| Agregat kabupaten/kota dan provinsi berbeda | [Audit agregasi baris 2–1.457](uji-agregasi-kabupaten-provinsi.csv#L2-L1457) berisi 1.456 pasangan: 1.294 berstatus `cocok` dan 162 `berbeda` ([baris K-009](../log-keputusan.csv#L10)). | Selisih dipertahankan dan tidak dikoreksi otomatis. | [K-009](../log-keputusan.csv#L10) |
| Metadata satuan, SDG, dan periode | Keputusan K-044–K-047 masing-masing mendokumentasikan satuan luas, satuan WDI, kode SDG kanonik, dan integritas periode ([baris K-044–K-047](../log-keputusan.csv#L45-L48)); kolom `dampak_baris` pada keputusan tersebut bernilai 0. | Satuan dan kode ditetapkan berdasarkan metadata/bukti yang dicatat; periode asli tidak dirata-ratakan ke tahunan di Silver. | [K-044–K-047](../log-keputusan.csv#L45-L48) |

### Integrasi dan rekonsiliasi

Panel Gold memuat 12 indikator provinsi (1.688 sel terisi dan 3.556 sel kosong berkategori; rincian di [panel-gold.md](panel-gold.md) atau `data/gold/panel.parquet`). Tabel nasional Gold menaruh seri utama dan pembanding berdampingan, sedangkan tabel rekonsiliasi berisi **33 baris data** ([rekonsiliasi.md](rekonsiliasi.md) atau [rekonsiliasi.parquet](../data/gold/rekonsiliasi.parquet)). Dari pasangan yang dibandingkan, median selisih relatif mutlaknya adalah **0.0%**.

| Pasangan | Yang dibandingkan | Median selisih relatif | Kategori | Penjelasan sederhana |
|---|---|---|---|---|
| P1 | Rumah rusak banjir: baris INDONESIA vs jumlah 38 provinsi | 0.0% | tidak berselisih (angka sama) | Seharusnya sama karena satu rumah rusak tidak dihitung ganda di dua provinsi (berbeda dengan frekuensi kejadian). |
| P2 | Rumah rusak 2025: tabel per jenis vs rekap nasional (berat + sedang + ringan) | 0.0% | tidak berselisih (angka sama) | Seharusnya sama karena kedua tabel tahun 2025 bersumber dari kompilasi publikasi yang sama. |
| P3 | Penduduk terdampak bencana iklim (WDI `EN.CLC.MDAT.ZS`): konteks | — | definisi berbeda | Konsep dan waktunya berbeda: WDI mengukur persen populasi terdampak (rata-rata 1990–2009), sedangkan BNPB menghitung jumlah unit rumah rusak fisik. |

Seluruh selisih apa adanya tetap ditampilkan tanpa ada yang dihapus atau disamakan paksa. Tahun pembanding yang berada di luar rentang seri utama tidak dimasukkan, namun seluruh periode seri utama tetap muncul meskipun belum ada pasangannya (*tanpa pasangan*). Keputusan teknis pasangan:
- **P1**: Baris INDONESIA dibandingkan langsung dengan jumlah total baris provinsi pada berkas yang sama (`GOLD_AGREGAT`).
- **P2**: Angka rumah rusak kategori berat, sedang, dan ringan pada rekap nasional dijumlahkan terlebih dahulu sebelum dibandingkan dengan tabel per jenis.
- **P3**: Diposisikan sebagai konteks pembanding internasional tanpa perhitungan selisih numerik langsung.

### Validasi dan reproduksibilitas

Validasi skema Silver dan Gold mencatat **24 aturan dievaluasi: 20 aturan keras LOLOS** (termasuk seluruh 7 aturan umum Silver, 3 aturan keras kasus, serta seluruh 10 aturan keras Gold dan rekonsiliasi) dan **4 aturan peringatan** yang memang dipertahankan apa adanya untuk transparansi audit ([`reports/validasi.md`](validasi.md#L5-L30); [`results/124450063/metrics.json`](../results/124450063/metrics.json)).

Pada uji reproduksi penuh dari klon bersih hingga terbentuknya `silver.parquet`, seluruh berkas Gold Parquet, dan `gudang.duckdb`, `python pipeline.py` selesai dalam **43,9 detik** pada mesin Windows (`results/124450071/metrics.json` / [`reports/individu/124450071.md`](individu/124450071.md)) dan **6,8 detik** pada eksekusi lokal macOS ketika data mentah sudah tersedia, dengan hasil 5 berkas Parquet yang identik (`equals() == True`).

**Perintah reproduksi** (sama dengan `README.md`):

```bash
git clone https://github.com/MuhammadNadhifAlRayyan/capstone-dw-kelompok-23.git && cd capstone-dw-kelompok-23
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 23
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```

**Keterbatasan yang tersisa:**
- **Tahap 7 (Skala arsip WDI & benchmark pandas vs DuckDB):** Modul `src/skala/` untuk memproses 142 rilis arsip WDI serta perbandingan empiris kinerja kueri pandas vs DuckDB belum sempat dikerjakan.
- **Cakupan provinsi seri luas lahan:** Seri `luas_sawah_rusak` dan `luas_lahan_kebun_hutan_rusak` hanya tersedia di tingkat nasional (`wilayah_kode = 9999`) pada sumber mentah CKAN BNPB sehingga tidak masuk panel provinsi Gold (`panel.parquet`), melainkan ditempatkan di `gold_nasional.parquet` ([`panel-gold.md`](panel-gold.md)).
- **Penyesuaian inflasi nilai moneter:** Seri `nilai_kerugian` dan `nilai_kerusakan` (rupiah) masih berupa nilai nominal dengan transformasi tambahan `log1p` karena indeks harga dan tahun dasar belum ditetapkan ([`K-104`](../log-keputusan.csv#L55)).

### Pembagian kerja

| NIM | Nama | Komponen | Tugas sampingan | Bagian laporan yang ditulis |
|---|---|---|---|---|
| `124450048` | Nabila Nur Azizah | Transformasi & Panel Gold (Tahap 4) | Koordinator tim & perumusan Sprint Goal | [`reports/panel-gold.md`](panel-gold.md), bagian *Validasi & reproduksibilitas* serta *Pembagian kerja* di `reports/tim.md`, dan `reports/individu/124450048.md` |
| `124450044` | Selma Siti Aisyah | Ekstraksi, Lineage, & Tabel Nasional Gold (Tahap 1 & 6) | Penelusuran lineage `_berkas_raw` / `_sha256_raw` | [`reports/ekstraksi.md`](ekstraksi.md), bagian *Data & lineage* di `reports/tim.md`, dan `reports/individu/124450044.md` |
| `124450091` | Alya Ramadhanti | Profil, Deteksi Anomali, & Pembersihan (Tahap 2–3) | Aturan seleksi observasi Gold (`src/gold/aturan.py`) | [`reports/anomali.md`](anomali.md), bagian *Masalah data & penanganannya* di `reports/tim.md`, dan `reports/individu/124450091.md` |
| `124450071` | Muhammad Nadhif Al Rayyan | Penyimpanan SQL DuckDB (Tahap 5) | Reproduksi klon bersih, `DEMO.md`, & `README.md` | [`reports/basis-data.md`](basis-data.md), bagian *Penyimpanan Basis Data SQL* di `reports/tim.md`, dan `reports/individu/124450071.md` |
| `124450080` | Abigael Limbong | Integrasi & Rekonsiliasi Nasional (Tahap 6) | Audit pasangan & sinkronisasi metrik rekonsiliasi | [`reports/rekonsiliasi.md`](rekonsiliasi.md), bagian *Integrasi & rekonsiliasi* di `reports/tim.md`, dan `reports/individu/124450080.md` |
| `124450063` | Fernando Dimetrius Barus | Validasi Skema & Dokumentasi (Tahap 8) | Pemeliharaan `docs/data-dictionary.md` & `tests/` | [`reports/validasi.md`](validasi.md), bagian *Ringkasan* di `reports/tim.md`, dan `reports/individu/124450063.md` |
