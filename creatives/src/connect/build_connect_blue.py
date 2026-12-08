"""TEXTURA Connect · Тбилиси 10.12 — синяя афиша в стиле «Найди своих» (волнистый синий фон, призрачный текст,
дата слева, плашка справа, крупный заголовок по центру), вместо людей-вырезок — фото зала с поднятыми руками."""
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "poster"))
from build_blue import bg  # noqa: E402

FF = ''.join(f"@font-face{{font-family:'Onest';src:url(../poster/fonts/onest-{sub}-{w}-normal.woff2) format('woff2');font-weight:{w};unicode-range:{rng}}}"
             for w in (500, 600, 700, 800, 900) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
LB = "#9CCBFF"


def build(fmt):
    st = fmt == "9x16"
    W, H = 1080, (1920 if st else 1350)
    if st:
        top, date_y, ghost_y, gs, ph_y, ph_h, title_y, foot_y = 150, 400, 330, 168, 560, 760, 1080, 1730
    else:
        top, date_y, ghost_y, gs, ph_y, ph_h, title_y, foot_y = 46, 215, 175, 150, 330, 560, 660, 1228
    css = FF + f"""*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#0B1F63}}
body{{font-family:'Onest',sans-serif;color:#fff;position:relative}}
.abs{{position:absolute}}
.ghost{{position:absolute;left:-30px;right:-30px;text-align:center;font-weight:900;letter-spacing:-.045em;line-height:.82;color:rgba(120,190,255,.3);z-index:1}}
.title{{position:absolute;left:30px;right:30px;text-align:center;z-index:5;text-shadow:0 6px 30px rgba(0,15,60,.5)}}
.kick{{font-size:{46 if st else 38}px;font-weight:800;letter-spacing:.02em}}
.dash{{width:56px;height:6px;background:#fff;margin:{18 if st else 12}px auto}}
.big{{font-size:{150 if st else 124}px;font-weight:900;letter-spacing:-.03em;line-height:.88;text-transform:uppercase}}
.city{{font-size:{58 if st else 48}px;font-weight:800;margin-top:{14 if st else 8}px}}
.lec{{margin-top:{30 if st else 18}px}}
.lec1{{display:inline-block;background:rgba(6,21,71,.45);border:2px solid {LB};border-radius:50px;padding:{12 if st else 9}px {30 if st else 24}px;font-size:{32 if st else 27}px;font-weight:700}}
.lec2{{font-size:{24 if st else 21}px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;margin-top:{14 if st else 10}px;opacity:.9}}
.date{{position:absolute;left:56px;font-size:{108 if st else 90}px;font-weight:800;line-height:.92;letter-spacing:-.02em;z-index:5;text-shadow:0 6px 30px rgba(0,15,60,.5)}}
.pill{{position:absolute;right:56px;background:#5AB2FF;color:#061547;border-radius:60px;padding:16px 30px;font-size:{25 if st else 22}px;font-weight:800;text-align:center;line-height:1.1;text-transform:uppercase;z-index:5}}
.foot{{position:absolute;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center;font-size:{30 if st else 25}px;font-weight:600;line-height:1.15;text-transform:uppercase;z-index:5}}
"""
    photo = (f'<div class="abs" style="left:0;right:0;top:{ph_y}px;height:{ph_h}px;z-index:3;'
             f'background:url(crowd.jpg) 45% 100%/auto {int(ph_h * 1.7)}px no-repeat;'
             f'-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 16%,#000 58%,transparent 96%)"></div>'
             f'<div class="abs" style="left:0;right:0;top:{ph_y}px;height:{ph_h}px;z-index:3;mix-blend-mode:soft-light;'
             f'background:linear-gradient(180deg,#2A6BEA,#1B4FD1);opacity:.6;'
             f'-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 16%,#000 58%,transparent 96%)"></div>'
             f'<div class="abs" style="left:0;right:0;top:{ph_y}px;height:{ph_h}px;z-index:3;mix-blend-mode:color;'
             f'background:#1B4FD1;opacity:.22;-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 16%,#000 58%,transparent 96%)"></div>')
    body = f"""{bg(W, H)}
<div class="abs" style="left:0;right:0;top:{top}px;text-align:center;z-index:5"><img src="textura_word.png" style="width:{270 if st else 230}px;display:block;margin:0 auto">
 <div style="margin-top:10px;font-size:{22 if st else 19}px;font-weight:600;letter-spacing:.62em;padding-left:.62em;color:{LB}">CONNECT</div></div>
<div class="ghost" style="top:{ghost_y}px;font-size:{gs}px">БОЛЬШОЙ<br>НЕТВОРКИНГ</div>
{photo}
<div class="date" style="top:{date_y}px">10.12<br>ЧТ</div>
<div class="pill" style="top:{date_y + 30}px">вход<br>свободный</div>
<div class="title" style="top:{title_y}px"><div class="kick">БОЛЬШОЙ НЕТВОРКИНГ</div><div class="dash"></div>
<div class="big">Найди<br>своих</div>
<div class="city">в Тбилиси</div>
<div class="lec"><div class="lec1">+ лекция «Как читать людей»</div>
<div class="lec2">Полина Язвенко · Ульяна Павлова</div></div></div>
<div class="foot" style="top:{foot_y}px"><div>Ginger Hotel<br>Тбилиси</div><div style="text-align:center;font-size:.8em">Регистрация —<br>ссылка в профиле</div><div style="text-align:right">Сбор<br>в 19:00</div></div>"""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'


for fmt in ("4x5", "9x16"):
    (HERE / f"connect-blue-{fmt}.html").write_text(build(fmt))
print("ok")
