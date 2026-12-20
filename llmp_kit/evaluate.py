"""評估一份 problem：規劃 → 翻譯成指令 → 在 ALFWorld 文字版執行 → 判斷結果。

用法（給批次程式呼叫，輸出一行 JSON）：
  python evaluate.py domain.pddl problem.pddl <測試題資料夾> [規劃器設定]

結果代碼（status）：
  success          成功
  syntax_error     PDDL 有語法或格式錯誤
  planner_timeout  規劃器在時限內沒找到計畫（不一定是 problem 錯）
  unsolvable       規劃器無解（init 漏寫或 goal 寫錯）
  translate_error  計畫裡有不認得的動作，無法翻成指令
  over_limit       計畫超過 50 步上限
  illegal_step     第 N 步不合法（init 與真實狀態不符，或 domain 漏了前提條件）
  goal_not_reached 每步都合法，但沒有完成任務（goal 寫錯）
"""
import sys
ARGS = list(sys.argv)

import json
import os
from fd_plan import plan, PlannerTimeout, DEFAULT_PLANNER
from alfworld_utils import make_env, plan_to_commands

MAX_STEPS = 50

MESSAGES = {
    "success": "成功（{steps} 步）",
    "syntax_error": "PDDL 有語法或格式錯誤 → {error}",
    "planner_timeout": "規劃器逾時 → {error}",
    "unsolvable": "規劃器無解 → init 漏寫或 goal 寫錯",
    "translate_error": "計畫無法翻成指令 → {error}",
    "over_limit": "計畫有 {plan_len} 步，超過 50 步上限",
    "illegal_step": "第 {fail_step} 步不合法 → problem 的 init 與真實狀態不符，或 domain 漏了前提條件",
    "goal_not_reached": "每步都合法，但沒有完成任務 → goal 寫錯",
}


def evaluate(domain_text, problem_text, trial, planner=DEFAULT_PLANNER):
    """回傳 dict：status、plan、commands、log（每步的指令、是否合法、觀察）等。"""
    r = dict(status=None, plan=[], commands=[], log=[], steps=0, plan_len=0,
             fail_step=None, error=None, task="", intro="", planner=planner, trial=trial)

    # 1. 規劃
    try:
        steps = plan(domain_text, problem_text, planner)
    except PlannerTimeout as e:
        r.update(status="planner_timeout", error=str(e))
        return r
    except BaseException as e:  # 翻譯器遇到格式錯誤有時會 sys.exit
        r.update(status="syntax_error", error=f"{type(e).__name__}: {e}")
        return r
    if steps is None:
        r["status"] = "unsolvable"
        return r
    r["plan"], r["plan_len"] = steps, len(steps)

    # 2. 翻譯
    try:
        cmds = plan_to_commands(steps)
    except Exception as e:
        r.update(status="translate_error", error=str(e))
        return r
    r["commands"] = cmds
    if len(cmds) > MAX_STEPS:
        r["status"] = "over_limit"
        return r

    # 3. 執行
    env = make_env(os.path.join(trial, "game.tw-pddl"), max_steps=MAX_STEPS)
    try:
        obs, info = env.reset()
        r["intro"] = obs.strip()                      # 完整開場（含 Welcome、房間描述、任務）
        r["task"] = obs.strip().split("\n\n")[-1]
        for i, c in enumerate(cmds, 1):
            legal = c in info["admissible_commands"]
            obs, _, done, info = env.step(c)
            r["log"].append(dict(cmd=c, legal=legal, obs=obs.strip()))
            r["steps"] = i
            if not legal:
                r.update(status="illegal_step", fail_step=i)
                return r
            if info["won"]:
                r["status"] = "success"
                return r
        r["status"] = "goal_not_reached"
        return r
    finally:
        env.close()


def message(r):
    return MESSAGES[r["status"]].format(**r)


def transcript(r, header=""):
    """完整紀錄：計畫 + 跟 alfworld-play-tw 一樣的遊戲畫面 + 結果。"""
    lines = [header, ""] if header else []
    if r.get("error"):
        lines += ["錯誤訊息：", r["error"], ""]
    if r["plan"]:
        lines.append("計畫：")
        lines += [f"  {i}. ({s})" for i, s in enumerate(r["plan"], 1)]
        lines.append("")
    if r.get("intro"):
        lines += ["=" * 60, f"Playing '{r['trial']}'.", r["intro"]]
        for st in r["log"]:
            lines.append(f"> {st['cmd']}")
            if not st["legal"]:
                lines.append("  [不合法：不在 admissible_commands 裡]")
            lines.append(st["obs"])
        if r["status"] == "success":
            lines.append("You won!")
        lines += ["=" * 60, ""]
    lines.append("結果：" + message(r))
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    res = evaluate(open(ARGS[1]).read(), open(ARGS[2]).read(), ARGS[3],
                   ARGS[4] if len(ARGS) > 4 else DEFAULT_PLANNER)
    print(json.dumps(res, ensure_ascii=False))
