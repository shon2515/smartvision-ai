"""Only whitelisted operations run against the current clip."""
import json
import re
from urllib.request import Request, urlopen
from urllib.error import HTTPError

BANKS="http://127.0.0.1:8888/v1/default/banks/"
OLLAMA="http://127.0.0.1:11434/api/chat"
LABELS=["car","truck","bus","motorcycle"]
INTENTS=["track","count","longest","first","last","list","summary","unsupported"]
SCHEMA={"type":"object","properties":{"intent":{"type":"string","enum":INTENTS},
    "label":{"type":"string","enum":["all",*LABELS]},"id":{"type":"integer"}},
    "required":["intent","label","id"]}


def api(url,data=None,method="POST"):
    body=json.dumps(data).encode() if data is not None else None
    req=Request(url,body,{"Content-Type":"application/json"},method=method)
    try:
        with urlopen(req,timeout=150) as response:
            return json.loads(response.read() or b"{}")
    except HTTPError as error:
        raise RuntimeError(f"{method} {url} returned HTTP {error.code} ({error.reason})") from error


def describe(r):
    return (f"Track {r['track']} was classified as a {r['label']}. "
            f"It appeared in {r['observations']} frames between frames {r['first']} and {r['last']}. "
            f"Review frame {r['review']}.")


def store(bank,rows,progress):
    url=BANKS+bank
    listing=api(BANKS.rstrip("/"),method="GET")
    known=listing.get("banks",listing.get("items",[])) if isinstance(listing,dict) else listing
    if not any(b.get("bank_id",b.get("id"))==bank for b in known):
        api(url,{"name":bank},"PUT")
    for i,r in enumerate(rows,1):
        item={"document_id":f"track-{r['track']}","content":describe(r)}
        res=api(url+"/memories",{"items":[item],"async":False})
        if res.get("success") is False:
            raise ValueError("Hindsight rejected a record")
        progress(i/len(rows))


def recall(bank,q,rows):
    result=api(BANKS+bank+"/memories/recall",{"query":q,"max_tokens":2048})
    known={f"track-{r['track']}":r for r in rows}
    ids=dict.fromkeys(x.get("document_id") for x in result["results"])
    return [known[i] for i in ids if i in known][:5]


def parse(q,ai):
    s=q.lower().strip().rstrip("?.!")
    if re.search(r"\b(speed|fastest|mph|kmh|driver|driving|plate|plates|owner|crash|color|colour|crossing|crossed|yesterday|distance|red|blue|white|black|green)\b",s):
        return "unsupported","all",0
    if ai:
        system=("Classify one English question about predicted vehicle tracks. Only support track ID lookup, "
                "count or list tracks, first or last by initial appearance, longest by observed frame count, "
                "or summary. Set id to 0 when unused and label to all unless specified. Reject unsupported "
                "properties, time or spatial filters, comparisons, multiple IDs or multi-part questions.")
        data=api(OLLAMA,{"model":"qwen3:4b","stream":False,"think":False,"format":SCHEMA,
            "options":{"temperature":0,"num_predict":128},"messages":[{"role":"system","content":system},
            {"role":"user","content":q}]})
        p=json.loads(data["message"]["content"])
        if p["intent"] not in INTENTS or p["label"] not in ["all",*LABELS]:
            raise ValueError("Invalid model response")
        if p["intent"]=="track" and str(p["id"]) not in re.findall(r"\d+",s):
            return "unsupported","all",0
        return p["intent"],p["label"],p["id"]
    match=re.fullmatch(r"(?:show |describe |what happened to )?(?:track |id |#)(\d{1,9})",s)
    if match:
        return "track","all",int(match[1])
    if s in ("summary","summarize the video","summarize this clip"):
        return "summary","all",0
    if s in ("longest","which track appeared in the most frames","first","last"):
        return s if s in INTENTS else "longest","all",0
    match=re.fullmatch(r"(how many|count|list|show)(?: all)? (cars?|trucks?|motorcycles?|bus(?:es)?|vehicles?|tracks?)(?: tracks?)?(?: were (?:detected|recorded))?",s)
    if match:
        label=next((x for x in LABELS if match[2].startswith(x)),"all")
        return ("count" if match[1] in ("count","how many") else "list"),label,0
    return "unsupported","all",0


def answer(q,rows,ai=False):
    kind,label,tid=parse(q,ai)
    if kind=="unsupported":
        return "This request is outside the supported track data. Try Show track 1, Count cars, Longest or Summary.",[]
    hits=[r for r in rows if label=="all" or r["label"]==label]
    if kind=="track":
        hits=[r for r in hits if r["track"]==tid]
    if not hits:
        return "No matching tracks in this analysis.",[]
    if kind in ("longest","first","last"):
        key="observations" if kind=="longest" else "first"
        v=(min if kind=="first" else max)(r[key] for r in hits)
        hits=[r for r in hits if r[key]==v]
    if kind in ("longest","first","last","track"):
        return describe(hits[0])+(f" {len(hits)} tracks tied." if len(hits)>1 else ""),hits
    breakdown=", ".join(f"{x} {sum(r['label']==x for r in hits)}" for x in LABELS if any(r['label']==x for r in hits))
    noun = "track" if len(hits)==1 else "tracks"
    return f"{len(hits)} predicted {noun} ({breakdown}). IDs may split or merge across frames.",hits
