"""規劃 → 翻譯成指令 → 在 ALFWorld 文字版執行，並判斷錯誤類型（跑一題，印出過程）。
用法：
  python run_llmp.py domain.pddl problem.pddl <測試題資料夾>
"""
import sys
ARGS = list(sys.argv)

from evaluate import evaluate, transcript

domain_f, problem_f, trial = ARGS[1], ARGS[2], ARGS[3]
r = evaluate(open(domain_f).read(), open(problem_f).read(), trial)

print(transcript(r), end="")
sys.exit(0 if r["status"] == "success" else 1)
