"""벡터 장면 5종. 모든 움직임은 2초 주기라 그림체를 바꿔도, 영상이 반복돼도 이어진다."""
import math, contextlib, skia
W, H = 1080, 1920
TAU = math.tau
sin = lambda x: math.sin(TAU * x)
cos = lambda x: math.cos(TAU * x)

def hx(c):
    c = c.lstrip('#'); return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))

def smooth(pts, closed=True):
    p = skia.Path(); n = len(pts); p.moveTo(*pts[0])
    g = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n-1, i))])
    for i in range(n if closed else n-1):
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        p.cubicTo(b[0]+(c[0]-a[0])/6, b[1]+(c[1]-a[1])/6, c[0]-(d[0]-b[0])/6, c[1]-(d[1]-b[1])/6, *c)
    if closed: p.close()
    return p

class Scene:
    def __init__(s): s.shapes = []; s.m = [skia.Matrix()]; s.g = 'bg'
    def add(s, path, col, col2=None, line=True, glow=False):
        q = skia.Path(path); q.transform(s.m[-1])
        s.shapes.append(dict(path=q, col=hx(col), col2=hx(col2) if col2 else None, g=s.g, line=line, glow=glow))
    def rect(s, x, y, w, h, col, col2=None, r=0, **k):
        p = skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r); s.add(p, col, col2, **k)
    def ell(s, x, y, rx, ry, col, **k):
        p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(x-rx, y-ry, x+rx, y+ry)); s.add(p, col, **k)
    def blob(s, pts, col, **k): s.add(smooth(pts), col, **k)
    def poly(s, pts, col, **k):
        p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close(); s.add(p, col, **k)
    def cap(s, pts, w, col, **k):
        k.setdefault('line', w > 24)
        pt = skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
        o = skia.Path(); pt.getFillPath(smooth(pts, False), o); s.add(o, col, **k)
    def ring(s, x, y, rx, ry, w, col, **k):
        e = skia.Path(); e.addOval(skia.Rect.MakeLTRB(x-rx, y-ry, x+rx, y+ry)); o = skia.Path()
        skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=w).getFillPath(e, o); s.add(o, col, **k)
    def star(s, x, y, r, col, n=4, k=.38):
        s.poly([(x+(r if i % 2 == 0 else r*k)*sin(i/(2*n)), y-(r if i % 2 == 0 else r*k)*cos(i/(2*n))) for i in range(2*n)], col, line=False, glow=True)
    @contextlib.contextmanager
    def at(s, x=0, y=0, rot=0, sx=1, sy=None):
        m = skia.Matrix(); m.setConcat(s.m[-1], skia.Matrix()); m.preTranslate(x, y); m.preRotate(rot); m.preScale(sx, sx if sy is None else sy)
        s.m.append(m); yield; s.m.pop()
    def eye(s, x, y, r, u, col='#2b2233', blink=.62):
        b = abs(((u-blink+.5) % 1)-.5)
        if b < .03: s.cap([(x-r*.9, y), (x, y+r*.45), (x+r*.9, y)], r*.35, col)
        else:
            s.ell(x, y, r*.86, r, col, line=False); s.ell(x+r*.28, y-r*.36, r*.32, r*.34, '#ffffff', line=False)
            s.ell(x-r*.3, y+r*.4, r*.16, r*.16, '#ffffff', line=False)
    def happy(s, x, y, r, col='#2b2233'): s.cap([(x-r, y+r*.35), (x, y-r*.45), (x+r, y+r*.35)], r*.38, col)

def fox(u):
    s = Scene()
    s.rect(-20, -20, W+40, H+40, '#2f4b8f', '#f7a98b', line=False)
    s.ell(790, 620, 150, 150, '#ffe9b8', glow=True)
    for i in range(9): s.star(70+i*127, 90+(i*197) % 470, 13+4*sin(u*2+i*.3), '#fff4d6')
    s.blob([(-200, 2000), (-200, 1010), (150, 860), (420, 980), (700, 840), (1000, 960), (1300, 850), (1300, 2000)], '#8f8fc9')
    s.g = 'mid'
    for i in range(-1, 5):
        x = i*360-360*u; y = 1330+30*(i % 1)
        s.rect(x+162, y-60, 36, 120, '#6b4650')
        for j, (w, yy) in enumerate([(150, -40), (120, -160), (86, -270)]):
            s.poly([(x+180-w, y+yy), (x+180, y+yy-190), (x+180+w, y+yy)], ['#2f7f79', '#38918a', '#45a599'][j])
            s.blob([(x+180-w*.42, y+yy-112), (x+180, y+yy-192), (x+180+w*.42, y+yy-112), (x+180+w*.15, y+yy-96), (x+180-w*.12, y+yy-118)], '#ffffff')
    pts = [(-540+540*i/2-540*u, 1380+(22 if i % 2 else -22)) for i in range(9)]
    s.blob([(-700, 2300)]+pts+[(1900, 2300)], '#e8efff')
    s.g = 'mid'
    for i in range(26):
        x = (i*211) % 1100; n = 1+i % 2; r = 7+(i % 4)*4
        s.ell(x+34*sin(u+i*.17), ((i*313) % 2000+2000*n*u*.5*(2 if n == 1 else 1)) % 2000-40, r, r, '#ffffff', line=False)
    s.g = 'char'
    b = 14*abs(sin(u*2)); O, D, WH, R = '#f5853f', '#d9652b', '#fff3e2', '#e23b4e'
    s.g = 'mid'; s.ell(530, 1512, 300, 34, '#b9c6ea', line=False); s.g = 'char'
    with s.at(0, -b):
        w = 34*sin(u*2)
        s.blob([(330, 1270), (210, 1290+w*.3), (90, 1190+w), (70, 1040+w*1.4), (150, 960+w*1.6), (250, 1010+w), (290, 1130+w*.5), (390, 1180)], O)
        s.blob([(72, 1120+w), (62, 1030+w*1.4), (150, 958+w*1.6), (238, 1004+w), (190, 1050+w), (150, 1030+w*1.2), (120, 1090+w)], WH)
        def leg(x, ph, c, z):
            a = 62*sin(u*2+ph); l = 28*max(0, cos(u*2+ph))
            s.cap([(x, 1310), (x+a*.45, 1400-l*.4), (x+a, 1485-l+b)], 66, c); s.cap([(x+a, 1487-l+b), (x+a+20, 1489-l+b)], 60, '#5a3440')
        leg(410, .5, D, 0); leg(640, 0, D, 0)
        s.blob([(330, 1240), (400, 1160), (560, 1140), (690, 1160), (730, 1260), (680, 1360), (520, 1385), (380, 1360)], O)
        s.blob([(450, 1372), (560, 1330), (680, 1330), (660, 1372), (540, 1390)], WH, line=False)
        leg(370, 0, O, 1); leg(680, .5, O, 1)
        with s.at(660, 1000, 4*sin(u*2+.1)):
            e = 5*sin(u*2+.2)
            for x, r in ((-120, -14), (120, 14)):
                with s.at(x, -130, r+e):
                    s.blob([(-78, 60), (-62, -60), (-6, -168), (56, -70), (78, 60)], O); s.blob([(-38, 40), (-30, -40), (-4, -108), (28, -40), (38, 40)], '#5a3440', line=False)
            s.blob([(0, -190), (170, -140), (232, 0), (190, 120), (70, 185), (0, 196), (-70, 185), (-190, 120), (-232, 0), (-170, -140)], O)
            s.blob([(0, 60), (70, -4), (170, 10), (222, 30), (188, 118), (70, 183), (0, 194), (-70, 183), (-188, 118), (-222, 30), (-170, 10), (-70, -4)], WH, line=False)
            s.eye(-88, 18, 33, u); s.eye(108, 18, 33, u)
            s.ell(-145, 84, 34, 20, '#ffb09a', line=False); s.ell(160, 84, 34, 20, '#ffb09a', line=False)
            s.ell(12, 74, 25, 18, '#4a2a38', line=False); s.cap([(-26, 110), (-6, 124), (12, 104), (30, 124), (50, 110)], 9, '#4a2a38')
        f = lambda k: 26*sin(u*2-k)
        s.blob([(500, 1170), (400, 1130+f(.1)), (290, 1120+f(.25)), (200, 1080+f(.4)), (190, 1150+f(.42)), (290, 1190+f(.27)), (400, 1205+f(.12)), (510, 1232)], '#c42b42')
        s.blob([(490, 1160), (580, 1206), (690, 1214), (800, 1170), (822, 1216), (700, 1276), (570, 1268), (480, 1226)], R)
        for x in (560, 640, 720): s.cap([(x, 1212+(6 if x == 640 else 0)), (x-8, 1262)], 12, '#ffd9a8')
    return s.shapes

def cat(u):
    s = Scene()
    s.rect(-20, -20, W+40, H+40, '#1a1446', '#6a2f8f', line=False)
    s.blob([(-100, 700), (300, 560), (700, 700), (1200, 480), (1200, 760), (760, 930), (300, 800), (-100, 960)], '#3b2378', line=False)
    for i in range(24): s.star((i*233) % 1080, (i*397+80) % 1900, 10+(i % 3)*6+6*sin(u*(1+i % 2)+i*.21), ['#fff6c9', '#ffffff', '#9fe8ff'][i % 3])
    s.g = 'mid'
    with s.at(200, 640+14*sin(u), -18):
        s.ell(0, 0, 118, 118, '#ff9f68'); s.blob([(-112, -30), (0, -8), (112, -34), (117, 8), (0, 36), (-116, 12)], '#ffcf8a', line=False)
        s.cap([(-120, 2), (-205, 28), (-130, 58), (0, 66), (130, 50), (205, 14), (120, -8)], 20, '#ffe6a8')
    s.ell(900, 1650, 330, 330, '#53c7c2')
    for x, y, r in ((780, 1530, 52), (930, 1440, 34), (960, 1600, 64)): s.ell(x, y, r, r*.8, '#36a3a8', line=False)
    s.g = 'char'
    SU, SH, OR = '#f4f1ff', '#c9c3ea', '#ff7a59'
    with s.at(540, 1080+26*sin(u), 6*sin(u+.2)):
        s.cap([(-120, 330), (-300, 380+20*sin(u)), (-420, 300+36*sin(u+.2)), (-560, 420+40*sin(u+.4)), (-700, 380)], 16, '#ffd34e')
        s.cap([(100, 320), (250, 370), (300, 270+30*sin(u*2)), (370, 230+44*sin(u*2+.15))], 46, '#f2a541')
        s.rect(-205, 90, 410, 270, '#8d86c9', r=60)
        fl = 40+22*sin(u*4)
        for x in (-165, 165):
            s.blob([(x-34, 350), (x, 420+fl*1.6), (x+34, 350)], '#ffb52e', glow=True); s.blob([(x-17, 350), (x, 385+fl), (x+17, 350)], '#fff1a8', line=False, glow=True)
        for sg in (-1, 1):
            k = 26*sin(u+.25*sg)
            s.cap([(sg*75, 340), (sg*100, 430), (sg*(120+k*.5), 510+k*.3)], 112, SU); s.cap([(sg*(112+k*.5), 535+k*.3), (sg*(142+k*.5), 540+k*.3)], 96, OR)
        s.cap([(-130, 175), (-250, 240), (-310, 330+22*sin(u))], 92, SU); s.ell(-316, 350+22*sin(u), 56, 56, OR)
        s.blob([(-150, 110), (150, 110), (185, 250), (140, 390), (0, 415), (-140, 390), (-185, 250)], SU)
        s.rect(-80, 220, 160, 105, SH, r=22); s.ell(-42, 272, 19, 19, '#ff5c7a', line=False); s.ell(6, 272, 19, 19, '#ffd34e', line=False); s.ell(52, 272, 19, 19, '#4fd6b8', line=False)
        w = 30*sin(u*2)
        s.cap([(130, 175), (265, 130), (330+w, -10)], 92, SU); s.ell(338+w*1.2, -36, 58, 58, OR)
        s.ell(0, -110, 288, 272, SU); s.ell(0, -104, 238, 222, '#2a2458')
        for sg in (-1, 1):
            s.blob([(sg*48, -230), (sg*128, -290), (sg*158, -180), (sg*120, -130)], '#f2a541'); s.blob([(sg*80, -224), (sg*122, -258), (sg*138, -190)], '#ffc4b5', line=False)
        s.blob([(0, -226), (120, -204), (178, -100), (150, 10), (60, 62), (0, 68), (-60, 62), (-150, 10), (-178, -100), (-120, -204)], '#f7b656')
        for x in (-38, 0, 38): s.cap([(x, -214), (x*.8, -174)], 17, '#d9822b')
        s.blob([(0, -44), (60, -40), (84, 6), (40, 52), (0, 60), (-40, 52), (-84, 6), (-60, -40)], '#fff1dc', line=False)
        s.eye(-80, -84, 36, u, blink=.4); s.eye(80, -84, 36, u, blink=.4)
        s.ell(-120, -26, 27, 17, '#ff9d8a', line=False); s.ell(120, -26, 27, 17, '#ff9d8a', line=False)
        s.blob([(-17, -36), (17, -36), (0, -16)], '#e85a6b', line=False); s.cap([(-34, 0), (-16, 14), (0, -8), (16, 14), (34, 0)], 9, '#5a3440')
        s.cap([(-196, -150), (-170, -215), (-120, -262)], 20, '#cfe9ff')
        s.cap([(0, -380), (0, -430)], 14, SH); s.ell(0, -446, 24, 24, '#ff5c7a', glow=True)
    s.g = 'fx'
    with s.at(845, 760+30*sin(u+.5), 14*sin(u+.3)):
        s.poly([(62, 0), (124, -46), (116, 0), (124, 46)], '#5fb7ff'); s.blob([(-90, 0), (-20, -52), (76, 0), (-20, 52)], '#7fd0ff'); s.ell(-48, -10, 10, 10, '#22315f', line=False)
        s.cap([(-6, -26), (8, 0), (-6, 26)], 8, '#4a93d9')
    return s.shapes

def penguin(u):
    s = Scene()
    s.rect(-20, -20, W+40, H+40, '#ff7e6b', '#ffe08a', line=False)
    s.ell(540, 900, 330, 330, '#fff0b3', glow=True)
    for i, (y, v) in enumerate(((560, 1), (730, 1))):
        for j in range(-1, 3):
            x = j*720+i*330-720*u*v
            s.blob([(x, y), (x+60, y-52), (x+130, y-74), (x+200, y-46), (x+270, y), (x+130, y+16)], '#fff6e0')
    s.g = 'mid'
    def wave(y, a, L, sp, c, ph=0):
        n = 40; pts = [(i*40-240, y+a*sin((i*40-240)/L+sp*u+ph)) for i in range(n)]
        s.blob([(-400, 2300)]+pts+[(1500, 2300)], c)
    wave(1210, 26, 540, 1, '#5cc9d6'); wave(1300, 34, 720, 1, '#2fa9c9', .3)
    s.g = 'char'
    B, WH, Y = '#2b3a67', '#fdfaf2', '#ffb22e'
    with s.at(540, 1400+30*sin(u+.05), -9+8*sin(u-.1)):
        s.blob([(-430, 6), (-260, -34), (100, -36), (400, -66), (470, -92), (430, -10), (240, 40), (-160, 48), (-380, 34)], '#ffd84d')
        s.cap([(-370, 8), (-100, 6), (180, 0), (400, -38)], 20, '#ff5f6d')
        k = 10*sin(u*2)
        for x in (-105, 110): s.blob([(x-74, -26), (x-40, -72), (x+40, -72), (x+78, -28), (x, -12)], Y)
        with s.at(0, -30, 5*sin(u+.3), 1, 1+.025*sin(u*2)):
            s.cap([(-170, -330), (-290, -350+2*k), (-385, -430+4*k)], 84, B)
            s.cap([(170, -330), (300, -340-2*k), (390, -410-4*k)], 84, B)
            s.blob([(0, -720), (140, -690), (212, -560), (214, -400), (236, -230), (180, -70), (0, -24), (-180, -70), (-236, -230), (-214, -400), (-212, -560), (-140, -690)], B)
            s.blob([(0, -372), (120, -400), (168, -250), (130, -96), (0, -52), (-130, -96), (-168, -250), (-120, -400)], WH)
            s.blob([(0, -596), (70, -640), (158, -600), (170, -490), (110, -404), (0, -384), (-110, -404), (-170, -490), (-158, -600), (-70, -640)], WH, line=False)
            for sg in (-1, 1): s.blob([(sg*14, -560), (sg*100, -572), (sg*180, -556), (sg*164, -474), (sg*96, -450), (sg*30, -484)], '#1f1b33')
            s.cap([(-30, -546), (30, -546)], 20, '#1f1b33')
            for sg in (-1, 1): s.cap([(sg*98-34, -494), (sg*98+12, -540)], 15, '#ff7fb0'); 
            s.blob([(-60, -462), (0, -494), (60, -462), (0, -408-abs(k)*.8)], Y); s.cap([(-44, -458), (0, -448), (44, -458)], 8, '#c96f12')
            s.ell(-138, -432, 28, 18, '#ffab9f', line=False); s.ell(138, -432, 28, 18, '#ffab9f', line=False)
            for i in range(9):
                a = -1+i/4; s.ell(a*150, -372+34*(1-a*a), 25, 25, ['#ff5f6d', '#ffd84d', '#ff8fc0'][i % 3])
            s.cap([(0, -712), (18, -770), (56, -790+k)], 20, B); s.cap([(-8, -712), (-14, -766), (-48, -786-k)], 20, B)
    s.g = 'fx'
    wave(1500, 40, 540, 2, '#1b86b5', .1)
    for j in range(-1, 5):
        yy = 1620+22*sin(j/4+u)
        x = j*270-270*u
        s.blob([(x, yy), (x+70, yy-26), (x+150, yy), (x+70, yy-4)], '#8fe3ee', line=False)
    wave(1730, 34, 720, 2, '#136a9c', .5)
    for i in range(16):
        q = (u*2+i*.137) % 1; a = -.9-.05*i; v = 300+(i*57) % 260
        x = 180-(i*31 % 140)-q*v*.4; y = 1440-q*v*1.5+q*q*v*1.5; r = (8+(i % 4)*6)*(1-q*.6)
        s.ell(x, y, r, r, '#eafcff', line=False)
    return s.shapes

def rabbit(u):
    s = Scene()
    s.rect(-20, -20, W+40, H+40, '#152457', '#5f6fc4', line=False)
    for i in range(18): s.star((i*271+60) % 1080, (i*173+60) % 900, 9+(i % 3)*4+5*sin(u*2+i*.27), '#fff3c4')
    s.ell(540, 960, 500, 500, '#ffe58f', glow=True)
    for x, y, r in ((300, 720, 60), (760, 650, 44), (850, 950, 70), (230, 1000, 40)): s.ell(x, y, r, r*.86, '#f8d06a', line=False)
    s.g = 'mid'
    for j, (x, y) in enumerate(((60, 720), (820, 560))):
        x += 24*sin(u+j*.5)
        s.blob([(x-140, y), (x-80, y-50), (x, y-76), (x+90, y-46), (x+170, y), (x+20, y+18)], '#c9d4ff')
    s.blob([(-200, 2200), (-200, 1530), (200, 1470), (540, 1450), (900, 1475), (1280, 1530), (1280, 2200)], '#f0b95e')
    for x, y, r in ((140, 1640, 60), (900, 1690, 80), (520, 1760, 60)): s.ell(x, y, r, r*.45, '#dc9d43', line=False)
    s.g = 'char'
    p = (u*2) % 1                                # 1초에 한 번, 박자에 맞춰 내리친다
    if p < .1: a = 0
    elif p < .72: q = (p-.1)/.62; a = q*q*(3-2*q)
    else: q = (p-.72)/.28; a = 1-q*q*q
    hit = max(0, 1-p/.22)
    WT, PK = '#fffaf4', '#ffb3c1'
    with s.at(700, 1400, 0, 1, 1-.03*hit):       # 토끼
        l = -7*(1-a)+5*a
        s.g = 'mid'; s.ell(10, 78, 210, 26, '#d1933c', line=False); s.g = 'char'
        s.ell(150, -40, 50, 48, WT)
        for x in (-80, 80): s.blob([(x-88, 66), (x-70, 14), (x, -8), (x+60, 20), (x+70, 66), (x-10, 82)], WT)
        with s.at(0, 0, l):
            s.blob([(-130, -270), (130, -270), (190, -110), (180, 30), (0, 52), (-180, 30), (-190, -110)], '#3f7fd6')
            s.blob([(-120, -300), (120, -300), (165, -190), (150, -130), (0, -110), (-150, -130), (-165, -190)], '#ff6f91')
            s.cap([(-70, -292), (0, -218), (70, -292)], 26, '#fff7e6'); s.cap([(4, -216), (-14, -150), (-36, -96)], 24, '#ffd84d'); s.cap([(4, -216), (34, -166)], 24, '#ffd84d')
            for x, r, d in ((-70, -10, 0), (76, 12, .1)):
                with s.at(x, -560, r+7*sin(u*2+d)-10*hit):
                    s.blob([(-50, 40), (-60, -110), (-34, -240), (0, -270), (34, -240), (60, -110), (50, 40)], WT); s.blob([(-24, 10), (-30, -110), (0, -220), (30, -110), (24, 10)], PK, line=False)
            s.blob([(0, -610), (130, -580), (200, -460), (176, -340), (70, -276), (0, -270), (-70, -276), (-176, -340), (-200, -460), (-130, -580)], WT)
            if hit > 0: s.happy(-104, -432, 32); s.happy(52, -432, 32)
            else: s.eye(-104, -432, 31, u, blink=.9); s.eye(52, -432, 31, u, blink=.9)
            s.ell(-152, -370, 30, 19, PK, line=False); s.ell(104, -370, 30, 19, PK, line=False)
            s.blob([(-42, -396), (-10, -396), (-26, -378)], '#e85a7b', line=False); s.cap([(-56, -362), (-40, -350), (-26, -368), (-12, -350), (4, -362)], 8, '#5a3440')
    s.blob([(170, 1330), (510, 1330), (470, 1450), (440, 1530), (490, 1590), (190, 1590), (240, 1530), (210, 1450)], '#a8653a')   # 절구
    s.cap([(262, 1420), (270, 1500)], 14, '#84492a'); s.cap([(420, 1410), (410, 1500)], 14, '#84492a')
    s.ell(340, 1332, 172, 44, '#7a4227')
    sq = 24*hit
    s.blob([(214-sq, 1334), (240-sq, 1290+sq), (340, 1262+sq*2), (440+sq, 1290+sq), (466+sq, 1334), (340, 1362)], '#fff6ea')
    s.ell(300, 1312+sq*.6, 8, 10, '#5a3440', line=False); s.ell(372, 1312+sq*.6, 8, 10, '#5a3440', line=False); s.cap([(322, 1322+sq*.6), (336, 1332+sq*.6), (350, 1322+sq*.6)], 7, '#5a3440')
    ang = 62*a                                    # 떡메
    with s.at(700, 1190, ang):
        s.cap([(-350, 52), (60, 40)], 30, '#c98a4b')
        s.rect(-420, -48, 120, 160, '#b8743e', r=26); s.rect(-420, 84, 120, 30, '#8a5230', r=12, line=False)
        for x in (-150, -40): s.cap([(60 if x == -40 else 30, -30), (x*.6, 6), (x, 44)], 66, '#ff6f91'); s.ell(x, 46, 40, 38, WT)
    s.g = 'fx'
    if hit > 0:
        for i in range(7):
            b = (i-3)/3; d = 70+190*(1-hit); s.star(340+b*d*1.2, 1290-d*(1.1-abs(b)*.6), 26*hit+6, '#fff3c4')
    for i, x in enumerate((880, 970, 925)):
        y = 1610-(74 if i == 2 else 0); s.blob([(x-52, y+34), (x-46, y-18), (x, y-42), (x+46, y-18), (x+52, y+34), (x, y+44)], ['#ffc6d5', '#c9efb5', '#fffaf0'][i])
        s.ell(x-14, y, 5, 7, '#5a3440', line=False); s.ell(x+14, y, 5, 7, '#5a3440', line=False)
    return s.shapes

def dino(u):
    s = Scene()
    s.rect(-20, -20, W+40, H+40, '#5b2145', '#c2413f', line=False)
    for i in range(6): s.rect(i*216-108, -20, 108, 1760, '#d9574a', line=False)
    s.blob([(-60, -60), (1140, -60), (1140, 480), (1040, 540), (940, 480), (840, 540), (740, 480), (640, 540), (540, 480), (440, 540), (340, 480), (240, 540), (140, 480), (40, 540), (-60, 480)], '#ff9a3c')
    s.g = 'mid'
    for i, x in enumerate((120, 960)):
        with s.at(x, 470, 5*sin(u+i*.4)):
            s.cap([(0, -40), (0, 90)], 10, '#3a1b2e'); s.blob([(0, 80), (84, 110), (104, 190), (84, 270), (0, 300), (-84, 270), (-104, 190), (-84, 110)], '#ff4b4b', glow=True)
            s.rect(-48, 74, 96, 26, '#3a1b2e', r=8); s.rect(-48, 284, 96, 26, '#3a1b2e', r=8); s.ell(0, 190, 42, 42, '#ffe08a', line=False)
    s.g = 'char'
    G, L, D = '#6fcf6a', '#eaf7b8', '#3f9e58'
    c = sin(u*4); lift = .5+.5*sin(u*2-.25)      # 씹기, 면 들어올리기
    with s.at(540, 1090, 2.5*sin(u), 1, 1+.012*c):
        for x, y, r in ((-205, -240, -40), (-112, -335, -18), (0, -372, 0), (112, -335, 18), (205, -240, 40)):
            with s.at(x, y, r+3*sin(u*2)): s.blob([(-52, 50), (0, -70), (52, 50)], '#ffb52e')
        s.blob([(-190, 160), (190, 160), (270, 420), (240, 560), (-240, 560), (-270, 420)], G)
        s.blob([(-110, 180), (110, 180), (150, 400), (0, 560), (-150, 400)], L, line=False)
        s.blob([(0, -330), (160, -300), (262, -170), (272, -20), (300+10*c, 90), (220, 200), (0, 236), (-220, 200), (-300-10*c, 90), (-272, -20), (-262, -170), (-160, -300)], G)
        s.blob([(0, 0), (150, 0), (240+8*c, 84), (190, 180), (0, 214), (-190, 180), (-240-8*c, 84), (-150, 0)], L, line=False)
        if u % 1 > .5: s.happy(-122, -80, 44); s.happy(122, -80, 44)
        else: s.eye(-122, -84, 46, u, blink=.25); s.eye(122, -84, 46, u, blink=.25)
        s.ell(-208, 26, 42, 26, '#ff9d8a', line=False); s.ell(208, 26, 42, 26, '#ff9d8a', line=False)
        s.ell(-32, 24, 9, 13, D, line=False); s.ell(32, 24, 9, 13, D, line=False)
        for x, y, r in ((-170, -200, 24), (150, -230, 30), (205, -160, 17)): s.ell(x, y, r, r*.8, D, line=False)
        o = 30+12*c; s.blob([(-58, 84), (0, 72), (58, 84), (44, 100+o), (0, 112+o), (-44, 100+o)], '#a83244')
    ny = 1185
    for i in range(6):                            # 면발
        x = 540+(i-2.5)*17; w = 9*sin(u*4+i*.2)
        s.cap([(x*.96+21.6, ny), (x+w, 1290), (x-w+(i-2.5)*4, 1400), (x+(i-2.5)*6, 1500)], 15, '#ffd772' if i % 2 else '#ffe9a6')
    s.cap([(250, 1480), (262, 1410), (330, 1360)], 82, G); s.cap([(830, 1490), (850, 1400), (770, 1330-34*lift)], 82, G)
    with s.at(0, -34*lift): s.cap([(850, 1250), (470, 1392)], 18, '#8a3b2c', line=True); s.cap([(870, 1300), (470, 1412)], 18, '#a84a34', line=True); s.ell(776, 1312, 50, 46, G)
    s.g = 'fx'
    s.rect(-40, 1700, W+80, 400, '#a8643b'); s.rect(-40, 1700, W+80, 34, '#c98250', line=False)
    s.ell(540, 1480, 350, 78, '#fff4e3'); s.ell(540, 1484, 306, 60, '#e87832', line=False)
    for i in range(7): x = 330+i*62; s.cap([(x, 1492), (x+30, 1470+5*sin(u+i*.2)), (x+62, 1494), (x+94, 1476)], 14, '#ffe08a' if i % 2 else '#ffd060')
    s.ell(360, 1482, 62, 32, '#fffdf4'); s.ell(360, 1480, 31, 18, '#ffab2e', line=False)
    s.ell(715, 1488, 54, 27, '#fffdf4'); s.cap([(690, 1488), (705, 1476), (728, 1480), (730, 1496), (712, 1498)], 8, '#ff7fa8')
    for i in range(6): s.ell(470+i*37, 1520-(i % 2)*12, 13, 8, '#4fb35c', line=False)
    s.blob([(190, 1484), (260, 1536), (540, 1560), (820, 1536), (890, 1484), (850, 1640), (720, 1740), (540, 1756), (360, 1740), (230, 1640)], '#e23b4e')
    s.cap([(226, 1596), (380, 1650), (540, 1662), (700, 1650), (854, 1596)], 20, '#ffe08a')
    s.rect(400, 1738, 280, 34, '#b92a3e', r=14)
    for i, x in enumerate((110, 205, 880, 975)):
        q = (u+i*.27) % 1; y = 1420-q*560; z = 52*math.sin(math.pi*q)
        if z > 6: s.cap([(x+22*sin(j*.16+q*2+i*.3), y+80-j*32) for j in range(6)], z*.42, '#ffe3cf', line=False)
    return s.shapes

SCENES = dict(fox=fox, cat=cat, penguin=penguin, rabbit=rabbit, dino=dino)
