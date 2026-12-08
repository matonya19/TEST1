"""TEXTURA Connect · Тбилиси 10.12 — «Большой нетворкинг» на фоне зала с поднятыми руками, ниже — выступление «Как читать людей»."""
import pathlib

HERE = pathlib.Path(__file__).parent
FF = ''.join(f"@font-face{{font-family:'Onest';src:url(../poster/fonts/onest-{sub}-{w}-normal.woff2) format('woff2');font-weight:{w};unicode-range:{rng}}}"
             for w in (400, 500, 600, 700, 800, 900) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
FF += ''.join(f"@font-face{{font-family:'Playfair';font-style:italic;src:url(../poster/fonts/playfair-display-{sub}-{w}-italic.woff2) format('woff2');font-weight:{w};unicode-range:{rng}}}"
              for w in (400, 500) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
BG = "#0D0907"
GOLD = "linear-gradient(180deg,#F6D9A4 0%,#E9B86E 55%,#C98E45 100%)"
G1 = "#E8B46A"

# параметры раскладки
L = {
    "9x16": dict(H=1920, ph=1180, logo=150, lw=300, hy=660, s1=84, s2=168, s3=134, gap=38,
                 ty=1150, t1=30, t2=78, t3=34, t4=30, dy=1480, d1=120, d2=40, cta=30, ctw=900, ctp=26),
    "4x5": dict(H=1350, ph=820, logo=56, lw=260, hy=370, s1=64, s2=128, s3=104, gap=26,
                ty=800, t1=24, t2=64, t3=30, t4=24, dy=1060, d1=0, d2=36, cta=28, ctw=820, ctp=20),
}


def poster(fmt):
    p = L[fmt]
    H = p["H"]
    css = FF + f"""*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:{H}px;overflow:hidden}}
body{{font-family:'Onest',sans-serif;color:#fff;background:{BG};position:relative}}
.a{{position:absolute}}
.c{{left:0;right:0;text-align:center}}
.gold{{background:{GOLD};-webkit-background-clip:text;background-clip:text;color:transparent}}
.serif{{font-family:'Playfair',serif;font-style:italic;font-weight:400}}
"""
    grain = ("<svg class='a' style='inset:0;opacity:.12;mix-blend-mode:overlay;z-index:9' width='1080' height='%d'>"
             "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter>"
             "<rect width='100%%' height='100%%' filter='url(#n)'/></svg>") % H
    st = fmt == "9x16"
    date_city = (f'<div style="font-size:{p["d1"]}px;font-weight:900;line-height:.9;letter-spacing:-.02em">ТБИЛИСИ</div>' if st else "")
    date_line = ("10 декабря · 19:00 · Ginger Hotel" if st else "Тбилиси · 10 декабря · 19:00 · Ginger Hotel")
    body = f"""
<div class="a" style="left:0;right:0;top:0;height:{p['ph']}px;background:url(crowd.jpg) {'40% 75%' if st else '42% 30%'}/auto {p['ph'] + (420 if st else 40)}px no-repeat;filter:saturate(.9) contrast(1.05) brightness(.82)"></div>
<div class="a" style="left:0;right:0;top:0;height:{p['ph']}px;background:
 linear-gradient(180deg,rgba(13,9,7,.85) 0,rgba(13,9,7,.25) {p['logo'] + 170}px,rgba(13,9,7,.1) 45%,rgba(13,9,7,.75) 78%,{BG} 100%),
 radial-gradient(ellipse 70% 50% at 50% 40%,rgba(255,170,90,.18),transparent 70%)"></div>
<div class="a c" style="top:{p['logo']}px;z-index:5"><img src="textura_word.png" style="width:{p['lw']}px;display:block;margin:0 auto">
 <div style="margin-top:{14 if st else 10}px;font-size:{24 if st else 20}px;font-weight:500;letter-spacing:.62em;padding-left:.62em;color:{G1}">CONNECT</div></div>
<div class="a c" style="top:{p['hy']}px;z-index:5">
 <div class="serif" style="font-size:{p['s1']}px;line-height:1;text-shadow:0 4px 30px rgba(0,0,0,.6)">найди своих</div>
 <div style="font-size:{p['s2']}px;font-weight:900;line-height:.86;letter-spacing:-.035em;margin-top:{p['gap'] // 2}px;text-shadow:0 8px 40px rgba(0,0,0,.5)">БОЛЬШОЙ</div>
 <div class="gold" style="font-size:{p['s3']}px;font-weight:900;line-height:.95;letter-spacing:-.03em;filter:drop-shadow(0 8px 30px rgba(0,0,0,.55))">НЕТВОРКИНГ</div>
</div>
<div class="a c" style="top:{p['ty']}px;z-index:5">
 <div style="display:inline-block;border:1.5px solid {G1};border-radius:40px;padding:{8 if st else 6}px 22px;font-size:{p['t1'] - 6}px;font-weight:700;letter-spacing:.2em;color:{G1}">+ ЛЕКЦИЯ</div>
 <div class="serif" style="font-size:{p['t2']}px;line-height:1.05;margin-top:{18 if st else 12}px">как читать людей</div>
 <div style="font-size:{p['t3']}px;font-weight:600;margin-top:{10 if st else 6}px;color:rgba(255,255,255,.88)">кого впускать в команду, бизнес и жизнь</div>
 <div style="font-size:{p['t4']}px;font-weight:500;margin-top:{14 if st else 10}px;color:rgba(255,255,255,.6)">Полина Язвенко · Ульяна Павлова</div>
</div>
<div class="a" style="left:120px;right:120px;top:{p['dy'] - (40 if st else 26)}px;height:1px;background:linear-gradient(90deg,transparent,rgba(232,180,106,.6),transparent);z-index:5"></div>
<div class="a c" style="top:{p['dy']}px;z-index:5">
 {date_city}
 <div style="font-size:{p['d2']}px;font-weight:600;margin-top:{18 if st else 0}px">{date_line}</div>
 <div style="width:{p['ctw']}px;margin:{28 if st else 20}px auto 0;background:linear-gradient(90deg,#F6D9A4,#E3A85C);color:#1A1008;border-radius:10px;padding:{p['ctp']}px 0;font-size:{p['cta']}px;font-weight:800;letter-spacing:.14em">ВХОД СВОБОДНЫЙ · ПО РЕГИСТРАЦИИ</div>
</div>
{grain}"""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'


for fmt in L:
    (HERE / f"connect-{fmt}.html").write_text(poster(fmt))
print("ok")
