"""Run python check.py in this folder."""
import sys,json
from pathlib import Path
from unittest.mock import patch
base=Path(__file__).resolve().parent
from hybrid import route
rows=json.loads((base/'urban.json').read_text())['rows']
cases=[
("How many vehicles were detected?",[1,2,3,4,5,6,7],"7 predicted vehicle tracks"),
("Count cars",[1,2,4,5,6,7],"6 predicted car tracks"),
("Count trucks",[3],"1 predicted truck track"),
("Count buses",[],"0 predicted bus tracks"),
("Count motorcycles",[],"0 predicted motorcycle tracks"),
("Which vehicle appeared in the most frames?",[3],"Review frame 142"),
("Find observations related to trucks.",[3],"Review frame 142"),
("Find observations related to cars.",[1,2,4,5,6,7],"6 matching tracks"),
("Show track 145",[],"No matching retained track"),
("What was the average vehicle speed?",[],"I can check track IDs")]
results=[]
with patch("assistant.recall",side_effect=ConnectionRefusedError),patch("assistant.parse",side_effect=AssertionError):
    for q,ids,phrase in cases:
        src,answer,hits,linked=route(q,rows,"offline")
        got=[r['track'] for r in hits]
        passed=got==ids and phrase in answer and not linked
        results.append(dict(question=q,expected=ids,actual=got,phrase=phrase,answer=answer,source=src,passed=passed))
print(sum(r["passed"] for r in results),"of",len(results))
(base/'checks.json').write_text(json.dumps(results,indent=2))
if not all(r['passed'] for r in results):sys.exit(1)
