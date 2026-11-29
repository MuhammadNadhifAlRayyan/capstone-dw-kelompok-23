"""Tahap 4–6 — Gold: panel provinsi x periode x indikator, tabel nasional, rekonsiliasi, dan SQL.

Urutan: daftar pasangan (Sprint 1, reports/pasangan-rekonsiliasi.md) -> panel Gold -> tabel nasional Gold
-> tabel rekonsiliasi -> Silver dan Gold dimuat ke DuckDB.
"""
from src.laporan import ROOT
from src.gold import muat_sql, nasional, nasional_gold, panel, rekonsiliasi
from src.gold.panel import bentuk_panel_gold

GOLD_DIR = ROOT / "data" / "gold"


def jalankan(silver):
    """Bangun dan simpan panel provinsi serta tabel nasional terpilih."""
    if silver is None or (isinstance(silver, dict) and not silver):
        raise ValueError("Gold memerlukan DataFrame Silver yang tidak kosong.")

    GOLD_DIR.mkdir(parents=True, exist_ok=True)
    panel_provinsi, selected_national, selection_counts = bentuk_panel_gold(silver)
    panel_provinsi.to_parquet(GOLD_DIR / "panel_provinsi_bencana.parquet", index=False)
    selected_national.to_parquet(GOLD_DIR / "gold_nasional.parquet", index=False)

    panel_lengkap = panel.jalankan(silver)
    nasional_lengkap = nasional_gold.jalankan(silver)
    rekonsiliasi_lengkap = rekonsiliasi.jalankan(nasional_lengkap)
    laporan_nasional = nasional.jalankan(silver)

    integrasi = {
        "panel": panel_lengkap,
        "nasional": nasional_lengkap,
        "rekonsiliasi": rekonsiliasi_lengkap,
        "nasional_silver": laporan_nasional["nasional"],
        "pasangan": laporan_nasional["pasangan"],
    }
    integrasi["panel_provinsi"] = panel_provinsi
    integrasi["nasional_terpilih"] = selected_national
    integrasi["baris_sql"] = muat_sql.jalankan(silver, integrasi)
    integrasi["gold_selection_counts"] = selection_counts
    return integrasi
