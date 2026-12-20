"""不呼叫 LLM 的流程測試：用標準答案假裝成 LLM 的回答。
  python test_offline.py delta <輸出資料夾> [--ids all]
  python test_offline.py llmp  <輸出資料夾> [--ids all]
delta 用官方 domain 假裝是 LLM 寫的，子目標 = 把標準答案的 goal 逐條拆開。"""
import sys

import alfred_scene as A
import codex_llm
import run

REAL = run.run_task   # 子行程會重新載入本檔，所以放在最外層


def fake_task(t, a):
    s = A.read_scene(t["path"])
    prob = A.oracle_problem(s)
    goal = run.parse(run.P.section(prob, ":goal"))[1][1:]
    if a.method == "delta":      # 官方 domain 已宣告 constants；真的 DELTA 由 GPT 自己寫 domain
        prob = A.for_planner(prob)
    full = [f"```pddl\n{open(A.DOMAIN).read()}\n```", str(list(s["objects"])), f"Here it is:\n```\n{prob}\n```",
            "\n".join(f"```\n(:goal\n  {run.dump(g)}\n)\n```" for g in goal)]
    answers = iter(full if a.method == "delta" else full[2:3])
    codex_llm.call = lambda *_: dict(text=next(answers), usage={}, warnings=[], thread="t")
    return REAL(t, a)


if __name__ == "__main__":
    run.run_task = fake_task
    sys.argv = ["run.py", "--method", sys.argv[1], "--out", sys.argv[2], *sys.argv[3:]]
    run.main()
