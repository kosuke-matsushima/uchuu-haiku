"""海士町シーン用の背景画像を 4 枚生成する。

velocity_vert.h5（SAR 垂直速度）を共通の地として、
シーンごとに異なる overlay を焼き込んだ PNG を出力する。

出力: uchuu-haiku/amacho/assets/bg_scene{1..4}.png
"""
from __future__ import annotations

import os

# rasterio bundled PROJ DB（venv は sar-amacho-vis のもの）
_VENV = "/Users/kosuke/ai/earth-sensing-group/earth-sensing/sar-amacho-vis/.venv"

from pathlib import Path

import h5py
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrow

ROOT = Path("/Users/kosuke/ai/earth-sensing-group/earth-sensing/uchuu-haiku")
OUT = ROOT / "amacho" / "assets"
OUT.mkdir(parents=True, exist_ok=True)

H5 = Path(
    "/Users/kosuke/ai/earth-sensing-group/earth-sensing/"
    "sar-amacho-vis/decomposition/rereferenced/velocity_vert.h5"
)

with h5py.File(H5, "r") as f:
    v = f["velocity"][:]
    attrs = dict(f.attrs)

# m/yr → mm/yr
v_mm = v * 1000.0
# nodata / 完全ゼロは NaN
v_mm = np.where(np.abs(v_mm) < 1e-9, np.nan, v_mm)

# 表示クリップ ±6 mm/yr
VLIM = 6.0

# 紙の色（emaki.html と同系）
PAPER = "#f5f3ec"

# 和紙背景に映える発散カラーマップ（藍-紙-朱）
CMAP = LinearSegmentedColormap.from_list(
    "amacho_div",
    [
        (0.00, "#3a5878"),   # 濃藍
        (0.25, "#6f8aa8"),   # 藍
        (0.45, "#d8d4c5"),   # 紙寄り
        (0.50, PAPER),       # 真ん中＝動かない＝紙に溶ける
        (0.55, "#e6cfc2"),   # 紙寄り（朱側）
        (0.75, "#b87a6a"),   # 朱
        (1.00, "#8a4438"),   # 濃朱
    ],
)

# 共通：figure 基本設定（軸なし、枠なし、紙背景）
def make_base(figsize=(12, 8), dpi=120):
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor(PAPER)
    ax.set_facecolor(PAPER)
    ax.set_axis_off()
    return fig, ax


def imshow_velocity(ax, alpha=0.85):
    return ax.imshow(
        v_mm,
        cmap=CMAP,
        vmin=-VLIM,
        vmax=VLIM,
        alpha=alpha,
        interpolation="bilinear",
    )


# === シーン 1：不動 ===
# 単純な velocity マップ。中央値ゼロが背景色に溶けて、点状のゆらぎだけが残る。
fig, ax = make_base()
imshow_velocity(ax, alpha=0.75)
out1 = OUT / "bg_scene1.png"
fig.savefig(out1, bbox_inches="tight", pad_inches=0, facecolor=PAPER, dpi=120)
plt.close(fig)
print(f"saved {out1}")


# === シーン 2：しかし（地球は廻る）===
# velocity マップを地として、東向きの細い流線を重ねる（自転）
fig, ax = make_base()
imshow_velocity(ax, alpha=0.55)  # 少し抑える
H, W = v_mm.shape
# 緯度線風の東向き streak（8 本）
n_lines = 8
for i in range(n_lines):
    y = (i + 0.5) * H / n_lines
    # 細い水平線、東に向かって fade out
    xs = np.linspace(0, W, 200)
    alphas = np.linspace(0.0, 0.55, 200)
    for j in range(len(xs) - 1):
        ax.plot(
            xs[j:j+2], [y, y],
            color="#1a1a1a",
            alpha=alphas[j] * 0.4,
            linewidth=0.6,
            solid_capstyle="round",
        )
    # 矢頭
    ax.annotate(
        "",
        xy=(W * 0.97, y),
        xytext=(W * 0.93, y),
        arrowprops=dict(arrowstyle="->", color="#1a1a1a", alpha=0.4, lw=0.7),
    )
ax.set_xlim(0, W)
ax.set_ylim(H, 0)
out2 = OUT / "bg_scene2.png"
fig.savefig(out2, bbox_inches="tight", pad_inches=0, facecolor=PAPER, dpi=120)
plt.close(fig)
print(f"saved {out2}")


# === シーン 3：漂流（プレート ESE）===
# velocity マップを地として、ESE 方向の太い矢印 1 本
fig, ax = make_base()
imshow_velocity(ax, alpha=0.5)
H, W = v_mm.shape
# 中央付近から ESE（azimuth 117.6° = 東から南へ 27.6°）
cx, cy = W * 0.30, H * 0.45
# 画像座標：x=East, y=South（画面下が南）
az_rad = np.radians(117.6)  # azimuth from north, clockwise
dx = np.sin(az_rad) * W * 0.55
dy = -np.cos(az_rad) * H * 0.55  # north = -y in image, so cos→-y
# 上の dy 計算は画像座標で「南」が +y のため
# az 117.6° は北東基準 117.6° → 東から南へ少し → +x, +y
dy = np.cos(az_rad) * H * 0.55 * (-1)  # 北を-y、南を+y、ENE→y成分は北寄り、ESE→y成分は南寄り
# やり直し：画像座標で北=上=y小、南=下=y大
# az=0(北) → dx=0, dy=-1
# az=90(東) → dx=+1, dy=0
# az=117.6(ESE) → dx=+sin(117.6), dy=-cos(117.6) = +0.886, +0.463
dx = np.sin(az_rad) * W * 0.55
dy = -np.cos(az_rad) * H * 0.55  # north = -y, south = +y
arrow = FancyArrow(
    cx, cy, dx, dy,
    width=2.5,
    head_width=14,
    head_length=18,
    length_includes_head=True,
    color="#2d6a3a",  # emaki と同じ深緑
    alpha=0.7,
    linewidth=0,
)
ax.add_patch(arrow)
# 並行する細い線でプレート流れ感を補強
for offset in [-30, -15, 15, 30]:
    # 直交方向にオフセット
    perp = np.array([-dy, dx]) / np.linalg.norm([dx, dy])
    ox, oy = cx + perp[0] * offset, cy + perp[1] * offset
    ax.plot(
        [ox, ox + dx], [oy, oy + dy],
        color="#2d6a3a",
        alpha=0.18,
        linewidth=0.6,
    )
ax.set_xlim(0, W)
ax.set_ylim(H, 0)
out3 = OUT / "bg_scene3.png"
fig.savefig(out3, bbox_inches="tight", pad_inches=0, facecolor=PAPER, dpi=120)
plt.close(fig)
print(f"saved {out3}")


# === シーン 4：問い（σ）===
# velocity マップを地として、|v| < σ=2.49 の領域を白い破線等高線で囲む
SIGMA = 2.49
fig, ax = make_base()
imshow_velocity(ax, alpha=0.4)  # 一番抑える
H, W = v_mm.shape
# σ 等高線
v_filled = np.where(np.isfinite(v_mm), v_mm, 0.0)
ax.contour(
    np.abs(v_filled),
    levels=[SIGMA],
    colors=["#1a1a1a"],
    linewidths=0.4,
    alpha=0.3,
    linestyles="dashed",
)
ax.set_xlim(0, W)
ax.set_ylim(H, 0)
out4 = OUT / "bg_scene4.png"
fig.savefig(out4, bbox_inches="tight", pad_inches=0, facecolor=PAPER, dpi=120)
plt.close(fig)
print(f"saved {out4}")

# velocity 統計（参考出力）
valid = v_mm[np.isfinite(v_mm)]
print(f"\nstats: median={np.median(valid):.3f} mean={np.mean(valid):.3f} "
      f"std={np.std(valid):.3f} mm/yr  (n={len(valid)})")


# ============================================================
# タイムラプス：累積変位の時間変化（2024-05 → 2026-04）
# ============================================================
# 累積変位（v7 ascending、demErr 補正済み）
TS = Path(
    "/Users/kosuke/ai/earth-sensing-group/earth-sensing/"
    "sar-amacho-vis/mintpy_v7/timeseries_ramp_demErr.h5"
)
TL_OUT = OUT / "timelapse"
TL_OUT.mkdir(parents=True, exist_ok=True)

with h5py.File(TS, "r") as f:
    dates = [d.decode() for d in f["date"][:]]
    ts = f["timeseries"][:]
print(f"\ntimeseries: {dates[0]} → {dates[-1]}  ({len(dates)} frames)")

# m → mm
ts_mm = ts * 1000.0
ts_mm = np.where(np.abs(ts_mm) < 1e-9, np.nan, ts_mm)

# タイムラプス用クリップ範囲：±5 mm（観測される実値スケール）
TL_VLIM = 5.0

frames_meta = []
for i, d in enumerate(dates):
    fig, ax = make_base(figsize=(10, 7), dpi=110)
    ax.imshow(
        ts_mm[i],
        cmap=CMAP,
        vmin=-TL_VLIM,
        vmax=TL_VLIM,
        alpha=0.85,
        interpolation="nearest",
    )
    out_path = TL_OUT / f"tl_{i:02d}.png"
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0,
                facecolor=PAPER, dpi=110)
    plt.close(fig)
    label = f"{d[:4]}-{d[4:6]}-{d[6:]}"
    frames_meta.append({"file": out_path.name, "date": label})
    print(f"  saved {out_path.name}  {label}")

# JS で読むメタ
import json
with open(TL_OUT / "frames.json", "w") as f:
    json.dump(frames_meta, f, indent=2, ensure_ascii=False)
print(f"meta: {TL_OUT / 'frames.json'}")
