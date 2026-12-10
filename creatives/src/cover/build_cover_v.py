"""TEXTURA Connect — три варианта обложки (1920×1080) на выбор."""
from pathlib import Path

HERE = Path(__file__).parent
BG, ACC, TBC = "#0B0812", "#4F8BFF", "#00ADEE"
FF = ''.join(f"@font-face{{font-family:'Onest';src:url(../poster/fonts/onest-{sub}-{w}-normal.woff2);font-weight:{w};unicode-range:{rng}}}"
             for w in (500, 600, 700, 900) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
MARK = (HERE / "tbc-mark.svg").read_text()


def page(body, extra=""):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{FF}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1920px;height:1080px;overflow:hidden;background:{BG};font-family:'Onest';color:#fff;position:relative}}
.a{{position:absolute}}
.meta{{font-size:18px;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:rgba(255,255,255,.5)}}
.h{{font-weight:900;letter-spacing:-.035em;line-height:.86;text-transform:uppercase}}
.glow{{position:absolute;border-radius:50%;filter:blur(140px);background:{ACC};opacity:.2}}
.mk svg{{display:block;width:100%;height:100%}}
{extra}</style></head><body>{body}</body></html>"""


def logo(h=34, gap=22, fs=20):
    return (f'<div style="display:flex;align-items:center;gap:{gap}px"><img src="textura_word.png" style="height:{h}px;display:block">'
            f'<span style="font-size:{fs}px;font-weight:700;letter-spacing:.5em;color:{ACC}">CONNECT</span></div>')


# A — триптих: каждое слово со своей частью фото, «Возможности» — в цвете TBC
def v_a():
    panels = [("Люди", "stage.jpg", "auto 1900px", "-745px -640px", ""),
              ("Идеи", "stage.jpg", "auto 1500px", "-170px -470px", ""),
              ("Возможности", "stage.jpg", "auto 1500px", "-1580px -470px", "tbc")]
    out = ""
    for i, (w, img, size, pos, kind) in enumerate(panels):
        x = 24 + i * 632
        tint = (f'<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(0,173,238,.15),rgba(0,119,165,.85));mix-blend-mode:normal"></div>'
                if kind else '<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(11,8,18,0) 35%,rgba(11,8,18,.85))"></div>')
        mk = (f'<div class="a mk" style="right:36px;top:36px;width:64px;height:57px">{MARK}</div>' if kind else "")
        fs = 74 if kind else 120
        out += f"""<div class="a" style="left:{x}px;top:190px;width:608px;height:866px;border-radius:36px;overflow:hidden;
 background:url({img}) {pos}/{size} no-repeat">{tint}{mk}
 <div class="a" style="left:0;right:0;top:20px;text-align:center;font-size:20px;font-weight:700;letter-spacing:.2em;color:rgba(255,255,255,.6)">0{i+1}</div>
 <div class="a h" style="left:0;right:0;bottom:48px;text-align:center;font-size:{fs}px">{w}</div></div>"""
    return page(f"""<div class="glow" style="left:1200px;top:-400px;width:1000px;height:700px"></div>
<div class="a" style="left:24px;right:24px;top:40px;display:flex;justify-content:space-between;align-items:center">
 <div style="transform:scale(2.4);transform-origin:0 50%;margin-left:12px">{logo(34, 22, 20)}</div>
 <div class="meta" style="margin-right:12px">Найди своих</div></div>{out}""")


# B — фото на весь слайд, главное — огромное TEXTURA CONNECT, три слова строкой через разделители
def v_b():
    words = [("Люди", "#fff"), ("Идеи", "#fff"), ("Возможности", TBC)]
    row = '<div style="width:3px;height:64px;background:rgba(255,255,255,.35)"></div>'.join(
        f'<div class="h" style="font-size:78px;color:{c};display:flex;align-items:center;gap:18px">{w}'
        f'{"<span class=mk style=width:56px;height:50px;display:inline-block>" + MARK + "</span>" if c == TBC else ""}</div>' for w, c in words)
    return page(f"""<div class="a" style="inset:0;background:url(stage.jpg) 50% 40%/cover"></div>
<div class="a" style="inset:0;background:linear-gradient(0deg,rgba(11,8,18,.95) 0%,rgba(11,8,18,.75) 35%,rgba(11,8,18,0) 70%)"></div>
<div class="a" style="left:0;right:0;top:0;height:200px;background:linear-gradient(180deg,rgba(11,8,18,.7),rgba(11,8,18,0))"></div>
<div class="a" style="left:96px;top:60px" ><div class="meta">Нетворкинг · выступления</div></div>
<div class="a" style="right:96px;top:60px"><div class="meta">Найди своих</div></div>
<div class="a" style="left:96px;right:96px;top:610px">
 <div style="display:flex;align-items:flex-end;gap:40px">
  <img src="textura_word.png" style="width:1090px;display:block">
  <div style="font-size:64px;font-weight:700;letter-spacing:.32em;color:{ACC};margin-bottom:-6px">CONNECT</div></div>
 <div style="display:flex;align-items:center;justify-content:space-between;margin-top:70px">{row}</div>
</div>""")


# C — как обложка тёмной презентации Co.: слева текст, справа фото, растворяющееся в фон
def v_c():
    return page(f"""<div class="a" style="left:520px;top:0;right:0;bottom:0;background:url(stage.jpg) 30% 50%/cover;
 -webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 38%)"></div>
<div class="a" style="left:0;right:0;bottom:0;height:300px;background:linear-gradient(0deg,rgba(11,8,18,.9),rgba(11,8,18,0))"></div>
<div class="glow" style="left:-360px;top:600px;width:900px;height:700px;opacity:.14"></div>
<div class="a" style="left:96px;top:110px">{logo(54, 30, 30)}</div>
<div class="a" style="left:96px;top:300px">
 <div class="h" style="font-size:150px">Люди</div>
 <div class="h" style="font-size:150px;margin-top:56px">Идеи</div>
 <div class="h" style="font-size:150px;margin-top:56px;color:{TBC};display:flex;align-items:flex-start;gap:20px">Возможности
  <span class="mk" style="width:70px;height:62px;display:inline-block;margin-top:4px">{MARK}</span></div>
</div>
<div class="a" style="left:96px;right:96px;bottom:48px;display:flex;justify-content:space-between">
 <div class="meta">Найди своих</div><div class="meta">Нетворкинг · выступления</div></div>""")


for k, f in (("a", v_a), ("b", v_b), ("c", v_c)):
    (HERE / f"cover-{k}.html").write_text(f())
