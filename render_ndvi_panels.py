"""NDVI 年次パネル PNG を生成する。

palmco/data/sentinel2/raster/ から年別の indices.tif (band 1=NDVI) を読み、
連句生成用のビジュアル PNG を 1 年 1 枚出力する。

出力: uchuu-haiku/panels/ndvi_<year>_<mmdd>.png
"""
from __future__ import annotations

import os

# rasterio bundled PROJ DB
_PROJ = "/Users/kosuke/ai/spacetech/palmco/.venv/lib/python3.14/site-packages/rasterio/proj_data"
os.environ["PROJ_LIB"] = _PROJ
os.environ["PROJ_DATA"] = _PROJ

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import rasterio

ROOT = Path("/Users/kosuke/ai/earth-sensing-group/earth-sensing/uchuu-haiku")
OUT = ROOT / "panels"
OUT.mkdir(parents=True, exist_ok=True)

RASTER_DIR = Path("/Users/kosuke/ai/spacetech/palmco/data/sentinel2/raster")

# 年ごとに 1 枚（雲少な目を選定）
SELECTED = [
    ("2019", "0901", "s2_2019_0901_cloud3.3_indices.tif", 3.3),
    ("2020", "0413", "s2_2020_0413_cloud4.3_indices.tif", 4.3),
    ("2021", "0617", "s2_2021_0617_cloud1.7_indices.tif", 1.7),
    ("2022", "0513", "s2_2022_0513_cloud6.6_indices.tif", 6.6),
    ("2023", "0413", "s2_2023_0413_cloud2.9_indices.tif", 2.9),
    ("2024", "0711", "s2_2024_0711_cloud12.1_indices.tif", 12.1),
    ("2025", "0716", "s2_2025_0716_cloud6.8_indices.tif", 6.8),
]

stats = []

for year, mmdd, fname, cloud in SELECTED:
    path = RASTER_DIR / fname
    with rasterio.open(path) as ds:
        arr = ds.read(1, masked=True)
        ndvi = arr.filled(np.nan).astype("float32")
        # NDVI 物理範囲外（背景・処理エラー）も除外
        ndvi[(ndvi < -1) | (ndvi > 1)] = np.nan

    valid = ndvi[np.isfinite(ndvi)]
    median = float(np.nanmedian(valid)) if valid.size else float("nan")
    p10 = float(np.nanpercentile(valid, 10)) if valid.size else float("nan")
    p90 = float(np.nanpercentile(valid, 90)) if valid.size else float("nan")

    fig, ax = plt.subplots(figsize=(8, 8), dpi=120)
    im = ax.imshow(ndvi, vmin=0.2, vmax=0.95, cmap="YlGn")
    ax.set_axis_off()
    season = {
        "01": "初春", "02": "晩冬", "03": "春", "04": "春",
        "05": "初夏", "06": "夏", "07": "盛夏", "08": "晩夏",
        "09": "初秋", "10": "秋", "11": "晩秋", "12": "冬",
    }[mmdd[:2]]
    title = f"{year}-{mmdd[:2]}-{mmdd[2:]}  Sei Galuh, Riau (Sumatra)\nNDVI median={median:.3f}  p10={p10:.3f}  p90={p90:.3f}  cloud={cloud}%"
    ax.set_title(title, fontsize=11)
    cbar = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cbar.set_label("NDVI")
    out_path = OUT / f"ndvi_{year}_{mmdd}.png"
    fig.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    stats.append({
        "year": year,
        "mmdd": mmdd,
        "date": f"{year}-{mmdd[:2]}-{mmdd[2:]}",
        "season_jp": season,
        "ndvi_median": round(median, 3),
        "ndvi_p10": round(p10, 3),
        "ndvi_p90": round(p90, 3),
        "cloud_pct": cloud,
        "panel": str(out_path),
    })
    print(f"saved {out_path}  NDVI median={median:.3f}")

with open(ROOT / "panels_meta.json", "w") as f:
    json.dump(stats, f, indent=2, ensure_ascii=False)
print(f"\nmeta: {ROOT / 'panels_meta.json'}")
