"""教练连通性自检（DESIGN_v3 §9）：python -m tools.coach_selftest

- local：直接通过（规则版永远可用）；
- http：需要先在仪表盘设置里手动输入 API key，发一条最小 prompt 验证连通；
- dsh：需要 coach_dsh_cmd 可执行。
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hot100 import coach, secrets  # noqa: E402
from hot100.config import load_config  # noqa: E402
from hot100.store import Store  # noqa: E402


def main() -> int:
    cfg = load_config()
    store = Store()
    st = coach.status(store, cfg)
    print(f"当前后端：{st['provider']}（请求 {st['requested']}）")
    print(f"key：{'已配置 ' + st['key_mask'] if st['key_set'] else '未配置'} · dsh 可用：{st['dsh_available']}")
    print(f"今日模型调用：{st['calls_today']}/{st['max_per_day']} · 隐私同意：{st['consent']}")
    try:
        provider = coach.resolve(cfg)
    except coach.CoachError as exc:
        print(f"FAIL 后端解析失败：{exc}")
        return 1
    if provider.name == "local":
        print("ok   本地规则版可用（无需网络）。配置 key 或 dsh 后可升级。")
        return 0
    if provider.name == "http" and store.get_meta("coach_consent") != "1":
        print("FAIL 尚未在设置里确认隐私同意，拒绝发送测试请求。")
        return 1
    try:
        text = provider.complete("你是连通性测试。", "只回复两个字母：OK", int(cfg.get("coach_timeout") or 60))
    except coach.CoachError as exc:
        print(f"FAIL {exc}")
        return 1
    print(f"ok   收到回复：{text.strip()[:80]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())