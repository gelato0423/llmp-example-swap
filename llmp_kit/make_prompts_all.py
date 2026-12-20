"""為 134 題產生 LLM+P 的 prompt（每種題型配一個同類型的 train 範例）。

用法：
  python make_prompts_all.py [--out ../prompts] [--ids 1,19]
輸出：
  <out>/<id>.txt              完整 prompt，直接貼給 LLM
  <out>/index.csv             題號、題型、任務、prompt 檔、答案要存的位置
  <out>/examples/<題型>.nl / .pddl / .result.txt   用到的範例與驗證結果
LLM 的回答存成 ../llm_problems/<id>.pddl（只要 (define ...) 那段），再跑：
  python run_batch.py --problems ../llm_problems --out ../results_llm
"""
import sys
ARGS = list(sys.argv)

import argparse
import csv
import os
from alfworld_utils import read_scene, scene_to_nl, oracle_problem
from evaluate import evaluate, message

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
TRAIN = os.path.join(ROOT, "alfdata", "json_2.1.1", "train")

# 每種題型的範例（train，房間與 valid_unseen 不重疊）
EXAMPLES = {
    "pick_and_place_simple":
        "pick_and_place_simple-AlarmClock-None-Desk-307/trial_T20190907_072303_146844",
    "look_at_obj_in_light":
        "look_at_obj_in_light-AlarmClock-None-DeskLamp-301/trial_T20190907_174127_043461",
    "pick_clean_then_place_in_recep":
        "pick_clean_then_place_in_recep-Apple-None-DiningTable-19/trial_T20190907_230021_185388",
    "pick_cool_then_place_in_recep":
        "pick_cool_then_place_in_recep-Apple-None-CounterTop-14/trial_T20190909_044958_536304",
    "pick_heat_then_place_in_recep":
        "pick_heat_then_place_in_recep-Apple-None-CounterTop-2/trial_T20190908_112534_364453",
    "pick_two_obj_and_place":
        "pick_two_obj_and_place-AlarmClock-None-Desk-304/trial_T20190907_215326_695860",
}


def build_prompt(domain, ex_nl, ex_pddl, te_nl):
    # LLM+P 的 prompt 模板（llm-pddl/main.py 的 create_llm_ic_pddl_prompt），
    # 另外附上 domain，讓 LLM 知道可用的謂詞。與 make_prompt.py 相同。
    return (
        "I want you to solve planning problems.\n"
        f"The domain PDDL file is:\n{domain}\n"
        f"An example planning problem is:\n{ex_nl}\n\n"
        f"The problem PDDL file to this problem is:\n{ex_pddl}\n\n"
        f"Now I have a new planning problem and its description is:\n{te_nl}\n\n"
        "Provide me with the problem PDDL file that describes the new planning problem "
        "directly without further explanations. Only return the PDDL file. Do not return anything else.\n"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=os.path.join(ROOT, "valid_unseen_134.csv"))
    ap.add_argument("--domain", default=os.path.join(HERE, "domain.pddl"))
    ap.add_argument("--out", default=os.path.join(ROOT, "prompts"))
    ap.add_argument("--ids", default=None)
    a = ap.parse_args(ARGS[1:])
    domain = open(a.domain).read()
    ex_dir = os.path.join(a.out, "examples")
    os.makedirs(ex_dir, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "llm_problems"), exist_ok=True)

    # 1. 範例：產生並驗證（標準答案必須成功）
    examples = {}
    for tt, rel in EXAMPLES.items():
        trial = os.path.join(TRAIN, rel)
        s = read_scene(os.path.join(trial, "game.tw-pddl"))
        assert s["task_type"] == tt, (tt, s["task_type"])
        nl, pddl = scene_to_nl(s), oracle_problem(s, "example")
        res = evaluate(domain, pddl, trial)
        open(os.path.join(ex_dir, f"{tt}.nl"), "w").write(nl + "\n")
        open(os.path.join(ex_dir, f"{tt}.pddl"), "w").write(pddl + "\n")
        open(os.path.join(ex_dir, f"{tt}.result.txt"), "w").write(
            f"{rel}\n" + "\n".join(res["commands"]) + f"\n結果：{message(res)}\n")
        print(f"範例 {tt}: {message(res)}", flush=True)
        if res["status"] != "success":
            sys.exit(f"範例 {tt} 的標準答案沒有成功，停止")
        examples[tt] = (nl, pddl)

    # 2. 每題 prompt
    with open(a.csv, encoding="utf-8-sig") as f:
        tasks = list(csv.DictReader(f))
    if a.ids:
        keep = set(a.ids.split(","))
        tasks = [t for t in tasks if t["id"] in keep]
    rows = []
    for t in tasks:
        s = read_scene(os.path.join(t["path"], "game.tw-pddl"))
        ex_nl, ex_pddl = examples[t["task_type"]]
        prompt = build_prompt(domain, ex_nl, ex_pddl, scene_to_nl(s))
        pf = os.path.join(a.out, f"{t['id']}.txt")
        open(pf, "w").write(prompt)
        rows.append([t["id"], t["task_type"], t["task"], f"{t['id']}.txt",
                     f"llm_problems/{t['id']}.pddl", len(prompt)])
        print(f"[{t['id']:>3}] {t['task_type']:32s} {len(prompt)} 字元", flush=True)

    with open(os.path.join(a.out, "index.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "task_type", "task", "prompt", "answer_file", "chars"])
        w.writerows(rows)
    print(f"\n已輸出 {len(rows)} 題到 {os.path.abspath(a.out)}")


if __name__ == "__main__":
    main()
