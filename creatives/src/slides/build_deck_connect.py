"""Презентация TEXTURA Connect · Тбилиси 10.12 — пересборка батумской «Силы сообществ»:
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
    ("Сила сообществ · 30.11", "TEXTURA Connect · 10.12"),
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

# порядок как в присланной Google-презентации
plan = (["@cover"] + ["00b-net", "pol-1", "pol-2", "tex-1", "00c-follow", "st-2", "lasha"]
        + ["@tbc"] + ["fg-3", "em-1", "em-2"])
order = []
for k in plan:
    if k == "@cover" or k == "@tbc":
        order.append(k)
        continue
    order.append(by_key[k])
    shutil.copy(ALL / by_key[k], OUT / by_key[k])
(OUT / "plan.json").write_text(json.dumps(order, ensure_ascii=False))
print(order)
