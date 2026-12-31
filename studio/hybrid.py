"""One-clip routing. All answers are computed from the retained rows."""
import re
import sqlite3
from contextlib import closing
from collections import Counter
import assistant as svc

ALIASES = {"car":r"cars?|automobiles?", "bus":r"bus(?:es)?",
           "truck":r"trucks?|lorr(?:y|ies)", "motorcycle":r"motorcycles?|motorbikes?"}
BLOCK = re.compile(r"\b(speed|fast\w*|slow\w*|velocity|mph|kmh|km|driver\w*|driving|licen[cs]e|plates?|owner\w*|crash\w*|accident\w*|colli\w*|colou?rs?|cross\w*|yesterday|distance|red|blue|white|black|green|orange|yellow|park\w*|moving|direction|left|right|pedestrians?|people|persons?|brand|make|model|unique|distinct|seconds?|minutes?|before|after|behind|except|excluding|without|not|never|bicycles?|vans?|taxis?)\b")
UNSUPPORTED = "I can check track IDs, classes, counts and observation spans. Try Count cars or Show track 3."


def eligible(rows, label, tid):
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE tracks(id INTEGER PRIMARY KEY, class TEXT)")
        db.executemany("INSERT INTO tracks VALUES(?,?)", [(r["track"],r["label"]) for r in rows])
        ids = {v[0] for v in db.execute(
            "SELECT id FROM tracks WHERE (?='all' OR class=?) AND (? IS NULL OR id=?)",
            (label,label,tid,tid))}
    return [r for r in rows if r["track"] in ids]


def route(question, rows, bank, mode="Hybrid AI", allow_qwen=True, allow_memory=True):
    q=question.lower().strip().rstrip("?.!")
    if mode=="Hindsight only":
        hits=svc.recall(bank,question,rows)
        return "Hindsight only", "Related sources only. Check relevance." if hits else "No linked records.",hits,[r["track"] for r in hits]
    if mode in ("Offline rules","Qwen3 only"):
        text,hits=svc.answer(question,rows,mode=="Qwen3 only")
        return mode,text,hits,[]
    labels=[k for k,v in ALIASES.items() if re.search(r"\b(?:"+v+r")\b",q)]
    numbers=re.findall(r"\d+",q)
    if not q or BLOCK.search(q):
        return "Scope check",UNSUPPORTED,[],[]
    if len(labels)>1 or len(numbers)>1 or re.search(r"\b(and|versus|or|vs)\b",q):
        return "Clarification","Please ask about one vehicle class or track at a time.",[],[]
    label=labels[0] if labels else "all"
    tid=None
    source="SQLite"
    if numbers:
        match=re.fullmatch(r"(?:(?:please )?(?:show|find|describe|inspect|show me|what happened to|tell me about|can you describe|can you provide information about) )?(?:the )?(?:(?:car|truck|bus|motorcycle|vehicle) )?(?:(?:track|track id|number|id) *)?#?(\d{1,9})(?: in (?:this|the) (?:clip|video))?",q)
        if not match:
            return "Clarification","For an exact lookup, use Show track followed by one ID.",[],[]
        tid=int(match[1])
        kind="track"
    elif re.fullmatch(r"(?:how many|count|what is the number of)(?: all)? (?:cars?|trucks?|buses|motorcycles?|vehicles?|tracks?)(?: tracks?)?(?: (?:were|are|have been) (?:there|detected|recorded|visible|tracked|seen))?(?: in (?:this|the) (?:video|clip|segment))?",q):
        kind="count"
    elif re.fullmatch(r"(?:find|show|retrieve|search for|list)(?: me)?(?: all)?(?: observations| records| tracks| information| evidence)?(?: related to| about| of| for)?(?: the)? (?:cars?|trucks?|bus(?:es)?|motorcycles?|vehicles?|tracks?|lorries|automobiles?)(?: in (?:this|the) (?:video|clip|segment))?",q):
        kind="related" if re.search(r"observations|records|related|evidence|information|search",q) else "list"
    elif q in ("summary","summarize this clip","summarize the video","summarize this video"):
        kind="summary"
    elif q in ("first","last","longest"):
        kind=q
    elif re.fullmatch(r"which (?:vehicle|track|car|truck|motorcycle|bus) (?:was visible (?:for )?(?:the )?longest(?: time)?|appeared in the most frames|appeared first|appeared last)",q):
        kind="first" if q.endswith("first") else "last" if q.endswith("last") else "longest"
    elif allow_qwen:
        try:
            kind, model_label, _=svc.parse(question,True)
        except (OSError, RuntimeError, ValueError, KeyError, TypeError):
            return "Qwen3 unavailable","Could not parse this wording. Try Summary, Longest or Count trucks.",[],[]
        if kind not in {"count","list","longest","first","last","summary"} or model_label!=label:
            return "Qwen3 · scope check",UNSUPPORTED,[],[]
        source="Qwen3 → SQLite"
    else:
        return "Offline scope check",UNSUPPORTED,[],[]
    hits=eligible(rows,label,tid)
    scope=label if label!="all" else "vehicle"
    if kind=="count":
        return source,f"{len(hits)} predicted {scope} track{'s' if len(hits)!=1 else ''} in the retained records.",hits,[]
    if not hits:
        return source,"No matching retained track in this clip.",[],[]
    if kind in {"first","last","longest"}:
        field="observations" if kind=="longest" else "first"
        limit=(min if kind=="first" else max)(r[field] for r in hits)
        hits=[r for r in hits if r[field]==limit]
    verified=[]
    if kind=="related" and allow_memory:
        try:
            candidates=svc.recall(bank,question,rows)
            allowed={r["track"] for r in hits}
            verified=list(dict.fromkeys(r["track"] for r in candidates if r["track"] in allowed))
            hits.sort(key=lambda r:verified.index(r["track"]) if r["track"] in verified else len(verified))
            source="Hindsight → SQLite filter" if verified else "SQLite fallback · no eligible memory hit"
        except (OSError,RuntimeError,ValueError,KeyError,TypeError):
            source="SQLite fallback · memory unavailable or not indexed"
    if len(hits)==1:
        text=svc.describe(hits[0])
    else:
        counts=Counter(r["label"] for r in hits)
        text=f"{len(hits)} matching tracks · "+", ".join(f"{k} {v}" for k,v in counts.items())
        if kind in {"first","last","longest"}:
            text+=". Tied results."
    return source,text,hits,verified
