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
DETAIL = {r['scene']: r for r in DATA['detail']}
FONT = "-apple-system, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
THEMES = {
    'light': dict(bg='#ffffff', panel='#f6f8fa', line='#d1d9e0', text='#1f2328', dim='#59636e', fast='#7c83f7', medium='#0284c7', quality='#0d9488', other='#8b98a5', onbar='#ffffff',
                  night='#eef6f6', wire='#0f766e'),
    'dark': dict(bg='#0d1117', panel='#151b23', line='#3d444d', text='#f0f6fc', dim='#9198a1', fast='#8b8ff8', medium='#38bdf8', quality='#2dd4bf', other='#66707b', onbar='#0d1117',
                 night='#0f1a20', wire='#5eead4'),
}
OURS = ('fast', 'medium', 'quality')
BETAS = ('beta3', 'beta4')
LABEL = {'amd': 'AMD 4.1.2 (official)', 'exact': 'cyboman exact', 'beta4': 'cyboman beta 4', 'beta3': 'cyboman beta 3', 'noexcuse-plus': 'NoExcuse FSR4+', 'noexcuse-minus': 'NoExcuse FSR4-',
         'noexcuse-lite': 'NoExcuse FSR4- Lite', 'fast': 'Filigree fast', 'medium': 'Filigree medium', 'quality': 'Filigree quality'}


def color(i):
    return i if i in OURS else 'other'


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


def legend(s, x, y, keys, names):
    for key in keys:
        s.rect(x, y, 12, 12, color(key), 3)
        s.text(x + 18, y + 11, names[key], 13, 'text' if key == 'quality' else 'dim', weight=700 if key == 'quality' else 400)
        x += 44 + 7.4 * len(names[key])


def bars(theme, file, name, title, sub, right, rows, key, scale, col):
    s = Svg(860, 92 + 34 * len(rows), theme, name)
    s.text(20, 30, title, 17, weight=600)
    s.text(20, 51, sub, 13, 'dim')
    s.text(840, 51, right, 13, 'dim', 'end')
    x0 = 190
    for i, r in enumerate(sorted(rows, key=lambda r: r[key])):
        y, mine = 70 + 34 * i, r['id'] in OURS
        s.text(x0 - 12, y + 17, LABEL[r['id']], 13, 'text' if mine else 'dim', 'end', 700 if mine else 400)
        s.rect(x0, y, r[key] * scale, 24, color(r['id']), 4)
        s.text(x0 + r[key] * scale - 10, y + 17, f'{r[key]:.2f}', 13, 'onbar', 'end', 700)
        s.text(840, y + 17, col(r), 13, 'text' if mine else 'dim', 'end', 700 if mine else 400)
    s.save(f'{file}-{theme}')


def speed(theme):
    rows = DATA['sample']
    bars(theme, 'speed', 'Upscaler time per frame and frame rate, 1080p to 4K, RX 7800 XT', 'Upscaler time per frame', 'milliseconds on an RX 7800 XT, 1080p → 4K, less is better',
         'FPS in the sample', rows, 'ms', 520 / max(r['ms'] for r in rows), lambda r: f"{r['fps']:.1f}")


def closeness(theme):               # both charts on one scale
    rows = DATA['sample']; scale = 520 / max(r['native_diff'] for r in rows)
    bars(theme, 'native', 'Difference from native 4K and fine detail kept, 1080p to 4K, camera moving', 'Difference from native 4K', 'RMS difference in levels of 255, 1080p → 4K, camera moving, less is closer',
         'fine detail (native = 100 %)', rows, 'native_diff', scale, lambda r: f"{r['detail'] * 100:.0f} %")
    bars(theme, 'official', 'Difference from the picture of AMD FSR 4.1.2 and fine detail next to it, 1080p to 4K, camera moving', 'Difference from AMD’s official FSR 4.1.2',
         'RMS difference in levels of 255, same scene and scale, less is closer', 'fine detail (AMD = 100 %)', [r for r in rows if r['id'] != 'amd'], 'amd_diff', scale, lambda r: f"{r['amd_detail'] * 100:.0f} %")


def tradeoff(theme):
    s = Svg(860, 470, theme, 'Fine detail kept against frame rate for FSR 4 variants, 1080p to 4K, RX 7800 XT')
    s.text(20, 30, 'Quality against speed', 17, weight=600)
    s.text(20, 51, 'AMD’s FSR sample on an RX 7800 XT, 1080p → 4K, camera moving; up and to the right is better', 13, 'dim')
    x0, y0, w, h = 64, 100, 776, 308
    X = lambda fps: x0 + (fps - 105) / 55 * w
    Y = lambda v: y0 + h - (v - 0.5) / 0.4 * h
    s.text(20, y0 - 18, 'fine detail kept (native = 100 %)', 12, 'dim')
    for v in (0.5, 0.6, 0.7, 0.8, 0.9):
        s.line(x0, Y(v), x0 + w, Y(v), stroke_width=1, opacity=0.6)
        s.text(x0 - 8, Y(v) + 4, f'{v * 100:.0f} %', 11, 'dim', 'end')
    for fps in range(110, 161, 10):
        s.text(X(fps), y0 + h + 18, str(fps), 11, 'dim', 'middle')
    s.text(x0 + w / 2, y0 + h + 40, 'FPS in the sample', 12, 'dim', 'middle')
    rows = [r for r in DATA['sample'] if r['id'] not in BETAS]      # beta 4 is the same picture as fast, bit for bit, and beta 3 scores the same here: one point
    best = [r for r in rows if not any(o['fps'] > r['fps'] and o['detail'] >= r['detail'] for o in rows)]
    best.sort(key=lambda r: r['fps'])
    for a, b in zip(best, best[1:]):
        s.line(X(a['fps']), Y(a['detail']), X(b['fps']), Y(b['detail']), 'quality', stroke_width=2, stroke_dasharray='6 5', opacity=0.7)
    s.label(X(159.5), Y(0.875), 'faster and sharper ↗', 13, 'quality', 'end', 600)
    s.label(X(134.5) + 14, Y(0.78), 'on this line: nothing else is both faster and sharper', 12, 'quality')
    # label place per variant: (dx, dy of the name, anchor)
    right, left, up, down = (13, -10, 'start'), (-13, -10, 'end'), (0, -28, 'middle'), (0, 22, 'middle')
    place = {'amd': up, 'exact': up, 'noexcuse-plus': down, 'noexcuse-minus': left, 'medium': left}
    for r in sorted(rows, key=lambda r: r['id'] in OURS):
        mine = r['id'] in OURS
        dx, dy, anchor = place.get(r['id'], right)
        x, y = X(r['fps']), Y(r['detail'])
        s.label(x + dx, y + dy, LABEL[r['id']] + (' (= beta 4)' if r['id'] == 'fast' else ''), 13, 'text' if mine else 'dim', anchor, 700 if mine else 400)
        s.label(x + dx, y + dy + 15, f"{r['fps']:.0f} FPS · {r['detail'] * 100:.0f} %", 11, 'dim', anchor)
        s.circle(x, y, 8 if mine else 6, color(r['id']), stroke=s.c['bg'], stroke_width=1.5)
    s.save(f'tradeoff-{theme}')


def motion(theme):
    ids = [('wires_slow', 'Thin wires', 'slow pan'), ('wires_fast', 'Thin wires', 'fast pan'), ('wires_sub', 'Thin lines', 'sub-pixel pan'), ('stripes', 'Fine stripes', 'on a moving object'),
           ('railing', 'Railing', 'bars in front'), ('ghost', 'Ghost outline', 'behind an object')]
    s = Svg(860, 372, theme, 'Flicker of thin detail in motion for the three versions of Filigree and AMD FSR 4.1.2')
    s.text(20, 30, 'Flicker and ghosting in motion', 17, weight=600)
    s.text(20, 51, 'cyboman beta 4 (= fast) is 100, less is better; synthetic scenes with a known true picture, 1080p → 4K', 13, 'dim')
    legend(s, 20, 68, OURS + ('amd',), LABEL)
    y0, h = 318, 172
    for v in (0, 50, 100):
        s.line(48, y0 - v / 100 * h, 840, y0 - v / 100 * h, stroke_width=1, opacity=0.6)
        s.text(40, y0 - v / 100 * h + 4, str(v), 11, 'dim', 'end')
    for i, (mid, name, sub) in enumerate(ids):
        r, gx = MOTION[mid]['performance'], 56 + 132 * i
        for j, key in enumerate(OURS + ('amd',)):
            v = 100 * r[key] / r['fast']
            bx, bh = gx + 29 * j, v / 100 * h
            s.rect(bx, y0 - bh, 26, bh, color(key), 3)
            s.label(bx + 13, y0 - bh - 6, f'{v:.0f}', 12, 'text' if key == 'quality' else 'dim', 'middle', 700 if key == 'quality' else 400)
        s.text(gx + 57, y0 + 20, name, 13, 'text', 'middle', 600)
        s.text(gx + 57, y0 + 37, sub, 12, 'dim', 'middle')
    s.save(f'motion-{theme}')


def detail(theme):
    groups = [('Pans by fractions of a pixel', [('perf/subslow', 'slow'), ('perf/subfast', 'fast')]),
              ('3D scenes', [('val/still', 'standing'), ('val/creep', 'creeping'), ('val/whip', 'fast turn'), ('val/bturn', 'turn'), ('val/bwalk', 'fast walk'), ('perf/walk3d', 'walk'), ('val/tilt', 'tilt'), ('val/sprint', 'sprint')])]
    keys, lo, hi, y0, h = ('medium', 'quality', 'amd'), -0.5, 2, 318, 210
    s = Svg(860, 384, theme, 'Distance to the true picture in motion: gain over cyboman beta 4 in dB, for medium, quality and AMD FSR 4.1.2')
    s.text(20, 30, 'How close to the true picture, in motion', 17, weight=600)
    s.text(20, 51, 'PSNR gain over cyboman beta 4 (= fast) in dB, more is better; 1080p → 4K, sharpening off', 13, 'dim')
    legend(s, 20, 68, keys, LABEL)
    Y = lambda v: y0 - (v - lo) / (hi - lo) * h
    for v in (0, 1, 2):
        s.line(48, Y(v), 840, Y(v), stroke_width=1.5 if v == 0 else 1, opacity=1 if v == 0 else 0.6)
        s.text(40, Y(v) + 4, f'+{v}' if v else '0', 11, 'dim', 'end')
    gx = 58
    for title, scenes in groups:
        s.text(gx + 38.5 * len(scenes) - 4, y0 + 48, title, 13, 'text', 'middle', 600)
        for scene, name in scenes:
            r = DETAIL[scene]['psnr_db']
            for j, key in enumerate(keys):
                v = r[key] - r['fast']
                bx = gx + 23 * j
                s.rect(bx, min(Y(v), Y(0)), 20, max(abs(Y(v) - Y(0)), 1), color(key), 2)
                s.label(bx + 10, Y(max(v, 0)) - 6 if v >= 0 else Y(v) + 14, '0.0' if abs(v) < 0.05 else f'{v:+.1f}'.replace('-', '−'), 11, 'text' if key == 'quality' else 'dim', 'middle', 700 if key == 'quality' else 400)
            s.text(gx + 33, y0 + 26, name, 12, 'dim', 'middle')
            gx += 77
        gx += 14
    s.save(f'detail-{theme}')


def banner(theme):
    s = Svg(1280, 320, theme, 'Filigree, an unofficial build of cyboman’s FSR 4 beta 4')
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
    s.text(64, 128, 'Filigree', 78, weight=800, letter_spacing=-1.5)
    s.text(66, 176, 'FSR 4 at half the cost on an RX 7800 XT,', 25, 'dim')
    s.text(66, 208, 'with rules that keep thin detail in the picture', 25, 'dim')
    s.text(66, 258, 'unofficial build of cyboman’s FSR 4 beta 4', 19, 'quality', weight=600)
    s.save(f'banner-{theme}')


os.makedirs(f'{ROOT}/docs/img', exist_ok=True)
for t in THEMES:
    for draw in (banner, speed, closeness, tradeoff, motion, detail):
        draw(t)
