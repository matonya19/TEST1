"""Презентация TEXTURA Connect · Тбилиси 16.12 — пересборка батумской «Силы сообществ»:
синий цвет TBC вместо фиолетового, фоновый мотив TX вместо Co., «TEXTURA × Co.» вместо cospace.world,
Co.Tbilisi на слайде «Будь на связи». После Лаши — презентация TBC (русская), в конце — Муратов и EventMates."""
import json, pathlib, re, shutil

HERE = pathlib.Path(__file__).parent
TBC = "#00ADEE"
src = (HERE / "build_deck_batumi.py").read_text()

BRAND = ('<img src="../img/textura_white.png" style="height:30px;display:block">'
         '<span style="font-size:30px;font-weight:300;color:rgba(255,255,255,.5);margin:0 4px">×</span>{LOGO}')
rep = [
    ('OUT = HERE / "deck_batumi"', 'OUT = HERE / "deck_connect_all"'),
    ('INK, BG = "#120A22", "#0B0812"', 'INK, BG = "#04131C", "#070B12"'),
    ("#1C1530", "#0E1A26"), ("#17121F", "#0C1620"),
    ('<div class="brand">{LOGO if brand else ""}<span>{"Batumi" if brand else ""}</span></div>',
     '<div class="brand">' + BRAND.replace("{LOGO}", '{LOGO if brand else ""}') + '</div>'),
    ("Сила сообществ · 30.11", "TEXTURA Connect · 16.12"),
    ('<div class="meta">cospace.world</div>', '<div class="meta">TEXTURA × Co.</div>'),
    ('font-size:720px">Co.</div>', 'font-size:720px">TX</div>'),
    ('font-size:430px">Co.</div>', 'font-size:430px">TX</div>'),
    ('A = "#A874FF"', f'A = "{TBC}"'),
    ("Анонсы встреч и сообществ Батуми — в Instagram Co.Batumi. Обучение публичным выступлениям — в TEXTURA.",
     "Анонсы всех встреч и сообществ — в&nbsp;Instagram Co.Tbilisi. Обучение публичным выступлениям — в&nbsp;TEXTURA."),
    ("bat_s3_0.png", "qr_co_tbilisi.png"),
    ("qr_eventmates_batumi.png", "qr_eventmates_tbilisi.png"),
    ("\"cs_fg.png\"", "\"qr_eventmates_tbilisi.png\""),
]
for a, b in rep:
    assert a in src, a
    src = src.replace(a, b)
# батумские сообщества и прочие слайды строятся тоже, но с синим акцентом
src = re.sub(r'(\n\s*A = )"#[0-9A-Fa-f]{6}"', rf'\1"{TBC}"', src)
ns = {"__file__": str(HERE / "build_deck_batumi.py"), "__name__": "deck_connect"}
exec(compile(src, "build_deck_connect", "exec"), ns)

ALL = HERE / "deck_connect_all"
OUT = HERE / "deck_connect"
shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
by_key = {f.split("-", 1)[1][:-5]: f for f in json.loads((ALL / "order.json").read_text())}

# спикер вечера — Ульяна Павлова (тексты с афиши «Как читать людей»)
def ulyana(A):
    page, CO = ns["page"], ns["CO"]
    return page(A, f"""
<div class="ph" style="left:96px;top:176px;width:760px;height:800px"><img src="../img/ulyana.jpg" style="object-position:50% 22%;transform:scale(1.45);transform-origin:52% 38%"></div>
<div class="col" style="left:920px;right:96px;top:176px;height:800px;justify-content:space-between">
<div><div class="kick">Спикер</div>
<div class="h" style="font-size:124px;margin-top:22px">Ульяна<br><span style="color:{A}">Павлова</span></div>
<div style="margin-top:28px"><span class="pill f" style="font-size:28px;padding:14px 30px">Эксперт по подбору команд</span></div>
<div style="display:flex;gap:56px;margin-top:30px">
 <div><div style="font-size:84px;font-weight:900;letter-spacing:-.03em;color:{A};line-height:1">25 лет</div><div class="txt" style="font-size:24px;margin-top:8px;color:rgba(255,255,255,.7)">практики</div></div>
 <div><div style="font-size:84px;font-weight:900;letter-spacing:-.03em;color:{A};line-height:1">300+</div><div class="txt" style="font-size:24px;margin-top:8px;color:rgba(255,255,255,.7)">сотрудников</div></div></div></div>
<div><div class="lbl" style="font-size:20px">Тема выступления</div>
<div class="h" style="font-size:72px;line-height:1">Как читать людей</div>
<div class="txt" style="font-size:30px;margin-top:16px">Кого впускать в&nbsp;команду, бизнес и&nbsp;жизнь</div></div></div>""", CO)

(ALL / "90-ulyana.html").write_text(ulyana(TBC))
by_key["ulyana"] = "90-ulyana.html"


# спикер 16.12 — Эдгар Геворгян (тексты с афиши «Как найти свою идею в блоге»)
def edgar(A):
    page, CO, qr_badge = ns["page"], ns["CO"], ns["qr_badge"]
    return page(A, f"""
<div class="ph" style="left:96px;top:176px;width:760px;height:800px"><img src="../img/edgar.jpg" style="object-position:50% 20%"></div>
<div class="col" style="left:920px;right:96px;top:176px;height:800px;justify-content:space-between">
<div><div class="kick">Спикер</div>
<div class="h" style="font-size:124px;margin-top:22px">Эдгар<br><span style="color:{A}">Геворгян</span></div>
<div style="margin-top:28px"><span class="pill f" style="font-size:26px;padding:14px 30px">Предприниматель · основатель студии растяжки Limber Life</span></div>
<div style="margin-top:30px"><div style="font-size:84px;font-weight:900;letter-spacing:-.03em;color:{A};line-height:1">940K</div>
<div class="txt" style="font-size:24px;margin-top:8px;color:rgba(255,255,255,.7)">подписчиков на YouTube</div></div></div>
<div><div class="lbl" style="font-size:20px">Тема выступления</div>
<div class="h" style="font-size:66px;line-height:1">Как найти свою идею в&nbsp;блоге</div>
<div class="txt" style="font-size:30px;margin-top:16px">и не сдаться по пути</div></div></div>{qr_badge("qr_edgar_ig.png", "Instagram", 600, 640, 230)}""", CO)

(ALL / "91-edgar.html").write_text(edgar(TBC))
by_key["edgar"] = "91-edgar.html"

# порядок как в присланной Google-презентации
plan = (["@cover"] + ["00b-net", "pol-1", "pol-2", "tex-1", "00c-follow", "st-2", "lasha"]
        + ["@tbc", "@tbc-lasha", "edgar", "@edgar-pdf"] + ["fg-3", "em-1", "em-2"])
order = []
for k in plan:
    if k.startswith("@"):
        order.append(k)
        continue
    order.append(by_key[k])
    shutil.copy(ALL / by_key[k], OUT / by_key[k])
(OUT / "plan.json").write_text(json.dumps(order, ensure_ascii=False))
print(order)
