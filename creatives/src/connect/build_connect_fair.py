"""TEXTURA Connect · Тбилиси 10.12 — по референсу «Street Fair»: тёмный фон, ч/б фото зала в овальных окнах,
огромный заголовок «Большой / нетворкинг» (вторая строка акцентом), круговая надпись «найди своих», блок бонуса сбоку."""
import pathlib

HERE = pathlib.Path(__file__).parent
FF = ''.join(f"@font-face{{font-family:'Onest';src:url(../poster/fonts/onest-{sub}-{w}-normal.woff2) format('woff2');font-weight:{w};unicode-range:{rng}}}"
             for w in (400, 500, 600, 700, 800, 900) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
FF += ''.join(f"@font-face{{font-family:'PF';font-style:italic;src:url(../poster/fonts/playfair-display-{sub}-{w}-italic.woff2) format('woff2');font-weight:{w};unicode-range:{rng}}}"
              for w in (400,) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
BG, ACC = "#16110F", "#FF7A2E"
DESC = "Как с первого разговора понять, твой это человек или нет — в&nbsp;работе, в&nbsp;дружбе и&nbsp;в&nbsp;любви"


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
    o = 130 if st else 0                 # смещение вниз для сторис
    sc = 1.0 if st else .8
    ov_top = o + (250 if st else 235)
    area_h = int(720 * sc)
    t1 = ov_top + int(650 * sc)          # «Большой»
    t2 = t1 + (150 if st else 130)       # «нетворкинг»
    t3 = t2 + (150 if st else 132)               # «в Тбилиси»
    bot = t3 + (160 if st else 122)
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
</div>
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
<div class="a" style="left:70px;right:70px;top:{t3}px;z-index:6;display:flex;justify-content:space-between;align-items:baseline">
 <div class="acc" style="font-size:{62 if st else 50}px;font-weight:900;letter-spacing:-.03em;line-height:1">10 декабря</div>
 <div style="font-family:'PF',serif;font-style:italic;font-weight:400;font-size:{120 if st else 96}px;line-height:1;letter-spacing:-.01em">в Тбилиси</div></div>
<div class="a" style="left:70px;right:70px;top:{bot}px;z-index:6;border-top:1.5px solid rgba(255,255,255,.25);padding-top:{26 if st else 18}px;display:flex;gap:{40 if st else 34}px;align-items:flex-start">
 <div style="flex:1.45">
  <div class="acc" style="font-size:{22 if st else 17}px;font-weight:800;letter-spacing:.16em">+ БОНУС ВЕЧЕРА</div>
  <div style="font-size:{54 if st else 40}px;font-weight:800;line-height:1.02;letter-spacing:-.015em;margin-top:{10 if st else 6}px">Как не ошибиться в&nbsp;людях</div>
  <div class="small" style="margin-top:{12 if st else 8}px;font-size:{24 if st else 17}px">{DESC}</div></div>
 <div style="flex:1">
  <div style="font-size:{22 if st else 17}px;font-weight:800;color:rgba(255,255,255,.6);letter-spacing:.16em">СПИКЕР</div>
  <div style="font-size:{54 if st else 40}px;font-weight:800;line-height:1.02;letter-spacing:-.015em;margin-top:{10 if st else 6}px">Ульяна{'<br>' if st else ' '}Павлова</div>
  <div class="small" style="margin-top:{12 if st else 8}px;font-size:{24 if st else 17}px">эксперт по подбору команд, 25&nbsp;лет практики, 300+&nbsp;сотрудников</div></div>
</div>"""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'


BLUE = ("#4F8BFF", "79,139,255", "#0E1016")
for fmt in ("4x5", "9x16"):
    html = build(fmt)
    (HERE / f"connect-fair-{fmt}.html").write_text(html)
    # синяя версия: тот же макет, другой акцент, свечение и фон
    (HERE / f"connect-fair-blue-{fmt}.html").write_text(
        html.replace(ACC, BLUE[0]).replace("255,122,46", BLUE[1]).replace(BG, BLUE[2]))
print("ok")
