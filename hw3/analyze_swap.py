"""Experiment 2 tables: success with LLM+P's own planner and goal form, per example set, paired by task."""
import collections, csv, json, os, re
from math import comb
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)


def load(d):
    out = {}
    for i in os.listdir(d):
        p = os.path.join(d, i, "result.json")
        if os.path.exists(p):
            r = json.load(open(p)); t = open(os.path.join(d, i, "problem.pddl")).read().lower(); g = t[t.find("(:goal"):]
            out[i] = dict(own=r["status"] == "success" and r["planner"] != "blind", final=r["status"],
                          quant=bool(re.search(r"\((exists|or)\b", g)))
    return out


def baseline():
    """All answers obtained with the original example. first=True marks the first answer to each task."""
    types = {t["id"]: t["task_type"] for t in csv.DictReader(open(ROOT + "/valid_unseen_134.csv", encoding="utf-8-sig"))}
    out = []
    # round 1 is part of results_llmp_all134; hw3/results/original holds the tasks collected later
    for src, first in (("results_llmp_all134", True), ("hw3/results/original", True), ("results_llmp_round2", False), ("results_llmp_round3", False)):
        for i, r in sorted(load(f"{ROOT}/{src}").items(), key=lambda x: int(x[0])):
            out.append(dict(source=src, id=i, task_type=types[i], first=first, **r))
    return out


def mcnemar(b, c):
    n = b + c
    return 1.0 if not n else min(1.0, 2 * sum(comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n)


if __name__ == "__main__":
    tasks = list(csv.DictReader(open(ROOT + "/valid_unseen_134.csv", encoding="utf-8-sig")))
    base = {**load(ROOT + "/results_llmp_all134"), **load(HERE + "/results/original")}
    sets = {s: load(f"{HERE}/results/{s}") for s in "ABC" if os.path.isdir(f"{HERE}/results/{s}")}
    rows = []
    for tt in ("clean", "cool", "heat"):
        ids = [t["id"] for t in tasks if t["task_type"].split("_")[1] == tt]
        for s, res in [("original", base), *sets.items()]:
            if not all(i in res for i in ids):
                print(f"INCOMPLETE, skipped: {tt} set {s}: {sum(i in res for i in ids)}/{len(ids)}"); continue
            up = sum(res[i]["own"] and not base[i]["own"] for i in ids); down = sum(base[i]["own"] and not res[i]["own"] for i in ids)
            rows.append(dict(task_type=tt, example_set=s, n=len(ids), own_success=sum(res[i]["own"] for i in ids),
                             quantified=sum(res[i]["quant"] for i in ids),
                             mismatch=sum(res[i]["quant"] == res[i]["own"] for i in ids),
                             final_success=sum(res[i]["final"] == "success" for i in ids),
                             gained=up, lost=down, p_mcnemar=f"{mcnemar(up, down):.2g}"))
    with open(HERE + "/results/swap_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
    for r in rows: print(*r.values(), sep="\t")
