"""用 Fast Downward 解 PDDL。
用法：python fd_plan.py domain.pddl problem.pddl [設定]

設定（planner）：
  seq-opt-lmcut（預設）  完整版 FD（up-fast-downward 套件，裝在 ../fdenv），A* + LM-cut，找最短計畫
  llmp-original           LLM+P 原始程式的設定：seq-opt-fdss-1、搜尋 200 秒、挑 cost 最低的計畫
  lama-first 等           完整版 FD 的其他 alias
  bundled                 ALFWorld 內附的精簡版 FD（沒有啟發式，等於盲目搜尋；
                          物品多的題目會跑不完，例如第 123 題）
"""
import sys
ARGS = list(sys.argv)

import os
import subprocess
import tempfile

DEFAULT_PLANNER = "seq-opt-lmcut"
TIME_LIMIT = 120  # 秒


class PlannerTimeout(Exception):
    pass


class PDDLError(Exception):
    pass


# 完整版 FD 裝在獨立的 venv（fdenv）：它的相依套件 fast-downward-translate 會覆蓋
# ALFWorld 用的 fast_downward/translate，不能裝在 alfenv 裡。可用環境變數 FD_ENV 指定別的位置。
FD_ENV = os.environ.get("FD_ENV", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fdenv"))


def _full_fd_cmd():
    import glob
    py = os.path.join(FD_ENV, "bin", "python")
    scripts = glob.glob(os.path.join(FD_ENV, "lib", "python*", "site-packages",
                                     "up_fast_downward", "downward", "fast-downward.py"))
    if not os.path.exists(py) or not scripts:
        raise RuntimeError(f"找不到完整版 Fast Downward（{FD_ENV}），請建立 fdenv 並 pip install up-fast-downward")
    return [py, scripts[0]]


def _plan_cost(lines):
    """計畫檔最後一行 '; cost = 4 (unit cost)' -> 4（同 llm-pddl 的 get_cost）"""
    for l in reversed(lines):
        if "cost" in l:
            parts = l.split()
            try:
                return float(parts[parts.index("cost") + 2])
            except (ValueError, IndexError):
                pass
    return 1e5


def plan_full(domain_text, problem_text, alias=DEFAULT_PLANNER, time_limit=TIME_LIMIT,
              limit_flag="--overall-time-limit"):
    with tempfile.TemporaryDirectory() as tmp:
        dom, prob = os.path.join(tmp, "domain.pddl"), os.path.join(tmp, "problem.pddl")
        open(dom, "w").write(domain_text)
        open(prob, "w").write(problem_text)
        p = subprocess.run(
            _full_fd_cmd() + ["--alias", alias, limit_flag, str(time_limit), dom, prob],
            cwd=tmp, capture_output=True, text=True)
        # 計畫檔：單一設定是 sas_plan；portfolio／anytime 設定會寫 sas_plan.1、sas_plan.2⋯
        # 跟 llm-pddl 一樣，全部讀進來挑 cost 最低的
        import glob
        best = None
        for f in glob.glob(os.path.join(tmp, "sas_plan*")):
            lines = [l.strip() for l in open(f) if l.strip()]
            cost = _plan_cost(lines)
            if best is None or cost < best[0]:
                best = (cost, [l.strip("()") for l in lines if not l.startswith(";")])
        # 找到計畫（0），或找到計畫後才超時／超記憶體（1~3，常見於 portfolio／anytime 設定）
        if p.returncode in (0, 1, 2, 3) and best:
            return best[1]
        if p.returncode in (10, 11, 12):   # 證明無解／搜尋完沒找到
            return None
        if p.returncode in (21, 23, 24):   # 時間或記憶體用完
            raise PlannerTimeout(f"規劃器在 {time_limit} 秒內沒找到計畫")
        lines = [l for l in (p.stdout + p.stderr).splitlines() if l.strip()]
        detail = next((l for l in reversed(lines) if "rror" in l), lines[-1] if lines else "")
        raise PDDLError(f"exit code {p.returncode}: {detail}")


def plan_bundled(domain_text, problem_text):
    from fast_downward import interface as fd
    _, sas = fd.pddl2sas(domain_text, problem_text)
    lib = fd.load_lib()
    try:
        lib.load_sas(sas.encode("utf-8"))
        if not lib.solve(False):
            return None
        n = lib.get_last_plan_length()
        ops = (fd.Operator * n)()
        lib.get_last_plan(ops)
        return [op.name for op in ops]
    finally:
        fd.close_lib(lib)


def plan(domain_text, problem_text, planner=DEFAULT_PLANNER):
    """回傳動作字串列表（例如 'goto middle shelf_2'），無解回傳 None。
    PDDL 有錯會丟例外；規劃逾時丟 PlannerTimeout。"""
    if planner == "bundled":
        return plan_bundled(domain_text, problem_text)
    if planner == "llmp-original":
        # LLM+P 原始程式（Cranial-XIX/llm-pddl main.py）的設定：
        #   --alias seq-opt-fdss-1 --search-time-limit 200，挑 cost 最低的計畫
        return plan_full(domain_text, problem_text, alias="seq-opt-fdss-1",
                         time_limit=200, limit_flag="--search-time-limit")
    return plan_full(domain_text, problem_text, alias=planner)


if __name__ == "__main__":
    steps = plan(open(ARGS[1]).read(), open(ARGS[2]).read(),
                 ARGS[3] if len(ARGS) > 3 else DEFAULT_PLANNER)
    if steps is None:
        print("無解（規劃器找不到計畫）")
    else:
        for i, s in enumerate(steps, 1):
            print(i, s)
