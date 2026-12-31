"""Inspect a track or verify the saved retrieval run using only Python."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean

DATA = Path(__file__).resolve().parent / "evidence"


def read_csv(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def audit(records):
    cases = json.loads((DATA / "questions.json").read_text(encoding="utf-8"))
    gold = {c["question"]: set(c["gold"]) for c in cases}
    runs = read_csv("results.csv")
    assert len(records) == 430 and len(gold) == 40 and len(runs) == 120
    assert all(ids <= records.keys() for ids in gold.values())
    assert len({(r["method"], r["question"]) for r in runs}) == 120
    for expected in read_csv("metrics.csv"):
        method = expected["method"]
        scores, controls = [], []
        for row in runs:
            if row["method"] != method:
                continue
            ids = row["retrieved"].split(";") if row["retrieved"] else []
            assert len(set(ids)) == len(ids) <= 5 and set(ids) <= records.keys()
            target = gold[row["question"]]
            if not target:
                controls.append(int(not ids))
                continue
            ranks = [i for i, key in enumerate(ids, 1) if key in target]
            scores.append((len(ranks)/5, len(ranks)/len(target),
                           1/ranks[0] if ranks else 0, int(bool(ranks))))
        assert len(scores) == 36 and len(controls) == 4
        for key, values in zip(["P@5", "R@5", "MRR@5", "Coverage", "Reject"],
                               [*zip(*scores), controls]):
            assert abs(mean(values) - float(expected[key])) < 1e-7, (method, key)
        print(f"{method:12} {sum(s[-1] for s in scores)}/36 hits   {sum(controls)}/4 empty controls")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clip", default="uav0000117_02622_v")
    parser.add_argument("--track", type=int, default=209)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    docs = [json.loads(line) for line in (DATA / "track_events.jsonl").read_text().splitlines()]
    records = {d["document_id"]: d for d in docs}
    assert len(records) == len(docs)
    if args.audit:
        if not __debug__:
            parser.error("Run without -O to enable audit checks.")
        audit(records)
    else:
        key = f"{args.clip}-track-{args.track}"
        if key not in records:
            raise SystemExit("No retained track for this clip and ID.")
        print(key)
        print(records[key]["text"])
