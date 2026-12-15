#!/usr/bin/env python3
"""
reels.py — vertical talking-head montage engine (style: soft minimal typography + accents).

Commands
  reels.py setup                       download fonts, emoji renderer deps (model separately: see SKILL)
  reels.py probe  SRC WORK             contact sheet, pauses, loudness -> WORK/
  reels.py asr    WORK CHUNKS_JSON     transcribe [[a,b],...] chunks of WORK/a16.wav -> WORK/asr.json
  reels.py words  PLAN                 build timeline (word timings) -> WORK/timeline.json, prints words
  reels.py preview PLAN t1 t2 ...      render still frames -> WORK/fr/p_*.jpg + grid WORK/fr/grid.jpg
  reels.py audio  PLAN                 voice clean + music + sfx -> WORK/mix.wav
  reels.py video  PLAN                 render frames (all CPUs) -> WORK/part*.mp4
  reels.py final  PLAN                 mux -> plan['out']   (runs audio+video if missing)
"""
import sys, os, json, math, subprocess, glob, re
import numpy as np
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'fonts'); EMOJI = os.path.join(HERE, 'emoji')
FPS, FW, FH, SR = 30, 1080, 1920, 48000
SHADOW = [0.55]   # set from plan['text_shadow'] (0.9-1.0 for bright footage)
ICE = (206, 247, 250)          # signature accent colour (pale ice-cyan)
WHITE = (255, 255, 255); BLACK = (0, 0, 0); INK = (17, 17, 20)


def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


# ============================================================ setup / probe / asr
def setup():
    os.makedirs(FONTS, exist_ok=True); os.makedirs(EMOJI, exist_ok=True)
    base = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
    for u, o in (('intertight/InterTight%5Bwght%5D.ttf', 'InterTight.ttf'),
                 ('cormorantgaramond/CormorantGaramond-Italic%5Bwght%5D.ttf', 'CormorantItalic.ttf'),
                 ('montserrat/Montserrat%5Bwght%5D.ttf', 'Montserrat.ttf')):
        if not os.path.exists(os.path.join(FONTS, o)):
            sh(['curl', '-sL', '-o', os.path.join(FONTS, o), base + u])
    sh([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', 'cairosvg', 'sherpa-onnx', 'opencv-python-headless', 'scipy'])
    print('setup ok')


def probe(src, work):
    os.makedirs(work + '/fr', exist_ok=True)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '16000', work + '/a16.wav'])
    sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'fps=1,scale=180:-1,tile=10x6', '-frames:v', '1', work + '/fr/sheet.jpg'])
    info = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height,r_frame_rate,color_transfer',
                           '-of', 'compact', src], capture_output=True, text=True).stdout
    sil = subprocess.run(['ffmpeg', '-i', work + '/a16.wav', '-af', 'silencedetect=noise=-40dB:d=0.25', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    pauses = re.findall(r'silence_(start|end): ([0-9.]+)', sil)
    vol = re.findall(r'mean_volume: ([-0-9.]+)', subprocess.run(['ffmpeg', '-i', work + '/a16.wav', '-af', 'volumedetect', '-f', 'null', '-'],
                                                               capture_output=True, text=True).stderr)
    print(info); print('pauses:', ' '.join(f'{k[0]}{float(v):.2f}' for k, v in pauses)); print('mean volume', vol)


def asr(work, chunks, model=None):
    import sherpa_onnx, wave
    d = model or os.environ.get('WHISPER_DIR', '/home/claude/models/sherpa-onnx-whisper-medium/')
    prec = os.environ.get('WHISPER_PREC', 'int8.')
    rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + f'medium-encoder.{prec}onnx', decoder=d + f'medium-decoder.{prec}onnx',
                                                     tokens=d + 'medium-tokens.txt', language='ru', task='transcribe', num_threads=os.cpu_count())
    w = wave.open(work + '/a16.wav'); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    out = []
    for s, e in chunks:
        st = rec.create_stream(); st.accept_waveform(16000, a[int(s * 16000):int(e * 16000)]); rec.decode_stream(st)
        out.append(dict(s=s, e=e, t=st.result.text.strip())); print(f'{s:6.2f}-{e:6.2f} {st.result.text.strip()}', flush=True)
    json.dump(out, open(work + '/asr.json', 'w'), ensure_ascii=False, indent=1)


# ============================================================ plan / timeline
def load_plan(p):
    plan = json.load(open(p))
    plan.setdefault('work', os.path.dirname(os.path.abspath(p)))
    plan.setdefault('tail', 0.5); plan.setdefault('overlays', [])
    plan.setdefault('subs', {}); plan.setdefault('grade', {}); plan.setdefault('music', {}); plan.setdefault('sfx', 'min')
    return plan


def env_db(work):
    import wave
    w = wave.open(work + '/a16.wav'); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 160; n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-10))
    return np.convolve(db, np.ones(5) / 5, 'same')


NUM_SPOKEN = re.compile(r'\d')


def spoken_len(w):
    if NUM_SPOKEN.search(w): return 6 * len(re.sub(r'\D', '', w)) + 4
    return len(re.sub(r'[^\wё]', '', w, flags=re.I))


def build_timeline(plan):
    work = plan['work']; env = env_db(work)
    words, segs, t = [], [], 0.0
    for i, s in enumerate(plan['segments']):
        dur = s['b'] - s['a']
        segs.append(dict(s, i=i, o=t, oe=t + dur))
        ia, ib = int(s['a'] * 100), int(s['b'] * 100)
        on = np.where(env[ia:ib] > plan.get('speech_db', -44))[0]
        sa = s['a'] + (on[0] / 100 if len(on) else 0); sb = s['a'] + (on[-1] / 100 if len(on) else dur)
        toks = [w for w in s.get('text', '').split() if w not in ('—', '-', '–')]
        if toks:
            wts = [max(2, spoken_len(w)) + 1.5 for w in toks]
            b = sa + np.cumsum([0] + wts) / sum(wts) * (sb - sa)
            for k in range(1, len(b) - 1):
                c = int(b[k] * 100); lo = max(c - 10, 0); b[k] = (lo + int(np.argmin(env[lo:c + 10]))) / 100
            b = np.maximum.accumulate(b)
            for k, w in enumerate(toks):
                words.append(dict(w=w, s=round(t + b[k] - s['a'], 3), e=round(t + b[k + 1] - s['a'], 3), seg=i))
        t += dur
    tl = dict(body=t, total=t + plan['tail'], segs=segs, words=words)
    json.dump(tl, open(work + '/timeline.json', 'w'), ensure_ascii=False, indent=1)
    return tl


def norm(w):
    return re.sub(r'[^\wё%]', '', w.lower())


class Cues:
    def __init__(self, tl): self.tl = tl; self.W = tl['words']

    def word_index(self, key):
        m = re.match(r'^(.*?)(?:#(\d+))?$', key); txt, n = m.group(1), int(m.group(2) or 0)
        hits = [i for i, w in enumerate(self.W) if norm(w['w']) == norm(txt)] or \
               [i for i, w in enumerate(self.W) if norm(w['w']).startswith(norm(txt))]
        if len(hits) <= n: raise KeyError(f'cue word not found: {key}')
        return hits[n]

    def __call__(self, at):
        """at: seconds | 'word' | 'word#n' | 'word+0.2' | 'seg:3' | 'end'"""
        if isinstance(at, (int, float)): return float(at)
        off = 0.0
        m = re.match(r'^(.*?)([+-]\d+(?:\.\d+)?)$', at)
        if m and not at.startswith('seg:'): at, off = m.group(1), float(m.group(2))
        elif m and at.startswith('seg:'): at, off = m.group(1), float(m.group(2))
        if at == 'end': return self.tl['body'] + off
        if at.startswith('seg:'): return self.tl['segs'][int(at[4:])]['o'] + off
        return self.W[self.word_index(at)]['s'] + off

    def follow(self, start_key, text, gap=0.14):
        """time each word of `text` to the matching spoken word after start_key"""
        i0 = self.word_index(start_key) if isinstance(start_key, str) else None
        toks = text.split(); times = []
        j = i0 if i0 is not None else 0
        t_prev = self(start_key) if i0 is None else self.W[i0]['s']
        for k, tok in enumerate(toks):
            key = norm(tok)[:4]; found = None
            if key and i0 is not None:
                for jj in range(j, min(j + 8, len(self.W))):
                    if norm(self.W[jj]['w']).startswith(key): found = jj; break
            if found is not None:
                times.append(max(self.W[found]['s'], t_prev)); j = found + 1
            else:
                times.append(t_prev + (gap if k else 0))
            t_prev = times[-1]
        return times


# ============================================================ drawing primitives
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops


@lru_cache(None)
def font(name, size, var=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f


FACES = {'sans': ('InterTight.ttf', 'Medium'), 'sans_semi': ('InterTight.ttf', 'SemiBold'), 'sans_reg': ('InterTight.ttf', 'Regular'),
         'serif': ('CormorantItalic.ttf', 'Medium Italic'), 'bold': ('Montserrat.ttf', 'Black'),
         'mont': ('Montserrat.ttf', 'Medium'), 'mont_semi': ('Montserrat.ttf', 'SemiBold'), 'mont_bold': ('Montserrat.ttf', 'Bold'),
         'alt': ('MA-ExtraBold.ttf', None)}


def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def prog(t, t0, d): return clamp((t - t0) / d) if d > 0 else float(t >= t0)
def ease_out(x): return 1 - (1 - x) ** 3
def ease_in(x): return x ** 3
def ease_io(x): return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
def back(x, s=1.7): x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2


@lru_cache(1024)
def text_spr(text, face, size, color=WHITE, tracking=0.0, shadow=0.55, max_w=None):
    """text sprite; tracking in em; soft shadow, no outline (house style)"""
    fname, var = FACES[face]
    if max_w:
        while size > 20 and font(fname, size, var).getlength(text) * (1 + tracking * 0.0) > max_w: size -= 2
    f = font(fname, size, var)
    tr = tracking * size
    widths = [f.getlength(ch) for ch in text]
    tw = int(sum(widths) + tr * max(0, len(text) - 1)) + 2
    asc, desc = f.getmetrics(); pad = int(size * 0.3) + 6
    W, H = tw + 2 * pad, asc + desc + 2 * pad
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); x = pad
    if tracking:
        for ch, wc in zip(text, widths): d.text((x, pad), ch, font=f, fill=255); x += wc + tr
    else:
        d.text((x, pad), text, font=f, fill=255)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if shadow:
        s = m.filter(ImageFilter.GaussianBlur(max(2, size * (0.06 if shadow <= 0.6 else 0.09))))
        if shadow > 0.6: s = s.point(lambda v: min(255, int(v * 1.6)))
        s = ImageChops.offset(s, 0, max(1, int(size * 0.03)))
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 255)); lay.putalpha(s.point(lambda v: int(v * shadow))); img = Image.alpha_composite(img, lay)
    lay = Image.new('RGBA', (W, H), tuple(color) + (255,)); lay.putalpha(m)
    img = Image.alpha_composite(img, lay)
    bb = img.getbbox() or (0, 0, 1, 1)
    return img.crop(bb)


def fade(img, a):
    if a >= 0.999: return img
    img = img.copy(); img.putalpha(img.getchannel('A').point(lambda v: int(v * max(a, 0)))); return img


def paste(cv, spr, cx, cy, scale=1.0, alpha=1.0, anchor='c', rot=0.0):
    if alpha <= 0.003 or scale <= 0.01: return
    if rot: spr = spr.rotate(rot, Image.BICUBIC, expand=True)
    if abs(scale - 1) > 0.004: spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    spr = fade(spr, alpha)
    x = cx - spr.width / 2 if anchor == 'c' else cx if anchor == 'l' else cx - spr.width
    y = cy - spr.height / 2
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(FW, x + spr.width), min(FH, y + spr.height)
    if x1 <= x0 or y1 <= y0: return
    if (x0, y0, x1, y1) != (x, y, x + spr.width, y + spr.height): spr = spr.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    cv.alpha_composite(spr, (x0, y0))


def ss(fn, w, h, S=3):
    big = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); fn(ImageDraw.Draw(big), S); return big.resize((w, h), Image.LANCZOS)


@lru_cache(64)
def emoji(code, size):
    os.makedirs(EMOJI, exist_ok=True); p = os.path.join(EMOJI, code + '.png')
    if not os.path.exists(p):
        import cairosvg
        svg = os.path.join(EMOJI, code + '.svg')
        sh(['curl', '-sL', '-o', svg, f'https://raw.githubusercontent.com/jdecked/twemoji/main/assets/svg/{code}.svg'])
        cairosvg.svg2png(url=svg, write_to=p, output_width=400, output_height=400)
    im = Image.open(p).convert('RGBA').resize((size, size), Image.LANCZOS)
    pad = int(size * 0.16); W = size + 2 * pad
    a = Image.new('L', (W, W), 0); a.paste(im.getchannel('A'), (pad, pad))
    ring = a.filter(ImageFilter.MaxFilter((int(size * 0.07) // 2) * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    shd = Image.new('RGBA', (W, W), (0, 0, 0, 255)); shd.putalpha(ring.filter(ImageFilter.GaussianBlur(size * 0.05)).point(lambda v: int(v * 0.4)))
    out.alpha_composite(shd, (0, int(size * 0.035)))
    wl = Image.new('RGBA', (W, W), (255, 255, 255, 255)); wl.putalpha(ring); out = Image.alpha_composite(out, wl)
    out.alpha_composite(im, (pad, pad)); return out


# ---- doodles (white hand-drawn line art for black "card" scenes)
@lru_cache(32)
def doodle(kind, size, seed=0):
    rs = np.random.default_rng(seed)

    def jit(pts, a=1.5): return [(x + rs.normal(0, a), y + rs.normal(0, a)) for x, y in pts]

    def draw(d, S):
        w = int(2.2 * S); c = size * S / 2
        if kind == 'star':
            for k in range(4):
                ang = k * math.pi / 4; r = c * (0.95 if k % 2 == 0 else 0.55)
                d.line([(c - r * math.cos(ang), c - r * math.sin(ang)), (c + r * math.cos(ang), c + r * math.sin(ang))], fill=WHITE, width=w)
        elif kind == 'orbit':
            for k in range(3):
                bb = (c - c * 0.95, c - c * (0.25 + 0.15 * k), c + c * 0.95, c + c * (0.25 + 0.15 * k))
                pts = [((bb[0] + bb[2]) / 2 + (bb[2] - bb[0]) / 2 * math.cos(a), (bb[1] + bb[3]) / 2 + (bb[3] - bb[1]) / 2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 80)]
                rot = k * 0.6; pts = [(c + (x - c) * math.cos(rot) - (y - c) * math.sin(rot), c + (x - c) * math.sin(rot) + (y - c) * math.cos(rot)) for x, y in pts]
                d.line(jit(pts, 1.0 * S), fill=WHITE, width=w)
            for k in range(7):
                x, y = rs.uniform(0.1, 0.9) * size * S, rs.uniform(0.1, 0.9) * size * S
                d.ellipse((x - 2 * S, y - 2 * S, x + 2 * S, y + 2 * S), fill=WHITE)
        elif kind == 'arrow':
            pts = [(c * 0.2 + c * 1.5 * t, c * 1.3 - math.sin(t * math.pi) * c * 0.6) for t in np.linspace(0, 1, 40)]
            d.line(jit(pts, 0.8 * S), fill=WHITE, width=w)
            x, y = pts[-1]; d.line([(x - c * 0.25, y - c * 0.18), (x, y), (x - c * 0.05, y - c * 0.3)], fill=WHITE, width=w)
        elif kind == 'squiggle':
            pts = [(c * 0.15 + c * 1.7 * t, c + math.sin(t * 6 * math.pi) * c * 0.25) for t in np.linspace(0, 1, 90)]
            d.line(jit(pts, 0.6 * S), fill=WHITE, width=w)
        elif kind == 'eye':
            pts = [(c * 0.1 + c * 1.8 * t, c - math.sin(t * math.pi) * c * 0.45) for t in np.linspace(0, 1, 50)]
            d.line(jit(pts, 0.8 * S), fill=WHITE, width=w)
            pts2 = [(c * 0.1 + c * 1.8 * t, c + math.sin(t * math.pi) * c * 0.3) for t in np.linspace(0, 1, 50)]
            d.line(jit(pts2, 0.8 * S), fill=WHITE, width=w)
            d.ellipse((c - c * 0.25, c - c * 0.3, c + c * 0.25, c + c * 0.2), outline=WHITE, width=w)
            for k in range(9):
                x = c * 0.25 + c * 1.5 * k / 8; y = c - math.sin((k / 8) * math.pi) * c * 0.45
                d.line([(x, y), (x - c * 0.05, y - c * 0.18)], fill=WHITE, width=w)
    return ss(draw, size, size)


# ============================================================ video renderer
class Renderer:
    def __init__(self, plan):
        import cv2; self.cv2 = cv2
        self.plan = plan; self.tl = json.load(open(plan['work'] + '/timeline.json'))
        self.SEG, self.W = self.tl['segs'], self.tl['words']; self.BODY, self.TOTAL = self.tl['body'], self.tl['total']
        SHADOW[0] = plan.get('text_shadow', 0.55)
        self.cue = Cues(self.tl); self.NF = int(round(self.TOTAL * FPS))
        self.ov = [self.resolve(o) for o in plan['overlays']]
        yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
        v = plan['grade'].get('vignette', 0.16)
        self.VIG = (1 - v * (((xx - FW / 2) / (FW * 0.75)) ** 2 + ((yy - FH * 0.45) / (FH * 0.72)) ** 2)).clip(0.6, 1)[..., None]
        self.lut = self.make_lut()
        self.cards = [o for o in self.ov if o['type'] == 'card']

    # ---------- overlay resolution
    def resolve(self, o):
        o = dict(o); c = self.cue
        o['t0'] = c(o.get('at', 0))
        if 'until' in o: o['t1'] = c(o['until'])
        else: o['t1'] = o['t0'] + o.get('dur', 1.2)
        if o['t1'] <= o['t0'] + 0.2:
            print(f"WARNING overlay {o.get('type')} '{o.get('text', o.get('emoji', ''))}' ends before it starts ({o['t0']:.2f}->{o['t1']:.2f}) - check cue occurrence #n")
            o['t1'] = o['t0'] + o.get('dur', 1.0)
        if o['type'] == 'headline' and o.get('sync', True) and isinstance(o.get('at'), str) and not o['at'].startswith('seg:'):
            base = re.sub(r'[+-]\d+(\.\d+)?$', '', o['at'])
            o['times'] = c.follow(base, o['text'].replace('*', ''))
            shift = o['t0'] - o['times'][0]; o['times'] = [x + shift for x in o['times']]
        elif o['type'] == 'headline':
            n = len(o['text'].split()); o['times'] = [o['t0'] + k * o.get('stagger', 0.14) for k in range(n)]
        return o

    # ---------- grade (auto light fix = technique 6)
    def make_lut(self):
        g = self.plan['grade']; x = np.arange(256) / 255.0
        gains = np.ones(3); gamma = 1.0
        if g.get('auto_light', True):
            fr = self.sample_frames()
            m = fr.reshape(-1, 3).mean(0) / 255
            gw = m.mean() / np.maximum(m, 1e-3); gains = 1 + (gw - 1) * 0.5          # half gray-world white balance
            lum = np.median(fr.mean(2)) / 255
            gamma = clamp(math.log(0.47) / math.log(max(lum, 0.05)), 0.8, 1.25)       # pull mid-tones toward 0.47
        warm = g.get('warm', 0.015); con = g.get('contrast', 1.06)
        out = []
        for ch, k in enumerate(gains * np.array([1 + warm, 1, 1 - warm])):
            y = np.clip(x * k, 0, 1) ** (1 / gamma)
            y = np.clip((y - 0.5) * con + 0.5, 0, 1)
            out.append(y)
        return (np.stack(out, 1) * 255).astype(np.uint8)

    def sample_frames(self):
        ts = np.linspace(self.SEG[0]['a'] + 0.5, self.SEG[-1]['b'] - 0.5, 5); ims = []
        for t in ts:
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', self.plan['src'], '-frames:v', '1', '-vf', 'scale=270:480',
                                  '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
            if len(raw) == 270 * 480 * 3: ims.append(np.frombuffer(raw, np.uint8).reshape(480, 270, 3))
        return np.stack(ims).astype(np.float32)

    def seg_at(self, t):
        cur = self.SEG[0]
        for s in self.SEG:
            if s['o'] <= t + 1e-6: cur = s
            else: break
        return cur

    def card_at(self, t):
        for c in self.cards:
            if c['t0'] <= t < c['t1']: return c
        return None

    def camera(self, frame, t):
        cv2 = self.cv2; s = self.seg_at(t)
        p = clamp((t - s['o']) / max(1e-3, s['oe'] - s['o']))
        z0, z1 = s.get('z', [1.0, 1.04]); z = z0 + (z1 - z0) * ease_io(p)
        if t - s['o'] < 0.16 and s['i'] > 0 and s.get('settle', True): z *= 1 + 0.045 * (1 - ease_out((t - s['o']) / 0.16))
        blur = 0
        if s.get('whip') and t - s['o'] < 0.2:
            q = (t - s['o']) / 0.2; z *= 1 + 0.25 * (1 - ease_out(q)); blur = int(30 * (1 - q) ** 2)
        if t >= self.BODY: z *= 1 + 0.03 * ease_out(clamp((t - self.BODY) / max(0.1, self.TOTAL - self.BODY)))
        cx, cy = s.get('c', [FW / 2, FH / 2])
        cx = clamp(cx, FW / 2 / z, FW - FW / 2 / z); cy = clamp(cy, FH / 2 / z, FH - FH / 2 / z)
        M = np.float32([[z, 0, FW / 2 - cx * z], [0, z, FH / 2 - cy * z]])
        img = cv2.warpAffine(frame, M, (FW, FH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if blur > 2: img = cv2.filter2D(img, -1, np.full((blur | 1, 1), 1 / (blur | 1), np.float32))
        out = np.empty_like(img)
        for c in range(3): out[..., c] = self.lut[img[..., c], c]
        f = out.astype(np.float32); L = f.mean(2, keepdims=True)
        f = L + (f - L) * (0.0 if s.get('bw') else self.plan['grade'].get('sat', 1.06))
        if z > 1.3: b = cv2.GaussianBlur(f, (0, 0), 2.0); f = f + (f - b) * 0.4
        return np.clip(f * self.VIG, 0, 255)

    # ---------- black "card" scene: video in a window + doodles
    def card_scene(self, base, t, c):
        cv2 = self.cv2
        q_in = ease_out(prog(t, c['t0'], 0.18)); q_out = ease_in(prog(t, c['t1'] - 0.12, 0.12))
        k = q_in * (1 - q_out)
        w = int(FW * c.get('size', 0.52)); h = int(w * c.get('aspect', 1.0))
        cy = int(FH * c.get('y', 0.5))
        # crop square region around frame centre-of-interest (upper body)
        sy = int(FH * c.get('crop_y', 0.42)); sz = int(FW * c.get('crop', 0.9)); x0 = (FW - sz) // 2; y0 = max(0, sy - int(sz * h / w) // 2)
        crop = base[y0:y0 + int(sz * h / w), x0:x0 + sz]
        win = cv2.resize(crop, (w, h), interpolation=cv2.INTER_AREA)
        bg = np.zeros_like(base) + np.array(c.get('bg', [8, 8, 10]), np.float32)
        # interpolate: full frame -> window
        W_ = int(FW + (w - FW) * k); H_ = int(FH + (h - FH) * k)
        if k < 0.999:
            big = cv2.resize(crop if k > 0.5 else base, (max(2, W_), max(2, H_)), interpolation=cv2.INTER_AREA)
            out = bg.copy(); X = (FW - W_) // 2; Y = int(FH / 2 + (cy - FH / 2) * k) - H_ // 2
            xs, ys = max(0, X), max(0, Y); xe, ye = min(FW, X + W_), min(FH, Y + H_)
            out[ys:ye, xs:xe] = big[ys - Y:ye - Y, xs - X:xe - X]
            return out
        out = bg; X = (FW - w) // 2; Y = cy - h // 2
        out[Y:Y + h, X:X + w] = win
        return out

    # ---------- overlays
    def draw(self, cv, t):
        P = self.plan
        for o in self.ov:
            if not (o['t0'] - 0.01 <= t < o['t1'] + 0.35): continue
            getattr(self, 'ov_' + o['type'])(cv, t, o)
        if t < self.BODY + 0.3: self.subs(cv, t)

    def out_k(self, t, o, d=0.18):
        return 1 - ease_in(prog(t, o['t1'], d))

    def ov_headline(self, cv, t, o):
        """typewriter headline: words appear when spoken. style: sans | serif | asterisk"""
        if t >= o['t1'] + 0.2: return
        style = o.get('style', 'sans'); y = FH * o.get('y', 0.2); size = o.get('size', 66 if style != 'serif' else 120)
        face = o.get('face', 'serif' if style == 'serif' else 'sans'); col = tuple(o.get('color', WHITE))
        words = o['text'].replace('*', '').split(); vis = sum(1 for tt in o['times'] if t >= tt)
        if vis == 0: return
        a = self.out_k(t, o)
        lines, cur = [], []
        maxw = o.get('max_w', 820)
        for wd in words[:vis] if o.get('typewriter', True) else words:
            if wd == '|':
                if cur: lines.append(cur)
                cur = []; continue
            trial = ' '.join(cur + [wd])
            if cur and font(*FACES[face][:1], size, FACES[face][1]).getlength(trial) > maxw: lines.append(cur); cur = [wd]
            else: cur.append(wd)
        if cur: lines.append(cur)
        lh = size * o.get('lh', 1.02 if style != 'serif' else 0.95)
        y0 = y - (len(lines) - 1) * lh / 2
        for li, ln in enumerate(lines):
            spr = text_spr(' '.join(ln), face, size, col, -0.01, SHADOW[0])
            paste(cv, spr, FW / 2, y0 + li * lh, 1, a)
        if style == 'asterisk' and vis >= len(words):
            st = text_spr('*', 'sans', int(size * 0.9), col, 0, SHADOW[0])
            full = text_spr(' '.join(words), face, size, col, -0.01, SHADOW[0])
            paste(cv, st, FW / 2 - full.width / 2 - st.width * 0.15, y - size * 0.32, 1, a)
            paste(cv, st, FW / 2 + full.width / 2 + st.width * 0.15, y - size * 0.32, 1, a)

    def ov_accent(self, cv, t, o):
        """HYPER-accent word: huge ice-cyan grotesk, may overflow the frame"""
        if t >= o['t1']: return
        lines = o['text'].split('|'); size = o.get('size', 250)
        y = FH * o.get('y', 0.17); lh = size * 0.86
        sc = 1.06 - 0.06 * ease_out(prog(t, o['t0'], 0.12))
        for i, ln in enumerate(lines):
            spr = text_spr(ln, 'sans_semi', size, tuple(o.get('color', ICE)), -0.045, 0.35)
            paste(cv, spr, FW / 2 + o.get('dx', 0), y + (i - (len(lines) - 1) / 2) * lh, sc, 1)

    def ov_number(self, cv, t, o):
        if t >= o['t1']: return
        spr = text_spr(f"[{o['n']}.]", 'sans_reg', o.get('size', 300), tuple(o.get('color', ICE)), -0.03, 0.3)
        sc = 1.05 - 0.05 * ease_out(prog(t, o['t0'], 0.12))
        paste(cv, spr, FW * o.get('x', 0.5), FH * o.get('y', 0.16), sc, 1)

    def ov_sticker(self, cv, t, o):
        p = prog(t, o['t0'], 0.36); po = prog(t, o['t1'], 0.16)
        if po >= 1: return
        sc = (0.2 + 0.8 * back(p, 2.4) if p < 1 else 1.0) * (1 - ease_in(po))
        wig = 6 * math.sin((t - o['t0']) * 8) * (1 - clamp((t - o['t0']) / 1.2)) + o.get('rot', 0)
        paste(cv, emoji(o['emoji'], o.get('size', 220)), o['x'], o['y'] + 5 * math.sin((t - o['t0']) * 4.5), sc, 1, rot=wig)

    def ov_doodle(self, cv, t, o):
        if t >= o['t1']: return
        a = clamp(prog(t, o['t0'], 0.12) * 1.0)
        wob = 3 * math.sin(t * 7 + o.get('seed', 0))
        frame_n = int(t * 8)  # "boil" the line art like hand animation
        spr = doodle(o['kind'], o.get('size', 240), (o.get('seed', 0) * 100 + frame_n % 3))
        paste(cv, spr, o['x'], o['y'] + wob, 1, a, rot=o.get('rot', 0))

    def ov_card(self, cv, t, o):
        pass  # handled in compose (background), doodles/stickers are separate overlays

    def ov_comments(self, cv, t, o):
        """stack of comment bubbles — ONLY real comments supplied by the user"""
        items = o['items']; y = FH * o.get('y', 0.6)
        a = self.out_k(t, o)
        for k, it in enumerate(items):
            tk = o['t0'] + k * o.get('stagger', 0.35)
            p = prog(t, tk, 0.3)
            if p <= 0: continue
            card = self.comment_card(it.get('name', ''), it['text'], o.get('w', 640))
            x = FW * o.get('x', 0.5) + (k % 2 * 2 - 1) * 40
            paste(cv, card, x, y + k * (card.height - 6), 0.7 + 0.3 * back(p), clamp(p * 3) * a)

    @lru_cache(32)
    def comment_card(self, name, text, w):
        f1 = font('InterTight.ttf', 24, 'SemiBold'); f2 = font('InterTight.ttf', 26, 'Regular')
        words, lines, cur = text.split(), [], ''
        for wd in words:
            if f2.getlength((cur + ' ' + wd).strip()) > w - 120: lines.append(cur); cur = wd
            else: cur = (cur + ' ' + wd).strip()
        lines.append(cur); h = 64 + 34 * len(lines) + 24
        def dr(d, S):
            d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), 26 * S, fill=(255, 255, 255, 245))
            d.ellipse((22 * S, 22 * S, 70 * S, 70 * S), fill=(214, 219, 228))
        img = ss(dr, w, h); d = ImageDraw.Draw(img)
        d.text((86, 22), name, font=f1, fill=INK)
        for i, ln in enumerate(lines): d.text((86, 56 + 34 * i), ln, font=f2, fill=(40, 40, 46))
        out = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
        shd = Image.new('L', out.size, 0); ImageDraw.Draw(shd).rounded_rectangle((20, 26, 20 + w, 26 + h), 26, fill=90)
        sl = Image.new('RGBA', out.size, (0, 0, 0, 255)); sl.putalpha(shd.filter(ImageFilter.GaussianBlur(12)))
        out = Image.alpha_composite(out, sl); out.alpha_composite(img, (20, 20)); return out

    def ov_profile(self, cv, t, o):
        """dark pill with handle — e.g. 'link in description' / account mention"""
        p = prog(t, o['t0'], 0.3); a = self.out_k(t, o)
        if p <= 0 or a <= 0: return
        card = self.profile_card(o['name'], o.get('sub', ''))
        paste(cv, card, FW / 2, FH * o.get('y', 0.62) + 30 * (1 - ease_out(p)), 1, clamp(p * 3) * a)

    @lru_cache(8)
    def profile_card(self, name, sub):
        f1 = font('InterTight.ttf', 28, 'SemiBold'); f2 = font('InterTight.ttf', 24, 'Regular')
        w = int(max(f1.getlength(name), f2.getlength(sub)) + 150); h = 96
        def dr(d, S):
            d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), 48 * S, fill=(22, 22, 26, 235))
            d.ellipse((18 * S, 18 * S, 78 * S, 78 * S), fill=ICE)
        img = ss(dr, w, h); d = ImageDraw.Draw(img)
        d.text((48, 48), name[:1].upper(), font=font('InterTight.ttf', 30, 'Bold'), fill=INK, anchor='mm')
        d.text((96, 18), name, font=f1, fill=WHITE); d.text((96, 54), sub, font=f2, fill=(190, 190, 198))
        return img

    def ov_stat(self, cv, t, o):
        """percentage card: white pill with big number on top, coloured panel with labelled bars below"""
        p = prog(t, o['t0'], 0.28); po = prog(t, o['t1'], 0.18)
        if po >= 1: return
        if o.get('row_at') and 'row_times' not in o: o['row_times'] = [self.cue(x) for x in o['row_at']]
        rows = []
        for k, (l, v) in enumerate(o['rows']):
            if o.get('row_times'):
                tk = o['row_times'][k]; q = ease_out(prog(t, tk, 0.4)); v = 0.06 + (float(v) - 0.06) * round(q * 6) / 6
            rows.append((l, float(v)))
        card = self.stat_card(o['value'], tuple(rows), tuple(o.get('panel', (142, 42, 46))),
                              tuple(o.get('frame', (246, 227, 211))), tuple(o.get('accent', (142, 42, 46))), tuple(o.get('bar', o.get('accent', (142, 42, 46)))),
                              o.get('w', 390), o.get('bar_x', 0.7))
        sc = (0.7 + 0.3 * back(p, 1.6)) * (1 - 0.15 * ease_in(po))
        paste(cv, card, FW * o.get('x', 0.5), FH * o.get('y', 0.67), sc, clamp(p * 3) * (1 - ease_in(po)))

    @lru_cache(32)
    def stat_card(self, value, rows, panel, frame, accent, bar, w, bar_x=0.7):
        ns = int(w * 0.2)
        while ns > 20 and font('Montserrat.ttf', ns, 'Bold').getlength(value) > w * 0.78: ns -= 2
        fnum = font('Montserrat.ttf', ns, 'Bold'); flab = font('Montserrat.ttf', int(w * 0.062), 'SemiBold')
        pad = int(w * 0.045); pillh = int(w * 0.3); rowh = int(w * 0.105)
        lab_w = w * 0.6; lines = []
        for lab, v in rows:
            if '|' in lab: lines.append((lab.split('|'), v)); continue
            parts, cur = [], ''
            for wd in lab.split():
                if cur and flab.getlength(cur + ' ' + wd) > lab_w: parts.append(cur); cur = wd
                else: cur = (cur + ' ' + wd).strip()
            parts.append(cur); lines.append((parts, v))
        nrow = sum(len(pp) for pp, _ in lines)
        h = pad * 2 + pillh + int(w * 0.05) + nrow * rowh + int(w * 0.04)
        R = int(w * 0.07)
        def dr(d, S):
            d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), R * S, fill=frame + (255,))
            d.rounded_rectangle((pad * S, pad * S, (w - pad) * S, (h - pad) * S), int(R * 0.8) * S, fill=panel + (255,))
            d.rounded_rectangle((pad * S, pad * S, (w - pad) * S, (pad + pillh) * S), int(pillh / 2) * S, fill=(255, 255, 255, 255))
            y = pad + pillh + int(w * 0.05)
            bx0, bx1 = int(w * bar_x), w - pad - int(w * 0.06); bh = int(rowh * 0.52)
            for parts, v in lines:
                yb = y + (rowh - bh) // 2
                d.rounded_rectangle((bx0 * S, yb * S, bx1 * S, (yb + bh) * S), bh * S // 2, fill=(255, 255, 255, 255))
                fx = bx0 + max(bh, (bx1 - bx0) * clamp(v))
                d.rounded_rectangle(((bx0 + 3) * S, (yb + 3) * S, (fx - 3) * S, (yb + bh - 3) * S), (bh - 6) * S // 2, fill=bar + (255,))
                y += len(parts) * rowh
        img = ss(dr, w, h); d = ImageDraw.Draw(img)
        d.text((w / 2, pad + pillh / 2), value, font=fnum, fill=accent, anchor='mm')
        y = pad + pillh + int(w * 0.05)
        for parts, v in lines:
            for k, ln in enumerate(parts): d.text((pad + int(w * 0.07), y + k * rowh + rowh / 2), ln, font=flab, fill=WHITE, anchor='lm')
            y += len(parts) * rowh
        out = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
        shd = Image.new('L', out.size, 0); ImageDraw.Draw(shd).rounded_rectangle((20, 26, 20 + w, 26 + h), R, fill=110)
        sl = Image.new('RGBA', out.size, (0, 0, 0, 255)); sl.putalpha(shd.filter(ImageFilter.GaussianBlur(14)))
        out = Image.alpha_composite(out, sl); out.alpha_composite(img, (20, 20)); return out

    def ov_text(self, cv, t, o):
        """free text label (any face) at x,y"""
        if t >= o['t1']: return
        p = 1.0 if o.get('static') else prog(t, o['t0'], 0.2); a = clamp(p * 3) * (1.0 if o.get('static') else self.out_k(t, o))
        lines = o['text'].split('|'); size = o.get('size', 56); lh = size * o.get('lh', 1.12)
        for i, ln in enumerate(lines):
            spr = text_spr(ln, o.get('face', 'sans'), size, tuple(o.get('color', WHITE)), o.get('tracking', -0.01), SHADOW[0])
            paste(cv, spr, FW * o.get('x', 0.5), FH * o.get('y', 0.3) + (i - (len(lines) - 1) / 2) * lh,
                  1.0 if o.get('static') else 0.92 + 0.08 * ease_out(p), a, anchor=o.get('anchor', 'c'))
            if o.get('emoji') and i == len(lines) - 1:
                em = emoji(o['emoji'], int(size * 0.9)); ex = FW * o['x'] + (spr.width if o.get('anchor') == 'l' else spr.width / 2) + em.width * 0.42
                paste(cv, em, ex, FH * o['y'] + (i - (len(lines) - 1) / 2) * lh, 1, a)

    # ---------- subtitles
    def subs(self, cv, t):
        S = self.plan['subs']; mode = S.get('mode', 'micro')
        if mode == 'none': return
        hide = [(o['t0'], o['t1']) for o in self.ov if o['type'] in S.get('hide_under', ['accent'])]
        if any(a <= t < b for a, b in hide): return
        if mode == 'micro':                     # one small word at a time (reference style)
            w = next((w for w in self.W if w['s'] <= t < max(w['e'], w['s'] + 0.12)), None)
            if not w: return
            txt = w['w'].lower().strip('…,.!?:;—«»"')
            if S.get('keep_case'): txt = w['w'].strip('…,.!?:;—«»"')
            spr = text_spr(txt, S.get('face', 'sans'), S.get('size', 40), WHITE, 0, max(0.7, SHADOW[0]))
            card = self.card_at(t)
            y = FH * (card.get('subs_y', 0.5) if card else S.get('y', 0.47))
            paste(cv, spr, FW * S.get('x', 0.5), y, 1, 1, anchor=S.get('anchor', 'c'))
        else:                                   # 'bold' karaoke groups
            self.subs_bold(cv, t, S)

    def subs_bold(self, cv, t, S):
        if not hasattr(self, '_groups'):
            gs, cur = [], []
            for i, w in enumerate(self.W):
                cur.append(w); nxt = self.W[i + 1] if i + 1 < len(self.W) else None
                ch = sum(len(x['w']) for x in cur)
                if nxt is None or nxt['seg'] != w['seg'] or len(cur) >= 3 or ch >= 15 or w['w'][-1] in ',.:!?—': gs.append(cur); cur = []
            self._groups = gs
        g = next((g for g in self._groups if g[0]['s'] <= t < g[-1]['e'] + 0.2), None)
        if not g: return
        size = S.get('size', 62); gap = 16; sprs = []
        for w in g:
            act = w['s'] <= t < w['e']
            sprs.append((text_spr(w['w'].upper().strip('…,.:;—'), 'bold', size, WHITE, 0, 0.9), act))
        tw = sum(s.width for s, _ in sprs) + gap * (len(sprs) - 1); x = FW / 2 - tw / 2
        sc = 0.85 + 0.15 * back(prog(t, g[0]['s'], 0.15))
        for spr, act in sprs:
            paste(cv, spr, x + spr.width / 2, FH * S.get('y', 0.69), sc * (1.08 if act else 1), 1 if act else 0.85); x += spr.width + gap

    # ---------- compose
    def compose(self, frame, t):
        base = self.camera(frame, t)
        c = self.card_at(t)
        if c: base = self.card_scene(base, t, c)
        cv = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); self.draw(cv, t)
        ov = np.asarray(cv, np.float32); a = ov[..., 3:4] / 255
        return np.clip(base * (1 - a) + ov[..., :3] * a, 0, 255).astype(np.uint8)

    def src_index(self, t):
        if t >= self.BODY: return None
        s = self.seg_at(t); return min(int(round((s['a'] + (t - s['o'])) * FPS)), int(s['b'] * FPS) - 1)

    def grab(self, si):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{si / FPS:.4f}', '-i', self.plan['src'], '-frames:v', '1', '-vf', f'scale={FW}:{FH}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        return np.frombuffer(raw, np.uint8).reshape(FH, FW, 3)

    def last_src(self): return int(self.SEG[-1]['b'] * FPS) - 4

    def run(self, worker, nw):
        chunk = (self.NF + nw - 1) // nw; fr = list(range(self.NF))[worker * chunk:(worker + 1) * chunk]
        idx = [self.src_index(f / FPS) for f in fr]; real = [i for i in idx if i is not None]
        start = min(real) if real else self.last_src() - 1
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{start / FPS:.4f}', '-i', self.plan['src'], '-vf', f'scale={FW}:{FH}',
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{FW}x{FH}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', self.plan['work'] + f'/part{worker}.mp4'],
                               stdin=subprocess.PIPE)
        cur_i, cur = start - 1, None; fsz = FW * FH * 3
        for f, si in zip(fr, idx):
            want = si if si is not None else self.last_src()
            while cur_i < want:
                buf = dec.stdout.read(fsz)
                if len(buf) < fsz: break
                cur = np.frombuffer(buf, np.uint8).reshape(FH, FW, 3); cur_i += 1
            enc.stdin.write(self.compose(cur, f / FPS).tobytes())
            if f % 150 == 0: print(f'w{worker} {f}/{self.NF}', flush=True)
        enc.stdin.close(); enc.wait(); dec.kill()


def cues(plan):
    r = Renderer(plan)
    for o in r.ov:
        print(f"{o['t0']:6.2f}-{o['t1']:6.2f}  {o['type']:9s} {o.get('text', o.get('emoji', o.get('kind', o.get('n', ''))))}")


def preview(plan, times):
    r = Renderer(plan); os.makedirs(plan['work'] + '/fr', exist_ok=True); paths = []
    for t in times:
        si = r.src_index(t); si = si if si is not None else r.last_src()
        p = plan['work'] + f'/fr/p_{t:05.2f}.jpg'
        Image.fromarray(r.compose(r.grab(si), t)).resize((360, 640)).save(p, quality=88); paths.append(p)
    cols = min(6, len(paths)); rows = (len(paths) + cols - 1) // cols
    grid = Image.new('RGB', (360 * cols, 640 * rows))
    for i, p in enumerate(paths): grid.paste(Image.open(p), ((i % cols) * 360, (i // cols) * 640))
    grid.save(plan['work'] + '/fr/grid.jpg', quality=85); print(plan['work'] + '/fr/grid.jpg')


def render_video(plan, script):
    n = os.cpu_count() or 2
    procs = [subprocess.Popen([sys.executable, script, '_worker', plan['_path'], str(i), str(n)]) for i in range(n)]
    for p in procs: p.wait()
    if any(p.returncode for p in procs): raise SystemExit('render failed')


# ============================================================ audio
def audio(plan):
    from scipy.signal import butter, sosfilt, fftconvolve
    work = plan['work']; tl = json.load(open(work + '/timeline.json')); cue = Cues(tl)
    TOTAL = tl['total']; N = int(TOTAL * SR) + SR; rng = np.random.default_rng(3)
    T = lambda s: int(round(s * SR))

    def rd(p):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        return np.frombuffer(raw, np.float32).reshape(-1, 2)

    def wr(p, a):
        sh(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=a.astype(np.float32).tobytes())

    src = rd(plan['src']).mean(1); voice = np.zeros(N, np.float32)
    for s in tl['segs']:
        seg = src[T(s['a']):T(s['b'])].copy(); f = T(0.012)
        if len(seg) > 2 * f: seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        voice[T(s['o']):T(s['o']) + len(seg)] += seg[:N - T(s['o'])]
    wr(work + '/voice_raw.wav', np.stack([voice, voice], 1))
    sh(['ffmpeg', '-v', 'error', '-y', '-i', work + '/voice_raw.wav', '-af',
        'highpass=f=85,afftdn=nf=-30:nr=10,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,'
        'acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=2,loudnorm=I=-15:TP=-2:LRA=7', '-ar', str(SR), work + '/voice.wav'])
    v = rd(work + '/voice.wav')[:N]; v = np.pad(v, ((0, N - len(v)), (0, 0)))

    lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
    hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
    bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
    def env(n, a, d): t = np.arange(n) / SR; return np.minimum(t / max(a, 1e-4), 1) * np.exp(-np.maximum(t - a, 0) / d)
    def place(bus, x, t, g=1.0, pan=0.0):
        i = T(t)
        if x.ndim == 1: x = np.stack([x * math.cos((pan + 1) * math.pi / 4) * 1.41, x * math.sin((pan + 1) * math.pi / 4) * 1.41], 1)
        j = min(N, i + len(x))
        if j > i >= 0: bus[i:j] += x[:j - i] * g

    # --- sound kit (technique 5): subtle UI-like sounds
    def click():          # mouse click
        n = T(0.04); y = bp(rng.standard_normal(n), 1800, 6000) * env(n, 0.0005, 0.004)
        y[T(0.012):] += bp(rng.standard_normal(n - T(0.012)), 1500, 5000) * env(n - T(0.012), 0.0005, 0.003) * 0.6; return y * 0.9
    def key():            # keyboard key
        n = T(0.05); c = rng.uniform(1200, 2600)
        y = bp(rng.standard_normal(n), c * 0.6, c * 1.5) * env(n, 0.0008, 0.008)
        y += np.sin(2 * np.pi * rng.uniform(180, 260) * np.arange(n) / SR) * env(n, 0.001, 0.01) * 0.3; return y * 0.8
    def whoosh(d=0.45):
        n = T(d); x = rng.standard_normal(n); out = np.zeros(n); B = 256; zi = np.zeros((2, 2))
        for i in range(0, n, B):
            fc = 300 * (5000 / 300) ** (i / n); sos = butter(2, [fc / 1.4, min(fc * 1.4, SR / 2 - 100)], 'band', fs=SR, output='sos')
            out[i:i + B], zi = sosfilt(sos, x[i:i + B], zi=zi)
        return out * np.sin(np.pi * np.linspace(0, 1, n) ** 0.7) ** 2 * 1.4
    def pop():
        n = T(0.08); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(1200 * (420 / 1200) ** (t / 0.08)) / SR
        return np.sin(ph) * env(n, 0.002, 0.022) * 0.7
    def boom():
        n = T(0.8); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(45 + 110 * np.exp(-t / 0.05)) / SR
        return np.tanh(1.5 * np.sin(ph)) * np.exp(-t / 0.25)
    def shutter():
        return np.concatenate([click(), np.zeros(T(0.05)), click() * 0.7])

    lvl = {'off': 0, 'min': 0.55, 'normal': 0.85}.get(plan['sfx'], 0.55)
    fx = np.zeros((N, 2))
    if lvl:
        rr = Renderer.__new__(Renderer); rr.plan = plan; rr.tl = tl; rr.cue = cue; rr.W = tl['words']
        for o in [Renderer.resolve(rr, o) for o in plan['overlays']]:
            s = o.get('sfx', 'auto')
            if s == 'none': continue
            ty = o['type']
            if s == 'auto':
                s = {'headline': 'keys', 'accent': 'click', 'number': 'click', 'sticker': 'pop', 'card': 'whoosh',
                     'comments': 'clicks', 'profile': 'click', 'doodle': 'none', 'text': 'click', 'stat': 'pop'}.get(ty, 'none')
            if s == 'keys':
                for tt in o['times']: place(fx, key(), tt, 0.20, rng.uniform(-0.3, 0.3))
            elif s == 'click': place(fx, click(), o['t0'], 0.30)
            elif s == 'clicks':
                for k in range(len(o['items'])): place(fx, click(), o['t0'] + k * o.get('stagger', 0.35), 0.26)
            elif s == 'pop': place(fx, pop(), o['t0'], 0.16)
            elif s == 'whoosh':
                place(fx, whoosh(), o['t0'] - 0.25, 0.16)
                if ty == 'card': place(fx, whoosh(0.35)[::-1], o['t1'] - 0.2, 0.12)
            elif s == 'boom': place(fx, boom(), o['t0'], 0.35)
            elif s == 'shutter': place(fx, shutter(), o['t0'], 0.3)
        for s in tl['segs']:
            if s.get('whip'): place(fx, whoosh(), s['o'] - 0.25, 0.16)
        fx *= lvl

    # --- music (technique 6): user file if given, else soft synthesized bed
    M = plan['music']; mus = np.zeros((N, 2))
    if M.get('file'):
        m = rd(M['file'])
        if len(m): mus = np.tile(m, (N // len(m) + 1, 1))[:N]
    elif M.get('synth', True):
        bpm = M.get('bpm', 96); beat = 60 / bpm; bar = beat * 4
        prog_ = [(57, 0), (65, 1), (60, 1), (67, 1)]   # Am F C G (warm)
        midi = lambda m: 440 * 2 ** ((m - 69) / 12)
        saw = lambda f, t: 2 * ((f * t) % 1) - 1
        for b in range(int(TOTAL / bar) + 2):
            r, maj = prog_[b % 4]; notes = [r, r + (4 if maj else 3), r + 7]
            n = T(bar + 0.4); tt = np.arange(n) / SR
            pad = sum(saw(midi(m - 12) * d, tt) for m in notes for d in (0.997, 1.003)) / 6
            pad = lp(pad, 1100) * np.minimum(tt / 0.4, 1) * np.minimum(np.maximum(bar + 0.4 - tt, 0) / 0.4, 1)
            place(mus, pad, b * bar, 0.2)
            for k in range(8):
                m = [notes[0] + 12, notes[1] + 12, notes[2] + 12, notes[1] + 12][k % 4]; nn = T(0.5); t2 = np.arange(nn) / SR
                pl = lp(np.sin(2 * np.pi * midi(m) * t2) + 0.3 * np.sin(4 * np.pi * midi(m) * t2), 3000) * env(nn, 0.003, 0.18)
                place(mus, pl, b * bar + k * beat / 2, 0.07, -0.4 if k % 2 else 0.4)
            for k in range(4):
                n2 = T(0.3); t3 = np.arange(n2) / SR
                kick = np.sin(2 * np.pi * np.cumsum(50 + 70 * np.exp(-t3 / 0.04)) / SR) * np.exp(-t3 / 0.09)
                place(mus, kick, b * bar + k * beat, 0.10)
                place(mus, hp(rng.standard_normal(T(0.03)), 7000) * env(T(0.03), 0.001, 0.01), b * bar + k * beat + beat / 2, 0.035)
    tt = np.arange(N) / SR
    mus *= np.clip(tt / 0.8, 0, 1)[:, None] * np.clip((TOTAL - tt) / 1.0, 0, 1)[:, None]
    # duck under voice
    va = np.abs(v.mean(1)); w = T(0.03); e = np.sqrt(np.convolve(va ** 2, np.ones(w) / w, 'same'))
    e = e / (np.percentile(e[e > 1e-4], 95) + 1e-9); smo = np.zeros(N); acc = 0.0
    for i in range(0, N, 256):
        x = e[i:i + 256].max(); acc = x if x > acc else acc * 0.94 + x * 0.06; smo[i:i + 256] = acc
    target = M.get('level', 0.22)                     # "minimal volume" — ~ -30 LUFS under voice
    if M.get('file'):
        rms = np.sqrt((mus ** 2).mean()) + 1e-9; mus = mus / rms * 0.03
    mus *= (target * (1 - 0.5 * np.clip(smo, 0, 1)))[:, None]
    mix = v + mus + fx
    wr(work + '/mix_pre.wav', mix)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', work + '/mix_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9', '-ar', str(SR), work + '/mix.wav'])
    for nm, a in (('stem_music', mus), ('stem_sfx', fx)): wr(work + f'/{nm}.wav', a)
    print('audio ok')


def final(plan, script):
    w = plan['work']
    if not os.path.exists(w + '/mix.wav'): audio(plan)
    parts = sorted(glob.glob(w + '/part*.mp4'))
    if not parts: render_video(plan, script); parts = sorted(glob.glob(w + '/part*.mp4'))
    open(w + '/parts.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', w + '/parts.txt', '-i', w + '/mix.wav', '-map', '0:v', '-map', '1:a',
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
        '-c:a', 'aac', '-b:a', '256k', '-shortest', plan['out']])
    print('final ->', plan['out'])


if __name__ == '__main__':
    a = sys.argv[1:]; script = os.path.abspath(__file__)
    if a[0] == 'setup': setup()
    elif a[0] == 'probe': probe(a[1], a[2])
    elif a[0] == 'asr': asr(a[1], json.loads(open(a[2]).read()) if os.path.exists(a[2]) else json.loads(a[2]))
    else:
        plan = load_plan(a[1]); plan['_path'] = os.path.abspath(a[1])
        if a[0] == 'words':
            tl = build_timeline(plan); seen = {}
            out = []
            for w in tl['words']:
                k = norm(w['w']); n = seen.get(k, 0); seen[k] = n + 1
                out.append(f"{w['s']:.2f} {w['w']}" + (f'#{n}' if n else ''))
            print(' | '.join(out))
            print('segments at:', [round(s['o'], 2) for s in tl['segs']], 'total', round(tl['total'], 2))
        elif a[0] == 'cues': cues(plan)
        elif a[0] == 'preview': preview(plan, [float(x) for x in a[2:]])
        elif a[0] == 'audio': audio(plan)
        elif a[0] == 'video': [os.remove(p) for p in glob.glob(plan['work'] + '/part*.mp4')]; render_video(plan, script)
        elif a[0] == '_worker': Renderer(plan).run(int(a[2]), int(a[3]))
        elif a[0] == 'final': final(plan, script)
