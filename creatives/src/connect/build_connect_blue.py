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
        top, date_y, ph_h, title_y, foot_y = 150, 380, 1100, 760, 1770
    else:
        top, date_y, ph_h, title_y, foot_y = 46, 200, 760, 420, 1250
    css = FF + f"""*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#0B1F63}}
body{{font-family:'Onest',sans-serif;color:#fff;position:relative}}
.abs{{position:absolute}}
.ghost{{position:absolute;left:-30px;right:-30px;text-align:center;font-weight:900;letter-spacing:-.045em;line-height:.82;color:rgba(120,190,255,.3);z-index:1}}
.title{{position:absolute;left:30px;right:30px;text-align:center;z-index:5;text-shadow:0 6px 30px rgba(0,15,60,.5)}}
.kick{{font-size:{50 if st else 40}px;font-weight:800;letter-spacing:.02em}}
.dash{{width:56px;height:6px;background:#fff;margin:{18 if st else 12}px auto}}
.big{{font-size:{200 if st else 150}px;font-weight:900;letter-spacing:-.03em;line-height:.88;text-transform:uppercase}}
.city{{font-size:{58 if st else 48}px;font-weight:800;margin-top:{14 if st else 8}px}}
.lec{{margin-top:{30 if st else 16}px}}
.lec3{{font-size:{34 if st else 24}px;font-weight:500;line-height:1.3;margin:{14 if st else 10}px auto 0;max-width:{900 if st else 860}px}}
.lec1{{display:inline-block;background:rgba(6,21,71,.45);border:2px solid {LB};border-radius:50px;padding:{12 if st else 9}px {30 if st else 24}px;font-size:{38 if st else 27}px;font-weight:700}}
.lec2{{font-size:{27 if st else 21}px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;margin-top:{14 if st else 10}px;opacity:.9}}
.date{{position:absolute;left:56px;font-size:{108 if st else 90}px;font-weight:800;line-height:.92;letter-spacing:-.02em;z-index:5;text-shadow:0 6px 30px rgba(0,15,60,.5)}}
.pill{{position:absolute;right:56px;background:#5AB2FF;color:#061547;border-radius:60px;padding:16px 30px;font-size:{25 if st else 22}px;font-weight:800;text-align:center;line-height:1.1;text-transform:uppercase;z-index:5}}
.foot{{position:absolute;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center;font-size:{30 if st else 25}px;font-weight:600;line-height:1.15;text-transform:uppercase;z-index:5}}
.card{{margin:{26 if st else 16}px auto 0;width:{940 if st else 900}px;background:#fff;color:#0B1F63;border-radius:{30 if st else 24}px;padding:{30 if st else 20}px {36 if st else 30}px {30 if st else 22}px;text-shadow:none;box-shadow:0 20px 50px rgba(0,15,60,.35)}}
.lbl{{display:inline-block;background:#1B4FD1;color:#fff;border-radius:40px;padding:{8 if st else 6}px 20px;font-size:{24 if st else 19}px;font-weight:800;letter-spacing:.1em;text-transform:uppercase}}
.ct{{font-size:{64 if st else 50}px;font-weight:900;letter-spacing:-.02em;line-height:1;margin-top:{14 if st else 10}px}}
.cd{{font-size:{30 if st else 23}px;font-weight:500;line-height:1.3;margin-top:{12 if st else 8}px;color:#1A2D6B}}
.cd b{{font-weight:800;color:#1B4FD1}}
.cn{{font-size:{23 if st else 18}px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;margin-top:{14 if st else 10}px;color:#5A6B9E}}
"""
    photo = (f'<div class="abs" style="left:0;right:0;top:0;height:{ph_h}px;z-index:2;'
             f'background:url(crowd.jpg) 45% 62%/auto {int(ph_h * 1.12)}px no-repeat;'
             f'-webkit-mask-image:linear-gradient(180deg,#000 0,#000 60%,transparent 98%)"></div>'
             f'<div class="abs" style="left:0;right:0;top:0;height:{top + 260}px;z-index:2;background:linear-gradient(180deg,rgba(0,0,0,.42),rgba(0,0,0,0))"></div>')
    body = f"""{bg(W, H)}
{photo}
<div class="abs" style="left:0;right:0;top:{top}px;text-align:center;z-index:5"><img src="textura_word.png" style="width:{270 if st else 230}px;display:block;margin:0 auto">
 <div style="margin-top:10px;font-size:{22 if st else 19}px;font-weight:600;letter-spacing:.62em;padding-left:.62em;color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.5)">CONNECT</div></div>
<div class="date" style="top:{date_y}px">10.12<br>ЧТ</div>
<div class="pill" style="top:{date_y + 30}px">вход<br>свободный</div>
<div class="title" style="top:{title_y}px"><div class="kick">БОЛЬШОЙ НЕТВОРКИНГ</div><div class="dash"></div>
<div class="big">Найди<br>своих</div>
<div class="city">в Тбилиси</div>
<div class="card"><span class="lbl">+ живой разбор</span>
<div class="ct">Как читать людей</div>
<div class="cd"><b>Без эзотерики</b> — реальные инструменты, которые работают в найме, в дружбе и в поиске партнёра</div>
<div class="cn">Полина Язвенко · Ульяна Павлова</div></div></div>
<div class="foot" style="top:{foot_y}px"><div>Ginger Hotel<br>Тбилиси</div><div style="text-align:center;font-size:.8em">Регистрация —<br>ссылка в профиле</div><div style="text-align:right">Сбор<br>в 19:00</div></div>"""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'


for fmt in ("4x5", "9x16"):
    (HERE / f"connect-blue-{fmt}.html").write_text(build(fmt))
print("ok")
