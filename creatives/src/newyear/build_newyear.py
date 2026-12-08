"""TEXTURA Connect · «Кого берём с собой в Новый год?» — 4:5 и 9:16."""
from pathlib import Path
import shutil

HERE = Path(__file__).parent
shutil.copy(HERE.parent / "connect" / "textura_word.png", HERE / "textura_word.png")

RED, CREAM, BG = "#E0402E", "#F1E6D2", "#0B0D0C"

# людей ставим в координатах исходного фона (1024×1024)
PEOPLE = [  # img, ширина картинки, центр лица по x внутри картинки, подбородок по y, лицо в px картинки
    dict(img="polina_x.png", w=640, fx=432, chin=392, face=270, cx=462),
    dict(img="ulyana2_cut.png", w=753, fx=345, chin=225, face=156, cx=594),
]
FACE = 70        # ширина лица в координатах фона
CHIN_Y = 410     # линия подбородка в координатах фона


def person(p):
    k = FACE / p["face"]
    w = p["w"] * k
    left = p["cx"] - p["fx"] * k
    top = CHIN_Y - p["chin"] * k
    return (f'<img src="{p["img"]}" style="position:absolute;left:{left:.1f}px;top:{top:.1f}px;'
            f'width:{w:.1f}px;filter:brightness(.93) saturate(.95) sepia(.08)">')


def build(fmt):
    st = fmt == "9x16"
    H = 1920 if st else 1350
    S = 1.55 if st else 1.28                 # масштаб сцены
    table = 1130 if st else 722              # где линия стола (y 533 фона) на постере
    top = table - 533 * S
    left = 540 - 512 * S
    tsz = 140 if st else 118                 # кегль заголовка
    t_top = 236 if st else 112
    info_top = top + 760 * S                 # пол под столом
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:'LB';src:url(fonts/lobster-cyrillic-400-normal.woff2)}}
@font-face{{font-family:'LB';src:url(fonts/lobster-latin-400-normal.woff2);unicode-range:U+0000-00FF}}
@font-face{{font-family:'ON';font-weight:500;src:url(fonts/onest-cyrillic-500-normal.woff2)}}
@font-face{{font-family:'ON';font-weight:700;src:url(fonts/onest-cyrillic-700-normal.woff2)}}
@font-face{{font-family:'ON';font-weight:900;src:url(fonts/onest-cyrillic-900-normal.woff2)}}
@font-face{{font-family:'ON';font-weight:500;src:url(fonts/onest-latin-500-normal.woff2);unicode-range:U+0000-00FF}}
@font-face{{font-family:'ON';font-weight:700;src:url(fonts/onest-latin-700-normal.woff2);unicode-range:U+0000-00FF}}
@font-face{{font-family:'ON';font-weight:900;src:url(fonts/onest-latin-900-normal.woff2);unicode-range:U+0000-00FF}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:{H}px;background:{BG};overflow:hidden;position:relative;font-family:'ON';color:{CREAM}}}
.a{{position:absolute}}
.scene{{position:absolute;left:0;top:0;width:1024px;height:1024px;transform-origin:0 0;
  transform:translate({left:.1f}px,{top:.1f}px) scale({S})}}
.scene img.l{{position:absolute;left:0;top:0;width:1024px;height:1024px}}
.lb{{font-family:'LB';font-weight:400;line-height:.92;letter-spacing:-.005em}}
.rule{{height:3px;background:{RED}}}
.cap{{font-weight:900;text-transform:uppercase;letter-spacing:.01em}}
</style></head><body>
<div class="scene">
 <img class="l" src="bg_big.jpg">
 {''.join(person(p) for p in PEOPLE)}
 <img class="l" src="fg_big.png">
</div>
<!-- верхняя растяжка в тёмный, чтобы заголовок читался -->
<div class="a" style="left:0;right:0;top:0;height:{top + 330*S:.0f}px;
  background:linear-gradient(180deg,{BG} 0%,{BG} {max(0, top)/(top + 330*S)*100:.0f}%,rgba(11,13,12,.55) 78%,rgba(11,13,12,0) 100%)"></div>
<!-- низ: пол уходит в темноту -->
<div class="a" style="left:0;right:0;top:{info_top - 60:.0f}px;bottom:0;
  background:linear-gradient(180deg,rgba(11,13,12,0) 0%,rgba(11,13,12,.55) 35%,rgba(11,13,12,.85) 100%)"></div>

<div class="a" style="left:0;right:0;top:{(110 if st else 44)}px;text-align:center">
 <img src="textura_word.png" style="height:{30 if st else 25}px;vertical-align:middle">
 <span style="font-size:{19 if st else 16}px;font-weight:700;letter-spacing:.5em;color:{RED};margin-left:14px;vertical-align:middle">CONNECT</span>
 <div style="font-size:{17 if st else 14}px;font-weight:700;letter-spacing:.3em;opacity:.7;margin-top:8px">ПРЕДСТАВЛЯЕТ</div>
</div>

<div class="a lb" style="left:0;right:0;top:{t_top}px;text-align:center;color:{RED};font-size:{tsz}px;
  text-shadow:0 6px 24px rgba(0,0,0,.55);transform:rotate(-3deg)">
 Кого берём<br>{'с собой<br>' if st else f'<span style="font-size:{tsz*.78:.0f}px">с собой</span> '}в&nbsp;Новый год?</div>

<div class="a" style="left:70px;right:70px;top:{info_top:.0f}px;text-align:center">
 <div class="lb" style="font-size:{86 if st else 68}px;text-shadow:0 4px 18px rgba(0,0,0,.7)">
  <span style="color:{RED}">10 декабря</span> · Тбилиси</div>
 <div class="rule" style="margin-top:{22 if st else 16}px"></div>
 <div class="cap" style="font-size:{64 if st else 50}px;line-height:1.05;margin-top:{20 if st else 14}px">Большой нетворкинг</div>
 <div style="font-size:{30 if st else 23}px;font-weight:700;margin-top:{12 if st else 8}px">
  <span style="color:{RED}">+ бонус вечера:</span> «Как не ошибиться в&nbsp;людях»{'<br>' if st else ' — '}спикер Ульяна Павлова</div>
 <div class="rule" style="margin-top:{20 if st else 14}px"></div>
 <div style="display:flex;justify-content:space-between;margin-top:{20 if st else 14}px;font-size:{25 if st else 20}px;font-weight:700;text-align:left">
  <div>Начало: 19:00<div style="font-size:.7em;font-weight:500;opacity:.7">четверг</div></div>
  <div>Вход свободный<div style="font-size:.7em;font-weight:500;opacity:.7">по&nbsp;регистрации, ссылка в&nbsp;профиле</div></div>
  <div style="text-align:right">Ginger Hotel<div style="font-size:.7em;font-weight:500;opacity:.7">Тбилиси</div></div>
 </div>
</div>
</body></html>"""


for fmt in ("4x5", "9x16"):
    (HERE / f"newyear-{fmt}.html").write_text(build(fmt))
