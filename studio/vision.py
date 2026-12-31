"""Frame-level tracking. One fresh tracker per analysis."""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib
import math
import os
import cv2
import imageio_ffmpeg as ff

os.environ.setdefault("YOLO_AUTOINSTALL","false")
os.environ.setdefault("YOLO_OFFLINE","true")
os.environ.setdefault("YOLO_VERBOSE","false")
ROOT = Path(__file__).resolve().parent
CLASSES = {2:"car", 3:"motorcycle", 5:"bus", 7:"truck"}
COLORS = {"car":(167,224,46),"truck":(32,175,253),"bus":(255,177,88),"motorcycle":(224,116,255)}


def weights():
    candidates = [Path(os.getenv("SMARTVISION_WEIGHTS","models/yolo11s.pt")),
                  ROOT/"models/yolo11s.pt", ROOT.parent/"SmartVision-AI/models/yolo11s.pt",
                  Path("C:/PROJECTS/SmartVision-AI/models/yolo11s.pt"),
                  Path("C:/PROJECTS/SmartVision-AI/yolo11s.pt")]
    return next((p.resolve() for p in candidates if p.is_file()),None)


def draw(im, box, label, focus=False):
    x,y,r,b = map(int,box)
    color = (0,230,255) if focus else COLORS[label.split()[0]]
    cv2.rectangle(im,(x,y),(r,b),color,4 if focus else 2)
    w = cv2.getTextSize(label,0,.52,1)[0][0]+10
    x = max(0,min(x,im.shape[1]-w))
    y = max(23,y)
    cv2.rectangle(im,(x,y-23),(x+w,y),color,-1)
    cv2.putText(im,label,(x+4,y-6),0,.52,(20,26,39),1,cv2.LINE_AA)


def analyze(folder, model_path, device, size, conf, seconds, progress):
    import torch
    from ultralytics import YOLO
    source = folder/"input.mp4"
    cap = cv2.VideoCapture(str(source))
    if not cap.isOpened():
        raise ValueError("Cannot decode this file. Try an H.264 MP4.")
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not math.isfinite(fps) or not 1 <= fps <= 240:
        cap.release()
        raise ValueError("Invalid frame rate. Convert to constant frame rate MP4.")
    limit = min(450,round(fps*seconds))
    if cap.get(3)*cap.get(4)>2100000:
        cap.release()
        raise ValueError("Use a video up to 1080p.")
    torch.set_num_threads(2)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    gpu = device != "CPU" and torch.cuda.is_available()
    model = YOLO(str(model_path))
    writers, tracks = [], defaultdict(list)
    count = 0
    try:
        for frame in range(1,limit+1):
            ok, im = cap.read()
            if not ok:
                break
            if frame == 1:
                h,w = im.shape[:2]
                ratio = min(1,1280/max(w,h))
                dims = (max(2,int(w*ratio)//2*2),max(2,int(h*ratio)//2*2))
                for name in ("original","tracked"):
                    writer = ff.write_frames(str(folder/(name+".mp4")),dims,pix_fmt_in="bgr24",
                        fps=fps,codec="libx264",macro_block_size=1,
                        output_params=["-preset","veryfast","-movflags","+faststart","-threads","2"])
                    writer.send(None)
                    writers.append(writer)
            im = cv2.resize(im,dims,interpolation=cv2.INTER_AREA)
            writers[0].send(im.tobytes())
            result = model.track(im, persist=True,tracker="bytetrack.yaml",classes=list(CLASSES),
                device=0 if gpu else "cpu",imgsz=size,conf=conf,verbose=False,save=False)[0]
            boxes = result.boxes
            if boxes is not None and boxes.id is not None:
                for box,tid,cls,score in zip(boxes.xyxy.tolist(),boxes.id.tolist(),boxes.cls.tolist(),boxes.conf.tolist()):
                    tid=int(tid)
                    label=CLASSES[int(cls)]
                    tracks[tid].append((frame,label,score,box))
                    draw(im,box,f"{label} #{tid} {score:.2f}")
            cv2.putText(im,f"FRAME {frame}",(10,im.shape[0]-14),0,.65,(255,255,255),2,cv2.LINE_AA)
            writers[1].send(im.tobytes())
            count=frame
            if frame==1 or frame%5==0:
                progress(frame,max(frame,min(total,limit) if total>0 else limit))
    finally:
        cap.release()
        for writer in writers:
            writer.close()
    if not count:
        raise ValueError("The video contains no readable frames.")
    for name in ("original","tracked"):
        check=cv2.VideoCapture(str(folder/(name+".mp4")))
        valid=check.isOpened() and int(check.get(cv2.CAP_PROP_FRAME_COUNT))==count
        check.release()
        if not valid:
            raise RuntimeError("Video output is incomplete. Check free disk space and H.264 support.")
    rows=[]
    for tid,obs in sorted(tracks.items()):
        label=Counter(x[1] for x in obs).most_common(1)[0][0]
        best=max((x for x in obs if x[1]==label),key=lambda x:x[2])
        rows.append(dict(track=tid,label=label,first=obs[0][0],last=obs[-1][0],observations=len(obs),
                         review=best[0],confidence=round(best[2],4),box=best[3]))
    import json
    digest=hashlib.sha256(source.read_bytes()+json.dumps(rows,sort_keys=True).encode()).hexdigest()[:20]
    return dict(rows=rows,n=count,fps=fps,device=torch.cuda.get_device_name(0) if gpu else "CPU",
                model=model_path.name,bank="sv-local-"+digest,short=total>count+1 and count<limit,
                size=size,conf=conf)


def evidence(folder,row):
    cap=cv2.VideoCapture(str(folder/"original.mp4"))
    cap.set(cv2.CAP_PROP_POS_FRAMES,row["review"]-1)
    ok, im=cap.read()
    cap.release()
    if not ok:
        raise ValueError("Review frame unavailable. Run analysis again.")
    draw(im,row["box"],f'{row["label"]} #{row["track"]} {row["confidence"]:.2f}',True)
    return cv2.imencode(".jpg",im)[1].tobytes()
