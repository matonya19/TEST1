"""Презентация вечера «Сила сообществ»: слайды сообществ в новом стиле (1920x1080).
Тёмная основа + у каждого сообщества свой акцентный цвет. Тексты — из исходной презентации, фото/QR — оттуда же."""
import pathlib, json

HERE = pathlib.Path(__file__).parent
OUT = HERE / "deck_batumi"; OUT.mkdir(exist_ok=True)
LOGO = (HERE.parent / "co-logo-white.svg").read_text().replace('width="77"', 'width="96"').replace('height="38"', 'height="47"')
FF = ''.join(f"@font-face{{font-family:'Onest';src:url(../../poster/fonts/onest-{sub}-{w}-normal.woff2) format('woff2');font-weight:{w};unicode-range:{rng}}}"
             for w in (400, 500, 600, 700, 800, 900) for sub, rng in (('latin', 'U+0000-00FF,U+2000-206F,U+2190-21FF'), ('cyrillic', 'U+0400-04FF')))
INK, BG = "#120A22", "#0B0812"


def css(A):
    return FF + f"""*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px;overflow:hidden}}
body{{font-family:'Onest',sans-serif;background:{BG};color:#fff;position:relative}}
.a{{position:absolute}}
.glow{{position:absolute;border-radius:50%;filter:blur(140px);background:{A};opacity:.20}}
/* фоновый мотив — контурные буквы бренда, а не заливка: читаются как буквы, не спорят с фото */
.giant{{position:absolute;font-weight:900;line-height:.8;letter-spacing:-.05em;color:transparent;-webkit-text-stroke:2px {A}66;white-space:nowrap;z-index:1}}
.top{{position:absolute;left:96px;right:96px;top:64px;display:flex;justify-content:space-between;align-items:center;z-index:9}}
.top .brand{{display:flex;align-items:center;gap:14px;font-size:32px;font-weight:500}}
.meta{{font-size:18px;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:rgba(255,255,255,.45)}}
.foot{{position:absolute;left:96px;right:96px;bottom:48px;display:flex;justify-content:space-between;z-index:9}}
.ph{{position:absolute;border-radius:40px;overflow:hidden;z-index:3;background:#1C1530}}
.ph img{{width:100%;height:100%;object-fit:cover;display:block}}
.kick{{font-size:20px;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:{A}}}
.h{{font-weight:900;letter-spacing:-.035em;line-height:.92;text-transform:uppercase}}
.col{{position:absolute;z-index:5;display:flex;flex-direction:column}}
.lbl{{font-size:.62em;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:{A};margin-bottom:.55em}}
.txt{{font-size:1em;line-height:1.4;color:rgba(255,255,255,.88);font-weight:400}}
.sec{{padding:1em 0;border-top:1.5px solid rgba(255,255,255,.10)}}
.sec:first-child{{border-top:none;padding-top:0}}
.card{{background:#17121F;border:1.5px solid {A}40;border-radius:32px;padding:40px 44px}}
.pill{{display:inline-block;border-radius:60px;padding:12px 26px;font-size:24px;font-weight:700;margin:0 10px 12px 0}}
.pill.f{{background:{A};color:{INK}}}
.pill.o{{border:2px solid {A}88;background:{A}18}}
.qr{{background:#fff;border-radius:28px;overflow:hidden;padding:22px}}
.qr img{{width:100%;height:100%;object-fit:contain;display:block}}
.row{{display:flex;gap:24px;line-height:1.55}}
.row b{{flex:none;width:6.4em;color:{A};font-weight:700}}
"""


FIT = """<script>document.fonts.ready.then(()=>{document.querySelectorAll('[data-fit]').forEach(e=>{
let s=parseFloat(e.dataset.fit);e.style.fontSize=s+'px';const max=parseFloat(e.dataset.max);
while(e.scrollHeight>max&&s>24){s-=1;e.style.fontSize=s+'px'}})});</script>"""


def page(A, body, motif="Co.", footleft="Найди своих", brand=True):
    glow = ('<div class="glow" style="left:1200px;top:-300px;width:1000px;height:760px"></div>'
            '<div class="glow" style="left:-360px;top:700px;width:900px;height:700px;opacity:.12"></div>')
    top = (f'<div class="top"><div class="brand">{LOGO if brand else ""}<span>{"Batumi" if brand else ""}</span></div>'
           f'<div class="meta">Сила сообществ · 30.11</div></div>')
    foot = f'<div class="foot"><div class="meta">{footleft}</div><div class="meta">cospace.world</div></div>'
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css(A)}</style></head><body>{glow}'
            f'{motif}{top}{body}{foot}{FIT}</body></html>')


def secs(items):
    out = []
    for lbl, t in items:
        l = f'<div class="lbl">{lbl}</div>' if lbl else ""
        out.append(f'<div class="sec">{l}<div class="txt">{t}</div></div>')
    return "".join(out)


CO = '<div class="giant" style="right:-40px;bottom:-60px;font-size:720px">Co.</div>'


# сетка: поля 96, контент 96..1824, верх контента 176, низ 976
def founder(A, first, last, community, items, photo, letter, pos="50% 25%", kick="Основатель сообщества"):
    nm = max(len(first), len(last))
    fs = 124 if nm <= 10 else (104 if nm <= 14 else 84)
    return page(A, f"""
<div class="ph" style="left:96px;top:176px;width:760px;height:800px"><img src="../img/{photo}" style="object-position:{pos}"></div>
<div class="col" style="left:920px;right:96px;top:176px;height:800px;justify-content:space-between">
<div><div class="kick">{kick}</div>
<div class="h" style="font-size:{fs}px;margin-top:22px">{first}<br><span style="color:{A}">{last}</span></div>
<div style="margin-top:28px"><span class="pill f" style="font-size:26px;padding:14px 30px">{community}</span></div></div>
<div class="card" data-fit="32" data-max="420">{secs(items)}</div></div>""", CO)


def about(A, name, tagline, items, photo, letter, pos="50% 50%", photo2=None, kick="О сообществе", qr=None, qrpos=(400, 440, 200)):
    if photo2:
        ph = (f'<div class="ph" style="left:96px;top:176px;width:600px;height:560px"><img src="../img/{photo}" style="object-position:{pos}"></div>'
              f'<div class="ph" style="left:720px;top:176px;width:336px;height:560px"><img src="../img/{photo2}"></div>')
    elif photo:
        ph = f'<div class="ph" style="left:96px;top:176px;width:960px;height:560px"><img src="../img/{photo}" style="object-position:{pos}"></div>'
    else:
        ph = (f'<div class="ph" style="left:96px;top:176px;width:960px;height:560px;background:#1C1530;border:1.5px solid {A}40;display:flex;align-items:center;justify-content:center">'
              f'<div style="font-weight:900;font-size:{min(200, int(1500 / max(6, len(name))))}px;letter-spacing:-.04em;color:{A};line-height:.9;text-align:center;padding:0 40px">{name.upper()}</div></div>')
    tg = f'<div class="txt" style="font-size:28px;margin-top:14px;color:rgba(255,255,255,.65)">{tagline}</div>' if tagline else ""
    nfs = 84 if len(name) <= 16 else 64
    return page(A, f"""
{ph}
<div class="col" style="left:96px;width:960px;top:776px"><div class="kick">{kick}</div>
<div class="h" style="font-size:{nfs}px;margin-top:14px">{name}</div>{tg}</div>
<div class="col" data-fit="32" data-max="{qrpos[2] if qr else 800}" style="left:1120px;right:96px;top:176px">{secs(items)}</div>{qr_badge(qr[0], qr[1], 1120, qrpos[0], qrpos[1]) if qr else ""}""", CO)


def join(A, name, first, rows, qr, caption="Страница на Co.Space"):
    r = "".join(f'<div class="row"><b>{k}</b><span>{v}</span></div>' for k, v in rows)
    cap = f'<div class="kick" style="margin-top:22px;text-align:center;color:rgba(255,255,255,.6)">{caption}</div>' if caption else ""
    motif = '<div class="giant" style="right:96px;bottom:92px;font-size:150px">НАЙДИ СВОИХ</div>'
    return page(A, f"""
<div class="col" style="left:96px;width:1060px;top:176px"><div class="kick">{name}</div>
<div class="h" style="font-size:100px;margin-top:20px">Как<br><span style="color:{A}">присоединиться</span></div>
<div data-fit="32" data-max="470" style="margin-top:40px">
<div class="sec"><div class="lbl">Первый шаг</div><div class="txt">{first}</div></div>
<div class="sec"><div class="lbl">Где нас найти</div><div class="txt">{r}</div></div></div></div>
<div class="col" style="left:1264px;width:560px;top:200px"><div class="qr" style="width:560px;height:560px"><img src="../img/{qr}"></div>{cap}</div>""", motif, "Наведи камеру на QR")


def single(A, name, tags, items, join_t, photo, qr, letter, pos="50% 50%", fit=False):
    pills = "".join(f'<span class="pill {"f" if i == 0 else "o"}">{t}</span>' for i, t in enumerate(tags))
    bg = 'background:#fff;padding:36px;' if fit else ''
    return page(A, f"""
<div class="ph" style="left:96px;top:176px;width:840px;height:560px;{bg}"><img src="../img/{photo}" style="object-position:{pos};{'object-fit:contain' if fit else ''}"></div>
<div class="col" style="left:96px;width:840px;top:776px"><div class="h" style="font-size:76px">{name}</div>
<div style="margin-top:22px">{pills}</div></div>
<div class="col" data-fit="32" data-max="500" style="left:1000px;right:96px;top:176px">{secs(items)}</div>
<div class="col" style="left:1000px;right:96px;top:716px;height:260px;flex-direction:row;gap:40px;align-items:flex-end">
<div class="qr" style="width:260px;height:260px;padding:14px;flex:none"><img src="../img/{qr}"></div>
<div style="padding-bottom:6px"><div class="kick">Как вступить</div><div class="txt" style="margin-top:12px;font-size:28px;word-break:break-word">{join_t}</div></div></div>""", CO)



def cover(A):
    motif = '<div class="giant" style="right:-30px;bottom:-70px;font-size:430px">Co.</div>'
    logo = LOGO.replace('width="96"', 'width="150"').replace('height="47"', 'height="74"')
    return page(A, f"""
<div class="a" style="left:1000px;top:0;right:0;bottom:0;background:url(../../poster/audience.jpg) 40% 50%/cover;filter:grayscale(.3) brightness(.55);
 -webkit-mask-image:linear-gradient(90deg,transparent,#000 45%);z-index:0"></div>
<div class="col" style="left:96px;top:210px;width:1100px">
<div style="display:flex;align-items:center;gap:36px">{logo}</div>
<div class="kick" style="margin-top:70px">Вечер сообществ Батуми</div>
<div class="h" style="font-size:190px;margin-top:22px;line-height:.86">Сила<br><span style="color:{A}">сообществ</span></div>
<div style="margin-top:54px;display:flex;gap:16px;flex-wrap:wrap">
<span class="pill f" style="font-size:30px;padding:16px 34px">30 ноября</span>
<span class="pill o" style="font-size:30px;padding:16px 34px">Батуми</span></div></div>""", "", brand=False)


def founder_stats(A, first, last, community, desc, stats, photo, pos="50% 20%", kick="Ведёт вечер", qr=None):
    st = "".join(f'<div style="flex:1"><div style="font-size:84px;font-weight:900;letter-spacing:-.03em;color:{A};line-height:1">{n}</div>'
                 f'<div style="font-size:24px;line-height:1.3;color:rgba(255,255,255,.7);margin-top:10px">{t}</div></div>' for n, t in stats)
    return page(A, f"""
<div class="ph" style="left:96px;top:176px;width:760px;height:800px"><img src="../img/{photo}" style="object-position:{pos}"></div>
<div class="col" style="left:920px;right:96px;top:176px;height:800px;justify-content:space-between">
<div><div class="kick">{kick}</div>
<div class="h" style="font-size:124px;margin-top:22px">{first}<br><span style="color:{A}">{last}</span></div>
<div style="margin-top:28px"><span class="pill f" style="font-size:26px;padding:14px 30px">{community}</span></div>
<div class="txt" style="font-size:30px;margin-top:30px">{desc}</div></div>
<div style="display:flex;gap:40px;border-top:1.5px solid rgba(255,255,255,.12);padding-top:34px">{st}</div></div>{qr_badge(qr[0], qr[1], 600, 640, 230) if qr else ""}""", CO)



def max_who(A):
    bl = "".join(f'<div style="display:flex;gap:22px;padding:14px 0;border-top:1.5px solid rgba(255,255,255,.10)"><span style="color:{A};font-weight:800">—</span><span>{t}</span></div>'
                 for t in ["Предприниматель, основатель Co.", "Создавал коливинги и сообщества в Турции.",
                           "Развивает глобальную экосистему community hubs.", "Строит Y Mirissa — жилой комплекс с community hub на Шри-Ланке."])
    return page(A, f"""
<div class="ph" style="left:96px;top:176px;width:760px;height:800px"><img src="../img/max_portrait2.jpg" style="object-position:50% 25%"></div>
<div class="col" style="left:920px;right:96px;top:176px;height:800px;justify-content:space-between">
<div><div class="kick">Основатель Co.</div>
<div class="h" style="font-size:124px;margin-top:22px">Макс<br><span style="color:{A}">Заикин</span></div>
<div class="txt" style="font-size:36px;margin-top:26px;color:#fff;font-weight:500">Создаёт инфраструктуру нового образа жизни</div></div>
<div class="txt" style="font-size:28px">{bl}</div>
<div style="display:flex;gap:14px;flex-wrap:wrap"><span class="pill f">Недвижимость</span><span class="pill o">×</span><span class="pill f">Сообщества</span><span class="pill o">×</span><span class="pill f">Технологии</span></div></div>{qr_badge("qr_max_ig.png", "Instagram", 600, 640, 230)}""", CO)


def what_co(A):
    cards = [("Сообщества", "Люди по интересам и ценностям"), ("Города", "Локальная инфраструктура жизни"),
             ("Хабы", "Пространства для жизни и работы"), ("События", "Знакомства и новый опыт")]
    c = "".join(f'<div class="card" style="flex:1;padding:36px 36px 40px"><div style="font-size:64px;font-weight:900;color:{A};line-height:1;letter-spacing:-.04em">0{i + 1}</div>'
                f'<div style="font-size:40px;font-weight:800;margin-top:26px;letter-spacing:-.02em">{t}</div>'
                f'<div class="txt" style="font-size:26px;margin-top:12px;color:rgba(255,255,255,.7)">{d}</div></div>' for i, (t, d) in enumerate(cards))
    return page(A, f"""
<div class="col" style="left:96px;right:96px;top:176px"><div class="kick">Что такое Co.</div>
<div class="h" style="font-size:132px;margin-top:22px">Найди своих.<br><span style="color:{A}">Найдёшь своё.</span></div>
<div class="txt" style="font-size:36px;margin-top:30px;color:#fff">Глобальная экосистема людей, сообществ и пространств.</div></div>
<div class="a" style="left:96px;right:96px;top:690px;display:flex;gap:28px;z-index:5">{c}</div>""", CO)


def power(A):
    items = ["Сообщества и их лидеры", "Хабы и пространства", "Люди, идеи и возможности"]
    it = "".join(f'<div style="display:flex;align-items:center;gap:28px;padding:26px 0;border-top:1.5px solid rgba(255,255,255,.12)">'
                 f'<span style="width:22px;height:22px;border-radius:50%;background:{A};flex:none"></span><span style="font-size:40px;font-weight:700">{t}</span></div>' for t in items)
    motif = '<div class="giant" style="right:-30px;bottom:-70px;font-size:430px">Co.</div>'
    return page(A, f"""
<div class="col" style="left:96px;width:900px;top:176px"><div class="kick">Сила сообществ</div>
<div class="h" style="font-size:124px;margin-top:22px;line-height:.86">Сила<br><span style="color:{A}">сообществ</span></div>
<div class="txt" style="font-size:36px;margin-top:34px;color:#fff">Объединяем тех, кто создаёт среду города.</div></div>
<div class="col" style="left:1120px;right:96px;top:250px">{it}<div style="border-top:1.5px solid rgba(255,255,255,.12)"></div></div>
<div class="a" style="left:96px;top:800px;z-index:5"><span class="pill f" style="font-size:40px;padding:22px 44px">Не конкурировать. Объединяться.</span></div>""", motif)



def statement(A, l1, l2, kick=""):
    motif = '<div class="giant" style="right:-30px;bottom:-70px;font-size:430px">Co.</div>'
    k = f'<div class="kick">{kick}</div>' if kick else ""
    return page(A, f"""
<div class="col" style="left:96px;right:96px;top:0;bottom:0;justify-content:center">{k}
<div class="h" style="font-size:150px;margin-top:26px;line-height:.9">{l1}</div>
<div class="h" style="font-size:150px;line-height:.9;color:{A}">{l2}</div></div>""", motif)


def speaker(A, first, last, org, topic, photo, pos="50% 20%"):
    return page(A, f"""
<div class="ph" style="left:96px;top:176px;width:760px;height:800px"><img src="../img/{photo}" style="object-position:{pos}"></div>
<div class="col" style="left:920px;right:96px;top:176px;height:800px;justify-content:space-between">
<div><div class="kick">Спикер</div>
<div class="h" style="font-size:124px;margin-top:22px">{first}<br><span style="color:{A}">{last}</span></div>
<div style="margin-top:28px"><span class="pill f" style="font-size:28px;padding:14px 30px">{org}</span></div></div>
<div><div class="lbl" style="font-size:20px">Тема выступления</div>
<div class="h" style="font-size:64px;line-height:1">{topic}</div></div></div>""", CO)


def em_founder(A):
    return page(A, f"""
<div class="ph" style="left:96px;top:176px;width:760px;height:800px;background:{A};display:flex;align-items:center;justify-content:center">
<div style="font-weight:900;font-size:120px;letter-spacing:-.04em;color:{INK};line-height:.9;text-align:center">Event<br>Mates</div></div>
<div class="col" style="left:920px;right:96px;top:176px;height:800px;justify-content:space-between">
<div><div class="kick">Основатель EventMates</div>
<div class="h" style="font-size:124px;margin-top:22px">Максим<br><span style="color:{A}">Муратов</span></div>
<div style="margin-top:28px"><span class="pill f" style="font-size:28px;padding:14px 30px">EventMates</span></div></div>
<div class="card" data-fit="30" data-max="440">{secs([("Кто я", "Основатель EventMates, IT-архитектор и разработчик."),
 ("Зачем я создал проект", "Чтобы участники находили единомышленников, партнёров и новые возможности для сотрудничества.")])}</div></div>""", CO)


def em_product(A):
    cards = [("AI-нетворкинг", "Поиск людей с учётом интересов и целей участников."),
             ("Регистрация и бейджи", "Печать именных бейджей прямо на входе."),
             ("Программа и активности", "Расписание, рассадка, опросы и обратная связь.")]
    c = "".join(f'<div class="card" style="flex:1;padding:32px 34px"><div style="font-size:56px;font-weight:900;color:{A};line-height:1">0{i+1}</div>'
                f'<div style="font-size:34px;font-weight:800;margin-top:20px">{t}</div><div class="txt" style="font-size:24px;margin-top:10px;color:rgba(255,255,255,.72)">{d}</div></div>'
                for i, (t, d) in enumerate(cards))
    return page(A, f"""
<div class="col" style="left:96px;width:1060px;top:176px"><div class="kick">EventMates</div>
<div class="h" style="font-size:72px;margin-top:20px">Больше полезных знакомств.<br><span style="color:{A}">Меньше рутины для организатора.</span></div></div>
<div class="a" style="left:96px;width:1060px;top:520px;display:flex;gap:24px;z-index:5">{c}</div>
<div class="a txt" style="left:96px;width:1060px;top:880px;font-size:24px;color:rgba(255,255,255,.6);z-index:5">Скоро: привлечение новых участников — персональные рекомендации ваших событий по интересам.</div>
<div class="card" style="position:absolute;left:1230px;right:96px;top:176px;height:800px;z-index:5;display:flex;flex-direction:column;justify-content:space-between">
<div><div class="lbl" style="font-size:20px">Организаторам сообществ и событий</div>
<div style="font-size:40px;font-weight:800;line-height:1.1">Попробуйте EventMates на вашем следующем мероприятии.</div>
<div class="txt" style="font-size:24px;margin-top:20px">Для мероприятий со свободным входом до 100 участников — <b style="color:{A}">0 ₾</b></div></div>
<div class="txt" style="font-size:28px;line-height:1.7"><div><span style="color:{A};font-weight:700">Telegram</span>&nbsp; @muratov_m_a</div>
<div><span style="color:{A};font-weight:700">Телефон</span>&nbsp; +995 551 126 537</div><div><span style="color:{A};font-weight:700">Сайт</span>&nbsp; eventmates.io</div></div></div>""", CO)



def gallery(A, name, imgs):
    # 7 фото мозаикой: сетка 4 колонки x 2 ряда, первое фото — 2x2
    pos = [(0, 0, 2, 2), (2, 0, 1, 1), (3, 0, 1, 1), (2, 1, 1, 1), (3, 1, 1, 1)]
    cw, ch, g, x0, y0 = 438, 300, 16, 96, 176
    t = ""
    for (c, r, w, h), im in zip(pos, imgs):
        t += (f'<div class="ph" style="left:{x0 + c * (cw + g)}px;top:{y0 + r * (ch + g)}px;width:{w * cw + (w - 1) * g}px;'
              f'height:{h * ch + (h - 1) * g}px;border-radius:28px"><img src="../img/{im}"></div>')
    return page(A, f"""{t}
<div class="col" style="left:96px;width:1400px;top:820px"><div class="kick">Как это выглядит</div>
<div class="h" style="font-size:84px;margin-top:14px">{name}</div></div>""", CO)



def networking_qr(A):
    motif = '<div class="giant" style="left:80px;bottom:96px;font-size:150px">НАЙДИ СВОИХ</div>'
    steps = ["Наведи камеру на QR", "Зарегистрируйся в EventMates", "Заполни интересы — приложение подскажет, с кем познакомиться"]
    st = "".join(f'<div style="display:flex;gap:26px;align-items:flex-start;padding:22px 0;border-top:1.5px solid rgba(255,255,255,.10)">'
                 f'<span style="font-size:44px;font-weight:900;color:{A};line-height:1;width:50px">{i+1}</span><span style="font-size:34px;font-weight:600;line-height:1.25">{t}</span></div>'
                 for i, t in enumerate(steps))
    return page(A, f"""
<div class="col" style="left:96px;width:1060px;top:176px"><div class="kick">Нетворкинг · EventMates</div>
<div class="h" style="font-size:96px;margin-top:22px">Ты уже<br><span style="color:{A}">зарегистрирован?</span></div>
<div style="margin-top:44px">{st}</div></div>
<div class="col" style="left:1264px;width:560px;top:200px"><div class="qr" style="width:560px;height:560px"><img src="../img/qr_eventmates_batumi.png"></div>
<div class="kick" style="margin-top:22px;text-align:center;color:rgba(255,255,255,.6)">Регистрация на нетворкинг</div></div>""", motif, "Наведи камеру на QR")



def qr_badge(img, label, left, top, size=230):
    return (f'<div class="a" style="left:{left}px;top:{top}px;width:{size}px;z-index:6;text-align:center">'
            f'<div style="background:#fff;border-radius:24px;padding:12px;box-shadow:0 20px 40px rgba(0,0,0,.45)">'
            f'<img src="../img/{img}" style="width:100%;display:block;border-radius:12px"></div>'
            f'<div class="meta" style="margin-top:12px;color:rgba(255,255,255,.75)">{label}</div></div>')



def follow2(A):
    return page(A, f"""
<div class="col" style="left:96px;width:700px;top:176px"><div class="kick">Подписывайся</div>
<div class="h" style="font-size:110px;margin-top:22px">Будь<br><span style="color:{A}">на связи</span></div>
<div class="txt" style="font-size:32px;margin-top:30px">Анонсы встреч и сообществ Батуми — в Instagram Co.Batumi. Обучение публичным выступлениям — в TEXTURA.</div></div>
<div class="a" style="left:860px;top:200px;width:440px;z-index:5;text-align:center"><div class="qr" style="padding:18px"><img src="../img/bat_s3_0.png" style="height:auto"></div></div>
<div class="a" style="left:1384px;top:200px;width:440px;z-index:5;text-align:center"><div class="qr" style="padding:18px"><img src="../img/bat_s3_1.png" style="height:auto"></div></div>""", CO)


def photographer(A):
    return page(A, f"""
<div class="ph" style="left:96px;top:176px;width:620px;height:800px"><img src="../img/maria.jpg" style="object-position:50% 30%"></div>
<div class="col" style="left:780px;width:560px;top:176px;height:800px;justify-content:space-between">
<div><div class="kick">Фотограф вечера</div>
<div class="h" style="font-size:124px;margin-top:22px">Мария</div>
<div style="margin-top:28px"><span class="pill f" style="font-size:26px;padding:14px 30px">Видеограф · фотограф</span></div></div>
<div class="txt" style="font-size:30px">
<div class="sec"><div class="lbl" style="font-size:20px">Снимаю</div>репортажи мероприятий и событий</div>
<div class="sec"><div class="lbl" style="font-size:20px">Делаю</div>рекламу и контент для заведений, мастеров и экспертов</div></div></div>
<div class="col" style="left:1404px;width:420px;top:300px"><div class="qr" style="width:420px;height:420px">{'<img src="../img/maria_qr.png">' if (HERE/'img'/'maria_qr.png').exists() else '<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;color:#120A22;font-size:26px;font-weight:700;text-align:center">QR Марии</div>'}</div>
<div class="kick" style="margin-top:20px;text-align:center;color:rgba(255,255,255,.6)">Фото с вечера — здесь</div></div>""", CO)



_sp = speaker
def speaker(A, *a, **k):
    return _sp(A, *a, **k).replace("</body>", qr_badge("bat_s12_1.png", "Instagram", 600, 640, 230) + "</body>") if a and a[0] == "Лаша" else _sp(A, *a, **k)
# ---------------- контент
S = []
A = "#A874FF"
S += [("00-cover", cover(A)),
      ("00b-net", networking_qr(A)),
      ("00c-follow", follow2(A)),
      ("00d-photo", photographer(A)),
      ("pol-1", founder_stats(A, "Полина", "Язвенко", "TEXTURA",
        "Предприниматель, тренер по публичным выступлениям, эксперт по публичности и медийности. Основатель онлайн-школы TEXTURA с образовательной лицензией.",
        [("500+", "спикеров обучено за 5 лет"), ("30+", "тренингов и программ"), ("3 года", "в прямом эфире на ТВ")],
        "polina_portrait.jpg", "50% 18%", qr=("qr_polina_ig.png", "Instagram"))),
      ("pol-2", about(A, "JB Glamping", "Глэмпинг в Грузии",
        [("Кто", "Полина Язвенко — сооснователь JB Glamping вместе с мужем"),
         ("Что это", "Глэмпинг в Грузии: купола посреди зелёных полей с видом на горы")],
        "bat_s5_1.jpg", "G", "50% 50%", kick="Сооснователь", qr=("bat_s5_2.png", "Instagram"), qrpos=(520, 320, 300))),
      ("tex-1", about(A, '<img src="../img/textura_white.png" style="height:64px;display:block;margin:6px 0 4px">', "",
        [("О сообществе", "Сообщество людей, которые создают компании, запускают проекты, инвестируют, строят личные бренды и влияют на рынок.")],
        "textura_stage.jpg", "T", "50% 50%", qr=("qr_textura_big.png", "TEXTURA"))),
      ("max-1", max_who(A)),
      ("max-2", what_co(A)),

      ("st-1", statement(A, "Люди для людей.", "Для всего остального есть технологии.")),
      ("st-2", statement(A, "Люди. Идеи.", "Возможности.")),
      ("lasha", speaker(A, "Лаша", "Чхенкели", "TBC Bank", "Банковские возможности для экспатов", "lasha.jpg", "50% 15%"))]


# ---------------- спикеры Батуми (инфо из присланной презентации) ----------------
def F(first, last, comm, who, about_, photo, pos="50% 25%", kick="Основатель сообщества"):
    items = [(None, who), (None, about_)]
    return founder(A, first, last, comm, items, "bs/" + photo, "B", pos, kick=kick)
def AB(name, tag, mis, do, who, photo, pos="50% 50%"):
    h = about(A, name, tag, [("Наша миссия", mis), ("Что делаем вместе", do), ("Для кого мы", who)], ("bs/" + photo) if photo else None, "B", pos)
    if photo and photo.startswith("s18"):
        h = h.replace('<img src="../img/bs/s18_8_10.png"', '<img src="../img/bs/s18_8_10.png" style="object-fit:contain;background:#fff;padding:80px"')
    return h
def J(name, first, rows, qr):
    return join(A, name, first, rows, "bs/" + qr, "Страница на Co.Space" if qr.startswith("cs_") else "Наведи камеру") if qr else join_noqr(name, first, rows)
def join_noqr(name, first, rows):
    r = "".join(f'<div class="row"><b>{k}</b><span>{v}</span></div>' for k, v in rows)
    motif = '<div class="giant" style="right:96px;bottom:92px;font-size:150px">НАЙДИ СВОИХ</div>'
    return page(A, f"""
<div class="col" style="left:96px;width:1500px;top:176px"><div class="kick">{name}</div>
<div class="h" style="font-size:100px;margin-top:20px">Как <span style="color:{A}">присоединиться</span></div>
<div data-fit="34" data-max="500" style="margin-top:50px;max-width:1200px">
<div class="sec"><div class="lbl">Первый шаг</div><div class="txt">{first}</div></div>
<div class="sec"><div class="lbl">Где нас найти</div><div class="txt">{r}</div></div></div></div>""", motif)

def J2(name, first, rows, qa, la, qb, lb):
    r = "".join(f'<div class="row"><b>{k}</b><span>{v}</span></div>' for k, v in rows)
    motif = '<div class="giant" style="right:96px;bottom:92px;font-size:120px">НАЙДИ СВОИХ</div>'
    q = lambda img, lab, x: (f'<div class="col" style="left:{x}px;width:380px;top:230px"><div class="qr" style="width:380px;height:380px;padding:18px"><img src="../img/bs/{img}"></div>'
                             f'<div class="kick" style="margin-top:18px;text-align:center;color:rgba(255,255,255,.7)">{lab}</div></div>')
    return page(A, f"""
<div class="col" style="left:96px;width:880px;top:176px"><div class="kick">{name}</div>
<div class="h" style="font-size:76px;margin-top:20px">Как<br><span style="color:{A}">присоединиться</span></div>
<div data-fit="32" data-max="560" style="margin-top:36px">
<div class="sec"><div class="lbl">Первый шаг</div><div class="txt">{first}</div></div>
<div class="sec"><div class="lbl">Где нас найти</div><div class="txt">{r}</div></div></div></div>
{q(qa, la, 1030)}{q(qb, lb, 1444)}""", motif, "Наведи камеру на QR")


SPK = [
 ("mm-1", F("Анна", "Борецкая", "Magic Morning", "Эксперт по маркетингу и продажам, соорганизатор бизнес-форума «Прорыв»",
   "Основала Magic Morning — женское комьюнити Батуми, где рождаются дружба, коллаборации и новые проекты.", "s01_4_6.jpg", "50% 20%", "Основательница сообщества")),
 ("mm-2", AB("Magic Morning", "Женское комьюнити Батуми с 2023 года: больше 600 участниц.",
   "Пространство, где каждая получает знания и знакомства и может сама выступить спикером.",
   "Каждую неделю встречи с экспертами: бизнес, психология, самореализация, красота и личностный рост.",
   "Для женщин Батуми, которые хотят расти, дружить и создавать проекты вместе.", "s02_4_6.jpg")),
 ("mm-3", J("Magic Morning", "Подпишитесь на Instagram сообщества и приходите на ближайшую встречу.",
   [("Instagram", "@magicmorning_batumi"), ("Встречи", "Батуми, каждую неделю")], "cs_mm.png")),
 ("vm-1", F("Евгения", "Любченко", "Вместе", "Женский психолог и инвестор",
   "Организовала «Вместе» — сообщество для женщин-экспатов, где находят своих и поддержку в новой стране.", "s04_4_6.jpg", "50% 25%", "Организатор сообщества")),
 ("vm-2", AB("Вместе", "Сообщество для женщин-экспатов в Батуми.", "Создать место, где можно найти своих и поддержку в новой стране.",
   "Тёплые встречи, выезды и ретриты, мастермайнды, встречи с экспертами и киноклуб.",
   "Для женщин, которые переехали в Батуми и ищут подруг и поддержку.", "s05_4_6.jpg")),
 ("vm-3", J("Вместе", "Наведите камеру на QR — откроется страница сообщества на Co.Space, оттуда можно сразу вступить.",
   [("Co.Space", "cospace.world/ru/communities/vmeste-women-batumi-ge"), ("Встречи", "Батуми")], "cs_vm.png")),
 ("un-1", F("Сергей", "Ермаков", "Unicorn Embassy Batumi", "Маркетолог и предприниматель, инвестиционная курортная недвижимость",
   "Основатель Estexa и клуба Arcturium, сити-лидер Unicorn Embassy Batumi.", "s06_4_6.jpg", "50% 25%", "Сити-лидер сообщества")),
 ("un-2", AB("Unicorn Embassy Batumi", "Соединяем IT-предпринимателей с реальным бизнесом Батуми.",
   "Связать стартапы с реальными заказчиками и задачами бизнеса Батуми.",
   "Митапы с реальным заказчиком: reverse pitch от девелоперов и бизнеса, кастдев, питчи стартапов и разбор от эдвайзеров.",
   "Для IT-предпринимателей и стартапов, а ещё для бизнеса, которому нужны технологические решения.", "un_collage.jpg")),
 ("un-3", J("Unicorn Embassy Batumi", "Вступай в чат Батуми: напиши свой #intro + LinkedIn, найди команду и клиентов, выступи с питчем или докладом. Анонсы встреч — в чате, вход бесплатный.",
   [("Telegram", "t.me/unicornembassy_batumi"), ("Питч", "пиши @CepgeiX в Telegram"), ("Instagram", "@unicorn_embassy"), ("Сайт", "unicornembassy.com")],
   "cs_un.png")),
 ("dom-1", F("Вадим", "Плашков", "Дом", "Коуч, автор книги «Ты и есть Реальность», ведущий подкаста «Честный разговор»",
   "Основал «Дом» — живое и тёплое сообщество людей, которые хотят делать жизнь друг друга больше.", "s08_4_6.jpg", "50% 25%")),
 ("dom-2", AB("Дом", "Где мы собрались — там наш Дом.", "Окружение, в котором появляются настоящая дружба, новые возможности и совместные проекты.",
   "Собираемся у моря, готовим еду, путешествуем, ходим в походы, занимаемся творчеством, играем и воплощаем идеи друг друга.",
   "Для всех, кто хочет создавать новое: не нужно быть экспертом, достаточно желания попробовать.", "s09_4_6.jpg")),
 ("dom-3", J("Дом", "Наведите камеру на QR и заходите в Telegram сообщества.", [("Telegram", "@homebatumilove"), ("Встречи", "Батуми, у моря")], "cs_dom.png")),
 ("kpb-1", F("Ульяна Павлова", "Василина Блинова", "Клуб расширения бизнеса", "Основали клуб в марте 2026 года",
   "Клуб расширения бизнеса — предприниматели помогают предпринимателям расширять бизнес.", "kpb_founders.jpg", "50% 20%", "Основательницы клуба")),
 ("kpb-2", AB("Клуб расширения бизнеса", "Сообщество собственников действующего бизнеса Батуми.",
   "Сильное сообщество реального бизнеса в Батуми, где предприниматели растут вместе.",
   "Мастермайнды, мозговые штурмы, разборы реальных кейсов и выступления действующих предпринимателей.",
   "Для предпринимателей и собственников действующего бизнеса, которые хотят масштабироваться.", "s12_4_6.jpg")),
 ("kpb-3", J("Клуб расширения бизнеса", "Заполните анкету по ссылке в шапке профиля Instagram клуба. Первое посещение бесплатно.",
   [("Встречи", "Каждый вторник, 10:00"), ("Место", "Ресторан «Сенат», Батуми"), ("Посещение", "50 лари, абонемент на 7 встреч — 300 лари")], "cs_kpb.png")),
 ("ts-1", F("Никита Щетько", "Натали Гения", "TechSapiens Community",
   "Никита — IT-профессионал с 15-летним опытом, фаундер и продакт-консультант. Натали — серийный предприниматель и блогер.",
   "TechSapiens — сообщество тех, кто делает IT-продукты в Грузии.", "s14_4_6.jpg", "50% 30%", "Основатели сообщества")),
 ("ts-2", AB("TechSapiens Community", "«В Батуми очень много крутых людей, которые не верят, что в Батуми много классных людей».",
   "Помогать тем, кто делает IT-продукты в Грузии, найти кофаундеров, команду, инвесторов и первых клиентов.",
   "Митапы в Батуми и Тбилиси, питч-баттлы, Traction Camp и выезды в горы.",
   "Фаундерам, инвесторам, разработчикам, дизайнерам и маркетологам, экспатам и местным.", "s15_4_6.jpg")),
 ("ts-3", J("TechSapiens Community", "Подпишитесь на Telegram-канал и Instagram, напишите нам, если есть идея.",
   [("Telegram", "t.me/tech_sapiens"), ("Instagram", "@techsapiens_community"), ("Встречи", "Батуми и иногда Тбилиси")], "cs_ts.png")),
 ("pv-1", F("Ольга", "Потапова", "PROSVET", "Фотограф, арт-директор, креативный продюсер, педагог и наставник творческих людей",
   "Основала PROSVET и ведёт авторский интенсив «Без рамок» о свободе самовыражения.", "s17_4_6.jpg", "50% 25%", "Основательница сообщества")),
 ("pv-2", AB("PROSVET", "Creative Community · Батуми. Пространство на пересечении творчества, искусства, бизнеса и культуры.",
   "Свобода самовыражения вместе с амбициями, творчество вместе с профессионализмом, а знакомства — в реальные возможности.",
   "Нетворкинги, мастермайнды, лекции с экспертами, творческие события, выезды и коллаборации.",
   "Творческим людям, предпринимателям и создателям проектов: от начинающих авторов до профессионалов.", "s18_8_10.png")),
 ("pv-3", J("PROSVET", "Наведите камеру на QR — откроется страница сообщества на Co.Space, оттуда можно вступить.", [("Co.Space", "cospace.world/ru/communities/komyuniti-tvorcheskikh-lyudey-prosvet"), ("Встречи", "Батуми, открытые и закрытые")],
   "cs_pv.png")),
 ("fc-1", F("Елена Гончарова", "Алёна Зубарева", "Fusion Club", "Сами знакомят гостей на каждом вечере: даже тот, кто пришёл один, уходит со своими.",
   "Fusion Club — клуб для предпринимателей и экспертов, которые построили жизнь за границей.", "fusion_founders.jpg", "50% 20%", "Основательницы клуба")),
 ("fc-2", AB("Fusion Club", "Место, где каждый звезда среди своих. Философия клуба: «Сиять. Расти. Выбирать своих».",
   "Дать людям своего уровня и своих ценностей место, где можно просто быть собой.",
   "Вечера с красной дорожкой и живой музыкой, «Утро своих» за кофе и «10 умов, один стол» для бизнеса.",
   "Предпринимателям и экспертам, которые многого добились в новой стране.", "fusion_logo.jpg")),
 ("fc-3", J2("Fusion Club", "Подпишитесь на Instagram клуба и следите за анонсами вечеров. Ближайшее мероприятие — по второму QR.",
   [("Instagram", "@fusionclub.batumi"), ("Сайт", "fusion-club-hub.lovable.app"), ("Встречи", "Батуми, впереди Тбилиси")],
   "cs_fc.png", "Страница на Co.Space", "qr_fc_event.png", "Мероприятие клуба")),
 ("ask-1", F("Наталья", "Гения", "Ask VC Georgia", "Предприниматель, комьюнити-билдер, часть международной команды Ask VC",
   "Развивает несколько сообществ: предпринимательство, блогинг, AI-разработка и саморазвитие.", "s23_4_6.jpg", "50% 25%", "Лидер сообщества")),
 ("ask-2", AB("Ask VC Georgia", "Локальное сообщество стартап-фаундеров, предпринимателей и инвесторов Грузии.",
   "Помогать находить единомышленников, партнёров и новые возможности для развития бизнеса.",
   "Обсуждаем запуск и масштабирование стартапов и привлечение инвестиций, проводим офлайн-встречи, мастер-классы и нетворкинг.",
   "Для всех, кто интересуется венчурными инвестициями и технологическим бизнесом.", None)),
 ("ask-3", J("Ask VC Georgia", "Вступайте в Telegram-чат сообщества: там анонсы встреч и полезные контакты.", [("Telegram", "t.me/ask_vc_georgia"), ("Встречи", "Офлайн в Грузии")], "cs_ask.png")),
 ("br-1", F("Сергей", "Денегин", "Батуми Развлечения", "Помогает людям объединяться по любым видам активности",
   "Миссия — сделать мир лучше, добрее, умнее, здоровее и общительнее.", "s26_4_6.jpg", "50% 25%")),
 ("br-2", AB("Батуми Развлечения", "Афиша, общение, игры, поездки, танцы и спорт — всё в одном чате.",
   "Сделать мир лучше, добрее, умнее, здоровее и общительнее.",
   "Афиша всех мероприятий Батуми, ЗОЖ, игры, танцы, спорт, кино, психология и взаимопомощь. Анонсы своих событий — бесплатно.",
   "Для всех, кто ищет новые знакомства или хочет позвать людей на своё мероприятие.", None)),
 ("br-3", J("Батуми Развлечения", "Наведите камеру на QR и заходите в чат: выбирайте темы и находите единомышленников.", [("Telegram", "@activetimege"), ("Встречи", "По всему Батуми")], "cs_br.png")),
 ("rv-1", F("Эвелина Галкина", "Нурия Малькова", "Рандеву", "Клуб реальных знакомств 35+ в Батуми",
   "Создали «Рандеву» — вечера, где знакомятся вживую, без неловкости и собеседований.", "s29_4_6.jpg", "50% 30%", "Основательницы клуба")),
 ("rv-2", AB("Рандеву", "Клуб реальных знакомств 35+ · Батуми.", "Сделать знакомства качественно другими: живыми и красивыми.",
   "Вечера, где мужчины и женщины знакомятся вживую: без неловкости и собеседований, только яркие эмоции и интересные участники.",
   "Для мужчин и женщин 35+, которые хотят знакомиться по-настоящему.", "s30_4_6.jpg")),
 ("et-1", F("Лев", "Ушаков", "Энергия театра", "Фасилитатор, режиссёр, тренер творческих состояний",
   "Работал с фондами ООН, МТС, Яндексом и Газпромбанком, ставил спектакли и вёл тренинги в 11 странах.", "s31_4_6.jpg", "50% 30%", "Создатель сообщества")),
 ("et-2", AB("Энергия театра", "Театральное сообщество Батуми.", "Объединить театральных людей Батуми, чтобы они поддерживали друг друга и создавали новое.",
   "Взаимоподдержка, кооперация и коллабы, организация событий.", "Режиссёрам, артистам, актёрам, продюсерам и участникам событий.", "s32_4_6.jpg", "50% 40%")),
 ("et-3", J("Энергия театра", "Наведите камеру на QR — откроется страница сообщества на Co.Space, оттуда можно вступить.",
   [("Co.Space", "cospace.world/ru/communities/energiya-teatra-batumi"), ("Встречи", "Батуми")], "cs_et.png")),
 ("fg-1", F("Николай", "Сащеко", "Финансовая грамотность", "Собирает в Батуми тех, кто хочет разобраться в деньгах",
   "Сообщество обычных людей, не профессиональных инвесторов: без требований к капиталу, участие бесплатное.", "s33_4_6.jpg", "50% 20%")),
 ("fg-2", AB("Финансовая грамотность", "Встречи раз в месяц, обычно в четверг в 20:00.", "Разбираться в деньгах вместе, делиться знаниями и опытом.",
   "Встречаемся лично и разбираем интересные темы. Больше всего любим пассивные инвестиции.",
   "Обычным людям, которые интересуются финансовой грамотностью. Без рекламы и скама.", "s34_4_6.jpg")),
 ("fg-3", J("Финансовая грамотность", "Наведите камеру на QR — откроется страница сообщества на Co.Space. Участие бесплатное.",
   [("Co.Space", "cospace.world/ru/communities/batumi-investors-groza-babok"), ("Встречи", "Батуми, раз в месяц, обычно в четверг в 20:00")], "cs_fg.png")),
]
ORDER = ["fc", "kpb", "mm", "un", "dom", "pv", "vm", "ts", "ask", "br", "et", "rv", "fg"]
_g = {}
for k, h in SPK:
    _g.setdefault(k.split("-")[0], []).append((k, h))
assert set(_g) == set(ORDER), set(_g) ^ set(ORDER)
S += [x for g in ORDER for x in _g[g]]
S += [("em-1", em_founder(A)), ("em-2", em_product(A))]

order = []
for i, (k, h) in enumerate(S, 1):
    fn = f"{i:02d}-{k}.html"; (OUT / fn).write_text(h); order.append(fn)
(OUT / "order.json").write_text(json.dumps(order))
print(len(order))
