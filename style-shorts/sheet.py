import sys, time, cv2, numpy as np
from multiprocessing import Pool
import scenes, styles
def f(a):
    n, i, sc = a; t = time.time(); im = styles.draw(n, scenes.SCENES[sc](.35), 21); return n, time.time()-t, cv2.resize(im, (450, 800), interpolation=cv2.INTER_AREA)
if __name__ == '__main__':
    k = list(scenes.SCENES); names = sys.argv[2].split(',') if len(sys.argv) > 2 else list(styles.STYLES)
    with Pool(4) as p: r = p.map(f, [(n, i, sys.argv[3] if len(sys.argv) > 3 else k[i % 5]) for i, n in enumerate(names)], 1)
    print([(n, round(t, 2)) for n, t, _ in r]); im = [x[2] for x in r]
    while len(im) % 4: im.append(im[0]*0)
    cv2.imwrite(sys.argv[1], np.vstack([np.hstack(im[i:i+4]) for i in range(0, len(im), 4)]))
