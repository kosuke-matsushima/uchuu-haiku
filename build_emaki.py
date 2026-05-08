"""HTML 絵巻ビューアを生成する。

panels_meta.json と連句データを読み、画像と句を縦に並べた
絵巻形式の HTML を出力する。
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/Users/kosuke/ai/earth-sensing-group/earth-sensing/uchuu-haiku")

with open(ROOT / "panels_meta.json", encoding="utf-8") as f:
    meta = json.load(f)

# 連句データ（歌仙ミニ・7句）— Image x Verse の対応
RENKU = [
    {
        "role": "発句",
        "form": "5-7-5",
        "verse": "初秋や　棕櫚の整列　蛇行川",
        "yomi": "はつあきや　しゅろのせいれつ　じゃこうがわ",
        "kigo": "初秋",
        "note": "整然と並ぶ油やしの区画と、蛇行する川。最初の観測。NDVI 0.787。",
    },
    {
        "role": "脇句",
        "form": "7-7",
        "verse": "春雨抜けて　緑の津波",
        "yomi": "はるさめぬけて　みどりのつなみ",
        "kigo": "春雨",
        "note": "雨季が抜け、林冠が爆ぜる。NDVI 中央値 0.853 — シリーズ最大。",
    },
    {
        "role": "第三",
        "form": "5-7-5",
        "verse": "夏来たる　棕櫚の若葉の　光りいて",
        "yomi": "なつきたる　しゅろのわかばの　ひかりいて",
        "kigo": "夏来る",
        "note": "東縁に黄の縞 — 新植列の若葉が光る。て止めで次へ繋ぐ。",
    },
    {
        "role": "四句目",
        "form": "7-7",
        "verse": "白雲ぽつり　緑の上に",
        "yomi": "しらくもぽつり　みどりのうえに",
        "kigo": "白雲",
        "note": "雲量 6.6%、樹海の上に白く点る。地は静か。",
    },
    {
        "role": "五句目",
        "form": "5-7-5",
        "verse": "春病みて　棕櫚の梢に　黄の翳り",
        "yomi": "はるやみて　しゅろのこずえに　きのかげり",
        "kigo": "春深し",
        "note": "NDVI 0.782 — シリーズ最低。Ganoderma BSR の影が脳裏をよぎる。",
    },
    {
        "role": "六句目",
        "form": "7-7",
        "verse": "目覚めて深し　緑の鼓動",
        "yomi": "めざめてふかし　みどりのこどう",
        "kigo": "（無季・人事）",
        "note": "NDVI 0.844 へ回復。林冠は深く、均質な海となる。",
    },
    {
        "role": "挙句",
        "form": "7-7",
        "verse": "雲またひとつ　緑をなでて",
        "yomi": "くもまたひとつ　みどりをなでて",
        "kigo": "雲",
        "note": "また夏。雲が緑をなで、地球は巡る。挙句として軽く結ぶ。",
    },
]

assert len(RENKU) == len(meta), f"Renku/meta count mismatch: {len(RENKU)} vs {len(meta)}"

LOCATION = "Sei Galuh, Riau, Sumatra (約 0.6°N, 101.4°E)"
SOURCE = "Sentinel-2 L2A (Microsoft Planetary Computer) / NDVI from B04, B08"

cards = []
for i, (m, r) in enumerate(zip(meta, RENKU), start=1):
    img_rel = f"panels/{Path(m['panel']).name}"
    verse_html = r["verse"].replace("　", "<br>")
    cards.append(f"""
    <article class="card">
      <div class="num">{i:02d} / {len(meta):02d}</div>
      <div class="image"><img src="{img_rel}" alt="NDVI {m['date']}"></div>
      <div class="meta">
        <div class="role"><span class="role-jp">{r['role']}</span><span class="form">{r['form']}</span></div>
        <div class="verse">{verse_html}</div>
        <div class="yomi">{r['yomi']}</div>
        <div class="footnote">
          <div><span class="lab">観測</span>{m['date']}（雲 {m['cloud_pct']}%）</div>
          <div><span class="lab">NDVI</span>median {m['ndvi_median']} ／ p10 {m['ndvi_p10']} ／ p90 {m['ndvi_p90']}</div>
          <div><span class="lab">季語</span>{r['kigo']}</div>
          <div class="note">{r['note']}</div>
        </div>
      </div>
    </article>
    """.strip())

html = f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>宇宙連句　— Sei Galuh 油やしの七年</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>
  :root {{
    --bg: #f5f3ec;
    --ink: #1a1a1a;
    --ink-soft: #555;
    --green: #2d6a3a;
    --line: #c9c2b3;
    --paper: #fbf9f3;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: "Hiragino Mincho ProN", "Yu Mincho", "Noto Serif JP", serif;
    line-height: 1.7;
  }}
  header {{
    text-align: center;
    padding: 64px 24px 32px;
    border-bottom: 1px solid var(--line);
  }}
  header h1 {{
    font-size: 28px;
    margin: 0 0 8px;
    letter-spacing: 0.2em;
  }}
  header .sub {{
    color: var(--ink-soft);
    font-size: 13px;
  }}
  header .source {{
    color: var(--ink-soft);
    font-size: 11px;
    margin-top: 12px;
  }}
  main {{
    max-width: 1080px;
    margin: 0 auto;
    padding: 32px 16px 96px;
  }}
  .card {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 32px;
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 4px;
    margin: 32px 0;
    padding: 32px;
    position: relative;
  }}
  @media (max-width: 760px) {{
    .card {{ grid-template-columns: 1fr; padding: 24px; }}
    .verse {{ font-size: 24px; }}
    /* 1列モードで .num が画像に被らないよう、画像の上に十分な余白 */
    .image {{ margin-top: 8px; }}
    .num {{ top: 8px; right: 12px; background: rgba(251,249,243,0.85); padding: 2px 6px; border-radius: 2px; }}
  }}
  .num {{
    position: absolute;
    top: 12px;
    right: 16px;
    font-family: "JetBrains Mono", monospace;
    font-size: 11px;
    color: var(--ink-soft);
    letter-spacing: 0.1em;
  }}
  .image img {{
    width: 100%;
    height: auto;
    display: block;
    border: 1px solid var(--line);
  }}
  .meta {{ display: flex; flex-direction: column; justify-content: center; }}
  .role {{
    display: flex;
    align-items: baseline;
    gap: 12px;
    margin-bottom: 16px;
    color: var(--green);
  }}
  .role-jp {{ font-size: 16px; letter-spacing: 0.2em; }}
  .form {{
    font-family: "JetBrains Mono", monospace;
    font-size: 11px;
    color: var(--ink-soft);
  }}
  .verse {{
    font-size: 28px;
    line-height: 1.9;
    margin: 8px 0 12px;
    letter-spacing: 0.05em;
    color: var(--ink);
  }}
  .yomi {{
    font-size: 12px;
    color: var(--ink-soft);
    letter-spacing: 0.1em;
    margin-bottom: 24px;
  }}
  .footnote {{
    border-top: 1px dashed var(--line);
    padding-top: 12px;
    font-size: 12px;
    color: var(--ink-soft);
    line-height: 1.6;
  }}
  .footnote .lab {{
    display: inline-block;
    width: 48px;
    color: var(--green);
  }}
  .footnote .note {{
    margin-top: 8px;
    color: var(--ink);
    font-size: 13px;
  }}
  footer {{
    text-align: center;
    padding: 32px 16px 64px;
    color: var(--ink-soft);
    font-size: 12px;
    border-top: 1px solid var(--line);
  }}
</style>
</head>
<body>
<header>
  <h1>宇宙連句</h1>
  <div class="sub">Sei Galuh 油やしの七年（2019 — 2025）</div>
  <div class="source">{LOCATION} ／ {SOURCE}</div>
</header>
<main>
  {''.join(cards)}
</main>
<footer>
  地球の観測日が季を決める。AI が衛星画像を見て詠む、歌仙ミニ。<br>
  uchuu-haiku PoC ／ Earth Sensing Group ／ 2026
</footer>
</body>
</html>
"""

out = ROOT / "emaki.html"
out.write_text(html, encoding="utf-8")
print(f"wrote {out}")
