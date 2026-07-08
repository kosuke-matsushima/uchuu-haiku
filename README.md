# 宇宙連句 (uchuu-haiku)

衛星データによる二部作アート。芭蕉「不易流行」を軸に、変化を詠む詩（第一部）と不動を詠む詩（第二部）を並べる。

A satellite-data diptych built on Basho's teaching of *fueki-ryuko* ("the unchanging and the ever-changing"). Part one verses change; part two verses stillness.

- 第一部「流行」— `emaki.html` — Sentinel-2 NDVI 時系列を7句の連句絵巻に
- 第二部「不易」— `amacho/index.html` — Sentinel-1 InSAR SBAS 速度場を4シーンの詩的スクロールに
- ハブ — `index.html` — 両部をつなぐ着地点

コンセプトの詳細は [`CONCEPT.md`](./CONCEPT.md) を参照。

## データソース

| 部 | データ | 対象 | 提供元 / ライセンス |
|---|---|---|---|
| 第一部 流行 | Sentinel-2 L2A, NDVI (B04/B08), 2019–2025 | Sei Galuh, Riau, Sumatra | Copernicus Sentinel data, via Microsoft Planetary Computer |
| 第二部 不易 | Sentinel-1 IW, InSAR SBAS 速度場, 2024–2026 | 中ノ島, 隠岐島前カルデラ（海士町） | Copernicus Sentinel data, processed with MintPy |
| 第二部 写真 | Dozen Caldera パノラマ ほか | 隠岐諸島 | Wikimedia Commons — 詳細は [`amacho/assets/photos/CREDITS.md`](./amacho/assets/photos/CREDITS.md)（CC BY-SA 3.0 / 4.0） |

## 起動方法

静的 HTML のみで完結（ビルド不要）。ローカル確認は任意の静的サーバーで:

```bash
python3 -m http.server 8000
# → http://localhost:8000/
```

アセット再生成（変更した場合のみ、要 Python 環境）:

```bash
python3 render_ndvi_panels.py    # 第一部: NDVI パネル PNG
python3 build_emaki.py           # 第一部: emaki.html を再生成
python3 build_amacho_assets.py   # 第二部: SAR/写真アセット
python3 build_figs.py            # 第二部: シーン内 SVG/PNG 図版
```

## デプロイ先

Vercel（`.vercel/project.json` にてプロジェクト紐付け済み、プロジェクト名 `uchuu-haiku`）。`vercel.json` は `cleanUrls` のみ設定 — ルート `/` は `index.html`（ハブページ）がそのまま配信される。
