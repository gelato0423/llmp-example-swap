# DELTA × ALFWorld（GPT-6.2，Codex CLI）

LLM+P 的 domain 用 `alfred_domain.pddl`：ALFWorld 的 `alfdata/logic/alfred.pddl`，規則不變，只多宣告 5 個類型名稱（Fast Downward 需要），並去掉註解掉的動作。DELTA 的動作說明也依這份撰寫。

DELTA：LLM 依序做 4 步：寫 domain → 刪無關物品 → 寫 problem → 拆子目標；第 5 步由 Fast Downward 逐一解子目標，最後在 ALFWorld 文字版執行。

## 執行

第一次要登入 ChatGPT：

```bash
codex_cli/bin/codex login
```

```bash
cd delta_kit
alfenv/bin/python run.py --method delta --ids 21
```

- `--method`：`delta`，或 `llmp`（對照組，同一模板，domain 換成官方版）
- `--ids`：題號、`pilot`（上週 30 題）、`all`（134 題）
- `--goal human`：任務句改用人類口語指令（有些標註本身是錯的，例如第 11、26 題）
- 用量用完會停下，重跑同一行指令會接著做；存檔的回答不會重問

## 固定條件

- 模型 `gpt-6.2-sol`、思考強度 `medium`；每題是新對話，DELTA 的 4 步在同一個對話
- 規劃器都是 Fast Downward，各用官方程式的設定：LLM+P `seq-opt-fdss-1` 搜尋 200 秒，DELTA `seq-opt-lmcut` 每個（子）問題 60 秒
- 備援：PDDL 合法但該設定不支援時（`exists`、`or` 目標、`forall` 前提等）改用 `astar(blind())`，同樣保證最佳。`results.csv` 的 `status` 是含備援的結果，`status_own_planner` 是只用自己規劃器的結果，`planner` 是實際用的設定
- 兩種方法的規劃器不同，nodes、plan_time 不能直接相比
- Codex 在隔離環境執行，看不到本專案；用到任何工具就不採用該回答

## 與官方程式的關係

prompt 直接執行官方程式碼產生（`official/`，未修改）；system 訊息、問的順序、同一對話、規劃器設定都照官方。

**LLM+P**（Cranial-XIX/llm-pddl）：prompt 一字不改。官方不會把 domain 給 GPT，只給一題範例。
- 範例每種題型一題（官方是每個 domain 一題）

**DELTA**（boschresearch/DELTA）：只改 ALFWorld 必要的部分，全部列在 `prompts.py` 的 `ADAPT_DOMAIN`、`ADAPT_PROBLEM`。
- 動作換成 `alfred.pddl` 的 9 個，取代官方的 goto / pick / drop；room 換成 location / receptacle
- 補三行說明新場景圖的欄位
- `ToggleObject` 說明多一句「在燈下看物品」的意思（LLM+P 是從同題型範例得知）

**兩種方法都有的差異**
- 模型是 GPT-6.2（Codex CLI），不能設定官方的 temperature 0
- GPT 回答若包在 ``` 裡會先取出 PDDL
- 成敗由 ALFWorld 文字版判定，不用 VAL
- 另外記錄備援規劃器的成績（官方沒有備援）
- LLM+P 的 problem 若重複宣告 domain 已有的 5 個類型名稱，規劃前由程式拿掉（Fast Downward 不接受重複）

`old_v1/` 與 `results_*_v1/` 是改成照官方之前的版本。

## 檔案

| 檔案 | 用途 |
|---|---|
| `run.py` | 主程式：問 LLM、規劃、執行、統計 |
| `alfred_scene.py` | 場景描述、標準答案、計畫翻指令；直接執行會重新產生下面兩項 |
| `alfred_domain.pddl`、`alfred_examples/` | 規劃用的官方 domain、LLM+P 的同題型範例 |
| `prompts.py` | 兩種方法的 prompt（呼叫 `official/`） |
| `codex_llm.py` | 呼叫 Codex |
| `pddl_state.py` | 子問題之間的狀態傳遞 |
| `test_offline.py` | 不用 LLM 的流程測試（標準答案，兩種方法都 134/134） |
| `official_example/` | 官方範例（boschresearch/DELTA，AGPL-3.0） |
