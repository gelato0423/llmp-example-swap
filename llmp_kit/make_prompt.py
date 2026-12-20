"""產生 LLM+P 要用的材料與 prompt。
用法：
  python make_prompt.py <範例題資料夾> <測試題資料夾> <輸出資料夾>
輸出：
  example.nl / example.pddl   範例（給 LLM 看的）
  task.nl                     測試題的場景描述
  task_oracle.pddl            測試題的標準答案 problem（不要給 LLM，之後比對用）
  prompt.txt                  完整 prompt，直接貼給 LLM
"""
import sys
ARGS = list(sys.argv)

import os
from alfworld_utils import read_scene, scene_to_nl, oracle_problem

example_dir, test_dir, out = ARGS[1], ARGS[2], ARGS[3]
os.makedirs(out, exist_ok=True)
domain = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "domain.pddl")).read()

ex = read_scene(os.path.join(example_dir, "game.tw-pddl"))
te = read_scene(os.path.join(test_dir, "game.tw-pddl"))
ex_nl, ex_pddl = scene_to_nl(ex), oracle_problem(ex, "example")
te_nl, te_pddl = scene_to_nl(te), oracle_problem(te, "task")

# LLM+P 的 prompt 模板（llm-pddl/main.py 的 create_llm_ic_pddl_prompt），
# 另外附上 domain，讓 LLM 知道可用的謂詞。
prompt = (
    "I want you to solve planning problems.\n"
    f"The domain PDDL file is:\n{domain}\n"
    f"An example planning problem is:\n{ex_nl}\n\n"
    f"The problem PDDL file to this problem is:\n{ex_pddl}\n\n"
    f"Now I have a new planning problem and its description is:\n{te_nl}\n\n"
    "Provide me with the problem PDDL file that describes the new planning problem "
    "directly without further explanations. Only return the PDDL file. Do not return anything else.\n"
)

for name, text in [("example.nl", ex_nl), ("example.pddl", ex_pddl), ("task.nl", te_nl),
                   ("task_oracle.pddl", te_pddl), ("prompt.txt", prompt)]:
    open(os.path.join(out, name), "w").write(text + "\n")
print("已輸出到", out)
