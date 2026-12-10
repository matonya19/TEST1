"""TEXTURA Connect — универсальная обложка презентации (1920×1080): Люди · Идеи · Возможности."""
from pathlib import Path

HERE = Path(__file__).parent
BG, ACC, TBC = "#0E1016", "#4F8BFF", "#00ADEE"

ROWS = [
    ("01", "Люди", "живые знакомства и&nbsp;нетворкинг", "#FFFFFF"),
    ("02", "Идеи", "выступления и&nbsp;истории участников", "#FFFFFF"),
    ("03", "Возможности", "вместе с&nbsp;TBC&nbsp;Bank", TBC),
]

rows = "".join(f"""
<div style="display:flex;align-items:baseline;gap:34px;margin-top:{0 if i == 0 else 26}px">
 <div style="font-size:28px;font-weight:700;color:rgba(255,255,255,.4);width:44px;flex:none">{n}</div>
 <div>
  <div style="font-size:{150 if w != "Возможности" else 132}px;font-weight:900;letter-spacing:-.035em;line-height:.92;color:{c}">{w}</div>
  <div style="font-family:'PF';font-style:italic;font-size:36px;color:{'rgba(255,255,255,.72)' if c == '#FFFFFF' else c};margin-top:10px">{d}</div>
 </div></div>""" for i, (n, w, d, c) in enumerate(ROWS))

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:'ON';font-weight:500;src:url(onest-cyrillic-500-normal.woff2)}}
@font-face{{font-family:'ON';font-weight:700;src:url(onest-cyrillic-700-normal.woff2)}}
@font-face{{font-family:'ON';font-weight:900;src:url(onest-cyrillic-900-normal.woff2)}}
@font-face{{font-family:'ON';font-weight:500;src:url(onest-latin-500-normal.woff2);unicode-range:U+0000-00FF}}
@font-face{{font-family:'ON';font-weight:700;src:url(onest-latin-700-normal.woff2);unicode-range:U+0000-00FF}}
@font-face{{font-family:'ON';font-weight:900;src:url(onest-latin-900-normal.woff2);unicode-range:U+0000-00FF}}
@font-face{{font-family:'PF';font-style:italic;src:url(playfair-display-cyrillic-400-italic.woff2)}}
@font-face{{font-family:'PF';font-style:italic;src:url(playfair-display-latin-400-italic.woff2);unicode-range:U+0000-00FF}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1920px;height:1080px;overflow:hidden;background:{BG};font-family:'ON';color:#fff;position:relative}}
.a{{position:absolute}}
</style></head><body>
<div class="a" style="left:820px;top:0;right:0;bottom:0;background:url(stage.jpg) 0% 55%/cover"></div>
<div class="a" style="left:820px;top:0;width:220px;bottom:0;background:linear-gradient(90deg,{BG} 0%,rgba(14,16,22,0) 100%)"></div>
<div class="a" style="left:820px;right:0;bottom:0;height:260px;background:linear-gradient(0deg,rgba(14,16,22,.7),rgba(14,16,22,0))"></div>

<div class="a" style="left:96px;top:88px">
 <img src="textura_word.png" style="width:300px;display:block">
 <div style="margin-top:12px;font-size:23px;font-weight:700;letter-spacing:.62em;color:{ACC}">CONNECT</div>
</div>

<div class="a" style="left:96px;top:310px">{rows}</div>

</body></html>"""

(HERE / "cover.html").write_text(html)
