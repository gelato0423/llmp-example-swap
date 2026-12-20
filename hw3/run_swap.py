"""Run LLM+P with a chosen example set. Answers are cached; rerun the same command to resume.
  python run_swap.py --set A --types clean
"""
import argparse, csv, os, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "delta_kit"))
import run, codex_llm, alfred_scene as A


def job(t, a):
    A.EXAMPLES = a.examples
    for k in range(3):
        try:
            return run.run_task(t, a)
        except codex_llm.LLMError as e:
            if k == 2 or "limit" in str(e).lower():
                raise
            time.sleep(30)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True, help="A, B, C, or original")
    ap.add_argument("--types", default="clean,cool,heat")
    ap.add_argument("--ids"); ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--no-llm", action="store_true")
    a = ap.parse_args()
    a.method, a.goal, a.model, a.effort = "llmp", "template", codex_llm.MODEL, codex_llm.EFFORT
    a.examples = A.EXAMPLES if a.set == "original" else os.path.join(HERE, "examples", a.set)
    a.out = os.path.join(HERE, "results", a.set); os.makedirs(a.out, exist_ok=True)
    tasks = [t for t in csv.DictReader(open(os.path.join(ROOT, "valid_unseen_134.csv"), encoding="utf-8-sig"))
             if t["task_type"].split("_")[1] in a.types.split(",") and (not a.ids or t["id"] in a.ids.split(","))]
    res, stop = {}, None
    with ProcessPoolExecutor(a.workers) as ex:
        futs = {ex.submit(job, t, a): t for t in tasks}
        for f in as_completed(futs):
            if f.cancelled():
                continue
            t = futs[f]
            try:
                r = res[t["id"]] = f.result()
                print(f"[{len(res)}/{len(tasks)}] {t['id']:>3} {t['task_type']} own={run.own(r)} final={r['status']}", flush=True)
            except codex_llm.LLMError as e:
                stop = stop or e
                for g in futs:
                    g.cancel()
    run.report(tasks, res, a)
    if stop:
        sys.exit(f"STOPPED: {stop}")
