"""TEXTURA Connect · Тбилиси 10.12 — по референсу «ORGATEC / SAVE THE DATE»: светлый фон, насыщенный фиолетовый
прямоугольник, огромный белый заголовок, полупрозрачный текст с засечками, фото зала внутри, карточка бонуса на краю."""
import pathlib

HERE = pathlib.Path(__file__).parent
FF = ''.join(f"@font-face{{font-family:'Onest';src:url(../poster/fonts/onest-{sub}-{w}-normal.woff2) format('woff2');font-weight:{w};unicode-range:{rng}}}"
             for w in (500, 600, 700, 800, 900) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
FF += ''.join(f"@font-face{{font-family:'PF';src:url(../poster/fonts/playfair-display-{sub}-{w}-normal.woff2) format('woff2');font-weight:{w};unicode-range:{rng}}}"
              for w in (400, 700) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
LIGHT, P1, P2, INK = "#EFEBF6", "#8A4DFF", "#5B1FD8", "#1E0B4A"

L = {
    "9x16": dict(H=1920, hd=200, rt=290, rb=1450, ht=340, h1=134, cy=640, c1=64, gt=740, g1=240, pt=880,
                 ct=1345, cw=860, k=22, t=60, d=29, s=22, ft=1770, f=24, logo=230),
    "4x5": dict(H=1350, hd=48, rt=125, rb=1010, ht=165, h1=120, cy=420, c1=52, gt=500, g1=190, pt=600,
                ct=905, cw=840, k=19, t=50, d=23, s=18, ft=1262, f=20, logo=200),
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
 background:linear-gradient(160deg,{P1},{P2});box-shadow:0 40px 80px rgba(60,20,140,.25)}}
.h{{position:absolute;left:0;right:0;text-align:center;color:#fff;font-weight:900;letter-spacing:-.035em;line-height:.86;text-transform:uppercase}}
.ghost{{position:absolute;left:0;right:0;text-align:center;font-family:'PF',serif;font-weight:400;line-height:.86;color:rgba(255,255,255,.34);text-transform:uppercase;letter-spacing:-.01em}}
.card{{position:absolute;left:{(1080 - p['cw']) // 2}px;width:{p['cw']}px;top:{p['ct']}px;background:#fff;border-radius:{26 if st else 22}px;
 padding:{30 if st else 22}px {38 if st else 30}px;box-shadow:0 30px 60px rgba(40,10,110,.28);z-index:6;text-align:center}}
.lbl{{display:inline-block;background:{P2};color:#fff;font-size:{p['k']}px;font-weight:800;letter-spacing:.12em;padding:{8 if st else 6}px 18px;border-radius:6px}}
.ct{{font-size:{p['t']}px;font-weight:900;letter-spacing:-.025em;line-height:1;margin-top:{16 if st else 12}px}}
.cd{{font-size:{p['d']}px;font-weight:500;line-height:1.3;margin-top:{12 if st else 8}px;color:#3A2A66}}
.cs{{font-size:{p['s']}px;font-weight:700;line-height:1.35;margin-top:{14 if st else 10}px;color:#6B5A99}}
.cs b{{color:{P2}}}
"""
    body = f"""
<div class="a" style="left:70px;top:{p['hd'] - (8 if st else 4)}px;z-index:5"><img src="textura_word.png" style="width:{p['logo']}px;display:block;filter:brightness(0) saturate(100%) invert(8%) sepia(60%) saturate(4000%) hue-rotate(255deg) brightness(70%)">
 <div style="margin-top:8px;font-size:{17 if st else 15}px;font-weight:700;letter-spacing:.6em;color:{P2}">CONNECT</div></div>
<div class="a" style="right:70px;top:{p['hd']}px;display:flex;align-items:center;gap:12px;font-size:{34 if st else 30}px;font-weight:900;letter-spacing:-.01em;z-index:5">
 <span style="background:{P2};color:#fff;padding:4px 12px;font-size:.82em">19:00</span>GINGER HOTEL</div>
<div class="rect">
 <div class="a" style="left:0;right:0;top:{p['pt'] - p['rt']}px;bottom:0;background:url(crowd.jpg) 45% 70%/auto {int((p['rb'] - p['pt']) * 1.35)}px no-repeat;
  -webkit-mask-image:linear-gradient(180deg,transparent 0,#000 48%,#000 100%)"></div>
 <div class="ghost" style="top:{p['gt'] - p['rt']}px;font-size:{p['g1']}px">Найди<br>своих</div>
 <div class="h" style="top:{p['ht'] - p['rt']}px;font-size:{p['h1']}px">Большой<br>нетворкинг</div>
 <div class="h" style="top:{p['cy'] - p['rt']}px;font-size:{p['c1']}px;letter-spacing:-.01em;line-height:1">Тбилиси · 10 декабря</div>
</div>
<div class="card"><span class="lbl">+ БОНУС ВЕЧЕРА</span>
 <div class="ct">Как не ошибиться в людях</div>
 <div class="cd">Анкеты и вопросы, по которым видно, кто перед тобой: в команде, в дружбе и в любви</div>
 <div class="cs">Спикер — <b>Ульяна Павлова</b>, эксперт по подбору команд<br>25 лет практики · 300+ сотрудников</div></div>
<div class="a" style="left:0;right:0;top:{p['ft']}px;text-align:center;font-size:{p['f']}px;font-weight:800;letter-spacing:.1em;color:{P2}">ВХОД СВОБОДНЫЙ · РЕГИСТРАЦИЯ ПО ССЫЛКЕ В ПРОФИЛЕ</div>"""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'


for fmt in L:
    (HERE / f"connect-purple-{fmt}.html").write_text(build(fmt))
print("ok")
