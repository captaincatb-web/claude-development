"""python render.py <fox|cat|penguin|rabbit|dino> <출력폴더> [ig]   ig = 인스타 릴스판(카드 도입부 + 안전영역 배치, 22초)"""
import sys, os, subprocess, functools, numpy as np, cv2, skia
from multiprocessing import get_context
import scenes, styles, music
from scenes import W, H
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; SEG = 60
EP = dict(  # 상단 문구, 그림체 순서, 비교 화면 얼굴 위치
    fox=('여우 한 마리, 그림체 8가지', 'sketch water pixel paper neon knit clay cinema', 1010),
    cat=('우주 고양이, 그림체 8가지', 'pixel sketch glass clay pop water neon cinema', 1000),
    penguin=('서핑 펭귄, 그림체 8가지', 'retro pop knit water pixel paper glass cinema', 1010),
    rabbit=('떡방아 토끼, 그림체 8가지', 'ink sketch paper glass pixel clay neon cinema', 1070),
    dino=('라면 먹는 공룡, 그림체 8가지', 'sketch retro knit pop pixel water clay cinema', 1090))
TF = skia.Typeface.MakeFromFile(f'{HERE}/assets/Jua.ttf')

@functools.lru_cache(None)
def text(t, size, fg=(255, 255, 255), ol=.2):
    """외곽선 글자 스프라이트 (BGR, 알파)"""
    f = skia.Font(TF, size); w = f.measureText(t); p = int(size*.35); s = skia.Surface(int(w)+2*p, int(size*1.3)+2*p); c = s.getCanvas(); c.clear(0)
    b = skia.TextBlob.MakeFromString(t, f); y = p+size
    c.drawTextBlob(b, p, y, skia.Paint(AntiAlias=True, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=size*ol, StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(28, 18, 40)))
    c.drawTextBlob(b, p, y, skia.Paint(AntiAlias=True, Color=skia.Color(*fg)))
    a = s.toarray(); return a[:, :, :3].astype(np.float32), a[:, :, 3:].astype(np.float32)/255
def put(im, spr, cx, cy, k=1.):
    c, a = spr
    if k != 1: c = cv2.resize(c, None, fx=k, fy=k); a = cv2.resize(a, None, fx=k, fy=k)[..., None]
    h, w = c.shape[:2]; x, y = int(cx-w/2), int(cy-h/2); X0, Y0, X1, Y1 = max(0, x), max(0, y), min(W, x+w), min(H, y+h)
    c, a = c[Y0-y:Y1-y, X0-x:X1-x], a[Y0-y:Y1-y, X0-x:X1-x]; r = im[Y0:Y1, X0:X1]; r[:] = (r*(1-a)+c*a).astype(np.uint8)
def spring(t): return 1 if t > .5 else 1-np.exp(-9*t)*np.cos(20*t)
IG = len(sys.argv) > 3 and sys.argv[3] == 'ig'
INTRO = SEG if IG else 0; DY = 50 if IG else 0
CACHE = {}
def job(a):
    ep, st, fr = a; return (st, fr), styles.draw(st, scenes.SCENES[ep](fr/SEG), fr)
def get(st, fr): h = styles.STYLES[st][1]; return CACHE[st, fr % SEG//h*h]
def wipe(i, p, cy):
    p = p*p*(3-2*p)
    if i % 3 == 0: return np.hypot(styles.xx-540, styles.yy-cy)-p*1350
    if i % 3 == 1: return (styles.xx+styles.yy*.45)-p*2000
    return (H-styles.yy)-p*2000+60*np.sin(styles.xx/90)
def dim(im, k):
    return (cv2.resize(cv2.GaussianBlur(cv2.resize(im, (108, 192), interpolation=cv2.INTER_AREA), (0, 0), 5), (W, H))*k).astype(np.uint8)
def intro(ep, n):
    """그림체 카드가 돌아가다 1번 카드가 화면으로 커진다"""
    _, names, cy = EP[ep]; names = names.split(); q = min(1, n/46); p = -1+9*(q*q*(3-2*q)); z = max(0, (n-47)/12); z = z*z*(3-2*z)
    im = dim(get('cinema', n), .5); base = np.float32([[.47, 0, 540-.47*540], [0, .47, 850-.47*cy]]); I = np.float32([[1, 0, 0], [0, 1, 0]])
    c = round(p)
    for j in sorted(range(c-3, c+4), key=lambda j: -abs(j-p)):
        o = j-p; s = .47*(1-.13*min(abs(o), 3)); r = np.deg2rad(8*o); X, Y = 540+o*(265-22*abs(o)), 850+26*o*o
        A = np.float32([[s*np.cos(r), -s*np.sin(r), 0], [s*np.sin(r), s*np.cos(r), 0]]); mid = abs(o) < .01 and z > 0
        A[:, 2] = np.array([X, Y])-A[:, :2]@np.array([540, cy])
        if mid: A = base*(1-z)+I*z
        y0, y1 = cy-700, cy+700; y1 = min(y1, H)
        if mid: y0, y1 = int(y0*(1-z)), int(y1*(1-z)+H*z)
        m = np.zeros((H, W), np.uint8); m[max(0, y0):y1] = 1; src = get(names[j % 8], n).copy()
        if z < .9: cv2.rectangle(src, (0, max(0, y0)), (W-1, y1-1), (255, 255, 255), 22)
        w = cv2.warpAffine(src, A, (W, H), flags=cv2.INTER_AREA); mm = cv2.warpAffine(m*255, A, (W, H)).astype(np.float32)[..., None]/255
        sh = cv2.GaussianBlur(cv2.resize(mm, (270, 480)), (0, 0), 7); sh = cv2.resize(np.roll(sh, 5, 0), (W, H))[..., None]
        im = (im*(1-.5*sh)*(1-mm)+w*mm).astype(np.uint8)
    if z < .35:
        put(im, text('당신의 1등은?', 132), 540, 340); put(im, text('그림체 8가지', 176, (255, 222, 74)), 540, 1330); put(im, text(EP[ep][0].split(',')[0], 76), 540, 1475)
    return im.tobytes()
def frame(a):
    ep, n = a; n -= INTRO
    if n < 0: return intro(ep, n+INTRO)
    top, names, cy = EP[ep]; names = names.split(); i, fr = divmod(n, SEG); t = fr/FPS
    if i < 8:
        im = get(names[i], fr).copy()
        if i and fr < 9:
            d = wipe(i, (fr+1)/10, cy); old = get(names[i-1], fr); im = np.where((d > 0)[..., None], old, im); im[np.abs(d) < 13] = 255
        elif fr < 15:
            z = 1+.045*np.exp(-(fr-(9 if i else 0))*.45) if (i and fr >= 9) else 1
            if z > 1.001: im = cv2.warpAffine(im, np.float32([[z, 0, 540*(1-z)], [0, z, cy*(1-z)]]), (W, H), flags=cv2.INTER_LINEAR)
        put(im, text(top, 58), 540, 205+DY)
        s, _, ko, en = styles.STYLES[names[i]]; k = max(.05, spring(t+.05)) if i else 1
        put(im, text(f'{i+1}. {ko}', 118, (255, 222, 74)), 540, 330+DY, k); put(im, text(en, 50), 540, 440+DY)
        for j in range(8):
            x = 540+(j-3.5)*54; cv2.circle(im, (int(x), 515+DY), 17, (40, 18, 28), -1, cv2.LINE_AA); cv2.circle(im, (int(x), 515+DY), 11, (74, 222, 255) if j <= i else (150, 130, 140), -1, cv2.LINE_AA)
        return im.tobytes()
    q = n-8*SEG; tt = q/FPS; im = get(names[7], fr); im = dim(im, .42)
    put(im, text('몇 번이 1등?', 128, (255, 222, 74)), 540, 215, max(.05, spring(tt+.04))); put(im, text('댓글로 번호 남겨줘!', 58), 540, 335)
    cw, ch = (440, 268) if IG else (440, 300)
    if IG and tt > 1.4: put(im, text('친구는 몇 번 고를까? 보내봐!', 62), 540, 1590, max(.05, spring(tt-1.4)))
    for j in range(8):
        k = spring(tt-j*.125) if tt >= j*.125 else 0
        if k < .05: continue
        x, y = 295+(j % 2)*465, (530+(j//2)*290) if IG else 560+(j//2)*325; src = get(names[j], fr); sh = 1080*ch//cw; crop = src[cy-sh//2-70:cy-sh//2-70+sh]
        w, h = int(cw*k), int(ch*k); c = cv2.resize(crop, (w, h), interpolation=cv2.INTER_AREA); X, Y = x-w//2, y-h//2
        cv2.rectangle(im, (X-7, Y-7), (X+w+6, Y+h+6), (255, 255, 255), -1); X0 = max(0, X); im[Y:Y+h, X0:X+w] = c[:, X0-X:]
        put(im, text(str(j+1), 84, (255, 222, 74)), x-cw/2+42, y-ch/2+48, k)
    return im.tobytes()
def main(ep, out):
    names = EP[ep][1].split(); os.makedirs(out, exist_ok=True); ctx = get_context('fork'); cv2.setNumThreads(1)
    jobs = [(ep, s, f) for s in names for f in range(0, SEG, styles.STYLES[s][1])]
    with ctx.Pool(4) as p:
        for k, v in p.imap_unordered(job, jobs, 4): CACHE[k] = v
    wav = f'{out}/{ep}{'_ig' if IG else ''}.wav'; music.make(ep, names, wav, IG); mp4 = f'{out}/{ep}{'_ig' if IG else ''}.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-maxrate', '14M', '-bufsize', '28M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    with ctx.Pool(3) as p:
        for b in p.imap(frame, [(ep, n) for n in range(INTRO+10*SEG)], 4): ff.stdin.write(b)
    if IG: cv2.imwrite(f'{out}/{ep}_cover.jpg', np.frombuffer(intro(ep, 0), np.uint8).reshape(H, W, 3), [cv2.IMWRITE_JPEG_QUALITY, 94])
    ff.stdin.close(); assert ff.wait() == 0; os.remove(wav); print(mp4, os.path.getsize(mp4)//1024, 'KB')
if __name__ == '__main__': main(*sys.argv[1:3])
