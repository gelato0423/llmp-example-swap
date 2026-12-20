"""用 Codex CLI（ChatGPT 帳號登入）呼叫 LLM，不開網頁版。

條件固定：指定型號與思考強度、不讀個人設定。system 訊息換成官方程式的內容。
thread 為 None 是新對話；給 thread id 則接續同一個對話（DELTA 官方 4 步在同一個對話）。
防止偷看答案：
  1. 用 bwrap 把家目錄、/mnt、/tmp 蓋掉，Codex 看不到本專案
  2. 關掉 shell、搜尋等工具
  3. 檢查事件紀錄，出現回答與思考以外的項目就報錯
"""
import json
import os
import subprocess
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CLI = os.path.join(ROOT, "codex_cli")
CODEX = os.path.join(CLI, "bin", "codex")
BWRAP = os.path.join(CLI, "codex-resources", "bwrap")
AUTH = os.path.expanduser("~/.codex")
MODEL, EFFORT = "gpt-6.2-sol", "medium"
OFF = ["shell_tool", "unified_exec", "apps", "plugins", "multi_agent", "browser_use", "computer_use",
       "image_generation", "view_image", "hooks", "goals", "tool_suggest", "shell_snapshot"]
ALLOWED = {"agent_message", "reasoning"}


class LLMError(Exception):
    """呼叫失敗（沒登入、用量用完、斷線）。不算題目失敗，修好後重跑會接著做。"""


def sandbox(ins):
    dns = os.path.realpath("/etc/resolv.conf")   # WSL 的 DNS 設定在 /mnt/wsl 下，要放回去才能連網
    return [BWRAP, "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
            "--tmpfs", "/mnt", "--tmpfs", "/tmp", "--tmpfs", os.path.expanduser("~"),
            "--ro-bind", dns, dns, "--bind", AUTH, AUTH, "--ro-bind", CLI, "/tmp/codex_cli", "--ro-bind", ins, "/tmp/ins",
            "--dir", "/tmp/work", "--chdir", "/tmp/work", "--die-with-parent"]


def call(system, user, thread=None, model=MODEL, effort=EFFORT, timeout=900):
    """回傳 dict(text, usage, thread)。"""
    with tempfile.TemporaryDirectory() as ins:
        open(os.path.join(ins, "system.txt"), "w").write(system)
        cmd = sandbox(ins) + ["/tmp/codex_cli/bin/codex", "exec"] + (["resume", thread] if thread else [])
        cmd += ["--ignore-user-config", "--ignore-rules", "--skip-git-repo-check", "--json", "-m", model]
        for kv in (f'model_reasoning_effort="{effort}"', 'web_search="disabled"', 'sandbox_mode="read-only"',
                   'approval_policy="never"', 'model_instructions_file="/tmp/ins/system.txt"'):
            cmd += ["-c", kv]
        for f in OFF:
            cmd += ["--disable", f]
        try:
            p = subprocess.run(cmd + ["-"], input=user, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise LLMError(f"Codex 超過 {timeout} 秒沒回應")
    text, usage, errors, other = None, None, [], set()
    for line in p.stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") == "thread.started":
            thread = ev["thread_id"]
        it = ev.get("item") or {}
        if it.get("type") == "agent_message" and ev["type"] == "item.completed":
            text = it.get("text")
        elif it.get("type") == "error" or ev.get("type") in ("error", "turn.failed"):
            errors.append(str(it.get("message") or ev.get("message") or ev.get("error")))
        elif it and it.get("type") not in ALLOWED:
            other.add(it.get("type"))
        if ev.get("type") == "turn.completed":
            usage = ev.get("usage")
    if other:
        raise LLMError(f"Codex 使用了工具 {sorted(other)}，這次回答不採用")
    if p.returncode or not text or usage is None:
        raise LLMError("; ".join(errors) or p.stderr.strip()[-800:] or f"exit {p.returncode}")
    return dict(text=text, usage=usage, warnings=errors, thread=thread)
