# Converts the black-on-white logo into a light-on-transparent version for dark backgrounds.
# Black/grey strokes -> warm white ink; gradient strokes keep their colour, blended smoothly.
import sys
from PIL import Image
import numpy as np
im = Image.open(sys.argv[1]).convert('RGB')
a = np.asarray(im).astype(float)
mn = a.min(axis=2); mx = a.max(axis=2)
alpha = 1 - mn/255.0
ratio = (mx-mn)/np.maximum(alpha*255,1)
w = np.clip((ratio-0.12)/0.45,0,1)[...,None]
col = np.clip((a-(1-alpha[...,None])*255)/np.maximum(alpha,1e-3)[...,None],0,255)
# boost colour brightness slightly so dark-blue tail reads on black
hsv_boost = np.clip(col*1.0 + (255-col.max(axis=2,keepdims=True))*0.35,0,255)
ink = np.array([245,242,234],float)
rgb = w*hsv_boost + (1-w)*ink
out = np.dstack([rgb, alpha*255]).astype(np.uint8)
img = Image.fromarray(out,'RGBA')
img = img.crop(img.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox())
W,H = img.size; s=max(W,H)+40
sq = Image.new('RGBA',(s,s),(0,0,0,0)); sq.paste(img,((s-W)//2,(s-H)//2))
sq.resize((800,800),Image.LANCZOS).save(sys.argv[2])
