"""HTML 絵巻ビューアを生成する。

panels_meta.json と連句データを読み、画像と句を縦書きで横並びにした
横スクロール絵巻形式の HTML を出力する。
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


def split_verse(verse: str) -> str:
    """連句の各文字を span に分割。　（全角スペース）は句切りで <br> に。

    各 span に CSS カスタムプロパティ --i（連番）を持たせて、
    出現アニメーションをカスケードさせる。
    """
    parts: list[str] = []
    idx = 0
    for ch in verse:
        if ch == "　":
            parts.append("<br>")
        else:
            parts.append(f'<span class="ch" style="--i:{idx}">{ch}</span>')
            idx += 1
    return "".join(parts)


cards = []
for i, (m, r) in enumerate(zip(meta, RENKU), start=1):
    img_rel = f"panels/{Path(m['panel']).name}"
    verse_html = split_verse(r["verse"])
    yomi_html = r["yomi"].replace("　", "<br>")
    cards.append(f"""
    <article class="card" data-idx="{i}">
      <div class="num">{i:02d} / {len(meta):02d}</div>
      <div class="role"><span class="role-jp">{r['role']}</span><span class="form">{r['form']}</span></div>
      <div class="image"><img src="{img_rel}" alt="NDVI {m['date']}" loading="lazy"></div>
      <div class="poem">
        <div class="verse" lang="ja">{verse_html}</div>
        <div class="yomi" aria-hidden="true">{yomi_html}</div>
      </div>
      <div class="footnote">
        <div><span class="lab">観測</span>{m['date']}（雲 {m['cloud_pct']}%）</div>
        <div><span class="lab">NDVI</span>median {m['ndvi_median']} ／ p10 {m['ndvi_p10']} ／ p90 {m['ndvi_p90']}</div>
        <div><span class="lab">季語</span>{r['kigo']}</div>
        <div class="note">{r['note']}</div>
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
  html, body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: "Hiragino Mincho ProN", "Yu Mincho", "Noto Serif JP", serif;
    line-height: 1.7;
    overflow-x: hidden;
  }}
  header {{
    text-align: center;
    padding: 40px 24px 20px;
    border-bottom: 1px solid var(--line);
  }}
  header h1 {{
    font-size: 28px;
    margin: 0 0 8px;
    letter-spacing: 0.3em;
  }}
  header .sub {{
    color: var(--ink-soft);
    font-size: 13px;
    letter-spacing: 0.1em;
  }}
  header .source {{
    color: var(--ink-soft);
    font-size: 11px;
    margin-top: 10px;
  }}
  header .hint {{
    margin-top: 14px;
    color: var(--green);
    font-size: 11px;
    letter-spacing: 0.4em;
    opacity: 0.7;
  }}

  /* 横スクロール絵巻：時間軸＝左→右（2019→2025）。各カード内部は縦書き右→左。 */
  main.scroll {{
    display: flex;
    flex-direction: row;
    overflow-x: auto;
    overflow-y: hidden;
    scroll-snap-type: x mandatory;
    scroll-snap-stop: always;
    height: calc(100dvh - 200px);
    min-height: 620px;
    padding: 24px 16px;
    gap: 24px;
    scroll-padding: 16px;
    scrollbar-width: thin;
    scrollbar-color: var(--line) transparent;
    -webkit-overflow-scrolling: touch;
  }}
  main.scroll::-webkit-scrollbar {{ height: 6px; }}
  main.scroll::-webkit-scrollbar-thumb {{ background: var(--line); border-radius: 3px; }}

  .card {{
    flex: 0 0 auto;
    width: min(880px, 92vw);
    height: 100%;
    scroll-snap-align: center;
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 4px;
    padding: 28px 32px 22px;
    position: relative;
    display: grid;
    grid-template-columns: 1fr 1.05fr;
    grid-template-rows: 1fr auto;
    gap: 18px 28px;
  }}
  .num {{
    position: absolute;
    top: 14px;
    right: 18px;
    font-family: "JetBrains Mono", monospace;
    font-size: 11px;
    color: var(--ink-soft);
    letter-spacing: 0.15em;
    z-index: 2;
  }}
  .role {{
    position: absolute;
    top: 14px;
    left: 20px;
    color: var(--green);
    display: flex;
    align-items: baseline;
    gap: 12px;
    z-index: 2;
  }}
  .role-jp {{ font-size: 14px; letter-spacing: 0.2em; }}
  .role .form {{
    font-family: "JetBrains Mono", monospace;
    font-size: 10px;
    color: var(--ink-soft);
    letter-spacing: 0.05em;
  }}

  .image {{
    grid-column: 1;
    grid-row: 1;
    margin-top: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
  }}
  .image img {{
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
    border: 1px solid var(--line);
  }}

  /* 句エリア：縦書き、yomi（左）+ verse（右）の二列 */
  .poem {{
    grid-column: 2;
    grid-row: 1;
    margin-top: 24px;
    display: flex;
    flex-direction: row-reverse;  /* verse 右、yomi 左 */
    align-items: stretch;
    justify-content: flex-start;
    gap: 20px;
    overflow: hidden;
    padding: 4px 8px 4px 0;
  }}
  .verse {{
    writing-mode: vertical-rl;
    text-orientation: mixed;
    font-size: clamp(22px, 2.6vw, 30px);
    line-height: 2.1;
    letter-spacing: 0.08em;
    color: var(--ink);
    flex: 0 0 auto;
    /* 共通 SVG 墨フィルタを verse 全体に：滲み感のある縁。 */
    filter: url(#ink-bleed);
  }}
  .verse .ch {{
    display: inline-block;
    opacity: 0;
    filter: blur(7px);
    transform: translate(0, 0.25em);
    transition:
      opacity 1.6s ease-out,
      filter 1.8s ease-out,
      transform 1.6s ease-out;
    transition-delay: calc(var(--i, 0) * 0.16s);
  }}
  .card.in-view .verse .ch {{
    opacity: 1;
    filter: blur(0);
    transform: translate(0, 0);
  }}
  .yomi {{
    writing-mode: vertical-rl;
    font-size: 11px;
    color: var(--ink-soft);
    letter-spacing: 0.3em;
    line-height: 2;
    flex: 0 0 auto;
    align-self: flex-start;
    opacity: 0;
    transition: opacity 1.4s ease-out 1.4s;
  }}
  .card.in-view .yomi {{ opacity: 0.85; }}

  .footnote {{
    grid-column: 1 / -1;
    grid-row: 2;
    border-top: 1px dashed var(--line);
    padding-top: 10px;
    font-size: 12px;
    color: var(--ink-soft);
    line-height: 1.55;
    display: flex;
    flex-wrap: wrap;
    gap: 4px 18px;
    align-items: baseline;
  }}
  .footnote > div {{ flex: 0 0 auto; }}
  .footnote .lab {{
    display: inline-block;
    width: 36px;
    color: var(--green);
  }}
  .footnote .note {{
    flex: 1 1 100%;
    margin-top: 4px;
    color: var(--ink);
    font-size: 12px;
  }}

  footer {{
    text-align: center;
    padding: 28px 16px 56px;
    color: var(--ink-soft);
    font-size: 12px;
    border-top: 1px solid var(--line);
  }}

  /* スマホ：横スクロールをやめて縦積みに。各カード内は縦書き継続。 */
  @media (max-width: 760px) {{
    main.scroll {{
      height: auto;
      min-height: 0;
      flex-direction: column;
      overflow-x: hidden;
      overflow-y: visible;
      scroll-snap-type: none;
      gap: 16px;
      padding: 16px;
    }}
    .card {{
      width: 100%;
      height: auto;
      grid-template-columns: 1fr;
      grid-template-rows: 44vh auto auto;
      gap: 16px 0;
      padding: 24px 18px 18px;
    }}
    .image {{ grid-row: 1; margin-top: 24px; }}
    .poem {{
      grid-column: 1;
      grid-row: 2;
      margin-top: 0;
      min-height: 260px;
      max-height: 60vh;
      padding: 4px 0;
    }}
    .footnote {{ grid-row: 3; }}
    .verse {{ font-size: 24px; line-height: 2; letter-spacing: 0.06em; }}
    .role {{ position: static; margin-bottom: 4px; }}
    .num {{ background: rgba(251,249,243,0.9); padding: 2px 6px; border-radius: 2px; }}
    header h1 {{ font-size: 22px; letter-spacing: 0.25em; }}
    header .hint {{ display: none; }}  /* スマホでは縦スクロールに戻るので案内不要 */
  }}

  /* OS の「視差効果を減らす」設定では、滲みを抑え即時表示に近づける */
  @media (prefers-reduced-motion: reduce) {{
    .verse .ch {{
      transition-duration: 0.3s !important;
      transition-delay: 0s !important;
      filter: none;
    }}
    .verse {{ filter: none; }}
    .yomi {{ transition-duration: 0.3s !important; transition-delay: 0s !important; }}
  }}
</style>
</head>
<body>

<!-- 共通 SVG 墨フィルタ：feTurbulence + feDisplacementMap で縁が微かに滲む。 -->
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <defs>
    <filter id="ink-bleed" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="5" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="1.2"/>
    </filter>
  </defs>
</svg>

<header>
  <h1>宇宙連句</h1>
  <div class="sub">Sei Galuh 油やしの七年（2019 — 2025）</div>
  <div class="source">{LOCATION} ／ {SOURCE}</div>
  <div class="hint">→ 横にスクロール（巻物）</div>
</header>

<main class="scroll" id="scroll">
{''.join(cards)}
</main>

<footer>
  地球の観測日が季を決める。AI が衛星画像を見て詠む、歌仙ミニ。<br>
  uchuu-haiku PoC ／ Earth Sensing Group ／ 2026
</footer>

<script>
(function() {{
  const scroll = document.getElementById('scroll');
  if (!scroll) return;
  const cards = scroll.querySelectorAll('.card');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // マウスホイールを横スクロールに変換（横レイアウト時、かつ余地がある間のみ）。
  // 端まで来たら preventDefault しないので、ページの縦スクロールに自然に渡る。
  scroll.addEventListener('wheel', (e) => {{
    if (getComputedStyle(scroll).flexDirection !== 'row') return;  // 縦積みなら何もしない
    if (e.deltaY === 0) return;
    if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;  // すでに横ホイール
    const max = scroll.scrollWidth - scroll.clientWidth;
    const cur = scroll.scrollLeft;
    const goingRight = e.deltaY > 0;
    const canScrollMore =
      (goingRight && cur < max - 1) || (!goingRight && cur > 1);
    if (!canScrollMore) return;
    e.preventDefault();
    scroll.scrollLeft += e.deltaY;
  }}, {{ passive: false }});

  // IntersectionObserver：カードがビューに入ったら .in-view を付けて文字が滲み出る。
  // 一度発火したら維持（外れても文字は出したまま、再入時のチカチカを防ぐ）。
  const isHorizontal = () => getComputedStyle(scroll).flexDirection === 'row';
  let io;
  function observe() {{
    if (io) io.disconnect();
    io = new IntersectionObserver((entries) => {{
      entries.forEach(en => {{
        if (en.isIntersecting) en.target.classList.add('in-view');
      }});
    }}, {{
      root: isHorizontal() ? scroll : null,
      threshold: isHorizontal() ? 0.5 : 0.3,
    }});
    cards.forEach(c => io.observe(c));
  }}
  observe();

  // ビューポートが横↔縦を切り替わったら IO を貼り直す。
  const mq = matchMedia('(max-width: 760px)');
  if (mq.addEventListener) mq.addEventListener('change', observe);

  // 縮約モードでは初期表示で全カードに in-view を付与（タイミング演出を抑える）。
  if (reduced) cards.forEach(c => c.classList.add('in-view'));
}})();
</script>

</body>
</html>
"""

out = ROOT / "emaki.html"
out.write_text(html, encoding="utf-8")
print(f"wrote {out}")
