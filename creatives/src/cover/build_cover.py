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
.w{{font-size:150px;height:160px;margin-bottom:40px;text-shadow:0 8px 40px rgba(0,0,0,.5)}}
.mk{{display:inline-block;margin-left:22px;vertical-align:top;position:relative;top:-6px}}
.mk svg{{width:74px;height:66px;display:block}}
</style></head><body>
<div class="a" style="inset:0;background:url(stage.jpg) 50% 45%/cover"></div>
<div class="a" style="inset:0;background:radial-gradient(ellipse 34% 48% at 50% 52%,rgba(11,8,18,.78) 0%,rgba(11,8,18,.45) 60%,rgba(11,8,18,0) 100%)"></div>
<div class="a" style="left:0;right:0;top:0;height:220px;background:linear-gradient(180deg,rgba(11,8,18,.85),rgba(11,8,18,0))"></div>
<div class="a" style="left:0;right:0;bottom:0;height:240px;background:linear-gradient(0deg,rgba(11,8,18,.85),rgba(11,8,18,0))"></div>

<div class="a" style="left:96px;top:64px;display:flex;align-items:center;gap:22px">
 <img src="textura_word.png" style="height:34px;display:block">
 <span style="font-size:20px;font-weight:700;letter-spacing:.5em;color:{ACC}">CONNECT</span></div>

<div class="a" style="left:0;right:0;top:300px;text-align:center">
 <div class="h w">Люди</div>
 <div class="h w">Идеи</div>
 <div class="h w" style="color:{TBC}">Возможности<span class="mk">{MARK}</span></div>
</div>

<div class="a" style="left:96px;right:96px;bottom:48px;display:flex;justify-content:space-between">
 <div class="meta">Найди своих</div><div class="meta">Нетворкинг · выступления</div></div>
</body></html>"""

(HERE / "cover.html").write_text(html)
