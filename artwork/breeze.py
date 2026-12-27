#!/usr/bin/env python3
# breeze.py DIR : the "Feel the Libre Breeze" poster, wide for the front page (breeze is for small screens) and tall for a wall. needs rsvg-convert, numpy, Pillow and Noto Sans
import io, re, subprocess, sys
import numpy as np
from PIL import Image
logo = ''.join(f'<path d="{d}"/>' for d in re.findall(r' d="([^"]+)"', open(sys.path[0] + '/../docs/img/c.svg').read()))
def poster(w, h, size, cx, cy, tx, ty, font, anchor):
    c = f'<g transform="translate({cx} {cy}) scale({size / 1330:.4f}) translate(965 -965) rotate(90)">{logo}</g>'
    # the wind: long threads of light
    wind = ''.join(f'<path d="M{-.1*w:.0f} {y*h:.0f}C{.25*w:.0f} {(y-a)*h:.0f} {.55*w:.0f} {(y+a)*h:.0f} {1.1*w:.0f} {(y-b)*h:.0f}" stroke-width="{t*h/800:.1f}" stroke-opacity="{o}"/>'
        for y, a, b, t, o in ((.60, .20, .16, 26, .10), (.64, .22, .20, 9, .22), (.67, .19, .24, 3, .45), (.73, .16, .20, 40, .08), (.77, .20, .27, 5, .30), (.82, .15, .22, 2, .5)))
    rng = np.random.default_rng(1)
    stars = ''.join(f'<circle cx="{x*w:.0f}" cy="{y*y*h*.5:.0f}" r="{r*h/800:.2f}" fill-opacity="{(1-y)*.8:.2f}"/>' for x, y, r in zip(rng.random(110), rng.random(110), .5 + rng.random(110)**4 * 1.6))
    k = h / 800
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b2f7c"/><stop offset=".3" stop-color="#2468c4"/>
<stop offset=".58" stop-color="#58aeea"/><stop offset=".8" stop-color="#a9dcf6"/><stop offset=".93" stop-color="#fbe3d6"/><stop offset="1" stop-color="#ffd2b8"/></linearGradient>
<radialGradient id="sun" cx="{cx}" cy="{h*1.02}" r="{.75*max(w, h)}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff6e6" stop-opacity=".95"/><stop offset=".35" stop-color="#ffe9d2" stop-opacity=".3"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<radialGradient id="halo" cx="{cx}" cy="{cy}" r="{size}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#dff4ff" stop-opacity=".6"/><stop offset="1" stop-color="#bfe6ff" stop-opacity="0"/></radialGradient>
<linearGradient id="fade" x1="0" y1="{cy-size*.5}" x2="0" y2="{cy+size*.52}" gradientUnits="userSpaceOnUse"><stop offset=".35" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity=".5"/></linearGradient>
<mask id="m"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{size*.05:.1f}"/></filter>
<filter id="soft" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="{4*k:.1f}"/></filter>
<filter id="hush" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="{font*.12:.1f}"/></filter>
</defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/><rect width="{w}" height="{h}" fill="url(#sun)"/>
<g fill="#fff">{stars}</g>
<rect width="{w}" height="{h}" fill="url(#halo)"/>
<g fill="none" stroke="#fff" filter="url(#soft)">{wind}</g>
<g fill="#fff" mask="url(#m)"><g filter="url(#glow)" opacity=".9">{c}</g>{c}</g>
<g font-family="Noto Sans" fill="#fff" text-anchor="{anchor}"><g fill="#0f4a96" opacity=".45" filter="url(#hush)"><text x="{tx}" y="{ty}" font-weight="300" font-size="{font}">Feel the Libre Breeze</text></g>
<text x="{tx}" y="{ty}" font-weight="200" font-size="{font}">Feel the Libre Breeze</text>
<text x="{tx}" y="{ty + font * .75}" font-weight="400" font-size="{font * .3:.0f}" letter-spacing="{font * .06:.0f}">Chamesle GNU/Noel 1</text></g>
</svg>'''
for name, a in (('breeze-wide', (2560, 640, 430, 640, 300, 1020, 325, 128, 'start')), ('breeze', (1920, 800, 440, 480, 380, 770, 400, 108, 'start')), ('breeze-tall', (2400, 3600, 1200, 1200, 1250, 1200, 2480, 206, 'middle'))):
    png = subprocess.run(['rsvg-convert'], input=poster(*a).encode(), stdout=subprocess.PIPE, check=True).stdout
    i = np.asarray(Image.open(io.BytesIO(png)).convert('RGB'), float)
    i += np.random.default_rng(2).normal(0, 1.6, i.shape[:2])[..., None]      # grain, or the sky has steps
    Image.fromarray(i.clip(0, 255).astype('uint8')).save(f'{sys.argv[1]}/{name}.jpg', quality=88)
