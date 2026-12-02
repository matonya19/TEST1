"""Афиша TEXTURA Talks: живой подкаст — София Моше × Полина Язвенко (4:5 и 9:16).
Стиль по референсу TEXTURA Sense: тёмный фон, тёплое свечение, вырезки рядом, крупный заголовок, имена разрядкой."""
import pathlib

HERE = pathlib.Path(__file__).parent
FF = ''.join(f"@font-face{{font-family:'Onest';src:url(../poster/fonts/onest-{sub}-{w}-normal.woff2) format('woff2');font-weight:{w};unicode-range:{rng}}}"
             for w in (300, 400, 500, 600, 700, 800, 900) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F'), ('cyrillic', 'U+0400-04FF')))
GOLD, BG = "#D6AF5A", "#150709"
# лицо в вырезке: центр (cx, cy) и ширина лица fw, ширина картинки w
SOF = dict(img="sofia_cut.png", cx=532, cy=388, fw=378, w=934)
POL = dict(img="polina_cut_m.png", cx=483, cy=337, fw=255, w=920)

DATE = "03/12"
TIME = "16:00"
PLACE = "Подкаст-студия<br>Kera Space"
TITLE = "Живой подкаст"
SUB = "с Софией Моше"


def place(p, F, fx, fy, z, extra=""):
    s = F / p["fw"]
    return (f'<img src="{p["img"]}" style="position:absolute;left:{fx - p["cx"] * s:.0f}px;top:{fy - p["cy"] * s:.0f}px;'
            f'width:{p["w"] * s:.0f}px;z-index:{z};{extra}">')


def poster(fmt):
    st = fmt == "9x16"
    H = 1920 if st else 1350
    o = 250 if st else 0                       # безопасная зона сторис сверху
    F = 305 if st else 280                     # София — главная, впереди
    FP = 235 if st else 215                    # Полина чуть меньше и за её спиной
    fy = o + (440 if st else 450)
    fade = fy + (460 if st else 380)
    css = FF + f"""*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:{H}px;overflow:hidden}}
body{{font-family:'Onest',sans-serif;color:#fff;background:{BG};position:relative}}
.a{{position:absolute}}
.blob{{position:absolute;border-radius:50%;filter:blur(120px)}}
.nm{{font-size:{50 if st else 44}px;font-weight:700;letter-spacing:.24em;line-height:1.12;text-transform:uppercase}}
.rl{{font-size:{22 if st else 19}px;font-weight:500;letter-spacing:.2em;line-height:1.45;text-transform:uppercase;color:rgba(255,255,255,.8);margin-top:18px}}
"""
    grain = ("<svg class='a' style='inset:0;opacity:.13;mix-blend-mode:overlay;z-index:8' width='1080' height='%d'>"
             "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter>"
             "<rect width='100%%' height='100%%' filter='url(#n)'/></svg>") % H
    body = f"""
<div class="a" style="inset:0;z-index:0;background:
 repeating-linear-gradient(90deg,rgba(0,0,0,0) 0,rgba(0,0,0,.35) 60px,rgba(0,0,0,0) 157px),
 repeating-linear-gradient(90deg,#2a0407 0,#6d0b13 22px,#a8182a 44px,#c42235 52px,#7a0d16 70px,#33050a 96px)"></div>
<div class="a" style="inset:0;z-index:1;background:
 radial-gradient(ellipse 520px 460px at 540px {fy - 40}px,rgba(255,180,120,.42),rgba(255,120,80,.12) 55%,transparent 75%),
 linear-gradient(180deg,rgba(12,3,5,.8),rgba(12,3,5,.15) {o + 340}px,rgba(12,3,5,0) {o + 500}px),
 linear-gradient(90deg,rgba(12,3,5,.75),rgba(12,3,5,0) 28%,rgba(12,3,5,0) 72%,rgba(12,3,5,.75))"></div>
{place(POL, FP, 410, fy - 40, 3, "filter:brightness(.84) saturate(.95) drop-shadow(0 0 30px rgba(0,0,0,.35))")}
{place(SOF, F, 680, fy + 10, 4, "filter:drop-shadow(-22px 0 36px rgba(20,0,0,.55));-webkit-mask-image:linear-gradient(90deg,#000 78%,transparent 99%)")}
<div class="a" style="left:0;right:0;top:{fade - 330}px;bottom:0;z-index:5;background:linear-gradient(180deg,rgba(21,7,9,0),rgba(21,7,9,.85) 210px,{BG} 330px)"></div>
<img class="a" src="textura_talks.png" style="left:70px;top:{o + 60}px;width:{400 if st else 360}px;z-index:6">
<div class="a" style="right:70px;top:{o + 48}px;z-index:6;font-size:{88 if st else 80}px;font-weight:800;color:{GOLD};letter-spacing:-.02em;text-align:right;line-height:1">{DATE}<div style="font-size:{40 if st else 36}px;font-weight:700;color:#fff;margin-top:12px">{TIME}</div><div style="font-size:{22 if st else 19}px;font-weight:600;color:rgba(255,255,255,.8);letter-spacing:.14em;text-transform:uppercase;line-height:1.35;margin-top:10px">{PLACE}</div></div>
<div class="a" style="left:0;right:0;top:{fade - (80 if st else 90)}px;z-index:6;text-align:center">
 <div style="display:inline-flex;align-items:center;gap:14px;border:2px solid {GOLD};border-radius:50px;padding:10px 26px;font-size:{22 if st else 20}px;font-weight:700;letter-spacing:.14em;text-transform:uppercase">
  <span style="width:14px;height:14px;border-radius:50%;background:#FF3B30;box-shadow:0 0 14px #FF3B30"></span>Прямой эфир · зрители в зале</div>
 <div style="margin-top:{30 if st else 24}px;font-size:{106 if st else 100}px;font-weight:900;line-height:.95;letter-spacing:-.03em;text-transform:uppercase">{TITLE}</div>
 <div style="margin-top:18px;font-size:{66 if st else 58}px;font-weight:400;font-style:italic;color:{GOLD};text-transform:uppercase;letter-spacing:.01em;transform:skewX(-8deg)">{SUB}</div>
</div>
<div class="a" style="left:80px;right:80px;bottom:{(250 if st else 60)}px;z-index:6;display:flex;justify-content:space-between">
 <div><div class="nm">Полина<br>Язвенко</div><div class="rl">Медиатренер,<br>основатель TEXTURA</div></div>
 <div style="text-align:right"><div class="nm">София<br>Моше</div><div class="rl">Эксперт по знакомствам<br>и отношениям · США</div></div>
</div>
{grain}"""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'


for fmt in ("4x5", "9x16"):
    (HERE / f"talks-{fmt}.html").write_text(poster(fmt))
print("ok")
