"""Run with python -m streamlit run app.py."""
from tempfile import TemporaryDirectory
from pathlib import Path
import pandas as pd
import streamlit as st
import vision
from assistant import store,describe
from hybrid import route
from report import report

st.set_page_config(page_title="SmartVision | Video Studio",layout="wide",initial_sidebar_state="collapsed")
state=st.session_state
st.markdown("""
<style>
.stApp .block-container{max-width:1320px;padding-top:3.2rem}
.hero{background:linear-gradient(110deg,#0b213d,#104b59);padding:25px 32px;border-radius:17px;color:white}
.hero small{color:#86e3cf;letter-spacing:2px;font-weight:700}
.hero h1{color:white;padding:7px 0;font-size:32px}
.hero div{font-size:15px;color:#d6e7f2}
[data-testid="stMetric"]{background:white;border-radius:12px;padding:12px 18px;border:1px solid #dfebef}
[data-testid="stMetricValue"]{font-weight:700}
</style>
<section class="hero"><small>SMARTVISION AI &nbsp; / &nbsp; V3 CLOUD</small>
<h1>Vehicle intelligence studio</h1><div>Track vehicles, ask about the clip and export the evidence.</div></section>
""",unsafe_allow_html=True)
import hashlib, urllib.request, tempfile
@st.cache_resource
def get_detector():
    folder=Path(tempfile.mkdtemp(prefix="sv-model-"))
    dest=folder/"yolo11s.pt"
    with urllib.request.urlopen("https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11s.pt",timeout=60) as r:
        data=r.read(25000000)
    if hashlib.sha256(data).hexdigest()!="85a76fe86dd8afe384648546b56a7a78580c7cb7b404fc595f97969322d502d5":
        raise ValueError("Unexpected model checksum")
    dest.write_bytes(data)
    return dest
path=None
with st.sidebar:
    st.subheader("Runtime")
    st.write("YOLO11s + ByteTrack")
    st.caption("CPU inference · SQLite search. Qwen3 and Hindsight are available only in Local Pro.")
    st.page_link("pages/1_Research_dashboard.py",label="Saved research results")
with st.container(border=True):
    left,right=st.columns([1.3,1])
    file=left.file_uploader("Choose a video",type=["mp4","mov","avi","mkv"],max_upload_size=30,key="input"+str(state.get("epoch",0)))
    left.caption("Up to 30 MB · first 5–15 seconds (max 450 frames) · silent H.264 previews · frame numbers start at 1")
    c,d=right.columns(2)
    device=c.selectbox("Device",["CPU"])
    size=d.selectbox("Detector size",[640,416])
    seconds=c.number_input("Seconds to process",5,15,6)
    conf=d.slider("Confidence",.1,.9,.30,.05)
    a,b,c=st.columns([1,1,2])
    run=a.button("Analyze video",type="primary",icon=":material/play_arrow:",disabled=file is None,width="stretch")
    clear=b.button("Clear session",icon=":material/delete:",width="stretch")
    c.page_link("pages/1_Research_dashboard.py",label="Browse saved research",icon=":material/analytics:")
st.caption("This demo processes uploads on the server. Use non-sensitive footage only. Clear session removes the current analysis files.")
if clear:
    if "work" in state:
        state.work.cleanup()
    epoch=state.get("epoch",0)+1
    state.clear()
    state.epoch=epoch
    st.rerun()
if run:
    temp=TemporaryDirectory(prefix="smartvision-")
    folder=Path(temp.name)
    bar=st.progress(0,"Preparing detector…")
    try:
        path=get_detector()
        (folder/"input.mp4").write_bytes(file.getbuffer())
        result=vision.analyze(folder,path,device,size,conf,seconds,
            lambda i,n:bar.progress(i/n,f"Tracking vehicles · frame {i} / {n}"))
    except Exception as exc:
        temp.cleanup()
        st.error(f"Analysis failed. {exc}")
        st.stop()
    finally:
        bar.empty()
    if "work" in state:
        state.work.cleanup()
    state.work=temp
    state.result=result
    state.filename=file.name
    state.chat=[]
    state.pop("focus_id",None)
if "result" not in state:
    st.markdown("#### Review workflow")
    for col,title,desc in zip(st.columns(3),["01   Detect & track","02   Ask & inspect","03   Export"],
        ["Compare the original and annotated videos side by side.","Search for a track or class and inspect its strongest detection.",
         "Download a PDF with a marked frame, track register, CSV and annotated MP4."]):
        with col.container(border=True):
            st.markdown("**"+title+"**")
            st.caption(desc)
    st.stop()
a=state.result
folder=Path(state.work.name)
st.text(f"Last completed analysis  /  {state.filename}  ·  {a['device']}  ·  {a['model']}  ·  {a['size']} px  ·  confidence {a['conf']:.2f}")
if a["short"]:
    st.warning("Decoding ended early. Results cover only the readable frames.")
min_seen=st.number_input("Minimum observations for search and reports",1,120,5)
rows=[r for r in a["rows"] if r["observations"]>=min_seen]
lookup={r["track"]:r for r in rows}
if state.get("threshold")!=min_seen:
    state.chat=[]
    state.threshold=min_seen
    state.pop("focus_id",None)
for col,(label,value) in zip(st.columns(4),[("Frames",a["n"]),("Duration",f'{a["n"]/a["fps"]:.1f} s'),
    ("All track IDs",len(a["rows"])),("Retained tracks",len(rows))]):
    col.metric(label,value)
st.caption("The overlay includes short tracks. Counts are predicted IDs and may include repeat sightings of one vehicle.")
before,chat,export=st.tabs(["Before & after","Ask & inspect","Reports & files"],key="review_tabs",on_change="rerun")
with before:
    for col,name,title in zip(st.columns(2),["original","tracked"],["Original segment","Tracking overlay"]):
        col.markdown("**"+title+"**")
        col.video(str(folder/(name+".mp4")))
    if rows:
        st.dataframe(pd.DataFrame(rows).drop(columns="box"),hide_index=True)
    else:
        st.info("No retained tracks. Reduce the observation threshold or try a different clip.")
focus=image=None
with chat:
    if rows:
        left,right=st.columns([1,1.18])
        with left:
            st.markdown("#### Vehicle search assistant")
            mode,ai,memory="Hybrid AI",False,False
            st.caption("SQLite search · Counts describe track IDs. Try the shortcuts below.")
            with st.form("ask",clear_on_submit=True):
                q=st.text_input("Ask about this segment",placeholder="Find observations related to trucks.",max_chars=300)
                ask=st.form_submit_button("Ask",type="primary")
            shortcuts=st.columns(3)
            for col,title,example in zip(shortcuts,["Count cars","Longest","Find trucks"],
                    ["Count cars","Which vehicle was visible for the longest time?","Find observations related to trucks."]):
                if col.button(title,width="stretch"):
                    ask,q=True,example
            if ask and q.strip():
                import time
                start=time.perf_counter()
                try:
                    with st.spinner("Checking track records…"):
                        engine,text,hits,verified=route(q,rows,a["bank"],mode,ai,memory)
                except Exception as exc:
                    engine,text,hits,verified=mode,f"Service error. {exc}",[],[]
                ids=[r["track"] for r in hits]
                state.chat.append(dict(question=q,engine=engine,answer=text,ids=ids,memory=verified,
                    elapsed_ms=round((time.perf_counter()-start)*1000,1)))
                if ids:
                    state.focus_id=ids[0]
            if state.chat:
                last=state.chat[-1]
                with st.container(border=True):
                    st.caption(last["engine"]+"  ·  "+str(last["elapsed_ms"])+" ms")
                    st.text(last["question"])
                    st.write(last["answer"])
                    if last["ids"]:
                        st.caption("Matched IDs · "+", ".join(map(str,last["ids"][:25]))+(" …" if len(last["ids"])>25 else ""))
                    if last["memory"]:
                        st.caption("Linked Hindsight IDs · "+", ".join(map(str,last["memory"])))
                with st.expander("Question history"):
                    st.dataframe(pd.DataFrame(state.chat[::-1]),hide_index=True)
                    import json
                    st.download_button("Download query log",json.dumps(state.chat,indent=2),"queries.json","application/json",on_click="ignore")
        with right:
            matches=state.chat[-1]["ids"] if state.chat else list(lookup)
            if state.chat and st.button("Browse all tracks"):
                state.browse_all=True
            if ask:
                state.browse_all=False
            if state.get("browse_all",False):
                matches=list(lookup)
                st.caption("Manual review · selection is independent of the last answer.")
            if matches:
                if state.get("focus_id") not in matches:
                    state.focus_id=matches[0]
                tid=st.selectbox("Inspect a retained track",matches,key="focus_id",
                    format_func=lambda i:f"Track {i} · {lookup[i]['label']} · frame {lookup[i]['review']}")
                focus=lookup[tid]
                image=vision.evidence(folder,focus)
                st.image(image,caption=describe(focus),width="stretch")
                st.caption("Yellow box · highest-confidence detection of the majority class.")
            else:
                st.info("No track selected. No evidence image will be attached to the PDF.")
    else:
        st.info("At least one retained track is required for search.")
with export:
    st.markdown("#### Download analysis")
    st.caption(f"PDF and CSV include {len(rows)} retained tracks. "+(f"PDF evidence shows track {focus['track']}." if focus else "No selected evidence frame."))
    csv=pd.DataFrame([{**{k:v for k,v in r.items() if k!='box'},**dict(zip(['x1','y1','x2','y2'],r['box']))} for r in rows],
                     columns="track label first last observations review confidence x1 y1 x2 y2".split())
    for col,(name,data,mime) in zip(st.columns(3),[
        ("report.pdf",report(a,rows,focus,image,min_seen),"application/pdf"),
        ("tracks.csv",csv.to_csv(index=False).encode("utf-8-sig"),"text/csv"),
        ("tracked.mp4",(folder/"tracked.mp4").read_bytes(),"video/mp4")]):
        col.download_button(name,data,name,mime,width="stretch",on_click="ignore")
    if image:
        st.download_button("Evidence JPG",image,f"track-{focus['track']}-frame-{focus['review']}.jpg","image/jpeg",on_click="ignore")
