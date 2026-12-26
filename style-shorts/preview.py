import sys, skia, numpy as np, cv2
from scenes import *
ims=[]
for n in SCENES:
    for u in (.1,.42):
        su=skia.Surface(W,H); c=su.getCanvas()
        for s in SCENES[n](u):
            p=skia.Paint(AntiAlias=True,Color=skia.Color(*s['col']))
            if s['col2']: p.setShader(skia.GradientShader.MakeLinear([(0,0),(0,H)],[skia.Color(*s['col']),skia.Color(*s['col2'])]))
            c.drawPath(s['path'],p)
        ims.append(cv2.resize(su.toarray()[:,:,:3],(360,640),interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(ims[:5]),np.hstack(ims[5:])]))
