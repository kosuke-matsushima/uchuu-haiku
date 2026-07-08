"""amacho の Fact ブロック直下に置く図を生成する。

- Scene 1: 速度場マップ（中ノ島、垂直成分、±5 mm/yr の発散カラー）
- Scene 4: 速度値ヒストグラム（±σ ラインつき）
- Scene 2, 3: 純 SVG で別途生成（このスクリプトでは扱わない）

データ元: sar-amacho-vis/decomposition/rereferenced/velocity_vert.h5
出力先 : amacho/assets/figs/
"""
from __future__ import annotations

from pathlib import Path

import h5py
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

ROOT = Path("/Users/kosuke/ai/earth-sensing-group/earth-sensing/uchuu-haiku")
SAR = Path("/Users/kosuke/ai/earth-sensing-group/earth-sensing/sar-amacho-vis")
OUT = ROOT / "amacho/assets/figs"
OUT.mkdir(parents=True, exist_ok=True)

# 視覚パレット（amacho/index.html と一致）
BG = "#fbf9f3"
INK = "#1a1a1a"
INK_SOFT = "#555555"
INK_FAINT = "#999999"
ACCENT = "#2d6a3a"
LINE = "#c9c2b3"
SIGMA = 1.30  # velocity_vert.h5 の std と一致（mm/yr）

mpl.rcParams.update({
    "font.family": ["Hiragino Mincho ProN", "Yu Mincho", "Noto Serif JP", "DejaVu Serif", "serif"],
    "font.size": 9,
    "axes.edgecolor": INK_SOFT,
    "axes.labelcolor": INK_SOFT,
    "xtick.color": INK_SOFT,
    "ytick.color": INK_SOFT,
    "savefig.transparent": True,
})

# 速度データ読み込み（U 成分、単位 m/yr → mm/yr）
with h5py.File(SAR / "decomposition/rereferenced/velocity_vert.h5", "r") as f:
    vert_m = f["velocity"][:].astype("float32")
vert_mm = vert_m * 1000.0  # m/yr → mm/yr
finite = np.isfinite(vert_mm)
v_clean = vert_mm[finite]
print(
    f"vert mm/yr — n={v_clean.size}, "
    f"median={np.median(v_clean):.3f}, std={v_clean.std():.3f}, "
    f"p1={np.percentile(v_clean,1):.2f}, p99={np.percentile(v_clean,99):.2f}"
)

# ----------------------------------------------------------------
# Scene 1: 速度場マップ（中ノ島、ほぼ全体ニュートラル）
# ----------------------------------------------------------------
# 配色：±5 mm/yr の発散カラー、ニュートラルは紙色寄りに
diverge = LinearSegmentedColormap.from_list(
    "amacho_diverge",
    ["#5a7fa8", "#cfd5db", BG, "#dcc8b8", "#a85a4f"],
    N=256,
)
fig, ax = plt.subplots(figsize=(4.2, 4.0), dpi=140)
fig.patch.set_alpha(0.0)
ax.set_facecolor("none")

masked = np.where(finite, vert_mm, np.nan)
norm = TwoSlopeNorm(vmin=-5.0, vcenter=0.0, vmax=5.0)
im = ax.imshow(masked, cmap=diverge, norm=norm, interpolation="bilinear")
ax.set_xticks([])
ax.set_yticks([])
for s in ax.spines.values():
    s.set_visible(False)

# 軽いカラーバー（極小、図の下に）
cax = fig.add_axes([0.20, 0.07, 0.60, 0.025])
cb = plt.colorbar(im, cax=cax, orientation="horizontal", ticks=[-5, 0, 5])
cb.outline.set_visible(False)
cb.ax.tick_params(length=0, labelsize=8, colors=INK_SOFT)
cb.ax.set_xticklabels(["−5", "0", "+5"])
cb.ax.set_xlabel("mm／年", fontsize=8, color=INK_SOFT, labelpad=2)

ax.set_position([0.04, 0.16, 0.92, 0.80])
fig.savefig(OUT / "fig_scene1_velocity.svg", bbox_inches="tight", pad_inches=0.05, transparent=True)
fig.savefig(OUT / "fig_scene1_velocity.png", bbox_inches="tight", pad_inches=0.05, transparent=True, dpi=180)
plt.close(fig)
print(f"  wrote {OUT / 'fig_scene1_velocity.svg'}")

# ----------------------------------------------------------------
# Scene 4: 速度ヒストグラム + ±σ
# ----------------------------------------------------------------
fig, ax = plt.subplots(figsize=(4.2, 1.7), dpi=140)
fig.patch.set_alpha(0.0)
ax.set_facecolor("none")

# 表示レンジ ±10 mm/yr に絞り、外側はクリップして注釈
clip = (v_clean > -10) & (v_clean < 10)
ax.hist(v_clean[clip], bins=80, range=(-10, 10), color=INK, alpha=0.85, edgecolor="none")

ymax = ax.get_ylim()[1]
# 0 と ±σ を緑線で
ax.axvline(0, color=ACCENT, linewidth=1.0, alpha=0.7)
ax.axvline(-SIGMA, color=ACCENT, linewidth=0.9, linestyle=(0, (3, 3)), alpha=0.85)
ax.axvline(+SIGMA, color=ACCENT, linewidth=0.9, linestyle=(0, (3, 3)), alpha=0.85)

ax.text(SIGMA + 0.2, ymax * 0.92, f"+{SIGMA:.2f}", color=ACCENT, fontsize=8, ha="left", va="top")
ax.text(-SIGMA - 0.2, ymax * 0.92, f"−{SIGMA:.2f}", color=ACCENT, fontsize=8, ha="right", va="top")

ax.set_xlim(-10, 10)
ax.set_xticks([-10, -5, 0, 5, 10])
ax.set_xticklabels(["−10", "−5", "0", "+5", "+10"])
ax.set_xlabel("mm／年", fontsize=9, color=INK_SOFT, labelpad=4)
ax.set_yticks([])
for spine in ("top", "right", "left"):
    ax.spines[spine].set_visible(False)
ax.spines["bottom"].set_color(INK_SOFT)
ax.tick_params(axis="x", length=3, labelsize=8)

fig.savefig(OUT / "fig_scene4_histogram.svg", bbox_inches="tight", pad_inches=0.1, transparent=True)
fig.savefig(OUT / "fig_scene4_histogram.png", bbox_inches="tight", pad_inches=0.1, transparent=True, dpi=180)
plt.close(fig)
print(f"  wrote {OUT / 'fig_scene4_histogram.svg'}")
