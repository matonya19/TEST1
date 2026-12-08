"""TEXTURA Connect · Тбилиси 10.12 — по референсу «ORGATEC / SAVE THE DATE»: светлый фон, насыщенный фиолетовый
прямоугольник, огромный белый заголовок, полупрозрачный текст с засечками, фото зала внутри, карточка бонуса на краю."""
import pathlib

HERE = pathlib.Path(__file__).parent
FF = ''.join(f"@font-face{{font-family:'Onest';src:url(../poster/fonts/onest-{sub}-{w}-normal.woff2) format('woff2');font-weight:{w};unicode-range:{rng}}}"
             for w in (500, 600, 700, 800, 900) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
FF += ''.join(f"@font-face{{font-family:'PF';src:url(../poster/fonts/playfair-display-{sub}-{w}-normal.woff2) format('woff2');font-weight:{w};unicode-range:{rng}}}"
              for w in (400, 700) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
LIGHT, P1, P2, INK = "#F6F1EC", "#FF7E33", "#E0501A", "#23140C"

L = {
    "9x16": dict(H=1920, hd=200, rt=290, rb=1330, ht=340, h1=134, cy=640, c1=64, gt=750, g1=230, pt=820,
                 ct=1388, cw=860, k=22, t=60, d=29, s=22, ft=1768, f=24, logo=230),
    "4x5": dict(H=1350, hd=48, rt=125, rb=905, ht=165, h1=120, cy=420, c1=52, gt=505, g1=176, pt=560,
                ct=938, cw=840, k=19, t=50, d=23, s=18, ft=1262, f=20, logo=200),
}


def build(fmt):
    p = L[fmt]
    H = p["H"]
    st = fmt == "9x16"
    rh = p["rb"] - p["rt"]
    css = FF + f"""*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:{H}px;overflow:hidden}}
body{{font-family:'Onest',sans-serif;background:{LIGHT};color:{INK};position:relative}}
.a{{position:absolute}}
.rect{{position:absolute;left:70px;right:70px;top:{p['rt']}px;height:{rh}px;overflow:hidden;
 background:linear-gradient(160deg,{P1},{P2});box-shadow:0 40px 80px rgba(160,60,10,.22)}}
.h{{position:absolute;left:0;right:0;text-align:center;color:#fff;font-weight:900;letter-spacing:-.035em;line-height:.86;text-transform:uppercase}}
.ghost{{position:absolute;left:0;right:0;text-align:center;font-family:'PF',serif;font-weight:400;line-height:.86;color:rgba(255,255,255,.34);text-transform:uppercase;letter-spacing:-.01em}}
.card{{position:absolute;left:70px;right:70px;top:{p['ct']}px;text-align:center;z-index:6}}
.lbl{{display:flex;align-items:center;justify-content:center;gap:18px;color:{P2};font-size:{p['k']}px;font-weight:800;letter-spacing:.3em}}
.lbl:before,.lbl:after{{content:"";height:1.5px;width:{90 if st else 70}px;background:{P2};opacity:.6}}
.ct{{font-size:{p['t'] + 6}px;font-weight:900;letter-spacing:-.025em;line-height:1;margin-top:{18 if st else 12}px}}
.cd{{font-size:{p['d']}px;font-weight:500;line-height:1.3;text-wrap:balance;margin-top:{12 if st else 8}px;color:#4A3A30}}
.cs{{font-size:{p['s']}px;font-weight:600;line-height:1.35;margin-top:{14 if st else 10}px;color:#7A6A60}}
.cs b{{color:{P2}}}
"""
    body = f"""
<div class="a" style="left:70px;top:{p['hd'] - (8 if st else 4)}px;z-index:5"><img src="textura_word.png" style="width:{p['logo']}px;display:block;filter:brightness(0)">
 <div style="margin-top:8px;font-size:{17 if st else 15}px;font-weight:700;letter-spacing:.6em;color:{P2}">CONNECT</div></div>
<div class="a" style="right:70px;top:{p['hd']}px;display:flex;align-items:center;gap:12px;font-size:{34 if st else 30}px;font-weight:900;letter-spacing:-.01em;z-index:5">
 <span style="color:{P2}">19:00</span><span style="opacity:.35;font-weight:500">/</span>GINGER HOTEL</div>
<div class="rect">
 <div class="a" style="left:0;right:0;top:{p['pt'] - p['rt']}px;bottom:0;background:url(crowd.jpg) 45% 75%/cover no-repeat;
  -webkit-mask-image:linear-gradient(180deg,transparent 0,#000 48%,#000 100%)"></div>
 <div class="ghost" style="top:{p['gt'] - p['rt']}px;font-size:{p['g1']}px">Найди<br>своих</div>
 <div class="h" style="top:{p['ht'] - p['rt']}px;font-size:{p['h1']}px">Большой<br>нетворкинг</div>
 <div class="h" style="top:{p['cy'] - p['rt']}px;font-size:{p['c1']}px;letter-spacing:-.01em;line-height:1">Тбилиси · 10 декабря</div>
</div>
<div class="card"><div class="lbl">+ БОНУС ВЕЧЕРА</div>
 <div class="ct">Как не ошибиться в людях</div>
 <div class="cd">Анкеты и вопросы, по которым видно, кто перед тобой: в команде, в дружбе и в любви</div>
 <div class="cs">Спикер — <b>Ульяна Павлова</b>, эксперт по подбору команд<br>25 лет практики · 300+ сотрудников</div></div>
<div class="a" style="left:0;right:0;top:{p['ft']}px;text-align:center;font-size:{p['f']}px;font-weight:800;letter-spacing:.1em;color:{P2}">ВХОД СВОБОДНЫЙ · РЕГИСТРАЦИЯ ПО ССЫЛКЕ В ПРОФИЛЕ</div>"""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'


for fmt in L:
    (HERE / f"connect-orange-{fmt}.html").write_text(build(fmt))
print("ok")
