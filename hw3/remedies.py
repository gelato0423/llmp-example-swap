"""Experiment 3: remedies for goals the planner configuration rejects. No LLM calls.
Every distinct baseline LLM+P answer whose goal uses exists/or is planned with:
  original  seq-opt-fdss-1 on the unchanged PDDL
  blind     astar(blind()) on the unchanged PDDL
  lama      lama-first on the unchanged PDDL (satisficing)
  rewrite   seq-opt-fdss-1 after replacing the goal by its first statically valid ground disjunct
Each plan is executed in ALFWorld.
"""
import collections, csv, json, os, re, statistics, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "delta_kit"))
import run, alfred_scene as A
from pddl_state import World, section, dump
from analyze_swap import baseline


def fluents(w):
    """Predicates that some action effect can change."""
    out = set()
    def walk(e):
        if not e: return
        h = e[0]
        if h == "and": [walk(x) for x in e[1:]]
        elif h == "not": walk(e[1])
        elif h in ("when", "forall"): walk(e[2])
        elif h not in ("increase", "decrease", "assign"): out.add(h)
    for _, _, eff in w.actions.values(): walk(eff)
    return out


def ground(f, env, w, fl):
    """Yield lists of fluent literals; each list is one ground disjunct of f. Static atoms are evaluated now."""
    h = f[0]
    if h == "and":
        def rec(xs):
            if not xs: yield []; return
            for a in ground(xs[0], env, w, fl):
                for b in rec(xs[1:]): yield a + b
        # static conjuncts first, so that impossible bindings are cut early
        yield from rec(sorted(f[1:], key=lambda x: x[0] in fl or x[0] in ("and", "or", "exists", "forall")))
    elif h == "or":
        for x in f[1:]: yield from ground(x, env, w, fl)
    elif h == "exists":
        for e in w._bindings(f[1], env): yield from ground(f[2], e, w, fl)
    elif h == "forall":
        yield from ground(["and"] + [x for e in w._bindings(f[1], env) for x in [sub(f[2], e)]], env, w, fl)
    elif h == "not" and f[1][0] in fl: yield [["not", sub(f[1], env)]]
    elif h in fl: yield [sub(f, env)]
    elif w.holds(f, env): yield []


def sub(f, env):
    return env.get(f, f) if isinstance(f, str) else [sub(x, env) for x in f]


def rewrite(domain, problem):
    w = World(domain, problem)
    lits = next(ground(section(w.problem, ":goal")[1], {}, w, fluents(w)), None)
    return None if lits is None else w.sub_problem([":goal", ["and"] + lits])


def one(job):
    src, i, tt, trial = job
    d = os.path.join(ROOT, src, i); dom = open(d + "/domain.pddl").read()
    p = A.for_planner(open(d + "/problem.pddl").read()); q = rewrite(dom, p)
    row = dict(source=src, id=i, task_type=tt)
    for name, alias, prob in (("original", "seq-opt-fdss-1", p), ("blind", "blind", p),
                              ("lama", "lama-first", p), ("rewrite", "seq-opt-fdss-1", q)):
        r = run.execute(run._fd(dom, prob, alias, 200), trial) if prob else dict(status="no_disjunct", plan_len=0, time=0, nodes=0)
        row.update({f"{name}_status": r["status"], f"{name}_len": r["plan_len"],
                    f"{name}_time": round(r["time"], 3), f"{name}_nodes": r["nodes"]})
    return row


if __name__ == "__main__":
    path = {t["id"]: t["path"] for t in csv.DictReader(open(ROOT + "/valid_unseen_134.csv", encoding="utf-8-sig"))}
    out = HERE + "/results/remedies.csv"           # stored rows are kept; delete the file to time everything again
    rows = list(csv.DictReader(open(out))) if os.path.exists(out) else []
    done = {(r["source"], r["id"]) for r in rows}
    todo = [x for x in baseline() if x["quant"] and (x["source"], x["id"]) not in done]
    print(len(rows), "stored,", len(todo), "to run", flush=True)
    with ProcessPoolExecutor(4) as ex:
        new = list(ex.map(one, [(x["source"], x["id"], x["task_type"], path[x["id"]]) for x in todo]))
    rows += [{k: str(v) for k, v in r.items()} for r in new]
    for r in rows:
        for k in r:
            if k.endswith("_time"): r[k] = float(r[k])
            elif k.endswith("_len"): r[k] = int(r[k])
    os.makedirs(HERE + "/results", exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
    for n in ("original", "blind", "lama", "rewrite"):
        ok = [r for r in rows if r[n + "_status"] == "success"]
        both = [r for r in ok if r["blind_status"] == "success"]
        print(f"{n:9s} {len(ok)}/{len(rows)}", dict(collections.Counter(r[n + "_status"] for r in rows)),
              "median s", statistics.median(r[n + "_time"] for r in rows), "max s", max(r[n + "_time"] for r in rows),
              "| longer than optimal:", sum(r[n + "_len"] > r["blind_len"] for r in both),
              "extra steps:", sum(r[n + "_len"] - r["blind_len"] for r in both))
