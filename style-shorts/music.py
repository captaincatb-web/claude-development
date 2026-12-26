"""자작곡 생성(저작권 걱정 없음). 120BPM 10마디=20초. 그림체가 바뀌면 멜로디 악기도 바뀐다."""
import numpy as np, wave
SR = 44100; BEAT = .5
f = lambda m: 440*2**((m-69)/12)
rng = np.random.default_rng(1)
def env(n, a, d): t = np.arange(n)/SR; return np.minimum(t/a, 1)*np.exp(-t/d)*np.minimum(1, (n-np.arange(n))/(.01*SR))
def lead(kind, m, dur):
    n = int(SR*(dur+.35)); t = np.arange(n)/SR; w = 2*np.pi*f(m)*t; s = np.sin
    if kind == 'pixel': return np.sign(s(w)+.35)*env(n, .002, .22)*.3
    if kind == 'neon': return sum((((f(m)*k*t) % 1)*2-1) for k in (1, 1.006, .994))*env(n, .01, .3)*.2
    if kind in ('knit', 'glass'): return (s(w)+.4*s(3.99*w)*np.exp(-t*9)+.2*s(6.8*w)*np.exp(-t*18))*env(n, .002, .5)*.62
    if kind in ('sketch', 'paper'): return (s(w)+.45*s(4*w)*np.exp(-t*30))*env(n, .002, .16)*.85          # 마림바
    if kind == 'ink': return (s(w*(1+.004*np.exp(-t*18)))+.6*s(2*w)*np.exp(-t*5)+.4*s(3*w)*np.exp(-t*9)+.2*s(5*w)*np.exp(-t*14))*env(n, .002, .4)*.55
    if kind == 'retro': return (s(w)+.5*s(2.003*w)+.3*s(3.01*w)+.22*s(4.02*w))*env(n, .003, .26)*.5
    if kind == 'pop': return np.tanh(2.6*(s(w)+.5*s(2*w)+.4*s(3*w)))*env(n, .012, .3)*.42
    if kind == 'clay': return s(w+2.2*s(w*.5)*np.exp(-t*7))*env(n, .006, .24)*.7
    if kind == 'water': return (s(w)+.3*s(2*w))*env(n, .02, .5)*.7
    return (s(w)+.55*s(2*w)+.3*s(3*w)+.18*s(4*w)+.4*s(w*1.004))*env(n, .025, .45)*.45                   # 극장판: 스트링 느낌
def add(b, x, t, g=1.):
    i = int(t*SR); idx = (i+np.arange(len(x))) % len(b); np.add.at(b, idx, x*g)            # 끝 여운이 앞으로 돌아와 매끄럽게 반복
def noise(d, dec, hp=True):
    x = rng.standard_normal(int(SR*d)); x = np.diff(x, prepend=0) if hp else np.convolve(x, np.ones(12)/12, 'same')*2; return x*np.exp(-np.arange(len(x))/SR/dec)
def kick(): t = np.arange(int(.3*SR))/SR; return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))))*np.exp(-t*11)
SONG = dict(  # (으뜸음, 코드 진행[근음, 구성음], 마디별 리듬 씨앗)
    fox=(0, [(60, (0, 4, 7)), (57, (0, 3, 7)), (65, (0, 4, 7)), (67, (0, 4, 7))], 3),
    cat=(0, [(62, (0, 3, 7, 10)), (67, (0, 4, 7, 10)), (60, (0, 4, 7, 11)), (69, (0, 3, 7))], 8),
    penguin=(0, [(67, (0, 4, 7)), (60, (0, 4, 7)), (62, (0, 4, 7)), (60, (0, 4, 7))], 12),
    rabbit=(0, [(57, (0, 3, 7)), (60, (0, 4, 7)), (62, (0, 5, 7)), (64, (0, 3, 7))], 21),
    dino=(0, [(65, (0, 4, 7)), (62, (0, 3, 7)), (58, (0, 4, 7)), (60, (0, 4, 7))], 34))
RH = [[0, .5, 1, 2, 2.5, 3], [0, 1, 1.5, 2, 3, 3.5], [0, .5, 1.5, 2, 2.5, 3], [0, .75, 1.5, 2, 3]]
def make(name, styles, path, intro=False):
    if intro: styles = [styles[-1]]+list(styles)                              # 인스타판: 앞에 도입부 1마디
    nb = len(styles); N = SR*2*(nb+2); L = nb*2
    _, ch, seed = SONG[name]; r = np.random.default_rng(seed); b = np.zeros(N); drums = np.zeros(N)
    motif = [(RH[r.integers(4)], r.integers(-1, 3, 6)) for _ in range(2)]; scale = {'penguin': (7, 9, 11, 2, 4), 'rabbit': (9, 0, 2, 4, 7), 'dino': (5, 7, 9, 0, 2)}.get(name, (0, 2, 4, 7, 9))
    sc = [m for m in range(64, 90) if m % 12 in scale]
    for bar in range(nb+2):
        root, iv = ch[bar % 4]; T = bar*2; st = styles[bar] if bar < nb else 'cinema' if bar == nb else styles[0]
        for q in (0, 1.5, 2, 3.5): add(b, lead('water', root-24+(7 if q == 3.5 else 0), .3), T+q*BEAT, .5)
        for q in (.5, 1.5, 2.5, 3.5):
            for i in iv: add(b, lead('sketch', root+i, .1), T+q*BEAT, .13)
        for i in iv: n = int(2.1*SR); t = np.arange(n)/SR; add(b, np.sin(2*np.pi*f(root+i)*t)*np.sin(np.pi*t/2.1), T, .055)
        rh, st0 = motif[(bar//1) % 4 == 2]; p = min(range(len(sc)), key=lambda i: abs(sc[i]-(root % 12+72)))
        for j, q in enumerate(rh):
            if j: p = int(np.clip(p+st0[j % 6]*(-1 if (j+bar) % 3 == 2 else 1), 0, len(sc)-1))
            add(b, lead(st, sc[p], .3), T+q*BEAT, .34)
        for q in range(4):
            if q % 2 == 0: add(drums, kick(), T+q*BEAT, .75)
            else: add(drums, noise(.16, .045), T+q*BEAT, .16); add(drums, noise(.08, .012, False), T+q*BEAT, .35)
            add(drums, noise(.05, .012), T+(q+.5)*BEAT, .085); add(drums, noise(.04, .008), T+q*BEAT, .05)
        if bar <= nb:                                                        # 그림체 전환 효과음
            n = int(.2*SR); t = np.arange(n)/SR; add(drums, noise(.22, 9)[:n]*(t/.2)**2, max(0, T-.2) if bar else L+3.8, .07)
            t = np.arange(int(.12*SR))/SR; add(drums, np.sin(2*np.pi*(420*t+2600*t*t))*np.exp(-t*30), T, .3)
        if name == 'rabbit':                                               # 떡메 치는 소리
            for q in (0, 1): t = np.arange(int(.2*SR))/SR; add(drums, np.sin(2*np.pi*(95*t+4*(1-np.exp(-t*50))))*np.exp(-t*20)+.25*noise(.2, .01, False), T+q, .6)
    if intro:
        for i in range(9): add(b, lead('pixel', sc[i % len(sc)], .1), .25+i*.14, .2)       # 카드 넘기는 소리
    for i in range(8): add(b, lead('knit', sc[4+i % 6], .2), L+i*.125, .28)     # 비교 화면 카드 등장
    x = np.tanh((b*.95+drums)*1.05); x = x/np.abs(x).max()*.89
    d = int(.011*SR); st = np.stack([x*.86+np.roll(x-drums*.6, d)*.12, x*.86+np.roll(x-drums*.6, 2*d)*.12], 1)
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1)*32000).astype('<i2').tobytes())
