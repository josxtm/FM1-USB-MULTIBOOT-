"""Private corpus preparation: extract 100 uniformly spaced actual decoded frames.
No detector, no labels. Do not publish extracted frames or manifest with hashes.
"""
import argparse, csv, hashlib, json
from pathlib import Path
import cv2 as cv
import numpy as np

p=argparse.ArgumentParser(); p.add_argument('video', type=Path); p.add_argument('output', type=Path); p.add_argument('--count', type=int, default=100); a=p.parse_args()
if not 2 <= a.count <= 1000: raise ValueError('count')
a.output.mkdir(parents=True, exist_ok=False)
cap=cv.VideoCapture(str(a.video))
if not cap.isOpened(): raise RuntimeError('video cannot open')
n=int(cap.get(cv.CAP_PROP_FRAME_COUNT)); fps=cap.get(cv.CAP_PROP_FPS)
if n<a.count or fps<=0: raise ValueError('source too short or missing fps')
indices=set(map(int,np.rint(np.linspace(0,n-1,a.count))))
rows=[]; i=0
try:
    while True:
        ok,im=cap.read()
        if not ok: break
        if i in indices:
            pts=cap.get(cv.CAP_PROP_POS_MSEC)
            name=f'frame-{i:06d}.png'; dest=a.output/name
            if not cv.imwrite(str(dest),im,[cv.IMWRITE_PNG_COMPRESSION,3]): raise IOError(name)
            rows.append(dict(frame_index=i,reported_pos_ms=round(pts,3),width=im.shape[1],height=im.shape[0],file=name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),label='UNANNOTATED',tl_x='',tl_y='',tr_x='',tr_y='',br_x='',br_y='',bl_x='',bl_y=''))
        i+=1
finally: cap.release()
with (a.output/'manifest.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ['frame_index']);w.writeheader();w.writerows(rows)
pts=[r['reported_pos_ms'] for r in rows]
summary=dict(requested=a.count,extracted=len(rows),decoded_frames=i,advertised_frames=n,reported_fps=fps,pts_strictly_increasing=all(y>x for x,y in zip(pts,pts[1:])),first_ms=pts[0] if pts else None,last_ms=pts[-1] if pts else None,distinct_png_hashes=len({r['sha256'] for r in rows}),annotation_status='UNANNOTATED')
(a.output/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary))
if len(rows)!=a.count or i!=n: raise RuntimeError('incomplete corpus; inspect manifest')
