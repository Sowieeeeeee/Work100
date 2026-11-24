"""教练后端三层（DESIGN_v3 §6.1）：dsh 子进程 → HTTP(OpenAI 兼容) → 本地规则。

统一契约：`complete(system, user, timeout) -> 原始文本`；
JSON 片段（adjustments/fingers）由 `parse_reply` 统一解析，失败退化为纯文本。
"""
from __future__ import annotations

import json
import re
import shlex
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

from .. import secrets

APPLY_FIELDS = ("focus_tags", "daily_target", "deadline", "exam_cadence", "max_new_per_day")


class CoachError(RuntimeError):
    """教练后端错误（面向用户的友好信息）。"""


class CoachProvider:
    name = "local"

    def complete(self, system: str, user: str, timeout: int = 60) -> str:
        raise NotImplementedError


class HttpCoach(CoachProvider):
    """stdlib urllib 调 OpenAI 兼容 /chat/completions（默认 DeepSeek）。"""

    name = "http"

    def __init__(self, base_url: str, model: str, api_key: str):
        self.base_url = (base_url or "https://api.deepseek.com").rstrip("/")
        self.model = model or "deepseek-chat"
        self.api_key = api_key

    def complete(self, system: str, user: str, timeout: int = 60) -> str:
        body = json.dumps({
            "model": self.model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "temperature": 0.3,
            "max_tokens": 1600,
            "stream": False,
        }).encode("utf-8")
        req = urllib.request.Request(
            self.base_url + "/chat/completions", data=body,
            headers={"Content-Type": "application/json",
                     "Authorization": "Bearer " + self.api_key},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code in (401, 403):
                raise CoachError("模型服务拒绝了 API key（401/403）：请在设置里检查 key 是否正确、账户是否有余额。") from exc
            if exc.code == 429:
                raise CoachError("模型服务限流（429）：稍后再试，或先用本地规则版。") from exc
            raise CoachError(f"模型服务返回 HTTP {exc.code}。") from exc
        except urllib.error.URLError as exc:
            raise CoachError(f"连不上模型服务：{exc.reason}。检查网络/代理，或改用本地规则版。") from exc
        except TimeoutError as exc:
            raise CoachError("模型服务超时：稍后再试。") from exc
        try:
            return str(data["choices"][0]["message"]["content"])
        except (KeyError, IndexError, TypeError) as exc:
            raise CoachError("模型服务响应格式异常（缺少 choices）。") from exc


class DshCoach(CoachProvider):
    """子进程调 dsh（DeepSeek Harness），key 由 dsh 自己管。

    命令模板可配：`coach_dsh_cmd` + `coach_dsh_args`，args 里的
    `{prompt_file}` 会被替换为临时 prompt 文件路径（避免命令行长度/转义问题）。
    stdout 即回复文本（JSON 契约由 parse_reply 解析）。
    """

    name = "dsh"

    def __init__(self, cmd: str, args: str):
        self.cmd = cmd
        self.args = shlex.split(args or "")

    def complete(self, system: str, user: str, timeout: int = 60) -> str:
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write(system + "\n\n" + user)
            prompt_file = fh.name
        try:
            argv = [self.cmd] + [a.replace("{prompt_file}", prompt_file) for a in self.args]
            try:
                proc = subprocess.run(argv, capture_output=True, timeout=timeout, text=True,
                                      encoding="utf-8", errors="replace")
            except subprocess.TimeoutExpired as exc:
                raise CoachError("dsh 超时：稍后再试。") from exc
            except OSError as exc:
                raise CoachError(f"无法启动 dsh：{exc}") from exc
            if proc.returncode != 0:
                tail = (proc.stderr or proc.stdout or "").strip()[-300:]
                raise CoachError(f"dsh 退出码 {proc.returncode}：{tail}")
            return (proc.stdout or "").strip()
        finally:
            try:
                Path(prompt_file).unlink()
            except OSError:
                pass


class LocalCoach(CoachProvider):
    """规则版标记：实际渲染在 coach.local，永远可用、零成本。"""

    name = "local"


def dsh_available(cfg: dict) -> bool:
    return bool(shutil.which(cfg.get("coach_dsh_cmd") or "dsh"))


def resolve(cfg: dict, api_key: str | None = None) -> CoachProvider:
    """auto：dsh 可执行 → DshCoach；否则有 key → HttpCoach；否则 LocalCoach。"""
    choice = cfg.get("coach_provider") or "auto"
    key = secrets.get_api_key() if api_key is None else api_key
    if choice in ("auto", "dsh"):
        cmd = cfg.get("coach_dsh_cmd") or "dsh"
        if shutil.which(cmd):
            return DshCoach(cmd, cfg.get("coach_dsh_args") or "")
        if choice == "dsh":
            raise CoachError(f"找不到 dsh 可执行文件：{cmd}（可在设置里改命令或切回 auto）")
    if choice in ("auto", "http"):
        if key:
            return HttpCoach(cfg.get("coach_base_url") or "https://api.deepseek.com",
                             cfg.get("coach_model") or "deepseek-chat", key)
        if choice == "http":
            raise CoachError("尚未配置 API key：请在设置里手动输入（不会明文回显）。")
    if choice == "local":
        return LocalCoach()
    return LocalCoach()


_JSON_BLOCK = re.compile(r"```json\s*(\{[\s\S]*?\})\s*```")


def parse_reply(text: str) -> dict:
    """从回复里提取 ```json {"adjustments":..., "fingers":...}```；失败退化纯文本。"""
    content = text or ""
    adjustments = None
    fingers: list[str] = []
    matches = list(_JSON_BLOCK.finditer(content))
    if matches:
        block = matches[-1]
        try:
            obj = json.loads(block.group(1))
        except ValueError:
            obj = None
        if isinstance(obj, dict):
            raw_adj = obj.get("adjustments")
            if isinstance(raw_adj, dict):
                adjustments = {k: v for k, v in raw_adj.items() if k in APPLY_FIELDS} or None
            raw_f = obj.get("fingers")
            if isinstance(raw_f, list):
                fingers = [str(t) for t in raw_f if isinstance(t, str) and 0 < len(t) <= 32][:8]
            content = (content[:block.start()] + content[block.end():]).strip()
    return {"content": content.strip(), "adjustments": adjustments, "fingers": fingers}