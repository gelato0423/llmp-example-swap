"""批次評估 valid_unseen 134 題。

用法：
  # 用標準答案 problem（上限）
  python run_batch.py --out results_oracle
  # 用 LLM 寫的 problem：資料夾裡放 <id>.pddl（例如 19.pddl）
  python run_batch.py --problems llm_problems/ --out results_llm
  # 只跑某幾題
  python run_batch.py --out results_oracle --ids 1,19,43
  # 換規劃器（預設 seq-opt-lmcut；bundled = ALFWorld 內附的精簡版）
  python run_batch.py --out results_oracle --planner lama-first

輸出（--out 資料夾）：
  <id>/task.nl         場景描述（給 LLM 的）
  <id>/problem.pddl    這次用的 problem
  <id>/result.json     完整結果（計畫、每步指令與觀察）
  <id>/transcript.txt  人看的執行紀錄
  results.csv          每題一列
  summary.txt          各題型成功率、錯誤類型統計
每題在獨立子行程中執行（有逾時保護）。
"""
import sys
ARGS = list(sys.argv)

import argparse
import collections
import csv
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV = os.path.join(HERE, "..", "valid_unseen_134.csv")


def load_tasks(csv_path):
    with open(csv_path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def run_one(task, domain_f, problems_dir, out, planner):
    """在子行程裡跑：產生 problem（或讀 LLM 的）→ 評估 → 寫檔。"""
    from alfworld_utils import read_scene, scene_to_nl, oracle_problem
    from evaluate import evaluate, message, transcript

    d = os.path.join(out, task["id"])
    os.makedirs(d, exist_ok=True)
    game = os.path.join(task["path"], "game.tw-pddl")
    scene = read_scene(game)
    open(os.path.join(d, "task.nl"), "w").write(scene_to_nl(scene) + "\n")

    if problems_dir:
        pf = os.path.join(problems_dir, f"{task['id']}.pddl")
        if not os.path.exists(pf):
            res = dict(status="missing_problem", plan=[], log=[], plan_len=0, steps=0,
                       fail_step=None, error=f"找不到 {pf}", task="")
            json.dump(res, open(os.path.join(d, "result.json"), "w"), ensure_ascii=False, indent=1)
            return
        problem = open(pf).read()
    else:
        problem = oracle_problem(scene, f"task-{task['id']}") + "\n"
    open(os.path.join(d, "problem.pddl"), "w").write(problem)

    res = evaluate(open(domain_f).read(), problem, task["path"], planner)
    json.dump(res, open(os.path.join(d, "result.json"), "w"), ensure_ascii=False, indent=1)

    header = f"題目 {task['id']}（{task['task_type']}）：{task['task']}"
    open(os.path.join(d, "transcript.txt"), "w").write(transcript(res, header))


def spawn(task, a):
    """用子行程跑一題，回傳結果 dict。"""
    cmd = [sys.executable, os.path.abspath(__file__), "--one", task["id"],
           "--csv", a.csv, "--domain", a.domain, "--out", a.out, "--planner", a.planner]
    if a.problems:
        cmd += ["--problems", a.problems]
    rf = os.path.join(a.out, task["id"], "result.json")
    if os.path.exists(rf):
        os.remove(rf)
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=a.timeout, cwd=HERE)
        err = p.stderr.strip().splitlines()[-1] if p.returncode and p.stderr.strip() else None
    except subprocess.TimeoutExpired:
        err = f"逾時（{a.timeout} 秒）"
    if os.path.exists(rf):
        return json.load(open(rf))
    return dict(status="crash", plan_len=0, steps=0, fail_step=None, error=err)


def summarize(tasks, results, out):
    statuses = sorted({r["status"] for r in results.values()})
    by_type = collections.defaultdict(list)
    for t in tasks:
        by_type[t["task_type"]].append(results[t["id"]]["status"])
    rows = []
    for tt, sts in sorted(by_type.items()) + [("全部", [s for v in by_type.values() for s in v])]:
        ok = sts.count("success")
        rows.append(f"{tt:34s} {ok:3d}/{len(sts):<3d} {100 * ok / len(sts):5.1f}%   " +
                    "  ".join(f"{s}={sts.count(s)}" for s in statuses if sts.count(s)))
    text = "\n".join(rows)
    open(os.path.join(out, "summary.txt"), "w").write(text + "\n")
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=DEFAULT_CSV)
    ap.add_argument("--domain", default=os.path.join(HERE, "domain.pddl"))
    ap.add_argument("--problems", default=None, help="LLM problem 資料夾（<id>.pddl）；不給就用標準答案")
    ap.add_argument("--out", required=True)
    ap.add_argument("--ids", default=None, help="只跑這些題號，逗號分隔")
    ap.add_argument("--planner", default="seq-opt-lmcut",
                    help="Fast Downward alias（預設 seq-opt-lmcut），或 bundled = ALFWorld 內附的精簡版")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--one", default=None, help=argparse.SUPPRESS)
    a = ap.parse_args(ARGS[1:])
    a.csv, a.domain, a.out = map(os.path.abspath, (a.csv, a.domain, a.out))
    if a.problems:
        a.problems = os.path.abspath(a.problems)

    tasks = load_tasks(a.csv)
    if a.one:
        run_one(next(t for t in tasks if t["id"] == a.one), a.domain, a.problems, a.out, a.planner)
        return
    if a.ids:
        keep = set(a.ids.split(","))
        tasks = [t for t in tasks if t["id"] in keep]
    os.makedirs(a.out, exist_ok=True)

    results = {}
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {t["id"]: ex.submit(spawn, t, a) for t in tasks}
        for t in tasks:
            r = results[t["id"]] = futs[t["id"]].result()
            extra = f" 第{r['fail_step']}步" if r.get("fail_step") else ""
            extra += f" {r['error']}" if r.get("error") else ""
            print(f"[{t['id']:>3}] {t['task_type']:32s} {r['status']}{extra}", flush=True)

    with open(os.path.join(a.out, "results.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "task_type", "task", "status", "plan_len", "steps", "fail_step", "error"])
        for t in tasks:
            r = results[t["id"]]
            w.writerow([t["id"], t["task_type"], t["task"], r["status"], r.get("plan_len"),
                        r.get("steps"), r.get("fail_step"), r.get("error") or ""])
    print("\n" + summarize(tasks, results, a.out))


if __name__ == "__main__":
    main()
