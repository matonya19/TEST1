"""Собирает презентацию TEXTURA Connect Тбилиси (PDF, PPTX и лёгкий PPTX для Google Диска) из PNG слайдов."""
import json, tempfile
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Emu

C = Path(__file__).resolve().parents[2]
plan = json.load(open(C / 'src/slides/deck_connect/plan.json'))
tbc = [f[:-5] for f in json.load(open(C / 'src/tbc/deck/order.json'))]
links = json.load(open(C / 'src/tbc/deck/links.json'))
BOX = lambda t: (96, 760, 820, 306) if t == '01-cover' else (1012, 678, 820, 306)
sl = []
for k in plan:
    if k == '@cover':
        sl.append(('png/cover/textura-connect-cover.png', None, None))
    elif k == '@tbc':
        sl += [(f'png/tbc/{t}.png', links.get(t), BOX(t)) for t in tbc[:-1]]
    elif k == '@tbc-lasha':
        sl.append((f'png/tbc/{tbc[-1]}.png', 'https://www.instagram.com/lashachkhenkeli37/', (1012, 520, 820, 440)))
    elif k == '@edgar-pdf':
        sl += [(f'png/edgar/p-{i:02d}.png', None, None) for i in range(1, 41)]
    else:
        sl.append((f'png/deck_connect/{k[:-5]}.png', None, None))
imgs = [Image.open(C / p).convert('RGB') for p, _, _ in sl]
imgs[0].save(C / 'textura-connect-tbilisi-deck.pdf', save_all=True, append_images=imgs[1:], resolution=144)
for name, jpg in (('textura-connect-tbilisi-deck.pptx', False), ('textura-connect-tbilisi-deck-gdrive.pptx', True)):
    td = tempfile.mkdtemp()
    prs = Presentation(); prs.slide_width = Emu(1920 * 9525); prs.slide_height = Emu(1080 * 9525)
    for i, (p, link, box) in enumerate(sl):
        f = str(C / p)
        if jpg:
            f = f'{td}/{i:02d}.jpg'; imgs[i].save(f, 'JPEG', quality=88, optimize=True)
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.shapes.add_picture(f, 0, 0, prs.slide_width, prs.slide_height)
        if link:
            x, y, w, h = box
            sh = s.shapes.add_shape(1, Emu(x * 9525), Emu(y * 9525), Emu(w * 9525), Emu(h * 9525))
            sh.fill.background(); sh.line.fill.background(); sh.click_action.hyperlink.address = link
    prs.save(C / name)
print(len(sl), 'slides')
