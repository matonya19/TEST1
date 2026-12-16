"""Логотип TEXTURA Connect: белое TEXTURA + CONNECT цветом, прозрачный фон."""
from pathlib import Path
H = Path(__file__).parent
for name, col in (("orange", "#FF7A28"), ("gold", "#D6AF5A")):
    (H / f"tc-{name}.html").write_text(f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:O;font-weight:600;src:url(../poster/fonts/onest-latin-600-normal.woff2)}}
html,body{{margin:0;background:transparent}}
.w{{display:inline-flex;flex-direction:column;align-items:center;padding:40px}}
img{{width:2000px;display:block}}
.c{{font-family:O;font-weight:600;font-size:150px;letter-spacing:.62em;margin-right:-.62em;color:{col};margin-top:70px;line-height:1}}
</style></head><body><div class="w" id="L"><img src="../connect/textura_word.png"><div class="c">CONNECT</div></div></body></html>""")
