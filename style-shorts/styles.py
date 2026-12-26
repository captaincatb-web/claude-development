"""같은 벡터 장면을 12가지 그림체로 그린다. draw(name, shapes, frame) -> BGR uint8 (1920x1080)"""
import numpy as np, cv2, skia, functools
from scenes import W, H
cv2.setNumThreads(1)
C = lambda c, a=255: skia.Color(int(c[0]), int(c[1]), int(c[2]), a)
lum = lambda c: (.3*c[0]+.59*c[1]+.11*c[2])/255
mix = lambda a, b, t: tuple(x+(y-x)*t for x, y in zip(a, b))
def sat(c, k):
    g = lum(c)*255; return tuple(min(255, max(0, g+(x-g)*k)) for x in c)

def surf(w=W, h=H, bg=(0, 0, 0)):
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(C(bg)); c.scale(w/W, h/H); return s, c
arr = lambda s: s.toarray()[:, :, :3].astype(np.float32)          # BGR
def fillp(sh, f=lambda c: c, aa=True):
    p = skia.Paint(AntiAlias=aa, Color=C(f(sh['col'])))
    if sh['col2']: p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, H)], [C(f(sh['col'])), C(f(sh['col2']))]))
    return p
def strokep(w, col, a=255, **k):
    return skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=C(col, a),
                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, **k)
def flat(shapes, w=W, h=H, f=lambda c: c, aa=True, line=0, lc=(43, 34, 51)):
    s, c = surf(w, h)
    for sh in shapes:
        c.drawPath(sh['path'], fillp(sh, f, aa))
        if line and sh['line']: c.drawPath(sh['path'], strokep(line, lc))
    return arr(s)
def mask(shapes, w, h, pick):
    s, c = surf(w, h)
    for sh in shapes:
        c.drawPath(sh['path'], skia.Paint(AntiAlias=True, Color=C((255,)*3 if pick(sh) else (0,)*3)))
    return arr(s)[:, :, 0]/255

@functools.lru_cache(None)
def noise(seed, cell, w=W, h=H, octv=4):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1; t = 0
    for i in range(octv):
        k = max(1, cell/2**i)
        o += a*cv2.resize(r.standard_normal((int(h/k)+3, int(w/k)+3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += a*a; a *= .55
    return o/t**.5
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
@functools.lru_cache(None)
def vig(k): return (1-k*(((xx/W-.5)**2+(yy/H-.5)**2)*2)**1.2)[..., None]
B = lambda im, s: cv2.GaussianBlur(im, (0, 0), s)
def glowblur(im, s, d=8):
    q = cv2.resize(im, (W//d, H//d), interpolation=cv2.INTER_AREA); return cv2.resize(B(q, s/d), (W, H), interpolation=cv2.INTER_LINEAR)
out = lambda im: np.clip(im, 0, 255).astype(np.uint8)

def wob(seg, dev, seed):
    return skia.PathEffect.MakeCompose(skia.CornerPathEffect.Make(seg), skia.DiscretePathEffect.Make(seg, dev, seed))

def sketch(sh, fr):
    k = fr//4; s, c = surf(bg=(246, 240, 226)); pc = (246, 240, 226)
    for i, q in enumerate(sh):
        c.drawPath(q['path'], skia.Paint(AntiAlias=True, Color=C(pc)))
        L = lum(q['col']) if not q['col2'] else .72
        if L < .86 or q['g'] == 'bg' and i == 0:
            c.save(); c.clipPath(q['path'], True); b = q['path'].getBounds()
            sp = 7+L*15; p = strokep(4, mix((46, 44, 54), q['col'], .35), int(240-120*L)); d = b.height()
            p.setPathEffect(wob(46, 4, (k*7+i) % 997))
            pt = skia.Path(); x = b.left()-d-(b.left()-d) % sp+(k % 3)*2
            if q['g'] == 'bg' and i == 0: sp = 26; p = strokep(3, (90, 90, 110), 90)
            while x < b.right():
                pt.moveTo(x, b.bottom()); pt.lineTo(x+d, b.top()); x += sp
            c.drawPath(pt, p)
            if L < .28: c.drawPath(q['path'], skia.Paint(AntiAlias=True, Color=C((40, 38, 48), 190)))
            c.restore()
        if q['line'] or L < .5:
            for n in range(2):
                p = strokep((9 if q['g'] == 'char' else 6)-n*4, (32, 30, 40), 245-n*60); p.setPathEffect(wob(min(40, 8+q['path'].getBounds().width()*.12), min(4+n*4, q['path'].getBounds().width()*.03), (k*13+i*3+n) % 997)); c.drawPath(q['path'], p)
    im = arr(s); g = noise(1, 2.2, octv=2); ink = (244-im.mean(2))/244
    return out(im+(g*26*np.clip(ink*1.6, 0, 1)+noise(2, 6)*3)[..., None])

def water(sh, fr):
    k = fr//5 % 3
    im = flat(sh, f=lambda c: mix(sat(c, 1.18), (255, 252, 244), .2))
    dx, dy = noise(10+k, 80, octv=2)*7, noise(20+k, 80, octv=2)*7
    im = cv2.remap(im, xx+dx, yy+dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    sm = B(im, 1.5); e = np.abs(sm-B(im, 9)).max(2); e = np.clip(e/60, 0, 1)
    bleed = glowblur(im, 26); m = np.clip(noise(30, 220)*.22+.22, 0, .6)[..., None]; im = sm*(1-m)+bleed*m
    pig = 1+noise(31, 150)*.1+noise(32, 5, octv=2)*.045
    im = 255-(255-im)*(pig*(1+.55*e))[..., None]
    b = np.minimum(np.minimum(xx, W-xx), np.minimum(yy, H-yy))+noise(33, 90)*16-34
    a = np.clip(b/7, 0, 1)[..., None]; pap = np.array([240, 249, 253], np.float32)
    return out((pap*(1-a)+im*a)+(noise(34, 3, octv=2)*4.5)[..., None])

def pixel(sh, fr):
    w, h = 135, 240; im = flat(sh, w, h, lambda c: sat(c, 1.2), aa=False)
    bg = im[:, :, :].copy()
    m = (mask(sh, w, h, lambda q: q['g'] == 'char') > .5).astype(np.uint8)
    bay = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16-.47
    d = np.tile(bay, (h//4+1, w//4+1))[:h, :w, None]; im = np.round((im+d*42*(1-m[..., None]*.9))/32)*32
    o = cv2.dilate(m, np.ones((3, 3), np.uint8))-m; im[o > 0] = (46, 22, 34)
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_NEAREST)
    g = np.ones((H, W, 1), np.float32); g[::8] = .93; g[:, ::8] = .93
    return out(im*g)

def paper(sh, fr):
    k = fr//4; s, c = surf(); r = np.random.default_rng(5)
    for i, q in enumerate(sh):
        big = q['line'] or q['col2']; j = ((k*37+i*17) % 7-3)*.45
        c.save(); c.translate(j, -j*.7); c.rotate(j*.08, W/2, H/2)
        if i:
            d = dict(bg=20, mid=18, char=11, fx=12)[q['g']]*(1 if big else .4)
            p = skia.Paint(AntiAlias=True, Color=C((25, 12, 35), 120), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, d*.55))
            c.save(); c.translate(d*.55, d*.9); c.drawPath(q['path'], p); c.restore()
        c.drawPath(q['path'], fillp(q, lambda c: sat(c, 1.05)))
        if big: 
            c.save(); c.clipPath(q['path'], True); c.translate(1.6, 2); c.drawPath(q['path'], strokep(3.5, (255, 255, 255), 105)); c.restore()
        c.restore()
    im = arr(s); f = noise(40, 3.2, octv=2)*7+noise(41, 26)*5; f += (B(noise(40, 3.2, octv=2), 1)-np.roll(B(noise(40, 3.2, octv=2), 1), 2, 1))*14
    return out((im+f[..., None])*vig(.35))

def neon(sh, fr):
    s, c = surf(); 
    import colorsys
    def nc(q):
        r, g, b = [x/255 for x in q['col']]; h, l, st = colorsys.rgb_to_hls(r, g, b)
        if st < .3 or l > .93: return (150, 235, 255) if q['g'] != 'char' else (255, 236, 250)
        return tuple(x*255 for x in colorsys.hls_to_rgb(h, .62, 1))
    for i, q in enumerate(sh):
        if i == 0: continue
        n = nc(q); w = 7 if q['line'] else 4; b = q['path'].getBounds()
        c.drawPath(q['path'], skia.Paint(AntiAlias=True, Color=C(mix((9, 6, 20), n, .035))))
        if q['g'] == 'char' and not q['line'] and lum(q['col']) < .25:
            if min(b.width(), b.height()) > 40: c.drawPath(q['path'], strokep(6, (255, 236, 250)))
            else: c.drawPath(q['path'], skia.Paint(AntiAlias=True, Color=C((255, 225, 245))))
        elif q['g'] == 'char' and lum(q['col']) > .98 and not q['line']: c.drawPath(q['path'], skia.Paint(AntiAlias=True, Color=C((255, 240, 250))))
        elif q['line'] or q['g'] == 'char' or q['glow']:
            c.drawPath(q['path'], strokep(w, n))
        elif q['g'] != 'bg': c.drawPath(q['path'], skia.Paint(AntiAlias=True, Color=C(n, 120)))
    im = arr(s); y = yy % 60; x = (xx+(yy//60 % 2)*70) % 140
    wall = np.where((y < 4) | (x < 4), 9, 17)[..., None]+noise(50, 5, octv=2)[..., None]*2.5
    fl = 1+.05*np.sin(fr*2.4)
    g1, g2 = glowblur(im, 12, 4), glowblur(im, 60)
    core = np.clip(im-120, 0, 255)*.75
    return out((wall*np.array([1.5, .8, 1.1])*(1+g2/55)+im+core+(g1*1.05+g2*1.05)*fl)*vig(.4))

def _relief(sh, w, h, R, soft=1.0):
    """도형마다 둥근 부피를 만들어 (색, 법선, 그림자) 를 돌려준다."""
    col = flat(sh[:1], w, h); hm = np.zeros((h, w), np.float32); sd = np.ones((h, w), np.float32); sc = w/W
    for q in sh[1:]:
        b = q['path'].getBounds(); x0, y0 = max(0, int(b.left()*sc)-3), max(0, int(b.top()*sc)-3); x1, y1 = min(w, int(b.right()*sc)+4), min(h, int(b.bottom()*sc)+4)
        if x1-x0 < 2 or y1-y0 < 2: continue
        s = skia.Surface(x1-x0, y1-y0); c = s.getCanvas(); c.clear(0); c.translate(-x0, -y0); c.scale(sc, sc)
        c.drawPath(q['path'], skia.Paint(AntiAlias=True, Color=0xFFFFFFFF)); m = s.toarray()[:, :, 3].astype(np.float32)/255
        big = q['line']; r = (R if big else R*.35)*sc
        pm = cv2.copyMakeBorder((m > .5).astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT if big else cv2.BORDER_CONSTANT)
        if x0 == 0: pm[:, 0] = pm[:, 1]
        if x1 == w: pm[:, -1] = pm[:, -2]
        if y1 == h: pm[-1] = pm[-2]
        if y0 == 0: pm[0] = pm[1]
        d = cv2.distanceTransform(pm, cv2.DIST_L2, 5)[1:-1, 1:-1]
        t = np.clip(d/r, 0, 1); z = np.sqrt(1-(1-t)**2)*r*soft
        # 그림자
        o = int((16 if big else 4)*sc); X0, Y0, X1, Y1 = max(0, x0-o), y0, min(w, x1+2*o), min(h, y1+3*o)
        t2 = np.zeros((Y1-Y0, X1-X0), np.float32); ax, ay = x0-X0+o//2, o
        hh, ww = min(m.shape[0], t2.shape[0]-ay), min(m.shape[1], t2.shape[1]-ax)
        if hh > 0 and ww > 0:
            t2[ay:ay+hh, ax:ax+ww] = m[:hh, :ww]; t2 = B(t2, max(1, o*.6)); sd[Y0:Y1, X0:X1] *= 1-.42*t2
        S = np.s_[y0:y1, x0:x1]; a = m[..., None]
        cc = np.array(q['col'][::-1], np.float32)
        col[S] = col[S]*(1-a)+cc*a; sd[S] = sd[S]*(1-m)+m; hm[S] = (hm[S]*(1 if not big else 0))*m*(0 if big else 1)+z*m+hm[S]*(1-m)
    return col, hm, sd
def _light(hm, L):
    gx = cv2.Sobel(hm, cv2.CV_32F, 1, 0, scale=.125); gy = cv2.Sobel(hm, cv2.CV_32F, 0, 1, scale=.125)
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array(L, np.float32); L /= np.linalg.norm(L); hv = L+np.array([0, 0, 1]); hv /= np.linalg.norm(hv)
    return n, np.clip(n@L, 0, 1), np.clip(n@hv, 0, 1)
up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)

def clay(sh, fr):
    w, h = 720, 1280; k = fr//4 % 4; col, hm, sd = _relief(sh, w, h, 62)
    a = noise(60+k, 34, w, h, 2)*1.1; fp = np.sin((xx[:h, :w]*.55+yy[:h, :w]*.85)*.55+noise(66, 60, w, h)*7)*.16*(noise(67+k, 90, w, h) > .5)
    hm = B(hm, 1.6)+a+B(fp.astype(np.float32), .7)+noise(65, 4, w, h, 2)*.1
    n, df, sp = _light(hm, (-.5, -.75, .85))
    s = (.42+.78*df)[..., None]; im = col*s*sd[..., None]+(sp**26*52)[..., None]
    im = im*np.array([.97, 1, 1.03])
    return out(up(im.astype(np.float32))*vig(.45))

def cinema(sh, fr):
    w, h = 810, 1440; base, hm, sd = _relief(sh, w, h, 150, .85)
    n, df, sp = _light(B(hm, 4), (-.45, -.7, .7)); m = mask(sh, w, h, lambda q: q['g'] == 'char')
    rim = np.clip(n[:, :, 0]*.75-n[:, :, 1]*.45, 0, 1)**1.6*(1-n[:, :, 2])*2.2
    ch = B(m, 1)[..., None]; s = (.5+.68*df)[..., None]
    im = base*(ch*s+(1-ch)*(.62+.45*df)[..., None])*sd[..., None]
    im += (rim*ch[..., 0])[..., None]*np.array([170, 205, 255])*.9+(sp**40*60*ch[..., 0])[..., None]
    ao = B(m, 26)*(1-m); im *= (1-.3*ao)[..., None]
    fur = noise(70, 3, w, h, 2)*2.2; im = up((im+fur[..., None]).astype(np.float32))
    gl = arr(_glow(sh)); fg = up(m)[..., None]
    blur = cv2.GaussianBlur(im, (0, 0), 3.2); im = im*fg+blur*(1-fg)
    im += (glowblur(gl, 34)*.28+glowblur(gl, 110)*.5)*(1-.75*fg)
    im += glowblur(np.clip(im-190, 0, 255), 24)*.55
    ray = np.clip(np.sin((xx*.9-yy*.55)/210+np.sin(fr/60*2*np.pi)*.5)*.5+.5, 0, 1)**3*np.clip(1-yy/1500, 0, 1)
    im += (ray*22)[..., None]*np.array([.75, .95, 1.1])
    return out((im*1.04-4)*vig(.6))
def _glow(sh):
    s, c = surf()
    for q in sh: c.drawPath(q['path'], skia.Paint(AntiAlias=True, Color=C(q['col'] if q['glow'] else (0, 0, 0))))
    return s

@functools.lru_cache(None)
def _knit_tile():
    cw, chh = 12, 10; y, x = np.mgrid[0:H, 0:W].astype(np.float32); cx = x % cw; hf = cw/2
    u = np.abs(cx-hf)/hf; yy2 = y+(1-u)*chh*.95; ry = np.floor(yy2/chh); fy = yy2/chh-ry
    side = np.where(cx < hf, 0, 1); across = np.sqrt(np.clip(1-((fy-.5)*2)**2, 0, 1)); al = 1-np.abs(u-.5)*.5
    sh = .36+.74*across*al; strand = 1+.12*np.sin((fy*2.2+u*1.2*np.where(side, 1, 1))*np.pi*3)
    return sh*strand*np.where(side, .95, 1.05), np.clip((ry*chh-chh*.4), 0, H-1).astype(int), np.clip(np.floor(x/cw)*cw+hf, 0, W-1).astype(int)
def knit(sh, fr):
    im = flat(sh, f=lambda c: sat(c, 1.08)); t, ry, rx = _knit_tile(); im = cv2.blur(im, (5, 5))[ry, rx]
    im = np.round(im/8)*8; fz = noise(80, 2, octv=1)*6+noise(81, 40)*5
    return out((im*.93+18)*t[..., None]+fz[..., None])

def retro(sh, fr):
    k = fr//2; s, c = surf(); g = lambda c: (max(28, min(248, (lum(c)-.5)*300+142)),)*3
    r = np.random.default_rng(k+3); c.translate(*(r.standard_normal(2)*1.6))
    for q in sh:
        c.drawPath(q['path'], fillp(q, g))
        if q['line'] and q['g'] != 'bg': c.drawPath(q['path'], strokep(11 if q['g'] == 'char' else 7, (16, 16, 16)))
    im = arr(s); im = B(im, 1.5); im += glowblur(np.clip(im-150, 0, 255), 20)*.35
    im += np.roll(noise(90, 2.4, octv=2), (k*131 % H, k*77 % W), (0, 1))[..., None]*14
    m, cc = surf(); 
    for _ in range(3): x = r.uniform(0, W); cc.drawLine(x, 0, x+r.uniform(-12, 12), H, strokep(r.uniform(1, 2.5), (255,)*3, 90))
    for _ in range(9): x, y = r.uniform(0, W), r.uniform(0, H); cc.drawCircle(x, y, r.uniform(2, 7), skia.Paint(Color=C((255,)*3, 150)))
    a = arr(m)[:, :, :1]/255; im = im*(1-a)+(225 if k % 2 else 25)*a
    return out(im*(1+.02*np.sin(k*1.9))*vig(.8)*np.array([.84, .95, 1.03]))

@functools.lru_cache(None)
def _voro():
    r = np.random.default_rng(9); g = 118; pts = [((i+r.uniform(.1, .9))*g, (j+r.uniform(.1, .9))*g) for i in range(-1, W//g+2) for j in range(-1, H//g+2)]
    sub = cv2.Subdiv2D((-400, -400, W+800, H+800)); [sub.insert((float(a), float(b))) for a, b in pts]
    f, _ = sub.getVoronoiFacetList([]); ln = np.zeros((H, W), np.uint8); v = np.zeros((H, W), np.float32)
    for q in f: q = q.astype(np.int32); cv2.fillPoly(v, [q], float(r.uniform(-1, 1))); cv2.polylines(ln, [q], True, 255, 5, cv2.LINE_AA)
    return ln.astype(np.float32)[..., None]/255, v
def glass(sh, fr):
    ln, v = _voro(); s, c = surf(); f = lambda c: sat(c, 1.5)
    m = mask(sh, W, H, lambda q: q['g'] == 'char' or (q['g'] == 'fx' and q['line']))[..., None]
    for q in sh: c.drawPath(q['path'], fillp(q, f))
    col = arr(s); l2, c2 = surf()
    for q in sh:
        c2.drawPath(q['path'], skia.Paint(Color=C((0, 0, 0))))
        if q['line']: c2.drawPath(q['path'], strokep(11, (255,)*3))
    lead = np.maximum(arr(l2)[:, :, :1]/255, ln*(1-m))
    tex = 1+v*.17*(1-m[..., 0])+noise(95, 46)*.09+noise(96, 9)*.035
    t = fr/60*2*np.pi; lx, ly = 540+260*np.sin(t), 800+160*np.cos(t); li = .72+.75*np.exp(-((xx-lx)**2+(yy-ly)**2)/(2*520**2))
    im = col*(tex*li)[..., None]; im += glowblur(np.clip(im-120, 0, 255), 40)*.42
    b = B(lead, 1.2); b = b[..., None] if b.ndim == 2 else b; hl = np.clip(b-np.roll(b, (3, 3), (0, 1)), 0, 1)
    return out((im*(1-b)+np.array([26, 20, 22])*b+hl*62)*vig(.5))

def pop(sh, fr):
    f = lambda c: sat(mix(c, (255, 255, 255), .06), 1.55)
    s, c = surf()
    for q in sh:
        c.drawPath(q['path'], fillp(q, f))
        if q['line']: c.drawPath(q['path'], strokep(14 if q['g'] == 'char' else 9, (20, 14, 28)))
    im = arr(s); m = mask(sh, W, H, lambda q: q['g'] in ('char', 'fx'))
    cs = 18; a, b = (xx+yy)*.7071, (xx-yy)*.7071; d = np.hypot((a % cs)-cs/2, (b % cs)-cs/2)
    g = np.clip(.15+.75*(yy/H), 0, 1)*(1-m)+m*np.clip((xx+yy-1100)/2600, 0, .62)
    dots = np.clip((np.sqrt(g)*cs*.56-d)*1.2+.5, 0, 1); dots *= np.where(g < .05, 0, 1)
    dark = im.max(2) < 70; dots[dark] = 0
    im = im*(1-dots[..., None]*np.array([.12, .42, .3]))
    ox = np.roll(im[:, :, 2], 5, 1); im = np.dstack([im[:, :, 0], im[:, :, 1], ox])
    return out(im*np.array([.93, .98, 1])+noise(98, 4)[..., None]*3)

def ink(sh, fr):
    k = fr//5 % 3; pap = np.array([214, 232, 240], np.float32)+(noise(100, 5, octv=2)*3+noise(101, 90)*4)[..., None]+(np.abs(noise(102, 14)) < .03)[..., None]*-7
    g = lambda q: (lambda L: (255*(1-(1-L)**1.15*(.62 if q['g'] == 'bg' else .9 if q['g'] == 'mid' else .95)),)*3)(lum(q['col'])*.75+.25*(lum(q['col'])**.5))
    s, c = surf(bg=(255,)*3); l, cl = surf(bg=(255,)*3); rd, cr = surf()
    for i, q in enumerate(sh):
        w = (255,)*3; r, gg, b = q['col']; red = q['g'] != 'bg' and r > 205 and gg < 125 and gg-25 < b < 165
        if not i:
            c.drawPath(q['path'], skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1500)], [C((104,)*3), C((225,)*3)])))
        else: c.drawPath(q['path'], skia.Paint(AntiAlias=True, Color=C(g(q)))); cl.drawPath(q['path'], skia.Paint(AntiAlias=True, Color=C(w)))
        cr.drawPath(q['path'], skia.Paint(AntiAlias=True, Color=C(w if red else (0,)*3)))
        if q['line'] and i:
            p = strokep(11 if q['g'] == 'char' else 6, (16,)*3, 245 if q['g'] == 'char' else 130); cl.drawPath(q['path'], p)
        elif lum(q['col']) < .3 and q['g'] == 'char': cl.drawPath(q['path'], skia.Paint(AntiAlias=True, Color=C((18,)*3)))
    dx, dy = noise(110+k, 70, octv=2)*6, noise(120+k, 70, octv=2)*6; R = lambda a: cv2.remap(a, xx+dx, yy+dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    wash = R(arr(s)[:, :, 0]); wash = 255-(255-(B(wash, 7)*.55+glowblur(wash, 34)*.45))*(1.02+noise(103, 130)*.15+noise(104, 4, octv=2)*.09)
    ln = R(arr(l)[:, :, 0]); dry = np.clip(noise(105, 5)*.5+1.05, .25, 1); ln = 255-(255-(B(ln, 1.2)*.75+B(ln, 6)*.25))*dry
    im = pap*np.clip(wash/255, 0, 1)[..., None]*np.clip(ln/255, .06, 1)[..., None]
    r = (B(R(arr(rd)[:, :, 0]), 3)/255*(.8+noise(106, 60)*.12))[..., None]; im = im*(1-r)+im*np.array([.32, .3, .98])*r
    return out(im)

STYLES = dict(sketch=(sketch, 4, '연필 스케치', 'PENCIL SKETCH'), water=(water, 5, '수채화', 'WATERCOLOR'), pixel=(pixel, 4, '픽셀 아트', 'PIXEL ART'),
    paper=(paper, 4, '종이 공예', 'PAPER CUT'), neon=(neon, 2, '네온 사인', 'NEON SIGN'), clay=(clay, 4, '클레이', 'CLAYMATION'), cinema=(cinema, 1, '극장판', 'CINEMATIC'),
    knit=(knit, 4, '뜨개질', 'KNITTED'), retro=(retro, 2, '1930년대 만화', '1930s CARTOON'), glass=(glass, 2, '스테인드글라스', 'STAINED GLASS'),
    pop=(pop, 2, '팝아트', 'POP ART'), ink=(ink, 5, '수묵화', 'INK WASH'))
def draw(name, shapes, fr): return STYLES[name][0](shapes, fr)
