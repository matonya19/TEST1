"""TEXTURA Connect — универсальная обложка презентации (1920×1080) в стиле тёмной презентации Co.:
ЛЮДИ · ИДЕИ · ВОЗМОЖНОСТИ (с TBC Bank)."""
from pathlib import Path

HERE = Path(__file__).parent
BG, ACC, TBC = "#0B0812", "#4F8BFF", "#00ADEE"
FF = ''.join(f"@font-face{{font-family:'Onest';src:url(../poster/fonts/onest-{sub}-{w}-normal.woff2);font-weight:{w};unicode-range:{rng}}}"
             for w in (500, 600, 700, 900) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
MARK = (HERE / "tbc-mark.svg").read_text().replace('width="36" height="32"', 'width="54" height="48"')

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{FF}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1920px;height:1080px;overflow:hidden;background:{BG};font-family:'Onest';color:#fff;position:relative}}
.a{{position:absolute}}
.glow{{position:absolute;border-radius:50%;filter:blur(140px);background:{ACC};opacity:.20}}
.meta{{font-size:18px;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:rgba(255,255,255,.45)}}
.h{{font-weight:900;letter-spacing:-.035em;line-height:.86;text-transform:uppercase}}
</style></head><body>
<div class="glow" style="left:1200px;top:-300px;width:1000px;height:760px"></div>
<div class="glow" style="left:-360px;top:700px;width:900px;height:700px;opacity:.12"></div>

<div class="a" style="left:96px;top:64px;display:flex;align-items:center;gap:22px">
 <img src="textura_word.png" style="height:34px;display:block">
 <span style="font-size:20px;font-weight:700;letter-spacing:.5em;color:{ACC}">CONNECT</span></div>

<div class="a" style="left:900px;top:150px;width:924px;height:616px;border-radius:40px;overflow:hidden">
 <img src="stage.jpg" style="width:100%;height:100%;object-fit:cover;object-position:50% 60%;display:block"></div>

<div class="a" style="left:96px;top:250px">
 <div style="font-size:20px;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:{ACC}">Нетворкинг · выступления · партнёры</div>
 <div class="h" style="font-size:190px;margin-top:34px">Люди</div>
 <div class="h" style="font-size:190px;margin-top:14px">Идеи</div>
</div>
<div class="a h" style="left:90px;top:792px;font-size:196px;color:{TBC}">Возможности</div>

<div class="a" style="left:96px;right:96px;bottom:48px;display:flex;justify-content:space-between;align-items:center">
 <div class="meta">Найди своих</div>
 <div style="display:flex;align-items:center;gap:16px"><span class="meta">Партнёр</span>{MARK}
  <span style="font-size:30px;font-weight:700;letter-spacing:-.01em">TBC Bank</span></div></div>
</body></html>"""

(HERE / "cover.html").write_text(html)
