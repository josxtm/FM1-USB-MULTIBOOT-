import cv2 as cv
import numpy as np
import sys, json, time
from pathlib import Path
# Private reference and video provided locally by tester; no media distributed.
ref_path, video_path, out_dir = sys.argv[1:4]
out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
cv.setNumThreads(2)
ref = cv.imread(ref_path)
assert ref is not None
# Calibration coordinates in reference resized to width 540; LCD active area manually estimated.
def resize(im):
    return cv.resize(im, (540, round(im.shape[0]*540/im.shape[1])), interpolation=cv.INTER_AREA)
ref = resize(ref)
quad = np.float32([[190,430],[261,430],[261,501],[190,501]])
mask = np.zeros(ref.shape[:2], np.uint8)
cv.rectangle(mask,(57,388),(490,650),255,-1)
cv.rectangle(mask,(173,414),(279,516),0,-1)
sift = cv.SIFT_create(nfeatures=2000)
k0,d0=sift.detectAndCompute(cv.cvtColor(ref,cv.COLOR_BGR2GRAY),mask)
bf=cv.BFMatcher()
cap=cv.VideoCapture(video_path)
assert cap.isOpened()
fps=cap.get(cv.CAP_PROP_FPS); n=int(cap.get(cv.CAP_PROP_FRAME_COUNT)); duration=n/fps
rows=[]; tiles=[]
for sec in range(int(np.ceil(duration))):
    cap.set(cv.CAP_PROP_POS_MSEC,1000*sec)
    ok,full=cap.read()
    if not ok: continue
    start=time.perf_counter(); im=resize(full)
    k,d=sift.detectAndCompute(cv.cvtColor(im,cv.COLOR_BGR2GRAY),None)
    matches=[] if d is None or len(d)<2 else [a for pair in bf.knnMatch(d0,d,k=2) if len(pair)==2 for a,b in [pair] if a.distance<.75*b.distance]
    h,inliers=(None,None) if len(matches)<8 else cv.findHomography(np.float32([k0[m.queryIdx].pt for m in matches]),np.float32([k[m.trainIdx].pt for m in matches]),cv.RANSAC,3.0)
    count=int(inliers.sum()) if inliers is not None else 0
    q=None if h is None else cv.perspectiveTransform(quad[None],h)[0]
    valid=q is not None and np.isfinite(q).all() and count>=12 and count/max(1,len(matches))>=.4 and cv.isContourConvex(q) and cv.contourArea(q)>400 and (q>=0).all() and (q[:,0]<im.shape[1]).all() and (q[:,1]<im.shape[0]).all()
    side=None; crop=np.zeros((140,140,3),np.uint8)
    if valid:
        qfull=q*np.float32([full.shape[1]/im.shape[1],full.shape[0]/im.shape[0]])
        side=float(min(np.linalg.norm(qfull[(i+1)%4]-qfull[i]) for i in range(4)))
        h2=cv.getPerspectiveTransform(qfull,np.float32([[0,0],[139,0],[139,139],[0,139]]))
        crop=cv.warpPerspective(full,h2,(140,140)); cv.polylines(im,[np.round(q).astype(np.int32)],True,(0,255,0),2)
    ms=(time.perf_counter()-start)*1000
    rows.append(dict(sec=sec,inliers=count,accepted=bool(valid),min_side_px=round(side,1) if side else None,processing_ms=round(ms,1)))
    thumb=cv.resize(im,(100,178)); tile=np.zeros((200,245,3),np.uint8);tile[:178,:100]=thumb;tile[:140,105:245]=crop
    cv.putText(tile,f'{sec}s {count} inliers', (3,193),cv.FONT_HERSHEY_SIMPLEX,.45,(255,255,255),1,cv.LINE_AA);tiles.append(tile)
cap.release()
report=dict(fps=fps,frames=n,duration=duration,samples=len(rows),accepted=sum(r['accepted'] for r in rows),opencv=cv.__version__,rows=rows)
(out/'report.json').write_text(json.dumps(report,indent=2)); print(json.dumps({k:v for k,v in report.items() if k!='rows'}))
while len(tiles)%5: tiles.append(np.zeros_like(tiles[0]))
cv.imwrite(str(out/'contact.jpg'),np.vstack([np.hstack(tiles[i:i+5]) for i in range(0,len(tiles),5)]))
