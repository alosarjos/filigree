#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# charts.py: draws the banner and the charts of the README from docs/data/benchmarks.json into docs/img/, one SVG per color theme.
# Needs only Python's standard library.
import json, math, os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(f'{ROOT}/docs/data/benchmarks.json', encoding='utf-8'))
SAMPLE = {r['id']: r for r in DATA['sample']}
MOTION = {r['id']: r for r in DATA['motion']}
FONT = "-apple-system, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
THEMES = {
    'light': dict(bg='#ffffff', panel='#f6f8fa', line='#d1d9e0', text='#1f2328', dim='#59636e', this='#0d9488', beta3='#6366f1', other='#8b98a5', onbar='#ffffff',
                  night='#eef6f6', wire='#0f766e'),
    'dark': dict(bg='#0d1117', panel='#151b23', line='#3d444d', text='#f0f6fc', dim='#9198a1', this='#2dd4bf', beta3='#8b8ff8', other='#66707b', onbar='#0d1117',
                 night='#0f1a20', wire='#5eead4'),
}
LABEL = {'official': 'AMD 4.1.2 (official)', 'exact': 'cyboman exact', 'beta3': 'cyboman beta 3', 'noexcuse-plus': 'NoExcuse FSR4+', 'noexcuse-minus': 'NoExcuse FSR4-',
         'noexcuse-lite': 'NoExcuse FSR4- Lite', 'this': 'fsr4-override'}


class Svg:
    def __init__(self, w, h, theme, title):
        self.c, self.w, self.h = THEMES[theme], w, h
        self.out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" font-family="{FONT}">',
                    f'<title>{escape(title)}</title>']

    def color(self, name):
        return self.c.get(name, name)

    def rect(self, x, y, w, h, fill, r=0, **kw):
        self.add('rect', x=x, y=y, width=w, height=h, rx=r, fill=self.color(fill), **kw)

    def line(self, x1, y1, x2, y2, stroke='line', **kw):
        self.add('line', x1=x1, y1=y1, x2=x2, y2=y2, stroke=self.color(stroke), **kw)

    def circle(self, x, y, r, fill, **kw):
        self.add('circle', cx=x, cy=y, r=r, fill=self.color(fill), **kw)

    def text(self, x, y, s, size=13, fill='text', anchor='start', weight=400, **kw):
        self.add('text', escape(s), x=x, y=y, font_size=size, fill=self.color(fill), text_anchor=anchor, font_weight=weight, **kw)

    def label(self, *a, **kw):      # text over grid lines
        self.text(*a, **kw, stroke=self.c['bg'], stroke_width=4, stroke_linejoin='round', paint_order='stroke')

    def add(self, tag, body=None, **attrs):
        a = ' '.join(f'{k.replace("_", "-")}="{round(v, 2) if isinstance(v, float) else v}"' for k, v in attrs.items())
        self.out.append(f'<{tag} {a}/>' if body is None else f'<{tag} {a}>{body}</{tag}>')

    def save(self, name):
        with open(f'{ROOT}/docs/img/{name}.svg', 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.out + ['</svg>', '']))


def speed(theme):
    rows = sorted(DATA['sample'], key=lambda r: r['ms'])
    s = Svg(860, 92 + 38 * len(rows), theme, 'Upscaler time per frame and frame rate, 1080p to 4K, RX 7800 XT')
    s.text(20, 30, 'Upscaler time per frame', 17, weight=600)
    s.text(20, 51, 'milliseconds on an RX 7800 XT, 1080p → 4K, less is better', 13, 'dim')
    s.text(840, 51, 'FPS in the sample', 13, 'dim', 'end')
    x0, scale = 190, 520 / max(r['ms'] for r in rows)
    for i, r in enumerate(rows):
        y, mine = 70 + 38 * i, r['id'] == 'this'
        s.text(x0 - 12, y + 18, LABEL[r['id']], 13, 'text' if mine else 'dim', 'end', 700 if mine else 400)
        s.rect(x0, y, r['ms'] * scale, 26, {'this': 'this', 'beta3': 'beta3'}.get(r['id'], 'other'), 4)
        s.text(x0 + r['ms'] * scale - 10, y + 18, f"{r['ms']:.2f}", 13, 'onbar', 'end', 700)
        s.text(840, y + 18, f"{r['fps']:.1f}", 13, 'text' if mine else 'dim', 'end', 700 if mine else 400)
    s.save(f'speed-{theme}')


def tradeoff(theme):
    s = Svg(860, 400, theme, 'Quality against upscaler time for seven FSR 4 variants')
    s.text(20, 30, 'What the speed costs', 17, weight=600)
    s.text(20, 51, 'picture against native 4K anti-aliasing, camera moving; up and to the left is better', 13, 'dim')
    # label side per variant: (dx, dy, anchor)
    right = (10, 4, 'start')
    panels = [('PSNR (dB)', 'psnr_db', 34.8, 36.2, 0.2, '%.1f', {'official': (0, -12, 'middle'), 'exact': (0, 20, 'middle'), 'noexcuse-plus': (0, -12, 'middle')}),
              ('Fine detail kept (1 = as sharp as native)', 'detail', 0.5, 0.9, 0.1, '%.1f', {'beta3': (-4, -11, 'start'), 'this': (12, 4, 'start'), 'official': (0, -12, 'middle'), 'exact': (0, -12, 'middle'), 'noexcuse-plus': (0, 20, 'middle')})]
    for k, (name, key, lo, hi, step, fmt, side) in enumerate(panels):
        x0, y0, w, h = 58 + 425 * k, 104, 350, 240
        X = lambda ms: x0 + (ms - 1.5) / 3.0 * w
        Y = lambda v: y0 + h - (v - lo) / (hi - lo) * h
        s.text(x0 - 38, y0 - 18, name, 13, weight=600)
        for i in range(round((hi - lo) / step) + 1):
            v = lo + i * step
            s.line(x0, Y(v), x0 + w, Y(v), stroke_width=1, opacity=0.6)
            s.text(x0 - 8, Y(v) + 4, fmt % v, 11, 'dim', 'end')
        for ms in (1.5, 2, 2.5, 3, 3.5, 4, 4.5):
            s.text(X(ms), y0 + h + 18, f'{ms:g}', 11, 'dim', 'middle')
        s.text(x0 + w / 2, y0 + h + 38, 'upscaler time (ms)', 12, 'dim', 'middle')
        for r in DATA['sample']:
            mine = r['id'] == 'this'
            dx, dy, anchor = side.get(r['id'], right)
            x, y = X(r['ms']), Y(r[key])
            s.label(x + dx, y + dy, LABEL[r['id']], 12, 'text' if mine else 'dim', anchor, 700 if mine else 400)
        for r in sorted(DATA['sample'], key=lambda r: r['id'] == 'this'):
            s.circle(X(r['ms']), Y(r[key]), 7 if r['id'] == 'this' else 5.5, {'this': 'this', 'beta3': 'beta3'}.get(r['id'], 'other'), stroke=s.c['bg'], stroke_width=1.5)
    s.save(f'tradeoff-{theme}')


def motion(theme):
    ids = [('wires_slow', 'Thin wires', 'slow pan'), ('wires_fast', 'Thin wires', 'fast pan'), ('stripes', 'Fine stripes', 'on a moving object'),
           ('railing', 'Railing', 'bars in front'), ('background', 'Background', 'while panning'), ('ghost', 'Ghost outline', 'behind an object')]
    s = Svg(860, 372, theme, 'Flicker of thin detail in motion for AMD FSR 4.1.2, cyboman beta 3 and fsr4-override')
    s.text(20, 30, 'Flicker and ghosting in motion', 17, weight=600)
    s.text(20, 51, 'cyboman beta 3 = 100, less is better; synthetic scenes with a known true picture, 1080p → 4K', 13, 'dim')
    x = 20
    for key, name, w in (('official', 'AMD 4.1.2 (official)', 160), ('beta3', 'cyboman beta 3', 130), ('this', 'fsr4-override', 0)):
        s.rect(x, 68, 12, 12, 'other' if key == 'official' else key, 3)
        s.text(x + 18, 79, name, 13, 'text' if key == 'this' else 'dim', weight=700 if key == 'this' else 400)
        x += w
    y0, h, gw = 318, 200, 136
    for v in (0, 50, 100):
        s.line(48, y0 - v / 100 * h, 840, y0 - v / 100 * h, stroke_width=1, opacity=0.6)
        s.text(40, y0 - v / 100 * h + 4, str(v), 11, 'dim', 'end')
    for i, (mid, name, sub) in enumerate(ids):
        r, gx = MOTION[mid]['performance'], 58 + 132 * i
        for j, key in enumerate(('official', 'beta3', 'this')):
            v = 100 * r[key] / r['beta3']
            bx, bh = gx + 38 * j, v / 100 * h
            s.rect(bx, y0 - bh, 34, bh, 'other' if key == 'official' else key, 3)
            s.label(bx + 17, y0 - bh - 6, f'{v:.0f}', 12, 'text' if key == 'this' else 'dim', 'middle', 700 if key == 'this' else 400)
        s.text(gx + 55, y0 + 20, name, 13, 'text', 'middle', 600)
        s.text(gx + 55, y0 + 37, sub, 12, 'dim', 'middle')
    s.save(f'motion-{theme}')


def banner(theme):
    s = Svg(1280, 320, theme, 'fsr4-override, an unofficial build of cyboman’s FSR 4 beta 3')
    s.rect(0.5, 0.5, 1279, 319, 'night', 18, stroke=s.c['line'])
    s.out.append('<clipPath id="c"><rect width="1280" height="320" rx="18"/></clipPath><g clip-path="url(#c)">')
    # a wire drawn on a grid that gets finer from left to right: cells the wire touches are filled
    wires = [lambda x: 96 + 46 * math.sin((x - 640) / 205), lambda x: 214 + 34 * math.sin((x - 560) / 160 + 1.2)]
    x = 690
    for cell, cols in ((32, 5), (16, 9), (8, 18), (4, 36)):
        for c in range(cols):
            cx = x + c * cell
            for f in wires:
                lo, hi = sorted((f(cx), f(cx + cell)))
                for row in range(int((lo - 1.5) // cell), int((hi + 1.5) // cell) + 1):
                    cover = min(1.0, (min(hi + 2, (row + 1) * cell) - max(lo - 2, row * cell)) / cell)
                    s.rect(cx, row * cell, cell - (1 if cell > 4 else 0.4), cell - (1 if cell > 4 else 0.4), 'wire', min(cell / 8, 3), opacity=round(0.25 + 0.7 * max(cover, 0), 2))
        x += cols * cell
    for f in wires:
        pts = ' '.join(f'{px},{f(px):.1f}' for px in range(x, 1290, 6))
        s.add('polyline', points=pts, fill='none', stroke=s.c['wire'], stroke_width=4, stroke_linecap='round')
    s.out.append('</g>')
    s.text(64, 128, 'fsr4-override', 68, weight=800, letter_spacing=-1.5)
    s.text(66, 176, 'Faster than AMD’s FSR 4.1.2 on an RX 7800 XT,', 25, 'dim')
    s.text(66, 208, 'steadier in motion than the beta it is built on', 25, 'dim')
    s.text(66, 258, 'unofficial build of cyboman’s FSR 4 beta 3', 19, 'this', weight=600)
    s.save(f'banner-{theme}')


os.makedirs(f'{ROOT}/docs/img', exist_ok=True)
for t in THEMES:
    for draw in (banner, speed, tradeoff, motion):
        draw(t)
