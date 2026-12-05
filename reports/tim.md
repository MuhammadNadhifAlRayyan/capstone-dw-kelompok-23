# Laporan tim — Kelompok 23, Kasus 23: Kerusakan dan kerugian akibat bencana

Status: laporan akhir Sprint 3 (final). Setiap angka utama dilengkapi dengan tautan ke baris data, keputusan, metrik, atau query yang dapat diulang. Silver Parquet tidak memiliki nomor baris tetap; untuk angka Silver, query di bawah memberi cara pemeriksaan yang deterministik.

### Ringkasan

Kasus 23 memuat 14 seri utama BNPB dan 1 seri pembanding WDI ([seluruh 15 seri di katalog](../docs/seri.csv#L2-L16)), dengan dua seri luas lahan BNPB (`luas_sawah_rusak`, `luas_lahan_kebun_hutan_rusak`) tersedia pada tingkat nasional, bukan provinsi ([katalog seri, baris 12–13](../docs/seri.csv#L12-L13)). Silver berisi **18.187 baris** untuk 15 seri, 40 nilai rincian, dan 39 wilayah, yang kemudian dibentuk menjadi panel Gold **5.244 baris** (12 indikator provinsi: `1.688` terisi dan `3.556` kosong berkategori) serta dimuat ke DuckDB (**5.305 baris** total lapis Gold). Temuan utama kualitas data menunjukkan tingginya sel kosong struktural akibat tahun tanpa terbitan provinsi maupun pemekaran wilayah (sehingga tidak diinterpolasi), variasi rincian rumah rusak antarsumber, nilai ekstrem yang tidak dihapus otomatis, serta selisih pada sebagian agregasi kabupaten/kota terhadap provinsi, sementara rekonsiliasi nasional P1–P2 mencatat median selisih relatif `0,0%`.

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

| Masalah | Bukti dan jumlah baris terdampak | Keputusan & penanganan | Alternatif yang ditolak | ID Log |
|---|---|---|---|---|
| Bentuk berkas berbeda (format) | XLSX memiliki header bertingkat dan sel wilayah gabungan (`dampak_baris = 0` pada nilai mentah). | Header dibaca bertingkat dan identitas wilayah diteruskan ke baris terkait; nilai mentah tidak dikoreksi. | Membiarkan sel bernilai `None` atau hanya mengambil baris pertama header. | [K-003](../log-keputusan.csv#L4) |
| Grid panel dan sel kosong (missing) | Grid Sprint 1 berisi **8.512 baris** ([grid-provinsi-tahap-3.csv](grid-provinsi-tahap-3.csv#L2-L8513)); pada panel Gold akhir tercatat **3.556 sel kosong** berkategori (`3.158` `tidak_diterbitkan`, `398` `belum_ada`). | Tahun tanpa sumber provinsi dibedakan dari nilai kosong; nilai kosong tidak diisi nol atau diinterpolasi. | Menghilangkan sel kosong dan menganggap tahun tanpa publikasi atau angka kosong sebagai nol. | [K-006](../log-keputusan.csv#L7), [K-010–K-011](../log-keputusan.csv#L11-L12) |
| Provinsi belum terbentuk (wilayah) | Pada grid, `status=wilayah_belum_terbentuk` berjumlah **514 baris** (**62** memiliki `nilai_sumber_asli`); pada panel Gold menjadi **398 sel** `belum_ada`. | Kode wilayah dipetakan ke 38 provinsi 2025 + `9999` Indonesia; nilai analisis provinsi dikosongkan sebelum wilayah resmi terbentuk. | Menggabungkan provinsi baru ke wilayah sebelum pemekaran dengan bobot penduduk atau memakai nilai retrospektif. | [K-001](../log-keputusan.csv#L2), [K-007](../log-keputusan.csv#L8) |
| Rincian rumah rusak berbeda | Tabel harmonisasi berisi **14.392 baris data** ([rincian-rumah-rusak-harmonisasi.csv](rincian-rumah-rusak-harmonisasi.csv#L2-L14393)); K-008 mencatat 14.401 dan dikoreksi pada K-049. | Alias jenis bencana disatukan. Total dibedakan dari tingkat berat/sedang/ringan; rincian yang tidak tersedia tidak dianggap nol. | Menganggap ketiadaan rincian sebagai nol atau menyamakan total dengan satu tingkat kerusakan. | [K-008](../log-keputusan.csv#L9), [K-049](../log-keputusan.csv#L50) |
| Angka ekstrem dan patahan seri (outlier) | [Calon-anomali.csv](calon-anomali.csv#L2-L202) berisi **201 calon anomali** (`158` sel Gold ditandai); seluruh hasil [uji patahan](uji-patahan-seri.csv#L2-L40) bernilai `ambang_patahan_terpenuhi = False` (`dampak_baris = 0`). | Tidak ada nilai yang dinyatakan salah hanya karena ekstrem; penanda diteruskan ke kolom `penanda` Gold tanpa mengubah nilai asli. | Menghapus atau menghaluskan semua nilai di luar pagar IQR atau menganggap lonjakan satu seri sebagai patahan tanpa bukti serentak. | [K-005](../log-keputusan.csv#L6), [K-105](../log-keputusan.csv#L56) |
| Salinan dan seleksi snapshot (duplikat) | [Audit snapshot 2024](audit-snapshot-2024.csv#L2-L267) mencatat **266 pasangan** (`228` salinan lintas snapshot di K-004); seleksi Gold menyaring **9.229 baris** snapshot/berkas duplikat (K-101) dan **729 baris** rincian jenis (K-102). | Salinan identik dihitung sekali; pada Gold dipilih snapshot terbaru (`URUTAN_BERKAS`), sedangkan rincian jenis dijumlahkan hanya bila baris total tidak tersedia. | Menjumlahkan semua snapshot, memilih angka terbesar, atau menghapus revisi tanpa aturan. | [K-004](../log-keputusan.csv#L5), [K-101–K-102](../log-keputusan.csv#L52-L53) |
| Agregat kabupaten/kota dan provinsi berbeda | [Audit agregasi](uji-agregasi-kabupaten-provinsi.csv#L2-L1457) berisi **1.456 pasangan**: `1.294` `cocok` dan **162 `berbeda`**. | Selisih dipertahankan apa adanya dan tidak dikoreksi otomatis. | Mengganti total provinsi dengan jumlah kabupaten/kota atau memaksa angka agar sama. | [K-009](../log-keputusan.csv#L10) |
| Metadata satuan, SDG, periode, dan skala rupiah | Keputusan K-044–K-047 (`dampak_baris = 0`), K-103 (periode tahunan di panel), dan K-104 (nilai rupiah nominal + `log1p`). | Satuan luas ditetapkan `hektar`, WDI `persen`, kode SDG baku, periode sub-tahunan tidak dirata-ratakan ke tahunan, serta kerugian & kerusakan dipisahkan. | Membiarkan satuan kosong/`tidak_ada`, merata-ratakan sub-tahunan ke tahunan, atau menjumlahkan kerugian & kerusakan. | [K-044–K-047](../log-keputusan.csv#L45-L48), [K-103–K-104](../log-keputusan.csv#L54-L55) |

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
