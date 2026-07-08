import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
ALPHA_CSV  = os.path.join(OUTPUT_DIR, "alpha_experiment_results.csv")
EVAL_CSV   = os.path.join(OUTPUT_DIR, "evaluasi_metrik_sistem.csv")

ALPHA_COLORS = {
    0.0: "#e74c3c",
    0.2: "#e67e22",
    0.4: "#f1c40f",
    0.6: "#2ecc71",
    0.8: "#3498db",
    1.0: "#9b59b6",
}

# =============================================================================
# GRAFIK A  --  1 grafik, 4 metrik sekaligus, grouped bar per alpha
# =============================================================================

def plot_A_single(df):
    """
    Satu grafik tunggal: grouped bar chart.
    X-axis  = nilai alpha (6 kelompok)
    Bar     = 4 warna berbeda untuk Precision@10, Recall@10, NDCG@10, ILD@10
    Tujuan  : melihat semua 4 metrik sekaligus untuk setiap nilai alpha.
    """
    alphas = df["alpha"].values
    n      = len(alphas)
    x      = np.arange(n)

    metrics = ["Precision@10", "Recall@10", "NDCG@10", "ILD@10"]
    labels  = ["Precision@10 (Akurasi)", "Recall@10 (Jangkauan)",
               "NDCG@10 (Kualitas Ranking)", "ILD@10 (Keragaman)"]
    colors  = ["#3498db", "#e74c3c", "#2ecc71", "#9b59b6"]

    n_metrics = len(metrics)
    total_w   = 0.75                       # total lebar 1 kelompok bar
    w         = total_w / n_metrics        # lebar tiap bar
    offsets   = np.linspace(-(total_w/2) + w/2,
                             (total_w/2) - w/2,
                             n_metrics)

    fig, ax = plt.subplots(figsize=(15, 7))
    fig.patch.set_facecolor("#f8f9fa")
    ax.set_facecolor("#fdfdfd")

    all_bars = []
    for i, (metric, label, color, offset) in enumerate(
            zip(metrics, labels, colors, offsets)):
        vals = df[metric].values if metric in df.columns else np.zeros(n)
        bars = ax.bar(x + offset, vals, w,
                      label=label, color=color,
                      alpha=0.88, edgecolor="white", linewidth=0.8)
        all_bars.append(bars)

        # Angka di atas bar
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2.,
                    h + 0.005,
                    f"{h:.3f}",
                    ha="center", va="bottom",
                    fontsize=7, fontweight="bold", color="#2c3e50",
                    rotation=90)

    # ---- Tandai kelompok alpha=0.8 (border emas di semua bar-nya) ----
    idx_08 = list(alphas).index(0.8) if 0.8 in list(alphas) else None
    if idx_08 is not None:
        for bar_group in all_bars:
            bar_group[idx_08].set_edgecolor("#f39c12")
            bar_group[idx_08].set_linewidth(2.2)
        # Shading latar belakang untuk kelompok alpha=0.8
        ax.axvspan(idx_08 - total_w/2 - 0.04,
                   idx_08 + total_w/2 + 0.04,
                   color="#fff3cd", alpha=0.45, zorder=0)
        ax.text(idx_08, ax.get_ylim()[1] if ax.get_ylim()[1] > 0 else 1.0,
                "", ha="center")   # placeholder agar ylim sudah set

    # ---- Sumbu & label ----
    xtick_labels = []
    for a in alphas:
        if a == 0.0:
            xtick_labels.append(f"α = {a}\n(CBF Murni)")
        elif a == 1.0:
            xtick_labels.append(f"α = {a}\n(CF Murni)")
        elif a == 0.8:
            xtick_labels.append(f"α = {a}\n[Dipilih ★]")
        else:
            xtick_labels.append(f"α = {a}")

    ax.set_xticks(x)
    ax.set_xticklabels(xtick_labels, fontsize=10, fontweight="bold")
    ax.set_ylabel("Nilai Metrik", fontsize=12)
    ax.set_xlabel("Nilai Alpha  ←  dominan CBF  |  dominan CF  →", fontsize=11)

    ax.set_title(
        "Grafik A: Pengaruh Parameter Alpha (α) terhadap 4 Metrik Evaluasi\n"
        "Hybrid Recommendation System  —  Precision, Recall, NDCG, ILD  (@10)",
        fontweight="bold", fontsize=14, pad=15, color="#2c3e50"
    )

    ax.legend(fontsize=10, loc="upper left",
              framealpha=0.9, edgecolor="#ccc")

    ax.grid(True, axis="y", alpha=0.25, linestyle="--")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylim(bottom=0)

    # Annotasi kelompok yang dipilih
    if idx_08 is not None:
        ymax = max(df[m].max() for m in metrics if m in df.columns)
        ax.annotate("Alpha Terpilih\n(α = 0.8)",
                    xy=(idx_08, ymax * 0.88),
                    xytext=(idx_08 + 1.0, ymax * 0.80),
                    fontsize=9, color="#d35400", fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color="#d35400", lw=1.5))

    # Catatan kaki
    fig.text(0.5, 0.01,
             "Catatan: ILD (Intra-List Diversity) memiliki skala lebih besar (0–1) dibanding metrik lain. "
             "Semakin besar alpha → bobot CF lebih dominan dalam Hybrid Score.",
             ha="center", fontsize=8.5, color="#777", style="italic")

    plt.tight_layout(rect=[0, 0.03, 1, 1])
    out = os.path.join(OUTPUT_DIR, "grafik_A_alpha_combined.png")
    plt.savefig(out, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close()
    print(f"  [OK] {out}")
    return out


# =============================================================================
# GRAFIK B1  --  ACO vs Hybrid
# =============================================================================

def plot_B1_aco_vs_hybrid(df_eval):
    hybrid_row = df_eval[df_eval["Model"] == "Weighted Hybrid"].iloc[0]
    aco_row    = df_eval[df_eval["Model"] == "Hybrid + ACO Re-ranking"].iloc[0]

    metrics       = ["Precision@10", "Recall@10", "NDCG@10", "ILD@10"]
    metric_labels = ["Precision@10\n(Akurasi)", "Recall@10\n(Jangkauan)",
                     "NDCG@10\n(Kualitas Ranking)", "ILD@10\n(Keragaman/Diversity)"]

    hybrid_vals = [hybrid_row[m] for m in metrics]
    aco_vals    = [aco_row[m]    for m in metrics]

    x     = np.arange(len(metrics))
    width = 0.35

    fig, ax = plt.subplots(figsize=(13, 8))
    fig.patch.set_facecolor("#f8f9fa")
    ax.set_facecolor("#fdfdfd")

    # ---- Warna & bar ----
    COLOR_H = "#5d6d7e"   # abu biru gelap untuk Hybrid
    COLOR_A = "#c0392b"   # merah untuk ACO

    bars_h = ax.bar(x - width/2, hybrid_vals, width,
                    label="Weighted Hybrid (sebelum ACO)",
                    color=COLOR_H, alpha=0.85, edgecolor="white", linewidth=1.0,
                    zorder=3)
    bars_a = ax.bar(x + width/2, aco_vals, width,
                    label="Hybrid + ACO Re-ranking (sesudah ACO)",
                    color=COLOR_A, alpha=0.85, edgecolor="white", linewidth=1.0,
                    zorder=3)

    # ---- Nilai di dalam bar (putih, rata tengah vertikal) ----
    for bar, val in zip(list(bars_h) + list(bars_a),
                        hybrid_vals + aco_vals):
        h = bar.get_height()
        # Hanya tampil jika bar cukup tinggi untuk dibaca
        if h > 0.015:
            ax.text(bar.get_x() + bar.get_width() / 2.,
                    h / 2,
                    f"{val:.4f}",
                    ha="center", va="center",
                    fontsize=9, fontweight="bold", color="white",
                    zorder=4)
        else:
            ax.text(bar.get_x() + bar.get_width() / 2.,
                    h + 0.004,
                    f"{val:.4f}",
                    ha="center", va="bottom",
                    fontsize=8.5, fontweight="bold", color="#333",
                    zorder=4)

    # ---- Badge delta DI ATAS pasangan bar ----
    ymax_all = max(max(hybrid_vals), max(aco_vals))
    for i, (hv, av) in enumerate(zip(hybrid_vals, aco_vals)):
        diff    = av - hv
        sign    = "+" if diff >= 0 else ""
        bg_col  = "#d5f5e3" if diff >= 0 else "#fdecea"
        txt_col = "#1e8449" if diff >= 0 else "#a93226"
        arrow   = "▲" if diff >= 0 else "▼"
        # Posisi: sedikit di atas bar yang lebih tinggi
        y_badge = max(hv, av) + ymax_all * 0.04
        ax.text(x[i], y_badge,
                f"{arrow} {sign}{diff:.4f}",
                ha="center", va="bottom",
                fontsize=10.5, fontweight="bold", color=txt_col,
                bbox=dict(boxstyle="round,pad=0.35", facecolor=bg_col,
                          edgecolor=txt_col, linewidth=1.3),
                zorder=5)

    # ---- Garis pemisah antar metrik ----
    for xi in x[:-1]:
        ax.axvline(x=xi + 0.5, color="#e0e0e0", linewidth=1.0,
                   linestyle="-", zorder=1)

    # ---- Sumbu & style ----
    ax.set_xticks(x)
    ax.set_xticklabels(metric_labels, fontsize=11, fontweight="bold")
    ax.set_ylabel("Nilai Metrik", fontsize=12)
    ax.set_xlabel("Metrik Evaluasi", fontsize=11)
    ax.set_ylim(0, ymax_all * 1.28)   # ruang untuk badge di atas
    ax.yaxis.set_tick_params(labelsize=10)
    ax.grid(True, axis="y", alpha=0.25, linestyle="--", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_linewidth(0.5)

    ax.set_title(
        "Grafik B: Perbandingan Weighted Hybrid vs Hybrid + ACO Re-ranking\n"
        "Evaluasi Efektivitas ACO dalam Meningkatkan Kualitas Rekomendasi (@10)",
        fontweight="bold", fontsize=13, pad=16, color="#2c3e50")

    ax.legend(fontsize=10.5, loc="upper left",
              framealpha=0.95, edgecolor="#ccc",
              handlelength=1.5, handleheight=1.2)

    # ---- Catatan trade-off di bagian bawah figure ----
    fig.text(0.5, 0.01,
             "▲ = meningkat setelah ACO Re-ranking   |   ▼ = menurun setelah ACO Re-ranking\n"
             "Trade-off: ACO meningkatkan Diversity (ILD) dengan sedikit menurunkan Precision, Recall, dan NDCG.\n"
             "Parameter ACO: num_ants=5, iterations=5 — dirancang efisien untuk sistem rekomendasi real-time.",
             ha="center", va="bottom", fontsize=9, color="#555", style="italic",
             linespacing=1.6)

    plt.tight_layout(rect=[0, 0.07, 1, 1])
    out = os.path.join(OUTPUT_DIR, "grafik_B1_aco_vs_hybrid.png")
    plt.savefig(out, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close()
    print(f"  [OK] {out}")
    return out


# =============================================================================
# HAPUS GRAFIK LAMA
# =============================================================================

def hapus_grafik_lama():
    old_files = [
        "grafik_1_perbandingan_metode.png",
        "grafik_2_efektivitas_aco.png",
        "grafik_alpha_experiment.png",
        "grafik_alpha_ndcg_ild.png",
        "grafik_alpha_precision_recall.png",
        "grafik_alpha_radar.png",
        "grafik_A1_alpha_precision_recall.png",
        "grafik_A2_alpha_ndcg.png",
        "grafik_A3_alpha_ild.png",
        "grafik_A4_alpha_radar.png",
        "grafik_A_alpha_combined.png",
    ]
    removed = []
    for fname in set(old_files):
        fpath = os.path.join(OUTPUT_DIR, fname)
        if os.path.exists(fpath):
            os.remove(fpath)
            removed.append(fname)
    if removed:
        print(f"  Dihapus ({len(removed)} file):")
        for r in removed:
            print(f"    - {r}")
    else:
        print("  Tidak ada grafik lama.")


# =============================================================================
# MAIN
# =============================================================================

def main():
    print("=" * 65)
    print("  GENERATE GRAFIK FINAL SKRIPSI")
    print("=" * 65)

    if not os.path.exists(ALPHA_CSV):
        print(f"[ERROR] Tidak ditemukan: {ALPHA_CSV}")
        sys.exit(1)
    if not os.path.exists(EVAL_CSV):
        print(f"[ERROR] Tidak ditemukan: {EVAL_CSV}")
        sys.exit(1)

    df_alpha = pd.read_csv(ALPHA_CSV)
    df_eval  = pd.read_csv(EVAL_CSV)

    print(f"\n  Data Alpha : {len(df_alpha)} baris, alpha = {df_alpha['alpha'].tolist()}")
    print(f"  Data Eval  : {len(df_eval)} baris")

    print("\n[1/3] Menghapus grafik lama...")
    hapus_grafik_lama()

    print("\n[2/3] Membuat Grafik A -- 4 metrik dalam 1 grafik tunggal...")
    plot_A_single(df_alpha)

    print("\n[3/3] Membuat Grafik B -- ACO vs Hybrid...")
    plot_B1_aco_vs_hybrid(df_eval)

    print("\n" + "=" * 65)
    print("  SELESAI -- Output di folder output/:")
    print("    grafik_A_alpha_combined.png   (4 metrik dalam 1 grafik)")
    print("    grafik_B1_aco_vs_hybrid.png   (Hybrid vs Hybrid+ACO)")
    print("=" * 65)

if __name__ == "__main__":
    main()
