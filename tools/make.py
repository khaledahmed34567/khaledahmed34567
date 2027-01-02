"""Draws the pictures of the profile page. Each one comes wide and, with -m, for a phone.

PORTFOLIO = a checkout of the portfolio (fonts, drawings), PARTS = a folder with the posters, the
certificates and IBM Plex Mono. Every word becomes an outline, so no font file is published.
"""
import base64, io, os, re, sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image

P, Q = os.environ['PORTFOLIO'], os.environ['PARTS']
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')
BG, BG2, PANEL, LINE, TEXT, MUTED, ACC, SOFT, BLUE = '#070b12', '#0b1220', '#0f1626', '#1d2940', '#eef3fb', '#9aabc4', '#3b82f6', '#60a5fa', '#2563eb'

def sans(w): return instantiateVariableFont(TTFont(P + '/fonts/sans-latin.woff2'), {'wght': w} | ({'wdth': 100} if 'wdth' in [a.axisTag for a in TTFont(P + '/fonts/sans-latin.woff2')['fvar'].axes] else {}))
F = {'r': sans(400), 'b': sans(600), 'h': sans(700), 'px': TTFont(P + '/fonts/hacen-pixer.ttf'),
     'm': TTFont(Q + '/package/files/ibm-plex-mono-latin-400-normal.woff2'), 'mb': TTFont(Q + '/package/files/ibm-plex-mono-latin-600-normal.woff2')}
GS, CM = {k: f.getGlyphSet() for k, f in F.items()}, {k: f.getBestCmap() for k, f in F.items()}

def width(s, f, z):
    return sum(GS[f][CM[f].get(ord(c), '.notdef')].width for c in s) * z / F[f]['head'].unitsPerEm

def path(s, x, y, f, z):
    k = z / F[f]['head'].unitsPerEm; pen = SVGPathPen(GS[f], lambda v: format(round(v, 1), 'g'))
    for c in s:
        assert c == ' ' or ord(c) in CM[f], (c, f, s)
        g = GS[f][CM[f][ord(c)]]; g.draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += g.width * k
    return pen.getCommands()

def t(s, x, y, f='r', z=18, c=TEXT, a='start', x2=''):
    w = width(s, f, z); x -= w if a == 'end' else w / 2 if a == 'middle' else 0
    return f'<path fill="{c}" {x2} d="{path(s, x, y, f, z)}"/>'

def wrap(s, w, f, z):
    out = ['']
    for word in s.split():
        n = (out[-1] + ' ' + word).strip()
        if width(n, f, z) > w and out[-1]: out.append(word)
        else: out[-1] = n
    return out

def para(s, x, y, w, f='r', z=18, c=MUTED, lh=1.6):
    L = wrap(s, w, f, z); return ''.join(t(l, x, y + i * z * lh, f, z, c) for i, l in enumerate(L)), y + len(L) * z * lh

def box(x, y, w, h, fill=PANEL, line=LINE, sh=None, d=8, x2=''):
    return (f'<rect x="{x+d}" y="{y+d}" width="{w}" height="{h}" fill="{sh}"/>' if sh else '') + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{line}" stroke-width="2" {x2}/>'

def chips(items, x, y, w, z=15, h=34, fill=BG2, c=TEXT, cls=False, n0=0):
    o, cx = '', x
    for i, s in enumerate(items):
        cw = width(s, 'r', z) + 24
        if cx + cw > x + w and cx > x: cx, y = x, y + h + 8
        o += (f'<g class="k" style="animation-delay:{(n0+i)*.07:.2f}s">' if cls else '<g>') + f'<rect x="{cx:.1f}" y="{y}" width="{cw:.1f}" height="{h}" fill="{fill}" stroke="{LINE}" stroke-width="1.5"/>' + t(s, cx + 12, y + h / 2 + z * .35, 'r', z, c) + '</g>'; cx += cw + 8
    return o, y + h

def b64(data, mime): return f'data:{mime};base64,' + base64.b64encode(data).decode()
def man(name, x, y, h):
    f = f'{P}/media/khaled/{name}.webp'; i = Image.open(f)
    return f'<image x="{x}" y="{y}" width="{i.width*h/i.height:.1f}" height="{h}" href="{b64(open(f,"rb").read(),"image/webp")}"/>'
def me(name, x, y, h, x2=''):
    """One of Khaled's still drawings, breathing a little."""
    i = Image.open(f'{Q}/me/{name}.png'); i.thumbnail((900, h * 1.9)); b = io.BytesIO(); i.save(b, 'WEBP', quality=86, method=6)
    return f'<image class="bob" x="{x}" y="{y}" width="{i.width*h/i.height:.1f}" height="{h}" href="{b64(b.getvalue(),"image/webp")}" {x2}/>', i.width * h / i.height
def pic(f, x, y, w, h, px, q=82, x2=''):
    i = Image.open(f).convert('RGB'); i.thumbnail((px, px * 2)); b = io.BytesIO(); i.save(b, 'WEBP', quality=q, method=6)
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" href="{b64(b.getvalue(),"image/webp")}" {x2}/>'

def say(s, x, y, z=18, left=True):
    w = width(s, 'b', z) + 32; h = z * 2.4
    tail = f'<path d="M{x-12} {y+h/2}l14 -9v18z" fill="{TEXT}"/>' if left else f'<path d="M{x+w*.35} {y+h-2}h20l-14 15z" fill="{TEXT}"/>'
    return f'<rect x="{x+5}" y="{y+5}" width="{w:.1f}" height="{h}" fill="{BLUE}"/><rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" fill="{TEXT}"/>{tail}' + t(s, x + 16, y + h / 2 + z * .35, 'b', z, '#0b1220')

GRID = f'<defs><pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#15203a" stroke-width="1" opacity=".6"/></pattern></defs>'
CSS = '@keyframes in{from{opacity:.35;transform:translateY(8px)}}@keyframes pop{from{opacity:0}}@keyframes blink{50%{opacity:0}}@keyframes go{to{offset-distance:100%}}.k{animation:in .5s both}.bob{animation:bob 2.400s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-4px)}}.gh{opacity:.16}'
def save(name, w, h, body, css='', bg=BG):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h:.0f}" width="{w}" height="{h:.0f}"><style>{CSS}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{GRID}' + (f'<rect width="{w}" height="{h:.0f}" fill="{bg}"/><rect width="{w}" height="{h:.0f}" fill="url(#g)"/>' if bg else '') + body + '</svg>'
    open(f'{OUT}/{name}.svg', 'w').write(s); print(name, f'{w}x{h:.0f}', len(s) // 1024, 'KB')

def wave(x, y, w, h, word):
    """The word as it goes on a wire: eight bits a letter."""
    bits = ''.join(format(ord(c), '08b') for c in word); s = w / len(bits); d = f'M{x} {y+h}'; last = 0
    for i, b in enumerate(bits):
        b = int(b)
        if b != last: d += f'V{y if b else y+h}'; last = b
        d += f'H{x+(i+1)*s:.1f}'
    return f'<path d="{d}" fill="none" stroke="{ACC}" stroke-width="3"/><path class="pulse" pathLength="1000" d="{d}" fill="none" stroke="#fff" stroke-width="3.500"/>'
PULSE = '.pulse{stroke-dasharray:70 930;animation:run 5s linear infinite}@keyframes run{from{stroke-dashoffset:1070}to{stroke-dashoffset:70}}'

def bounds(f, ch='H'):
    from fontTools.pens.boundsPen import BoundsPen
    b = BoundsPen(GS[f]); GS[f][CM[f][ord(ch)]].draw(b); u = F[f]['head'].unitsPerEm; return b.bounds[1] / u, b.bounds[3] / u
def name(word, x, y, z, n0):
    """Pixel letters that drop in one by one."""
    o = ''
    for i, c in enumerate(word):
        o += f'<g class="l" style="animation-delay:{(n0+i)*.08:.2f}s">' + t(c, x, y, 'px', z) + '</g>'; x += width(c, 'px', z)
    return o
LET = '.l{animation:drop .5s cubic-bezier(.2,.8,.2,1) both}@keyframes drop{from{opacity:.3;transform:translateY(-16px)}}'

def hero(m):
    W = 480 if m else 1000; css = PULSE + LET; lede = 'I build security and web software, including TabShark, a packet analyzer for Windows and the web. My focus is network security, ethical hacking and applied AI.'
    z = (400 if m else 590) / width('KHALED', 'px', 1); lh = z * .98
    lo, hi = bounds('px'); cap = hi * z; tall = (hi - lo) * z; gap = tall * 1.07
    x = 32 if m else 44; y = (34 if m else 48) + cap
    b = name('KHALED', x, y, z, 0) + name('AHMED', x, y + gap, z, 6); y += gap - lo * z
    for l in (['Cybersecurity and', 'software developer'] if m else ['Cybersecurity and software developer']): y += 36 if m else 44; b += t(l, x, y, 'b', 25, SOFT)
    q, y = para(lede, x, y + 36, W - 2 * x if m else 590, 'r', 20 if m else 19.5); b += q
    def card(a, c, x, y, r, fill, c1, c2, sh, w=232): return f'<g transform="rotate({r} {x+w/2} {y+36})"><rect x="{x+7}" y="{y+7}" width="{w}" height="74" fill="{sh}"/><rect x="{x}" y="{y}" width="{w}" height="74" fill="{fill}"/>' + t(a, x + 18, y + 30, 'r', 15, c1) + t(c, x + 18, y + 55, 'b', 18, c2) + '</g>'
    if m:
        y += 6; b += man('hello', 34, y, 300) + say('Hi, I’m Khaled. Welcome!', 190, y + 6, 16) + card('Campus Ambassador', 'CyberHx', 214, y + 92, -2.5, TEXT, '#33415c', '#0b1220', BLUE, 218) + card('Campus Ambassador', 'Beyond the Prompt 2027', 214, y + 190, 2, BLUE, '#dbe7ff', '#fff', LINE, 240); y += 300; bot = y + 2
    else:
        b += say('Hi, I’m Khaled. Welcome!', 716, 36, 17, False) + man('hello', 752, 92, 300) + card('Campus Ambassador', 'CyberHx', 716, 384, -2.5, TEXT, '#33415c', '#0b1220', BLUE, 240) + card('Campus Ambassador', 'Beyond the Prompt 2027', 722, 470, 2, BLUE, '#dbe7ff', '#fff', LINE, 240); bot = max(y + 14, 566)
    wy = bot + 30; cells = ''; step = (W - 2 * x) / 6
    for i, c in enumerate('KHALED'):
        cx = x + i * step; cells += f'<path d="M{cx:.0f} {wy+62}v46" stroke="{LINE}" stroke-width="2"/>' + t(c, cx + 9, wy + 84, 'px', 26) + t(f'0x{ord(c):02x}' + ('' if m else ' ' + format(ord(c), '08b')), cx + 9, wy + 105, 'm', 13 if m else 13.5, MUTED)
    H = wy + 142
    frame = box(8, 8, W - 24, H - 24, '#0b1220', LINE, BLUE, 8) + f'<rect x="8" y="8" width="{W-24}" height="{bot-8:.0f}" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>'
    save('hero' + m, W, H, frame + b + wave(x, wy, W - 2 * x, 44, 'KHALED') + cells, css)

def stats(m):
    W = 480 if m else 1000; c = [('13', 'certificates'), ('10', 'issuers'), ('32', 'skills'), ('2', 'ambassador roles')]; n = 2 if m else 4; s = (W - 24) / n; H = (110 * 4 / n) + 24; b = box(8, 8, W - 24, H - 24, PANEL, LINE, LINE)
    for i, (a, l) in enumerate(c):
        x, y = 8 + i % n * s, 8 + i // n * 110
        b += (f'<path d="M{x} {y}v110" stroke="{LINE}" stroke-width="2"/>' if i % n else '') + (f'<path d="M8 {y}h{W-24}" stroke="{LINE}" stroke-width="2"/>' if i // n and not i % n else '') + f'<g class="k" style="animation-delay:{i*.15}s">' + t(a, x + 24, y + 58, 'h', 44) + t(l, x + 24, y + 86, 'r', 18, MUTED) + '</g>'
    save('stats' + m, W, H, b)

def head(key, word, line, who, m, still=False):
    W = 480 if m else 1000; h = 128 if m else 172; top = 12
    if still: b, wd = me(who, 8, top, h)
    else: i = Image.open(f'{P}/media/khaled/{who}.webp'); wd = i.width * h / i.height; b = man(who, 8, top, h)
    if who == 'car': b = f'<g class="drive">{b}</g>'
    x = 8 + wd + (16 if m else 34); z = min(78 if m else 112, (W - x - 10) / width(word, 'px', 1)); lo, hi = bounds('px'); tall = (hi - lo) * z; sz = 16 if m else 20
    y = top + (h - tall - sz * 2.4 - (18 if m else 24)) / 2
    b += name(word, x, y + hi * z, z, 0) + '<g class="k" style="animation-delay:.6s">' + say(line, x + 12, y + tall + (18 if m else 24), sz) + '</g>'
    save('h-' + key + m, W, h + 24, b, LET + '.drive{animation:drive 1.600s cubic-bezier(.2,.8,.2,1) both}@keyframes drive{from{transform:translateX(-120px)}}')

def crew(m):
    """The other drawings, walking by."""
    W = 480 if m else 1000; h = 150 if m else 190; g, x = '', 0
    for k, n in enumerate(('finger', 'phone', 'game', 'ice', 'stand', 'grill')):
        i, w = me(n, x, 24, h, f'style="animation-delay:-{k*.4:.1f}s"'); g += i; x += w + 70
    g = f'<g id="w">{g}</g>'
    save('crew' + m, W, h + 44, f'<path d="M0 {h+24}H{W}" stroke="{LINE}" stroke-width="2"/><g class="pass">{g}<use href="#w" x="{x:.0f}"/></g>', f'.pass{{animation:pass 40s linear infinite}}@keyframes pass{{to{{transform:translateX(-{x:.0f}px)}}}}')

def project(key, title, text, tags, cta, art, m, logo=None):
    W = 480 if m else 1000
    if m:
        ah = 250; tx, ty, tw = 32, 8 + ah + 46, W - 64
    else: tx, ty, tw = 592, 62, 366
    q = t(title, tx, ty, 'h', 32); p, y = para(text, tx, ty + 36, tw, 'r', 18.5 if m else 17); c, y = chips(tags, tx, y + 2, tw, 15, 32); q += p + c; y += 20
    bw = width(cta, 'b', 18) + 62; q += f'<rect x="{tx+5}" y="{y+5}" width="{bw:.0f}" height="48" fill="{LINE}"/><rect x="{tx}" y="{y}" width="{bw:.0f}" height="48" fill="{BLUE}"/>' + t(cta, tx + 20, y + 30, 'b', 18, '#fff') + f'<path class="ar" d="M{tx+bw-34:.0f} {y+24}h16m-6 -6l6 6l-6 6" fill="none" stroke="#fff" stroke-width="2.200"/>'; y += 48
    H = max(y + 46, 0 if m else 400); aw = W - 24 if m else 560; AH = ah if m else H - 24
    b = box(8, 8, W - 24, H - 24, PANEL, LINE, LINE) + f'<rect x="8" y="8" width="{aw}" height="{AH:.0f}" fill="#05080e" stroke="{LINE}" stroke-width="2"/>'
    a, css = art(9, 9, aw - 2, AH - 2, m); save(key + m, W, H, b + a + q, '.ar{animation:ar 1.400s ease-in-out infinite}@keyframes ar{50%{transform:translateX(5px)}}' + css)

def poster(f): return lambda x, y, w, h, m: (pic(f, x, y, w, h, 1120), '')

def orca_art(x, y, w, h, m):
    z = 15 if m else 17.5; K, S, N = SOFT, '#8be0b4', TEXT
    L = [[('let ', K), ('sizes = [n * ', N), ('100', S), (' for ', K), ('n ', N), ('in ', K), ('1..5', S), (' if ', K), ('n != ', N), ('3', S), (']', N)], [('say ', K), ('"${sizes.sum():,} bytes"', S)], [('say ', K), ('2 ** 100', N)]]
    O = ['1,200 bytes', '1267650600228229401496703205376']
    px, py = x + 28, y + (34 if m else 56); z0 = 46 if m else 64; o = t('ORCA', px, py + z0 * .5, 'px', z0); yy = py + z0 * .5 + (40 if m else 58); css = ''; lh = z * (1.6 if m else 1.75); n = 0
    def line(body, yy, n, steps): return f'<g class="gh">{body}</g><g class="ty" style="animation-delay:{n:.1f}s;animation-timing-function:steps({steps})">{body}</g>'
    for l in L:
        cx, body = px, ''
        for s, c in l: body += t(s, cx, yy, 'm', z, c) if s.strip() else ''; cx += width(s, 'm', z)
        o += line(body, yy, n, sum(len(s) for s, _ in l)); n += 1.1; yy += lh
    o += f'<path d="M{px} {yy-4:.0f}H{x+w-28}" stroke="{LINE}" stroke-width="2"/>'; yy += lh * .9
    for s in O: o += f'<g class="ou" style="animation-delay:{n:.1f}s">' + t(s, px, yy, 'm', z, MUTED) + '</g>'; n += .3; yy += lh
    return o, '.ty{animation:ty 1s both}@keyframes ty{from{clip-path:inset(-10px 100% -10px 0)}to{clip-path:inset(-10px 0 -10px 0)}}.ou{animation:pop .2s both}'

def qodwa_art(x, y, w, h, m):
    i = Image.open(OUT + '/../tools/qodwa-word.png') if os.path.exists(OUT + '/../tools/qodwa-word.png') else None
    b = io.BytesIO(); i.save(b, 'WEBP', lossless=True); ww = min(w - 90, 400); hh = ww * i.height / i.width; cy = y + h * .56
    stars = ''.join(f'<path class="st" style="animation-delay:{k*.37%3:.2f}s" d="M{x+18+(w-150)*((k*.618+k*k*.031)%1):.0f} {y+14+h*.3*((k*.377+k*k*.013)%1):.0f}l1.500 5l5 1.500l-5 1.500l-1.500 5l-1.500 -5l-5 -1.500l5 -1.500z" fill="#f3d9a4"/>' for k in range(20))
    # a desert night behind the word: two dunes and a crescent
    d = f'<defs><clipPath id="qa"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><linearGradient id="qs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1122"/><stop offset="1" stop-color="#2a1a2b"/></linearGradient></defs><g clip-path="url(#qa)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#qs)"/>{stars}<path d="M{x+w-92} {y+34}a30 30 0 1 0 22 50a24 24 0 1 1 -22 -50z" fill="#f3d9a4"/><path d="M{x} {y+h*.8}C{x+w*.2} {y+h*.66} {x+w*.35} {y+h*.7} {x+w*.5} {y+h*.8}S{x+w*.85} {y+h*.92} {x+w} {y+h*.76}V{y+h}H{x}z" fill="#3b2030"/><path d="M{x} {y+h*.94}C{x+w*.3} {y+h*.78} {x+w*.6} {y+h*.98} {x+w} {y+h*.86}V{y+h}H{x}z" fill="#562a33"/></g>'
    return d + f'<image x="{x+(w-ww)/2:.0f}" y="{cy-hh/2-14:.0f}" width="{ww}" height="{hh:.0f}" href="{b64(b.getvalue(),"image/webp")}"/>', '.st{animation:tw 3s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}'

def ticket(m):
    W = 480 if m else 1000; css = '.ar{animation:ar 1.400s ease-in-out infinite}@keyframes ar{50%{transform:translateX(5px)}}'
    def btn(x, y): w = 128; return f'<rect x="{x}" y="{y}" width="{w}" height="52" fill="#fff"/>' + t('Get it', x + 20, y + 33, 'b', 20, '#1e3a8a') + f'<path class="ar" d="M{x+92} {y+26}h16m-6 -6l6 6l-6 6" fill="none" stroke="#1e3a8a" stroke-width="2.200"/>'
    txt = 'TabShark Plus for 7 days. No card and no renewal: write your email, enter the code, and it opens. Once per person.'
    if m:
        p, y = para(txt, 32, 96, 416, 'r', 19, '#dbe7ff'); cut = y + 8; H = cut + 110
        b = f'<rect x="8" y="8" width="464" height="{H-16:.0f}" fill="{BLUE}"/>' + t('A week of Plus, on me', 32, 58, 'h', 34, '#fff') + p + f'<path d="M26 {cut:.0f}H454" stroke="#fff" stroke-opacity=".7" stroke-width="3" stroke-dasharray="9 7"/><circle cx="8" cy="{cut:.0f}" r="16" fill="{BG}"/><circle cx="472" cy="{cut:.0f}" r="16" fill="{BG}"/>' + t('PLUS', 32, cut + 68, 'h', 46, '#fff') + btn(320, cut + 26)
    else:
        H = 236; p, _ = para(txt, 250, 122, 440, 'r', 19, '#dbe7ff')
        b = f'<rect x="8" y="8" width="984" height="{H-16}" fill="{BLUE}"/>' + me('hero', 48, 18, 198)[0] + t('A week of Plus, on me', 250, 80, 'h', 36, '#fff') + p + f'<path d="M740 26V{H-26}" stroke="#fff" stroke-opacity=".7" stroke-width="3" stroke-dasharray="9 7"/><circle cx="740" cy="8" r="16" fill="{BG}"/><circle cx="740" cy="{H-8}" r="16" fill="{BG}"/>' + t('PLUS', 866, 112, 'h', 58, '#fff', 'middle') + btn(802, 140)
    save('ticket' + m, W, H, b, css)

def about(m):
    W = 480 if m else 1000; z = 15 if m else 17; lh = z * 1.68; G = '#8be0b4'
    src = ["# who I am", "name = 'Khaled Ahmed'", "builds = 'security and web software'", "focus = ['network security',", "         'ethical hacking',", "         'applied AI']", "roles = ['CyberHx',", "         'Beyond the Prompt 2027']", "", "print(f'Hi, I am {name}.')", "print(f'I build {builds}.')", "print('My focus:', ', '.join(focus))", "print('Campus Ambassador for',", "      ' and '.join(roles))"]
    out = ['Hi, I am Khaled Ahmed.', 'I build security and web software.', 'My focus: network security, ethical hacking, applied AI', 'Campus Ambassador for CyberHx and Beyond the Prompt 2027']
    b, y, n = '', 92, .3
    for l in src:
        body, cx = '', 32
        for tok in re.findall(r"#.*|f?'[^']*'|[^'#]+?(?=f?'|$)", l):
            if tok.strip(): body += t(tok, cx, y, 'm', z, '#6b7d99' if tok[0] == '#' else SOFT if "'" in tok else TEXT)
            cx += width(tok, 'm', z)
        if l: d = len(l) * .028; b += f'<g class="gh">{body}</g><g class="ty" style="animation-duration:{d:.2f}s;animation-delay:{n:.2f}s;animation-timing-function:steps({len(l)})">{body}</g>'; n += d + .08
        y += lh
    ox, oy, ow = (32, y + 34, 416) if m else (632, 92, 330); n += .4
    c = f'<g class="ou" style="animation-delay:{n:.2f}s">' + t('$ python about.py', ox, oy, 'm', z, '#6b7d99') + '</g>'; yy = oy + 34; n += .5
    for l in out: q, yy = para(l, ox, yy, ow, 'r', 18, TEXT, 1.5); c += f'<g class="gh">{q}</g><g class="ou" style="animation-delay:{n:.2f}s">{q}</g>'; n += .35; yy += 9
    H = (yy + 30) if m else y + 22
    f = box(8, 8, W - 24, H - 24, PANEL, LINE, LINE) + (f'<rect x="9" y="{y+2:.0f}" width="{W-26}" height="{H-y-19:.0f}" fill="#05080e"/><path d="M8 {y+2:.0f}H{W-16}" stroke="{LINE}" stroke-width="2"/>' if m else f'<rect x="608" y="9" width="375" height="{H-26:.0f}" fill="#05080e"/><path d="M608 8V{H-16:.0f}" stroke="{LINE}" stroke-width="2"/>') + f'<path d="M8 54H{W-16 if m else 608}" stroke="{LINE}" stroke-width="2"/><rect x="9" y="9" width="128" height="44" fill="#05080e"/><path d="M9 54h128" stroke="{ACC}" stroke-width="4"/>' + t('about.py', 32, 37, 'm', 17)
    cur = f'<rect class="cu" x="{ox}" y="{yy-8:.0f}" width="10" height="19" fill="{SOFT}"/>'
    save('about' + m, W, H, f + b + c + cur, '.ty{animation:ty 1s both}@keyframes ty{from{clip-path:inset(-10px 100% -10px 0)}to{clip-path:inset(-10px 0 -10px 0)}}.ou{animation:pop .15s both}.cu{animation:blink 1.100s step-end infinite}')

def packet(m):
    """A real DNS question, 71 bytes. The layers light up one after the other."""
    raw = bytes.fromhex('a42bb011c3903c22fb7a105e0800450000392a01400040118d57c0a8010ac0a80101cf7a00350025c2ff1a2b01000001000000000000076578616d706c6503636f6d0000010001'); assert len(raw) == 71
    L = [('Ethernet', 0, 14, 'Which card on this network it goes to'), ('IPv4', 14, 34, '192.168.1.10 asks 192.168.1.1'), ('UDP', 34, 42, 'Port 53, where name servers listen'), ('DNS', 42, 71, 'Where is example.com?')]
    W = 480 if m else 1000; per = 8 if m else 16; css = ''; T = 10
    lx, ly, lw, rh = 8, 62, (W - 24 if m else 380), 74; gx, gy = (32, ly + rh * 4 + 42) if m else (420, 100); z = 17; cw = 31 if m else 27; gh = 34; tx = gx + 14 + cw * per + 12
    rows = -(-71 // per); H = (gy + rows * gh + 24) if m else ly + rh * 4 + 32
    b = box(8, 8, W - 24, H - 24, PANEL, LINE, LINE) + f'<rect x="8" y="8" width="{W-24}" height="54" fill="{BLUE}"/>' + t('DNS', 32, 42, 'mb', 18, '#fff') + t('Where is example.com?', 88, 42, 'b', 19, '#fff') + t('71 bytes', W - 40, 42, 'r', 17, '#dbe7ff', 'end')
    if not m: b += f'<rect x="388" y="62" width="{W-24-381}" height="{H-16-62-1}" fill="#05080e"/><path d="M388 62V{H-16}" stroke="{LINE}" stroke-width="2"/>'
    for i, (nm, a, e, why) in enumerate(L):
        y = ly + i * rh; css += f'.a{i}{{opacity:{1 if i==3 else 0};animation:a{i} {T}s infinite}}@keyframes a{i}{{' + ''.join(f'{p}%{{opacity:{o}}}' for p, o in ([(0, 1), (23, 1), (25, 0), (98, 0), (100, 1)] if i == 0 else [(0, 0), (i*25-2, 0), (i*25, 1), (i*25+23, 1), (min(i*25+25, 100), 0), (100, 0)])) + '}'
        b += f'<g class="a{i}"><rect x="9" y="{y+1}" width="{lw-2}" height="{rh-2}" fill="#172b54"/><rect x="9" y="{y+1}" width="5" height="{rh-2}" fill="{ACC}"/></g><path d="M8 {y+rh}h{lw}" stroke="{LINE}" stroke-width="2"/>' + t(nm, 32, y + 32, 'b', 19) + t(f'{e-a} bytes', lx + lw - 20, y + 32, 'r', 16, MUTED, 'end') + t(why, 32, y + 57, 'r', 16, MUTED)
        for k in range(a, e): r, c = divmod(k, per); b += f'<rect class="a{i}" x="{gx+c*cw-3:.0f}" y="{gy+r*gh-21}" width="{cw}" height="{gh-4}" fill="{BLUE}"/>'
    for k, v in enumerate(raw):
        r, c = divmod(k, per); b += t(f'{v:02x}', gx + c * cw, gy + r * gh, 'm', z, TEXT)
    if not m:
        for i, (nm, a, e, why) in enumerate(L): b += f'<g class="a{i}">' + t(f'Bytes {a} to {e-1}: {nm}', gx, H - 62, 'b', 18, SOFT) + '</g>'
        b += t('One layer inside the other, the way TabShark opens it.', gx, H - 36, 'r', 16, MUTED)
    save('packet' + m, W, H, b, css)

CERTS = ['advanced-git', 'aws-security-datacamp', 'ibm-ethical-hacking', 'advanced-pentest-kali', 'web-app-security', 'metasploit-beginners', 'security-ethical-hacking', 'cyber-analyst-edureka', 'secure-ai-by-design', 'network-security-cisco', 'security-principles-isc2', 'linux-unhatched', 'genai-aws']
def certs(m):
    """The thirteen certificates pass by. The wide picture has two rows, the phone one."""
    W = 480 if m else 1000; cw, ch = 226, 174; rows = [CERTS[:7], CERTS[7:]]; b = '<defs>'; css = ''
    for i, c in enumerate(CERTS): b += f'<symbol id="c{i}" viewBox="0 0 {cw} {ch}"><rect width="{cw}" height="{ch}" fill="#fff"/>' + pic(f'{Q}/c/{c}.jpg', 4, 4, cw - 8, ch - 8, 440, 74) + '</symbol>'
    b += '</defs>'; n = 0; y = 18
    for r, l in enumerate(rows):
        s = (cw + 16) * len(l); css += f'.r{r}{{animation:r{r} {len(l)*5}s linear infinite}}@keyframes r{r}{{{"from" if r else "to"}{{transform:translateX(-{s}px)}}}}'
        b += f'<g class="r{r}">' + ''.join(f'<use href="#c{n+k%len(l)}" x="{8+k*(cw+16)}" y="{y}" width="{cw}" height="{ch}"/>' for k in range(len(l) * 2 if s > W - 250 else len(l) * 3)) + '</g>'; n += len(l); y += ch + 16
    save('certs' + m, W, y + 2, b, css)

SK = [('AI & Automation', ['Secure AI by Design', 'Generative AI Fundamentals']),
 ('Cybersecurity & Network Analysis', ['Penetration Testing (Kali Linux)', 'Metasploit', 'Packet Analysis (Wireshark)', 'Protocol Decoding', 'Web App Security (OWASP Top 10)', 'Vulnerability Assessment (OpenVAS)', 'SOC Monitoring & SIEM', 'Incident Response', 'Cyber Forensics', 'Secure & Privacy by Design']),
 ('Programming & Scripting', ['Python', 'JavaScript (ES6+)', 'Java', 'C', 'SQL', 'HTML5', 'CSS3', 'Bash']),
 ('Software & Web Development', ['OOP', 'Full-Stack Web Development', 'RESTful APIs', 'OAuth, 2FA/TOTP', 'Responsive UI/UX', 'Git & GitHub', 'Advanced Git: Merging, Worktrees']),
 ('Systems, Cloud & Databases', ['Linux System Administration', 'AWS Cloud & DevOps', 'CI/CD', 'Database Design & SQL', 'AWS IAM & Least Privilege'])]
def skills(m):
    W = 480 if m else 1000; y, b, n = 8, '', 0; assert sum(len(l) for _, l in SK) == 32
    for i, (h, l) in enumerate(SK):
        if i: b += f'<path d="M8 {y}H{W-16}" stroke="{LINE}" stroke-width="2"/>'
        if m: b += t(h, 32, y + 40, 'b', 21); c, e = chips(l, 32, y + 58, 410, 16.5, 36, cls=True, n0=n)
        else:
            for k, s in enumerate(wrap(h, 240, 'b', 20)): b += t(s, 36, y + 46 + k * 26, 'b', 20)
            c, e = chips(l, 320, y + 24, 640, 17, 38, cls=True, n0=n); e = max(e, y + 84)
        b += c; n += len(l); y = e + 24
    save('skills' + m, W, y + 16, box(8, 8, W - 24, y - 8, PANEL, LINE, LINE) + b)

def talk(m):
    W = 480 if m else 1000; css = LET
    if m: b = name("LET’S", 32, 88, 84, 0) + name('TALK', 32, 160, 84, 5) + t('Short messages are best.', 32, 200, 'r', 19, MUTED) + t('contact@khaled3hmed.me', 32, 240, 'b', 23, SOFT) + man('mail', 24, 262, 240) + say('I’ll reply by email.', 268, 330, 17); H = 530
    else: b = name("LET’S TALK", 40, 110, min(108, 660 / width("LET’S TALK", "px", 1)), 0) + t('Short messages are best. Add a link if there is something to look at.', 42, 158, 'r', 19, MUTED) + t('contact@khaled3hmed.me', 42, 206, 'b', 28, SOFT) + man('mail', 740, 24, 236); H = 290
    save('talk' + m, W, H, box(8, 8, W - 24, H - 24, PANEL, LINE, BLUE) + b, css)

def button(key, label, main=False):
    w = width(label, 'b', 19) + 44
    save('b-' + key, round(w + 8), 58, f'<rect x="6" y="6" width="{w:.0f}" height="48" fill="{LINE}"/><rect x="1" y="1" width="{w:.0f}" height="48" fill="{BLUE if main else PANEL}" stroke="{BLUE if main else "#33456b"}" stroke-width="2"/>' + t(label, 23, 32, 'b', 19), bg=None)

if __name__ == '__main__':
    for m in ('', '-m'):
        hero(m); stats(m); about(m); ticket(m); packet(m); certs(m); skills(m); talk(m); crew(m)
        for a in (('about', 'ABOUT ME', 'This is me, written as code.', 'code'), ('work', 'WORK', 'Things I made. Have a look around.', 'car'), ('packet', 'OPEN A PACKET', 'One layer at a time.', 'stack'), ('certs', 'CERTIFICATES', 'One topic leads to the next.', 'cert'), ('skills', 'SKILLS', 'These are the tools I work with.', 'hood')): head(*a, m, a[3] in ('car', 'hood'))
        project('tabshark', 'TabShark', 'A packet analyzer for Windows and the web. It opens .pcap and .pcapng captures and shows every packet, layer, field and raw byte, with filters, conversations and the problems it found.', ['Electron', 'JavaScript', 'PCAP / pcapng', 'JSON API'], 'Open TabShark', poster(Q + '/ts.png'), m)
        project('orbitalgate', 'OrbitalGate', 'A security lab for AI agents. A document hides an instruction and a secret leaves. The lab attacks a vulnerable build and a hardened one, marks every stage, and signs the evidence.', ['Python', 'FastAPI', 'AI agents', 'Ed25519'], 'Open OrbitalGate', poster(P + '/media/orbitalgate/poster.png'), m)
        project('orca', 'Orca', 'A programming language that starts easy and stays powerful: structs, traits, generics, errors as values and a standard library. It runs in the browser or from the terminal.', ['Interpreter', 'CLI', 'Standard library', 'Node'], 'Open Orca', orca_art, m)
        project('qodwa', 'Qodwa', 'Stories of the Companions and the Prophets, told as episodes. In Arabic.', ['18 episodes', '5 series'], 'Open Qodwa', qodwa_art, m)
    for a in (('site', 'khaled3hmed.me', True), ('cv', 'My CV'), ('linkedin', 'LinkedIn'), ('write', 'Write to me', True), ('instagram', 'Instagram'), ('facebook', 'Facebook')): button(*a)
