"""A deliberately messy R&D-style script, used as pipeline test input.

No types, no validation, mixed concerns, hardcoded config - the kind of
thing vibesmith is meant to turn into a solid service.
"""

import csv

THRESHOLD = 0.75
PATH = "data.csv"


def run():
    rows = []
    with open(PATH) as f:
        for r in csv.DictReader(f):
            rows.append(r)

    out = []
    for r in rows:
        score = float(r["score"])
        if score > THRESHOLD:
            out.append({"id": r["id"], "score": score, "label": "high"})
        else:
            out.append({"id": r["id"], "score": score, "label": "low"})

    total = 0
    for o in out:
        total = total + o["score"]
    print("avg", total / len(out))
    return out


if __name__ == "__main__":
    run()
