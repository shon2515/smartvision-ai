"""SmartVision • local review of saved predictions and retrieval experiments."""
from pathlib import Path
import json
import os
import re
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "evidence"
TEAL, BLUE, GOLD = "#078878", "#4176d3", "#e99b35"
COLORS = {"car": TEAL, "truck": BLUE, "bus": GOLD}
st.set_page_config(page_title="SmartVision | Traffic intelligence", page_icon="🚦", layout="wide")
st.markdown("""
<style>
.stApp .block-container{max-width:1340px;padding:2.8rem 3.5% 3rem}
header[data-testid=stHeader]{background:transparent;height:2rem}
.hero{margin-bottom:14px;background:linear-gradient(110deg,#0c203a,#103852);border-radius:16px;padding:23px 30px;color:white;display:flex;align-items:center;justify-content:space-between;gap:18px}
.brand{font-size:27px;font-weight:750;letter-spacing:-1px}
.brand span{color:#5ce1c1}
.sub{font-size:14px;color:#ccdae7;margin-top:4px}
.tag{color:#8cebd8;border:1px solid #427584;border-radius:30px;padding:7px 14px;font-size:12px;font-weight:600}
[data-testid=stVerticalBlockBorderWrapper], [data-testid=stVerticalBlock][style*="border: 1px"]{background:white}
[data-testid=stMetric]{background:white;border:1px solid #dfe7ef;padding:13px 18px;border-radius:13px}
[data-testid=stMetricValue]{font-weight:700;letter-spacing:-1px}
[data-testid=stMetricLabel] p{color:#52687c;font-weight:600}
@media(max-width:680px){.tag{display:none}.hero{padding:16px}.stApp .block-container{padding-top:3rem}}
</style>
<div class="hero"><div><div class="brand"><span>◈</span> SmartVision <span>AI</span></div>
<div class="sub">Traffic intelligence &nbsp; / &nbsp; Vehicle tracking and search evaluation</div></div>
<div class="tag">● &nbsp; VisDrone &nbsp; · &nbsp; Saved predictions</div></div>
""", unsafe_allow_html=True)


@st.cache_data
def load():
    df = pd.read_json(DATA / "track_events.jsonl", lines=True)
    if len(df) != 430 or not df.document_id.is_unique:
        raise ValueError("Expected 430 unique track records.")
    return df


def chart(fig, height=265, **extra):
    fig.update_layout(height=height, margin=dict(l=115 if fig.data[0].type=="bar" and fig.data[0].orientation=="h" else 32, r=15, t=10, b=5),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#415770", size=13), **extra)
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False, "scrollZoom": False})


def metrics(values):
    for col, (label, value) in zip(st.columns(len(values)), values):
        col.metric(label, value)


def export(df, name):
    st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8-sig"),
                       name + ".csv", "text/csv", icon=":material/download:")


def review(row):
    st.markdown(f"#### Track {row.track} · {row.label.title()}")
    st.caption(row.sequence)
    metrics([("First frame", row['first']), ("Last frame", row['last']),
             ("Observations", row.observations), ("Review frame", row.review_frame)])
    st.code(row.document_id, language=None)
    directory = Path(os.environ.get("VISDRONE_SEQUENCES", ROOT / "data/raw/VisDrone2019-MOT-val/sequences"))
    folder = directory / row.sequence
    frame = next((p for p in folder.glob("*.jpg") if p.stem.isdigit()
                  and int(p.stem) == row.review_frame), None)
    if frame:
        st.image(str(frame), caption=f"Original frame {row.review_frame} · no overlays")
    else:
        st.caption("Frame image unavailable. Set VISDRONE_SEQUENCES locally to display source frames.")


df = load()
clips = sorted(df.sequence.unique())
page = st.segmented_control("Workspace", ["Overview", "Track explorer", "Retrieval benchmark"],
                            default="Overview", label_visibility="collapsed", selection_mode="single")
if not page or page == "Overview":
    st.subheader("Vehicle activity")
    a, b, c = st.columns([1.3, 1, 1])
    clip = a.selectbox("Video clip", ["All indexed clips", *clips])
    label = b.selectbox("Vehicle class", ["All classes", *COLORS], format_func=str.title)
    minimum = c.number_input("Minimum observations", 5, int(df.observations.max()), 5)
    view = df[df.observations >= minimum]
    if clip in clips:
        view = view[view.sequence == clip]
    if label in COLORS:
        view = view[view.label == label]
    metrics([("Indexed tracks", len(view)), ("Clips with matches", view.sequence.nunique()),
             ("Observations", f"{view.observations.sum():,}"),
             ("Median frames per track", f"{view.observations.median():g}" if len(view) else "—")])
    if view.empty:
        st.info("No tracks match these filters. Lower the minimum or select another class.")
        st.stop()
    left, right = st.columns([1.65, 1])
    with left.container(border=True):
        st.markdown("#### Tracks by clip")
        groups = view.groupby("sequence").size().sort_values()
        names = [x[3:10].lstrip("0") + " · " + x[11:16] for x in groups.index]
        fig = go.Figure(go.Bar(x=groups.values, y=names, orientation="h", text=groups.values,
            textposition="outside", marker_color=[TEAL if n==groups.max() else "#729cdf" for n in groups],
            customdata=groups.index, hovertemplate="%{customdata}<br>%{x} tracks<extra></extra>"))
        fig.update_xaxes(range=[0, groups.max()*1.2], gridcolor="#e3ebf3", title="Retained tracks")
        fig.update_yaxes(type="category",automargin=True)
        chart(fig, bargap=.38)
    with right.container(border=True):
        st.markdown("#### Vehicle mix")
        counts = view.label.value_counts()
        fig = go.Figure(go.Pie(labels=counts.index.str.title(), values=counts.values, hole=.74,
            marker_colors=[COLORS[x] for x in counts.index], textinfo="none",
            hovertemplate="%{label} · %{value} (%{percent})<extra></extra>"))
        chart(fig, legend=dict(orientation="h", x=.5, xanchor="center", y=-.05),
              annotations=[dict(text=f"<b>{len(view)}</b><br>tracks", x=.5, y=.5, font_size=22, showarrow=False)])
    st.caption("Six of seven clips contain retained tracks. Each track has at least five observations. Tracks may represent the same vehicle.")
    with st.expander("Filtered records and CSV export"):
        st.dataframe(view.drop(columns="text"), hide_index=True)
        export(view, "filtered_tracks")
    with st.expander("Watch the data walkthroughs"):
        for col, name in zip(st.columns(2), ["timeline", "wording"]):
            col.video(str(ROOT / "assets" / (name + ".mp4")))
elif page == "Track explorer":
    st.subheader("Find a review frame")
    a,b = st.columns([1,2])
    clip = a.selectbox("Video clip", clips)
    query = b.text_input("Track ID, class or command", placeholder="Show track 209")
    st.caption("Try 209, Show track 209, trucks, or longest. Leave blank to browse the selected clip. Search uses fixed rules.")
    subset = df[df.sequence == clip].sort_values(["first","track"])
    hits = subset
    q = query.strip().lower().rstrip("?.")
    match = re.fullmatch(r"(?:(?:show )?(?:track|id)\s*#?\s*)?(\d{1,10})", q)
    if match:
        hits = subset[subset.track == int(match[1])]
    elif q.rstrip("s") in COLORS:
        hits = subset[subset.label == q.rstrip("s")]
    elif q == "longest":
        hits = subset[subset.observations == subset.observations.max()]
    elif q:
        st.warning("Unsupported command. Use a track number, car, truck, bus or longest.")
        st.stop()
    if hits.empty:
        st.info("No retained record matches this request in the selected clip.")
        st.stop()
    ids = hits.track.tolist()
    selected = st.selectbox(f"Matching tracks ({len(ids)})", ids, index=ids.index(209) if 209 in ids else 0)
    row = hits[hits.track == selected].iloc[0]
    review(row)
    with st.container(border=True):
        st.markdown("#### Track spans in this clip")
        fig = go.Figure()
        for active in [False, True]:
            xs,ys,tip=[],[],[]
            for i,r in enumerate(subset.itertuples()):
                if (r.track == selected) != active:
                    continue
                xs.extend([r.first,r.last,None])
                ys.extend([i,i,None])
                tip.extend([f"Track {r.track} · {r.label} · frames {r.first}–{r.last}"]*3)
            fig.add_scatter(x=xs,y=ys,text=tip,mode="lines",line_color=TEAL if active else "#a9c0de",
                            line_width=5 if active else 2, hovertemplate="%{text}<extra></extra>")
        fig.add_vline(x=int(row.review_frame),line_color=GOLD,line_dash="dot")
        fig.update_yaxes(visible=False,autorange="reversed")
        fig.update_xaxes(title="Frame number",gridcolor="#e3ebf3")
        chart(fig,330,showlegend=False)
        st.caption("Teal highlights the selected track. The orange marker indicates the review frame. Spans can contain gaps.")
    export(hits, "matching_tracks")
else:
    st.subheader("Retrieval benchmark")
    st.caption("Saved experiments • No live model calls. A hit means a relevant source appeared in the first five results.")
    counts = pd.read_csv(DATA/"source_counts.csv")
    fig = go.Figure()
    for key,color in [("structured",BLUE),("paraphrase",TEAL)]:
        fig.add_bar(name=key.title(), x=counts.method,y=counts[key],marker_color=color,
                    text=[f"{x}/18" for x in counts[key]],textposition="outside")
    fig.update_yaxes(range=[0,21],gridcolor="#e3ebf3")
    st.markdown("#### Same 18 requests, different wording")
    chart(fig,310,legend=dict(orientation="h",y=1.16))
    st.info("The strict parser missed all 18 paraphrases. Hindsight found the same 12 requests in both formats. No method covered both requested clips in any of the three multi-clip tests.")
    st.markdown("#### Development run · 40 questions")
    st.caption("Hybrid here refers to V1. Coverage and recall use 36 answerable queries. Reject measures empty results on four controls.")
    scores = pd.read_csv(DATA/"metrics.csv")
    st.dataframe(scores.round(3),hide_index=True)
    runs = pd.read_csv(DATA/"results.csv").fillna({"retrieved":""})
    gold = {c["question"]:set(c["gold"]) for c in json.loads((DATA/"questions.json").read_text())}
    group = st.selectbox("Question group",runs.group.unique())
    q = st.selectbox("Inspect a saved question",runs[runs.group==group].question.unique())
    for col,(_,r) in zip(st.columns(3), runs[runs.question==q].sort_values("method").iterrows()):
        with col.container(border=True):
            st.markdown("**"+r.method+"**")
            st.caption(f"{r.ms:,.2f} ms")
            for key in filter(None,r.retrieved.split(";")):
                st.text(("✓ " if key in gold[q] else "· ")+key)
            if not r.retrieved:
                st.write("Empty result")
    st.caption("✓ indicates a reference record. Negative controls have no reference records.")
    export(runs, "development_rankings")
