"""TEXTURA Connect · Тбилиси 10.12 — по референсу «Street Fair»: тёмный фон, ч/б фото зала в овальных окнах,
огромный заголовок «Большой / нетворкинг» (вторая строка акцентом), круговая надпись «найди своих», блок бонуса сбоку."""
import pathlib

HERE = pathlib.Path(__file__).parent
FF = ''.join(f"@font-face{{font-family:'Onest';src:url(../poster/fonts/onest-{sub}-{w}-normal.woff2) format('woff2');font-weight:{w};unicode-range:{rng}}}"
             for w in (400, 500, 600, 700, 800, 900) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
BG, ACC = "#16110F", "#FF7A2E"
DESC = "Как с первого разговора понять, твой это человек или нет — в работе, в дружбе и в любви"


def ovals(top, sc, area_h):
    # (left, width, top-offset, height) в координатах 4:5; sc — вертикальный масштаб
    shapes = [(70, 80, 70, 520), (165, 145, 20, 650), (325, 430, 0, 700), (770, 145, 20, 650), (930, 80, 70, 520)]
    out = []
    for x, w, dy, h in shapes:
        y, hh = top + dy * sc, h * sc
        out.append(f'<div class="ov" style="left:{x}px;top:{y:.0f}px;width:{w}px;height:{hh:.0f}px;'
                   f'background-size:auto {area_h * 1.3:.0f}px;background-position:{-x + (1080 - area_h * 1.95) / 2:.0f}px {-(y - top) - area_h * .3:.0f}px"></div>')
    return "".join(out)


def build(fmt):
    st = fmt == "9x16"
    H = 1920 if st else 1350
    o = 160 if st else 0                 # смещение вниз для сторис
    sc = 1.2 if st else 1.0
    ov_top = o + (250 if st else 235)
    area_h = int(720 * sc)
    t1 = ov_top + int(650 * sc)          # «Большой»
    t2 = t1 + (150 if st else 132)       # «нетворкинг»
    bot = t2 + (400 if st else 205)
    css = FF + f"""*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:{H}px;overflow:hidden}}
body{{font-family:'Onest',sans-serif;background:{BG};color:#fff;position:relative}}
.a{{position:absolute}}
.ov{{position:absolute;border-radius:50%;background-image:url(crowd.jpg);background-repeat:no-repeat;filter:grayscale(1) contrast(1.08) brightness(.9);z-index:2}}
.big{{position:absolute;left:62px;font-weight:900;letter-spacing:-.055em;line-height:.8;z-index:5}}
.small{{font-size:{19 if st else 16}px;line-height:1.4;color:rgba(255,255,255,.78)}}
.acc{{color:{ACC}}}
"""
    circ = f"""<svg class="a" style="left:{700}px;top:{ov_top - 40}px;z-index:6" width="170" height="170" viewBox="0 0 170 170">
<defs><path id="c" d="M85,85 m-62,0 a62,62 0 1,1 124,0 a62,62 0 1,1 -124,0"/></defs>
<text font-family="Onest" font-weight="700" font-size="17" letter-spacing="4.2" fill="#fff"><textPath href="#c">НАЙДИ СВОИХ · НАЙДИ СВОИХ · НАЙДИ СВОИХ ·</textPath></text>
<circle cx="85" cy="85" r="7" fill="{ACC}"/></svg>"""
    body = f"""
<div class="a" style="right:-260px;top:{t1 - 260}px;width:760px;height:760px;border-radius:50%;background:radial-gradient(circle,rgba(255,122,46,.55),rgba(255,122,46,0) 65%);z-index:1"></div>
<div class="a" style="left:70px;top:{o + 64}px;z-index:5"><img src="textura_word.png" style="width:{220 if st else 190}px;display:block">
 <div style="margin-top:8px;font-size:{17 if st else 15}px;font-weight:600;letter-spacing:.6em" class="acc">CONNECT</div>
 <div style="margin-top:{26 if st else 20}px;font-size:{78 if st else 66}px;font-weight:900;letter-spacing:-.04em;line-height:.85">10.12</div>
 <div style="width:{150 if st else 128}px;height:5px;background:#fff;margin-top:12px"></div></div>
<div class="a" style="left:{330}px;top:{o + 62}px;width:{370}px;z-index:5">
 <div style="font-size:{34 if st else 29}px;font-weight:700;line-height:1.15">Свои люди, новые контакты и живые знакомства</div>
 <div class="small" style="margin-top:12px">Вечер, где знакомятся по-настоящему: приходи один — уйдёшь с кругом</div></div>
<div class="a" style="left:{745}px;top:{o + 70}px;width:{265}px;z-index:5">
 <div class="small">Тбилиси, Ginger Hotel. Сбор гостей в 19:00, вход свободный по регистрации</div>
 <div class="acc" style="margin-top:14px;font-size:{17 if st else 15}px;font-weight:800;letter-spacing:.08em">_ССЫЛКА В ПРОФИЛЕ</div></div>
{ovals(ov_top, sc, area_h)}
{circ}
<div class="a acc" style="left:70px;top:{t1 - (62 if st else 54)}px;z-index:6;font-family:monospace;font-size:{28 if st else 24}px;font-weight:700;letter-spacing:.06em;border-bottom:3px solid {ACC};padding-bottom:4px">СБОР — 19:00</div>
<div class="big" style="top:{t1}px;font-size:{166 if st else 148}px">Большой</div>
<div class="big acc" style="top:{t2}px;font-size:{180 if st else 172}px;left:{50 if st else 56}px">нетворкинг</div>
<div class="a" style="left:{70 if st else 735}px;top:{t2 + 200 if st else t1 - 22}px;width:{940 if st else 285}px;z-index:6">
 <div style="font-size:{22 if st else 16}px;font-weight:800;letter-spacing:.14em" class="acc">+ БОНУС ВЕЧЕРА</div>
 <div style="font-size:{52 if st else 28}px;font-weight:800;line-height:1.05;margin-top:8px">Как не ошибиться в людях</div>
 <div class="small" style="margin-top:{12 if st else 8}px;font-size:{26 if st else 16}px">{DESC}</div></div>
<div class="a" style="left:70px;right:70px;top:{bot}px;display:flex;justify-content:space-between;align-items:flex-start;z-index:6">
 <div><div style="font-size:{64 if st else 56}px;font-weight:900;line-height:.88;letter-spacing:-.03em">10<span class="acc">*</span><br>ДЕК</div>
  <div class="acc" style="font-size:{17 if st else 15}px;margin-top:8px;font-weight:600">Тбилиси · четверг</div></div>
 <div style="margin-left:40px;flex:1">
  <div style="font-size:{21 if st else 18}px;font-weight:700">Спикер</div>
  <div style="font-size:{34 if st else 30}px;font-weight:800;line-height:1.05;margin-top:4px">Ульяна Павлова</div>
  <div class="small" style="margin-top:6px">эксперт по подбору команд<br>25 лет практики · 300+ сотрудников</div></div>
 <div style="text-align:right">
  <div class="acc" style="font-size:{26 if st else 23}px;font-weight:800">Вход свободный</div>
  <div class="small" style="margin-top:6px">Ginger Hotel, Тбилиси<br>регистрация — ссылка в профиле</div></div>
</div>"""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'


for fmt in ("4x5", "9x16"):
    (HERE / f"connect-fair-{fmt}.html").write_text(build(fmt))
print("ok")
