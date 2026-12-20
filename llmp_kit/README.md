# LLM+P × ALFWorld

domain 固定（人寫，`domain.pddl`），LLM 只寫 problem；規劃器產生計畫，在 ALFWorld 文字版執行，看是否完成任務。

## 環境

```bash
source alfenv/bin/activate
export ALFWORLD_DATA=alfdata
cd llmp_kit
```

| 位置 | 內容 |
|---|---|
| `../alfenv/` | ALFWorld（含精簡版 Fast Downward，文字版遊戲本身要用） |
| `../fdenv/` | 完整版 Fast Downward（`up-fast-downward`），規劃用 |
| `../valid_unseen_134.csv` | 134 題清單 |

**不要把 `up-fast-downward` 裝進 alfenv**：它的相依套件 `fast-downward-translate` 會覆蓋 ALFWorld 的 `fast_downward/translate`，文字版遊戲就載入不了。fdenv 壞了的話：

```bash
python3 -m venv fdenv
fdenv/bin/pip install up-fast-downward
```

## 檔案

| 檔案 | 用途 |
|---|---|
| `domain.pddl` | domain：goto / open / close / take / move / heat / cool / clean / use，支援 6 種題型 |
| `domain_simple.pddl` | 舊版 domain（只有前 5 個動作，只支援 pick_and_place_simple） |
| `fd_plan.py` | 規劃器。預設 `seq-opt-lmcut`（完整版 FD，A* + LM-cut，最短計畫） |
| `evaluate.py` | 評估一份 problem：規劃 → 翻譯 → 文字版執行 → 判斷結果 |
| `run_llmp.py` | 跑一題並印出過程 |
| `run_batch.py` | 批次跑 134 題 |
| `make_prompt.py` | 產生某題的 prompt 與標準答案 |
| `make_prompts_all.py` | 產生 134 題的 prompt 到 `../prompts/`（每種題型配一個同類型 train 範例） |
| `alfworld_utils.py` | 讀真實狀態、場景描述、標準答案 problem、計畫翻指令 |
| `out_mug/` | 第 19 題的材料（`llm_problem.pddl` 是 LLM 寫的，已驗證成功） |

## 跑一題

```bash
python run_llmp.py domain.pddl out_mug/llm_problem.pddl \
  alfdata/json_2.1.1/valid_unseen/pick_and_place_simple-Mug-None-Desk-308/trial_T20190908_125200_737896
```

## 批次

```bash
# 標準答案 problem（上限）
python run_batch.py --out ../results_oracle
# LLM 寫的 problem：資料夾裡放 <id>.pddl
python run_batch.py --problems ../llm_problems --out ../results_llm
# 用 LLM+P 原始程式的規劃器設定（seq-opt-fdss-1、搜尋 200 秒、挑 cost 最低）
python run_batch.py --problems ../llm_problems --out ../results_llm_pilot_llmp --planner llmp-original --timeout 900
# 只跑幾題、換規劃器
python run_batch.py --out ../results_test --ids 1,19,123 --planner lama-first
```

輸出：每題一個資料夾（`task.nl`、`problem.pddl`、`result.json`、`transcript.txt`），加上 `results.csv`、`summary.txt`。

標準答案結果：**134/134 成功**，計畫長度 3–10 步（`../results_oracle/`）。

## 結果代碼

| status | 代表 |
|---|---|
| success | 成功 |
| syntax_error | PDDL 有語法或格式錯誤 |
| planner_timeout | 規劃器 120 秒內沒找到計畫（不一定是 problem 錯） |
| unsolvable | 規劃器無解 → init 漏寫或 goal 寫錯 |
| translate_error | 計畫裡有不認得的動作 |
| over_limit | 計畫超過 50 步上限 |
| illegal_step | 第 N 步不合法 → init 與真實狀態不符，或 domain 漏了前提條件 |
| goal_not_reached | 每步都合法，但沒有完成任務 → goal 寫錯 |
| missing_problem / crash | 找不到 LLM 的 problem 檔／程式出錯 |

## 注意

- 官方 goal 是「存在某個該類型的物品／容器」，標準答案直接挑第一個符合類型的實例。
- ALFWorld 有些物品同時列在兩個容器（例如 `desklamp 1` 在 desk 1 和 shelf 3），場景描述照實列出。
- 場景描述的任務句子取自遊戲開場（`Your task is to: ...`），不用 `get_templated_task_desc`（它每次隨機挑句型）。所以有些題目跟 CSV 的 task 欄句型不同。
- heat / cool 不需要先打開微波爐／冰箱（依官方 domain）。
- ALFWorld 內附的精簡版 FD 沒有啟發式，只能盲目搜尋；物品多的題目會跑不完（第 123 題超過 300 秒），所以改用完整版。要比較可加 `--planner bundled`。
