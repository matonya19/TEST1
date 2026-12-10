"""TBC для экспатов — презентация 1920×1080: по слайду на услугу, картинка + текст + QR на страницу услуги.
Тексты и ссылки — со страницы tbcbank.ge/en/for-expats (декабрь 2026)."""
from pathlib import Path
import json
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers.pil import RoundedModuleDrawer
from qrcode.image.styles.colormasks import SolidFillColorMask

HERE = Path(__file__).parent
OUT = HERE / "deck"
OUT.mkdir(exist_ok=True)
(HERE / "qr").mkdir(exist_ok=True)

INK, BLUE, DEEP, BG = "#0F1A22", "#00ADEE", "#0077A5", "#F3F6F8"
EXPATS = "https://tbcbank.ge/en/for-expats"

SLIDES = [
    # key, тег, заголовок, описание, пункты, картинка, позиция кадра, ссылка, подпись к QR
    ("acc-mobile", "Открыть счёт · способ 1", "Счёт через Mobilebank",
     "Если у вас есть ВНЖ Грузии, счёт открывается прямо в&nbsp;приложении, без визита в&nbsp;отделение. Счёт открывается сразу.",
     ["Личный номер (ID)", "Селфи для биометрической идентификации"],
     "acc_mobile.jpg", "50% 40%", "https://tbconline.ge/mb/register", "Регистрация в Mobilebank"),
    ("acc-video", "Открыть счёт · способ 2", "Счёт через VideoBank",
     "Заявку можно подать удалённо, на&nbsp;сайте. Нужен только действующий загранпаспорт.",
     ["<b>Вы в Грузии:</b> заявка на сайте → забрать карту в&nbsp;отделении",
      "<b>Вы не в Грузии:</b> заявка → видеозвонок с сотрудником → счёт и&nbsp;карта"],
     "acc_video.jpg", "50% 40%", EXPATS, "Страница для экспатов → Via VideoBank"),
    ("acc-branch", "Открыть счёт · способ 3", "Счёт в отделении",
     "Приходите в любое отделение TBC с&nbsp;паспортом, номером телефона и&nbsp;email (для нерезидентов).",
     ["Мультивалютный счёт: GEL, USD, EUR и другие валюты", "Цифровая карта активируется сразу, физическую можно заказать"],
     "acc_branch.jpg", "50% 50%", "https://tbcbank.ge/en/simplified-onboarding-for-non-residents", "Ближайшие отделения"),
    ("card", "Карты", "TBC Card",
     "Международная карта: оплачивайте покупки в&nbsp;Грузии и за&nbsp;границей и пользуйтесь эксклюзивными предложениями.",
     ["Заказ в Mobilebank за 30 секунд", "Цифровая карта работает сразу после добавления в&nbsp;кошелёк",
      "Физическая — через 1 рабочий день в&nbsp;Тбилиси"],
     "card.jpg", "50% 50%", "https://tbcbank.ge/en/for-expats/tbc-card", "TBC Card для экспатов"),
    ("travel", "Карты", "Travel Card Miles&amp;Smiles",
     "Карта Visa Signature от TBC Concept, Turkish Airlines и&nbsp;Visa.",
     ["Доступна клиентам Concept 360"],
     "travel.png", "50% 50%", "https://tbcbank.ge/en/travel-card", "Travel Card"),
    ("money", "Переводы", "Денежные переводы",
     "Снимайте и отправляйте деньги через TBC Mobile Banking 24/7.",
     ["Повышенные лимиты", "Специальный курс обмена"],
     "money.jpg", "50% 35%", "https://tbcbank.ge/en/other-products/money-transfers", "Денежные переводы"),
    ("swift", "Переводы", "Международные переводы SWIFT",
     "Отправляйте валютные переводы SWIFT прямо из Mobilebank.",
     ["Без визита в отделение", "Без входа в интернет-банк"],
     "swift.jpg", "50% 30%", "https://tbcbank.ge/en/international-transfers-feature-in-mobilebank", "Переводы SWIFT"),
    ("instant", "Переводы", "Мгновенные переводы 24/7",
     "Переводите деньги между своими картами в&nbsp;любое время — зачисление мгновенное.",
     ["Можно добавить карты грузинских и&nbsp;иностранных банков"],
     "instant.jpg", "50% 30%", "https://tbcbank.ge/en/instant-transfers", "Мгновенные переводы"),
    ("rate", "Обмен валюты", "Свой курс обмена",
     "Кроме обмена валюты в&nbsp;Mobile Banking, можно запросить желаемый курс.",
     ["Укажите курс и отправьте заявку", "Дождитесь лучшего предложения"],
     "rate.jpg", "50% 30%", "https://app.tbcbank.ge/YiId/g75en8tf", "Запросить курс"),
    ("deposit", "Сбережения", "Депозит",
     "Выберите депозит под свои цели: деньги в&nbsp;сохранности и&nbsp;приносят доход.",
     [], "deposit.jpg", "50% 40%", "https://tbcbank.ge/en/deposits", "Депозиты"),
    ("invest", "Сбережения", "Инвестиции",
     "Инвестируйте прямо в&nbsp;Mobilebank.",
     ["Старт от $1", "9000+ акций и&nbsp;ETF компаний США"],
     "invest.jpg", "50% 50%", "https://tbcbank.ge/en/for-expats/investments", "Инвестиции"),
    ("crypto", "Сбережения", "Криптовалюта",
     "Купите первую криптовалюту и&nbsp;изучите разные инвестиционные возможности в&nbsp;одном месте.",
     [], "crypto.png", "50% 50%", "https://tbcbank.ge/en/crypto", "Криптовалюта"),
    ("mortgage", "Кредиты", "Ипотека",
     "Нужная сумма на гибких условиях.",
     ["Покупка недвижимости", "Ремонт", "Строительство"],
     "mortgage.jpg", "50% 40%", "https://tbcbank.ge/en/for-expats/mortgage", "Ипотека для экспатов"),
    ("loan", "Кредиты", "Кредиты",
     "Выберите кредит, который подходит именно вам.",
     ["Потребительский", "Ипотечный", "Автокредит и другие"],
     "loan.jpg", "70% 40%", "https://tbcbank.ge/en/for-expats/loans", "Кредиты для экспатов"),
    ("pass", "Безопасность", "TBC Pass",
     "Приложение DigiPass генерирует коды безопасности — их можно использовать вместо SMS-кодов.",
     [], "pass.png", "50% 50%", "https://tbcbank.ge/en/digital-services/tbc-pass", "TBC Pass"),
    ("palm", "Новое", "Оплата ладонью",
     "Платите без карты, телефона и&nbsp;других устройств — просто отсканируйте ладонь.",
     [], "palm.png", "50% 50%", "https://tbcbank.ge/en/other-products/palm-pay", "Palm Pay"),
]

SLIDES_EN = [
    ("acc-mobile", "Open an account · option 1", "Account via Mobilebank",
     "If you have a Georgian residence permit, open an account directly in&nbsp;Mobilebank — no branch visit needed. The account is opened instantly.",
     ["Personal ID number", "A selfie for biometric identification"],
     "acc_mobile.jpg", "50% 40%", "https://tbconline.ge/mb/register", "Register in Mobilebank"),
    ("acc-video", "Open an account · option 2", "Account via VideoBank",
     "Submit a request remotely on the website. All you need is a valid foreign passport.",
     ["<b>In Georgia:</b> apply online → collect your card at a&nbsp;branch",
      "<b>Outside Georgia:</b> apply online → video call with TBC → account and&nbsp;card"],
     "acc_video.jpg", "50% 40%", EXPATS, "Expats page → Via VideoBank"),
    ("acc-branch", "Open an account · option 3", "Account at a branch",
     "Visit any TBC branch with your passport, mobile phone number and email (required for non-residents).",
     ["Multi-currency account: GEL, USD, EUR and more", "Instant digital card, physical card on request"],
     "acc_branch.jpg", "50% 50%", "https://tbcbank.ge/en/simplified-onboarding-for-non-residents", "Find the nearest branch"),
    ("card", "Cards", "TBC Card",
     "An international card: pay in Georgia and abroad and enjoy a range of exclusive benefits.",
     ["Order in Mobilebank in 30 seconds", "Digital card works right after adding it to your wallet",
      "Physical card in 1 business day in&nbsp;Tbilisi"],
     "card.jpg", "50% 50%", "https://tbcbank.ge/en/for-expats/tbc-card", "TBC Card for expats"),
    ("travel", "Cards", "Travel Card Miles&amp;Smiles",
     "Visa Signature card by TBC Concept, Turkish Airlines and&nbsp;Visa.",
     ["Available to Concept 360 customers"],
     "travel.png", "50% 50%", "https://tbcbank.ge/en/travel-card", "Travel Card"),
    ("money", "Transfers", "Money transfers",
     "Cash out or send money through TBC Mobile Banking 24/7.",
     ["Increased limits", "Special exchange rate"],
     "money.jpg", "50% 35%", "https://tbcbank.ge/en/other-products/money-transfers", "Money transfers"),
    ("swift", "Transfers", "International transfers (SWIFT)",
     "Make international currency transfers directly from Mobilebank.",
     ["No branch visit", "No Internet Banking login needed"],
     "swift.jpg", "50% 30%", "https://tbcbank.ge/en/international-transfers-feature-in-mobilebank", "SWIFT transfers"),
    ("instant", "Transfers", "Instant transfers 24/7",
     "Send or receive money between your cards anytime with instant processing.",
     ["Add cards issued by Georgian or international banks"],
     "instant.jpg", "50% 30%", "https://tbcbank.ge/en/instant-transfers", "Instant transfers"),
    ("rate", "Currency exchange", "Request your exchange rate",
     "Besides currency exchange in Mobile Banking, you can request your preferred rate.",
     ["Choose your rate and submit a request", "Wait for the best offer"],
     "rate.jpg", "50% 30%", "https://app.tbcbank.ge/YiId/g75en8tf", "Request a rate"),
    ("deposit", "Savings", "Deposit",
     "Choose a deposit that suits your needs, keep your money safe and earn returns.",
     [], "deposit.jpg", "50% 40%", "https://tbcbank.ge/en/deposits", "Deposits"),
    ("invest", "Savings", "Investments",
     "Invest directly from Mobilebank.",
     ["Start from just $1", "9000+ US stocks and ETFs"],
     "invest.jpg", "50% 50%", "https://tbcbank.ge/en/for-expats/investments", "Investments"),
    ("crypto", "Savings", "Crypto",
     "Buy your first crypto and explore a variety of investment opportunities in one place.",
     [], "crypto.png", "50% 50%", "https://tbcbank.ge/en/crypto", "Crypto"),
    ("mortgage", "Loans", "Mortgage",
     "The amount you need with flexible terms.",
     ["Purchase", "Renovation", "Construction"],
     "mortgage.jpg", "50% 40%", "https://tbcbank.ge/en/for-expats/mortgage", "Mortgage for expats"),
    ("loan", "Loans", "Loans",
     "Choose the loan that best suits your needs.",
     ["Consumer", "Mortgage", "Auto and more"],
     "loan.jpg", "70% 40%", "https://tbcbank.ge/en/for-expats/loans", "Loans for expats"),
    ("pass", "Security", "TBC Pass",
     "The DigiPass app generates security codes you can use instead of SMS codes.",
     [], "pass.png", "50% 50%", "https://tbcbank.ge/en/digital-services/tbc-pass", "TBC Pass"),
    ("palm", "New", "Pay with your palm",
     "Pay without a card, phone or any other device — simply scan your palm.",
     [], "palm.png", "50% 50%", "https://tbcbank.ge/en/other-products/palm-pay", "Palm Pay"),
]
N = len(SLIDES) + 4
LASHA_IG = "https://www.instagram.com/lashachkhenkeli37/"


def qr(key, url):
    q = qrcode.QRCode(border=0, box_size=20, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url)
    q.make(fit=True)
    img = q.make_image(image_factory=StyledPilImage, module_drawer=RoundedModuleDrawer(),
                       color_mask=SolidFillColorMask(back_color=(255, 255, 255), front_color=(15, 26, 34)))
    img.save(HERE / "qr" / f"{key}.png")
    return f"../qr/{key}.png"


def short(url):
    return url.replace("https://", "").replace("www.", "")


CSS = f"""
@font-face{{font-family:'ON';font-weight:400;src:url(../onest-cyrillic-400-normal.woff2)}}
@font-face{{font-family:'ON';font-weight:500;src:url(../onest-cyrillic-500-normal.woff2)}}
@font-face{{font-family:'ON';font-weight:700;src:url(../onest-cyrillic-700-normal.woff2)}}
@font-face{{font-family:'ON';font-weight:800;src:url(../onest-cyrillic-800-normal.woff2)}}
@font-face{{font-family:'ON';font-weight:400;src:url(../onest-latin-400-normal.woff2);unicode-range:U+0000-00FF,U+2192}}
@font-face{{font-family:'ON';font-weight:500;src:url(../onest-latin-500-normal.woff2);unicode-range:U+0000-00FF,U+2192}}
@font-face{{font-family:'ON';font-weight:700;src:url(../onest-latin-700-normal.woff2);unicode-range:U+0000-00FF,U+2192}}
@font-face{{font-family:'ON';font-weight:800;src:url(../onest-latin-800-normal.woff2);unicode-range:U+0000-00FF,U+2192}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1920px;height:1080px;overflow:hidden;background:{BG};font-family:'ON';color:{INK};position:relative}}
.a{{position:absolute}}
.ph{{border-radius:36px;overflow:hidden;background:#dfe6ea}}
.ph img{{width:100%;height:100%;object-fit:cover;display:block}}
.tag{{font-size:24px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:{DEEP}}}
.num{{font-size:24px;font-weight:700;color:rgba(15,26,34,.35);letter-spacing:.06em}}
h1{{font-size:76px;font-weight:800;line-height:1.02;letter-spacing:-.025em}}
.desc{{font-size:34px;line-height:1.38;font-weight:500;color:rgba(15,26,34,.78)}}
ul{{list-style:none}}
li{{font-size:30px;line-height:1.3;font-weight:500;padding-left:46px;position:relative;margin-top:16px}}
li:before{{content:'';position:absolute;left:0;top:9px;width:22px;height:22px;border-radius:50%;background:{BLUE}}}
li b{{font-weight:800}}
.qrbox{{background:#fff;border-radius:32px;padding:28px;display:flex;gap:34px;align-items:center;box-shadow:0 10px 40px rgba(15,26,34,.08)}}
.qrbox img{{width:250px;height:250px;display:block}}
.scan{{font-size:34px;font-weight:800;line-height:1.12}}
.cap{{font-size:24px;font-weight:600;color:{DEEP};margin-top:14px}}
.url{{font-size:19px;color:rgba(15,26,34,.45);margin-top:8px;word-break:break-all}}
.brand{{font-size:26px;font-weight:800;letter-spacing:-.01em}}
.brand span{{color:{BLUE}}}
"""


UI = {
 "ru": dict(scan="Наведите камеру телефона на QR", brand="для экспатов", slide="слайд"),
 "en": dict(scan="Point your phone camera at the QR code", brand="for expats", slide="slide"),
}
L = "ru"


def page(body):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'


def qrbox(key, url, cap, left, top, width, img=None, shown=None):
    src = img or qr(key, url)
    st = ' style="width:330px;height:380px;object-fit:contain"' if img else ""
    return f"""<div class="a qrbox" style="left:{left}px;top:{top}px;width:{width}px">
 <img src="{src}"{st}>
 <div><div class="scan">{UI[L]["scan"]}</div><div class="cap">{cap}</div><div class="url">{shown or short(url)}</div></div></div>"""


def product(i, s):
    key, tag, title, desc, items, img, pos, url, cap = s
    lis = "".join(f"<li>{x}</li>" for x in items)
    contain = False
    imgcss = f"object-fit:contain;background:#fff" if contain else f"object-position:{pos}"
    return page(f"""
<div class="a ph" style="left:72px;top:72px;width:860px;height:936px"><img src="../img/{img}" style="{imgcss}"></div>
<div class="a" style="left:1012px;top:88px;right:88px;display:flex;justify-content:space-between">
 <div class="tag">{tag}</div><div class="num">{i:02d} / {N:02d}</div></div>
<div class="a" style="left:1012px;top:156px;right:88px">
 <h1>{title}</h1>
 <div class="desc" style="margin-top:30px">{desc}</div>
 <ul style="margin-top:22px">{lis}</ul>
</div>
{qrbox(key, url, cap, 1012, 678, 820)}
<div class="a brand" style="left:1012px;top:1000px">TBC <span>{UI[L]["brand"]}</span></div>""")


def cover():
    tiles = [("acc_mobile.jpg", "50% 40%"), ("card.jpg", "50% 50%"), ("money.jpg", "50% 35%"), ("invest.jpg", "50% 50%")]
    t = "".join(f'<div class="ph" style="width:420px;height:450px"><img src="../img/{f}" style="object-position:{p}"></div>' for f, p in tiles)
    return page(f"""
<div class="a" style="left:96px;top:96px" ><div class="tag">{T("Гид по услугам банка", "A guide to the bank's services")}</div></div>
<div class="a" style="left:96px;top:170px;width:880px">
 <h1 style="font-size:112px">TBC Bank<br><span style="color:{BLUE}">{UI[L]["brand"]}</span></h1>
 <div class="desc" style="margin-top:40px;font-size:38px">{T("Как открыть счёт, карта, переводы, депозиты, инвестиции и&nbsp;кредиты.", "How to open an account, cards, transfers, deposits, investments and&nbsp;loans.")}</div>
 <div class="desc" style="margin-top:26px;font-size:30px;color:{DEEP};font-weight:700">{T("На каждом слайде — QR-код: наведите камеру телефона и&nbsp;сразу попадёте на&nbsp;нужную страницу.", "Every slide has a QR code: point your phone camera at it to open the right page.")}</div>
</div>
{qrbox("expats", EXPATS, T("Все услуги для экспатов", "All services for expats"), 96, 760, 820)}
<div class="a" style="left:1040px;top:72px;display:grid;grid-template-columns:420px 420px;gap:24px">{t}</div>""")


def ways():
    rows = [("1", "Mobilebank", T("есть ВНЖ Грузии · ID + селфи", "Georgian residence permit · ID + selfie"), "03"),
            ("2", "VideoBank", T("удалённо · нужен только загранпаспорт", "remotely · only a foreign passport"), "04"),
            ("3", T("В отделении", "At a branch"), T("паспорт, телефон, email", "passport, phone, email"), "05")]
    r = "".join(f"""<div style="display:flex;align-items:center;gap:36px;padding:28px 0;border-top:2px solid rgba(15,26,34,.1)">
 <div style="width:96px;height:96px;border-radius:50%;background:{BLUE};color:#fff;font-size:48px;font-weight:800;display:flex;align-items:center;justify-content:center;flex:none">{n}</div>
 <div style="flex:1"><div style="font-size:48px;font-weight:800">{a}</div><div class="desc" style="font-size:30px;margin-top:4px">{b}</div></div>
 <div class="num" style="font-size:26px">{UI[L]["slide"]} {s} →</div></div>""" for n, a, b, s in rows)
    return page(f"""
<div class="a" style="left:96px;top:88px;width:900px;display:flex;justify-content:space-between">
 <div class="tag">{T("Открыть счёт", "Open an account")}</div><div class="num">02 / {N:02d}</div></div>
<div class="a" style="left:96px;top:156px;width:900px"><h1>{T("Три способа открыть счёт в&nbsp;TBC", "Three ways to open a&nbsp;TBC account")}</h1>
 <div class="desc" style="margin-top:28px">{T("Счёт открывается сразу. Выберите удобный способ — подробности и&nbsp;QR на&nbsp;следующих слайдах.", "The account is opened instantly. Choose the way that suits you — details and QR codes on the next slides.")}</div></div>
<div class="a" style="left:96px;top:450px;width:900px">{r}</div>
<div class="a ph" style="left:1064px;top:72px;width:784px;height:936px"><img src="../img/acc_branch.jpg" style="object-position:50% 50%"></div>""")


def app():
    return page(f"""
<div class="a ph" style="left:72px;top:72px;width:860px;height:936px;background:#E7F2FD"><img src="../img/app.png" style="object-position:60% 50%"></div>
<div class="a" style="left:1012px;top:88px;right:88px;display:flex;justify-content:space-between">
 <div class="tag">{T("Приложение", "Mobile app")}</div><div class="num">{N-1:02d} / {N:02d}</div></div>
<div class="a" style="left:1012px;top:156px;right:88px">
 <h1>{T("Всё в TBC Mobile Banking", "Everything in TBC Mobile Banking")}</h1>
 <div class="desc" style="margin-top:30px">{T("Управляйте финансами из&nbsp;одного приложения.", "Manage your finances easily from one app.")}</div>
 <ul style="margin-top:22px">{"".join(f"<li>{x}</li>" for x in T(["Переводы и обмен валюты", "Платежи и депозиты", "Карты в цифровом кошельке"], ["Transfers and currency exchange", "Payments and deposits", "Digital wallet management"]))}</ul>
</div>
{qrbox("app", "https://tbcbank.onelink.me/YiId/x5o5jfc3", T("Скачать приложение", "Download the app"), 1012, 678, 820)}
<div class="a brand" style="left:1012px;top:1000px">TBC <span>{UI[L]["brand"]}</span></div>""")


def T(ru, en):
    return ru if L == "ru" else en


def lasha():
    return page(f"""
<div class="a ph" style="left:72px;top:72px;width:860px;height:936px"><img src="../img/lasha.jpg" style="object-position:50% 18%"></div>
<div class="a" style="left:1012px;top:88px;right:88px;display:flex;justify-content:space-between">
 <div class="tag">{T("Ваш контакт в TBC", "Your contact at TBC")}</div><div class="num">{N:02d} / {N:02d}</div></div>
<div class="a" style="left:1012px;top:156px;right:88px">
 <h1>{T("Лаша Чхенкели", "Lasha Chkhenkeli")}</h1>
 <div class="desc" style="margin-top:30px">TBC Bank · {T("банковские возможности для экспатов", "banking opportunities for expats")}</div>
 <ul style="margin-top:22px"><li>{T("Подписывайтесь и пишите в&nbsp;Instagram", "Follow and message on&nbsp;Instagram")}</li></ul>
</div>
{qrbox("lasha", LASHA_IG, "Instagram", 1012, 520, 820, img="../img/qr_lasha_ig.png", shown="@lashachkhenkeli37")}
<div class="a brand" style="left:1012px;top:1000px">TBC <span>{UI[L]["brand"]}</span></div>""")


for L in ("ru", "en"):
    OUT = HERE / ("deck" if L == "ru" else "deck_en")
    OUT.mkdir(exist_ok=True)
    order = []
    def save(name, html):
        (OUT / f"{name}.html").write_text(html)
        order.append(f"{name}.html")
    S = SLIDES if L == "ru" else SLIDES_EN
    save("01-cover", cover())
    save("02-ways", ways())
    for i, sl in enumerate(S, start=3):
        save(f"{i:02d}-{sl[0]}", product(i, sl))
    save(f"{N-1:02d}-app", app())
    save(f"{N:02d}-lasha", lasha())
    (OUT / "order.json").write_text(json.dumps(order))
    LINKS = {f"{i:02d}-{sl[0]}": sl[7] for i, sl in enumerate(S, start=3)}
    LINKS.update({"01-cover": EXPATS, f"{N-1:02d}-app": "https://tbcbank.onelink.me/YiId/x5o5jfc3"})
    (OUT / "links.json").write_text(json.dumps(LINKS, indent=1))
    print(L, len(order), "slides")
