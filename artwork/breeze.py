#!/usr/bin/env python3
# breeze.py DIR : the "Feel the Breeze" poster, wide for the front page and tall for a wall. needs rsvg-convert and Noto Sans
import re, subprocess, sys
logo = re.findall(r' d="([^"]+)"', open(sys.path[0] + '/../docs/img/c.svg').read())
def poster(w, h, size, cx, cy, tx, ty, font, anchor):
    s = size / 1330
    c = f'<g transform="translate({cx} {cy}) scale({s:.4f}) translate(965 -965) rotate(90)">%s</g>'
    p = ''.join(f'<path d="{d}"/>' for d in logo)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1560b4"/><stop offset=".45" stop-color="#3f95dd"/>
<stop offset=".8" stop-color="#8cc8f2"/><stop offset="1" stop-color="#cfeafb"/></linearGradient>
</defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
{c % f'<g fill="#fff">{p}</g>'}
<text x="{tx}" y="{ty}" font-family="Noto Sans" font-weight="300" font-size="{font}" fill="#fff" text-anchor="{anchor}">Feel the Breeze</text>
<text x="{tx}" y="{ty + font * .75}" font-family="Noto Sans" font-weight="400" font-size="{font * .36:.0f}" fill="#fff" text-anchor="{anchor}">Chamesle 1</text>
</svg>'''
for name, svg in (('breeze', poster(1920, 800, 460, 480, 400, 830, 420, 120, 'start')),
                  ('breeze-tall', poster(2400, 3600, 1150, 1200, 1300, 1200, 2620, 250, 'middle'))):
    # letters become shapes: nobody else has to have the font
    subprocess.run(['rsvg-convert', '-f', 'svg', '-o', f'{sys.argv[1]}/{name}.svg'], input=svg.encode(), check=True)
