"""用 GPT-6.2（Codex CLI）跑 DELTA 或 LLM+P，在 ALFWorld 文字版執行並評分。

  python run.py --method delta --ids 21              # 1 題
  python run.py --method delta --ids pilot           # 上週的 30 題
  python run.py --method llmp  --ids pilot           # 對照組
  加 --goal human                                    # 任務句改用人類口語指令

輸出 ../results_<方法>_alfred_<指令>/：每題有 prompt、回答、PDDL、result.json、transcript.txt；
總表是 results.csv、summary.txt。LLM 回答會存檔，中斷後重跑同一行指令會接著做。
"""
import argparse
import ast
import collections
import csv
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, "llmp_kit")
os.environ.setdefault("ALFWORLD_DATA", os.path.join(ROOT, "alfdata"))
sys.path.insert(0, HERE)
sys.path.insert(1, KIT)

import codex_llm
import prompts as P
import alfred_scene as A
from pddl_state import World, dump, parse

MAX_STEPS = 50
# 兩種方法各用自己官方程式的 Fast Downward 設定
#   LLM+P：Cranial-XIX/llm-pddl main.py；DELTA：boschresearch/DELTA planner.py（論文限時 60 秒）
OWN = {"llmp": ("seq-opt-fdss-1", 200), "delta": ("seq-opt-lmcut", 60)}
PILOT = open(os.path.join(ROOT, "prompts", "pilot30.txt")).read().strip()


# ---------- 規劃 ----------
def fd(domain, problem, method="delta"):
    """先用該方法自己的設定。PDDL 合法但該設定不支援時（exists／or 目標、forall 前提等
    會產生 axiom），改用 A* + blind：同樣保證最佳，只是較慢。planner 欄記錄實際用了哪個。"""
    alias, limit = OWN[method]
    r = _fd(domain, problem, alias, limit)
    if r["status"] == "planner_unsupported":
        b = _fd(domain, problem, "blind", limit)
        return {**b, "time": r["time"] + b["time"]}
    return r


def _fd(domain, problem, planner, limit):
    """回傳 dict(status, plan, time, nodes, error, planner)。"""
    from fd_plan import _full_fd_cmd, _plan_cost
    with tempfile.TemporaryDirectory() as tmp:
        for n, t in (("domain.pddl", domain), ("problem.pddl", problem)):
            open(os.path.join(tmp, n), "w").write(t)
        t0 = time.time()
        # LLM+P 官方用 --search-time-limit；DELTA 官方限制的是整體時間
        flag = "--search-time-limit" if limit == OWN["llmp"][1] else "--overall-time-limit"
        cmd = _full_fd_cmd() + (["--alias", planner] if planner != "blind" else []) + [flag, str(limit)]
        cmd += ["domain.pddl", "problem.pddl"] + (["--search", "astar(blind())"] if planner == "blind" else [])
        p = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
        wall = time.time() - t0
        out = p.stdout + p.stderr
        m = re.findall(r"Expanded (\d+) state", out)          # portfolio 會依序跑好幾個設定，全部加總
        s = re.findall(r"Search time: ([\d.e-]+)s", out)
        r = dict(plan=None, time=wall, search_time=sum(map(float, s)) if s else None,
                 nodes=sum(map(int, m)), error=None, planner=planner)
        # portfolio 可能寫出多個計畫檔，同 llm-pddl 取 cost 最低的
        best = None
        for f in glob.glob(os.path.join(tmp, "sas_plan*")):
            lines = [l.strip() for l in open(f) if l.strip()]
            cost = _plan_cost(lines)
            if best is None or cost < best[0]:
                best = (cost, [l.strip("()") for l in lines if not l.startswith(";")])
        if p.returncode in (0, 1, 2, 3) and best:
            return {**r, "status": "ok", "plan": best[1]}
        if p.returncode in (10, 11, 12):
            return {**r, "status": "unsolvable"}
        if p.returncode in (21, 22, 23, 24):
            return {**r, "status": "planner_timeout", "error": f"exit {p.returncode}"}
        if p.returncode == 34:       # 例如 goal 用了 or：PDDL 合法，但 lmcut 不支援
            return {**r, "status": "planner_unsupported", "error": f"PDDL 合法，但規劃器設定 {planner} 不支援"}
        lines = [l.strip() for l in out.splitlines() if l.strip()]
        err = next((l for l in reversed(lines) if "rror" in l and "exit code" not in l), lines[-1] if lines else "")
        return {**r, "status": "syntax_error", "error": f"exit {p.returncode}: {err}"}


def plan_decomposed(domain, problem, subgoals):
    """DELTA 第 5 步：逐一解子目標，結束狀態傳給下一個。"""
    r = dict(status="ok", plan=[], time=0.0, search_time=0.0, nodes=0, error=None, done=0, sub=[], planner=OWN["delta"][0])
    if not subgoals:
        return {**r, "status": "no_subgoal", "plan": None}
    try:
        w = World(domain, problem)
        for i, g in enumerate(subgoals, 1):
            s = fd(domain, w.sub_problem(g))
            r["time"] += s["time"]
            r["search_time"] += s["search_time"] or 0
            r["nodes"] += s["nodes"]
            if s["planner"] == "blind":
                r["planner"] = "blind"
            r["sub"].append(dict(goal=g, plan=s["plan"], nodes=s["nodes"], planner=s["planner"]))
            if s["status"] != "ok":
                return {**r, "status": s["status"], "plan": None,
                        "error": f"第 {i} 個子目標 {g}：{s['error'] or s['status']}"}
            for step in s["plan"]:
                w.apply(step)
            r["plan"] += s["plan"]
            r["done"] = i
    except Exception as e:
        return {**r, "status": "syntax_error", "plan": None, "error": f"{type(e).__name__}: {e}"}
    return r


def execute(pl, trial):
    """把計畫放進 ALFWorld 文字版執行。判定方式與 llmp_kit/evaluate.py 相同。"""
    from alfworld_utils import make_env
    r = {**pl, "log": [], "intro": "", "fail_step": None, "trial": trial, "steps": 0,
         "plan_len": len(pl["plan"] or [])}
    r["plan"] = pl["plan"] or []
    if pl["status"] != "ok":
        return r
    try:
        cmds = A.plan_to_commands(r["plan"])
    except Exception as e:
        return {**r, "status": "translate_error", "error": str(e)}
    if len(cmds) > MAX_STEPS:
        return {**r, "status": "over_limit"}
    env = make_env(os.path.join(trial, "game.tw-pddl"), max_steps=MAX_STEPS)
    try:
        obs, info = env.reset()
        r["intro"] = obs.strip()
        for i, c in enumerate(cmds, 1):
            legal = c in info["admissible_commands"]
            obs, _, _, info = env.step(c)
            r["log"].append(dict(cmd=c, legal=legal, obs=obs.strip()))
            r["steps"] = i
            if not legal:
                return {**r, "status": "illegal_step", "fail_step": i}
            if info["won"]:
                return {**r, "status": "success"}
        return {**r, "status": "goal_not_reached"}
    finally:
        env.close()


# ---------- LLM 回答的解析 ----------
def get_pddl(text):
    """取出 (define ...)，忽略 ``` 與前後說明。"""
    i = text.find("(define")
    if i < 0:
        return text.strip() + "\n"
    depth = 0
    for m in re.finditer(r";[^\n]*|[()]", text[i:]):
        depth += {"(": 1, ")": -1}.get(m.group(), 0)
        if depth == 0:
            return text[i:i + m.end()] + "\n"
    return text[i:] + "\n"


def get_list(text):
    m = re.search(r"\[.*\]", text, re.S)
    try:
        return [str(x) for x in ast.literal_eval(m[0])]
    except (TypeError, ValueError, SyntaxError):
        return None


def get_subgoals(text):
    out = []
    for m in re.finditer(r"\(:goal", text):
        g = P.section(text[m.start():], ":goal")
        try:
            out.append(dump(parse(g)))
        except ValueError:
            out.append(g)
    return out


# ---------- 每題 ----------
class Asker:
    """依序呼叫 LLM（同一題在同一個對話）並存檔；同樣的 prompt 已有回答就直接用。"""

    def __init__(self, d, a):
        self.d, self.a, self.n, self.usage, self.time = d, a, 0, {}, 0.0   # usage：Codex 回報的是同一對話的累計值
        self.thread = None

    def __call__(self, name, prompt):
        system, user = prompt
        self.n += 1
        base = os.path.join(self.d, f"{self.n}_{name}")
        key = dict(model=self.a.model, effort=self.a.effort, system=system, user=user)
        if os.path.exists(base + ".json"):
            c = json.load(open(base + ".json"))
            if c["key"] == key:
                self.usage = c["usage"]; self.time += c["seconds"]; self.thread = c["thread"]
                return c["text"]
        if self.a.no_llm:
            raise codex_llm.LLMError(f"沒有存檔的回答：{base}")
        for f in glob.glob(os.path.join(self.d, "[0-9]_*")):     # 後面步驟的舊存檔不再適用
            if int(os.path.basename(f)[0]) >= self.n:
                os.remove(f)
        t0 = time.time()
        try:
            r = codex_llm.call(system, user, self.thread, self.a.model, self.a.effort)
        except codex_llm.LLMError:
            # 對話中途失敗會留下沒有回答的訊息，所以整題下次從第 1 步重來
            for f in glob.glob(os.path.join(self.d, "[0-9]_*")):
                os.remove(f)
            raise
        sec, self.thread = time.time() - t0, r["thread"]
        usage = {k: v for k, v in r["usage"].items() if isinstance(v, int)}
        open(base + ".prompt.txt", "w").write(f"[SYSTEM]\n{system}\n\n[USER]\n{user}\n")
        open(base + ".response.txt", "w").write(r["text"])
        json.dump(dict(key=key, text=r["text"], usage=usage, seconds=sec, thread=self.thread, warnings=r["warnings"]),
                  open(base + ".json", "w"), ensure_ascii=False, indent=1)
        self.usage = usage; self.time += sec
        return r["text"]


def run_task(t, a):
    d = os.path.join(a.out, t["id"])
    os.makedirs(d, exist_ok=True)
    s = A.read_scene(t["path"])
    if a.goal == "human":
        s["task"] = t["human_instruction"].strip().rstrip(".")
    ask, extra = Asker(d, a), {}

    if a.method == "llmp":
        ex = os.path.join(A.EXAMPLES, t["task_type"])
        problem = get_pddl(ask("problem", P.p_llmp(A.scene_to_nl(s), open(A.DOMAIN).read(),
                                                   open(ex + ".nl").read().rstrip("\n"),
                                                   open(ex + ".pddl").read().rstrip("\n"))))
        domain = open(A.DOMAIN).read()
        res = execute(fd(domain, A.for_planner(problem), "llmp"), t["path"])
    else:
        goal, sg = s["task"], A.scene_graph(s, f"scene_{t['id']}")
        domain_raw = ask("domain", P.p_domain())      # 官方把原始回答（含 ```）帶進後面的 prompt
        domain = get_pddl(domain_raw)
        items = sorted({i for r in sg["receptacles"].values() for i in r["items"]})
        keep = get_list(ask("prune", P.p_prune(items, goal, domain_raw)))
        extra["keep"], extra["items_before"] = keep, len(items)
        pruned = P.prune(sg, keep if keep is not None else items, "receptacles")
        kinds = {d["type"] for r in pruned["receptacles"].values() for d in r["items"].values()}
        pruned["can_contain"] = {r: [o for o in v if o in kinds] for r, v in sg["can_contain"].items()}
        problem_raw = ask("problem", P.p_problem(pruned, goal, domain_raw))
        problem = get_pddl(problem_raw)
        subgoals = get_subgoals(ask("decompose", P.p_decompose(goal, keep, problem_raw, domain_raw)))
        open(os.path.join(d, "subgoals.pddl"), "w").write("\n".join(subgoals) + "\n")
        whole = execute(fd(domain, problem), t["path"])      # 不拆目標（論文的 w/o decomposition）
        extra["whole"] = {k: whole[k] for k in ("status", "plan", "plan_len", "time", "search_time", "nodes",
                                                "fail_step", "error", "planner")}
        res = execute(plan_decomposed(domain, problem, subgoals), t["path"])
    open(os.path.join(d, "domain.pddl"), "w").write(domain)
    open(os.path.join(d, "problem.pddl"), "w").write(problem)

    res.update(extra, id=t["id"], goal_text=s["task"], llm_calls=ask.n, llm_time=ask.time, usage=dict(ask.usage))
    json.dump(res, open(os.path.join(d, "result.json"), "w"), ensure_ascii=False, indent=1)
    out = [f"題目 {t['id']}（{t['task_type']}）：{s['task']}", f"結果：{res['status']}"]
    if res["error"]:
        out.append(f"錯誤：{res['error']}")
    out += ["", "計畫：", *[f"  {i}. ({x})" for i, x in enumerate(res["plan"], 1)], ""]
    if res["intro"]:          # 有進遊戲才有畫面，格式同 alfworld-play-tw
        out += [f"Playing '{res['trial']}'.", res["intro"]]
    for x in res["log"]:
        out += [f"> {x['cmd']}" + ("" if x["legal"] else "   [不合法]"), x["obs"]]
    if res["status"] == "success":
        out.append("You won!")
    out += ["", f"總步數：{res['steps']}"]
    open(os.path.join(d, "transcript.txt"), "w").write("\n".join(out) + "\n")
    return res


def own(r):
    """只用該方法自己的規劃器設定（不用備援）時的結果。"""
    return "planner_unsupported" if r["planner"] == "blind" else r["status"]


def report(tasks, results, a):
    cols = ["id", "task_type", "goal", "status", "status_own_planner", "status_no_decomp", "plan_len", "plan_len_no_decomp",
            "nodes", "nodes_no_decomp", "plan_time", "plan_time_no_decomp", "planner", "planner_no_decomp", "subgoals", "items_before", "items_kept",
            "llm_calls", "llm_time", "input_tokens", "output_tokens", "error"]
    by = collections.defaultdict(list)
    with open(os.path.join(a.out, "results.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for t in tasks:
            r = results.get(t["id"])
            if not r:
                continue
            by[t["task_type"]].append(r)
            o = r.get("whole", {})
            w.writerow([t["id"], t["task_type"], r["goal_text"], r["status"], own(r), o.get("status"), r["plan_len"],
                        o.get("plan_len"), r["nodes"], o.get("nodes"), round(r["time"], 3),
                        round(o["time"], 3) if o else None, r["planner"], o.get("planner"), len(r.get("sub", [])) or None, r.get("items_before"),
                        len(r["keep"]) if r.get("keep") is not None else None, r["llm_calls"],
                        round(r["llm_time"], 1), r["usage"].get("input_tokens"), r["usage"].get("output_tokens"),
                        r["error"]])
    lines = [f"{a.method}  指令={a.goal}  {a.model}（{a.effort}）  {OWN[a.method][0]} {OWN[a.method][1]}s（不支援時改用 blind）"]
    every = [r for v in by.values() for r in v]
    for k, v in sorted(by.items()) + [("全部", every)]:
        c = collections.Counter(r["status"] for r in v)
        line = f"{k:34s} {c['success']:3d}/{len(v):<3d} " + " ".join(f"{s}={n}" for s, n in c.items())
        line += f"   只用自己的規劃器 {sum(own(r) == 'success' for r in v)}/{len(v)}"
        if a.method == "delta":
            line += f"   不拆目標 {sum(r['whole']['status'] == 'success' for r in v)}/{len(v)}"
        lines.append(line)
    if len(every) < len(tasks):
        lines.append(f"還有 {len(tasks) - len(every)} 題沒跑完（不計入上表）")
    open(os.path.join(a.out, "summary.txt"), "w").write("\n".join(lines) + "\n")
    print("\n" + "\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", choices=["delta", "llmp"], required=True)
    ap.add_argument("--goal", choices=["template", "human"], default="template")
    ap.add_argument("--ids", default="pilot", help="題號用逗號分隔，或 pilot / all")
    ap.add_argument("--model", default=codex_llm.MODEL)
    ap.add_argument("--effort", default=codex_llm.EFFORT)
    ap.add_argument("--out", default=None)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--no-llm", action="store_true", help="只用存檔的回答，不呼叫 LLM")
    a = ap.parse_args()
    a.out = os.path.abspath(a.out or os.path.join(ROOT, f"results_{a.method}_alfred_{a.goal}"))
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(ROOT, "valid_unseen_134.csv"), encoding="utf-8-sig") as f:
        tasks = list(csv.DictReader(f))
    if a.ids != "all":
        want = set((PILOT if a.ids == "pilot" else a.ids).split(","))
        tasks = [t for t in tasks if t["id"] in want]
    results, stop = {}, None
    with ProcessPoolExecutor(a.workers) as ex:
        futs = {ex.submit(run_task, t, a): t for t in tasks}
        for f in as_completed(futs):
            t = futs[f]
            if f.cancelled():
                continue
            try:
                r = results[t["id"]] = f.result()
                print(f"[{t['id']:>3}] {t['task_type']:32s} {r['status']} {r['error'] or ''}", flush=True)
            except codex_llm.LLMError as e:
                if not stop:
                    stop = e
                    print(f"LLM 呼叫失敗，停止：{e}\n修好後重跑同一行指令會接著做。", flush=True)
                for g in futs:
                    g.cancel()
    report(tasks, results, a)
    sys.exit(1 if stop else 0)


if __name__ == "__main__":
    main()
