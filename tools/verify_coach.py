"""P5 验收（二）：教练后端离线验证（临时库 + 临时 secrets，不碰真实数据、不发网络请求）。

用法：python -m tools.verify_coach
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hot100 import coach, problem_source, secrets  # noqa: E402
from hot100.coach import provider as prov  # noqa: E402
from hot100.config import DEFAULT_CONFIG  # noqa: E402
from hot100.store import Store  # noqa: E402

FAILS: list[str] = []
CHECKS = 0


def check(cond: bool, label: str, detail: str = "") -> None:
    global CHECKS
    CHECKS += 1
    if cond:
        print(f"  ok   {label}")
    else:
        print(f"  FAIL {label}{(' — ' + detail) if detail else ''}")
        FAILS.append(label)


def fake_result(pass_rate=0.0):
    rows = [{"index": 1, "status": "fail", "ok": False, "input": "[]", "expected": "[]",
             "actual": "[1]", "detail": "", "ms": 1.0}]
    return {"results": rows, "metrics": {
        "total": 1, "passed": 0, "failed": 1, "errors": 0, "pass_rate": pass_rate,
        "total_ms": 1.0, "avg_ms": 1.0, "max_ms": 1.0, "interrupted": False}}


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="hot100-coach-"))
    store = Store(tmp / "state.db")
    cfg = dict(DEFAULT_CONFIG)
    problem = problem_source.core().get(1)

    print("== parse_reply JSON 契约")
    text = '点评正文\n```json\n{"adjustments": {"max_new_per_day": 5, "bogus": 1}, "fingers": ["boundary", 3]}\n```'
    p = prov.parse_reply(text)
    check(p["adjustments"] == {"max_new_per_day": 5}, f"白名单过滤 {p['adjustments']}")
    check(p["fingers"] == ["boundary"], f"fingers 只收字符串 {p['fingers']}")
    check("点评正文" in p["content"] and "```" not in p["content"], "json 块从正文剥离")
    p2 = prov.parse_reply("正文\n```json\n{broken}\n```")
    check(p2["adjustments"] is None and "broken" in p2["content"], "坏 JSON 退化纯文本")
    p3 = prov.parse_reply("没有块")
    check(p3 == {"content": "没有块", "adjustments": None, "fingers": []}, "无块原样返回")

    print("== resolve 三层")
    check(prov.resolve(cfg, api_key="").name == "local", "auto 无 key 无 dsh → local")
    check(prov.resolve(cfg, api_key="sk-test1234").name == "http", "auto 有 key → http")
    check(prov.resolve({**cfg, "coach_provider": "local"}, api_key="sk-x").name == "local", "强制 local")
    try:
        prov.resolve({**cfg, "coach_provider": "http"}, api_key="")
        check(False, "强制 http 无 key 应报错")
    except prov.CoachError:
        check(True, "强制 http 无 key 报错")

    print("== secrets 与掩码")
    sp = tmp / "secrets.json"
    orig_path = secrets.secrets_path
    secrets.secrets_path = lambda: sp
    secrets.set_api_key("sk-abcd1234efgh")
    check(secrets.get_api_key() == "sk-abcd1234efgh", "写入后可读（本地文件）")
    mask = secrets.key_mask(secrets.get_api_key())
    check(mask == "****efgh" and "abcd" not in mask, f"掩码只露末 4 位 {mask}")
    check("coach_api_key" not in DEFAULT_CONFIG, "key 不在 config 字段里")
    saved = json.loads(sp.read_text(encoding="utf-8"))
    check("coach_api_key" in saved, "key 存在 secrets.json")

    print("== 本地规则版点评 + 缓存")
    cfg_local = {**cfg, "coach_provider": "local"}
    r1 = coach.review(store, cfg_local, problem, "acm", "def solve(nums, target):\n    return [0, 0]\n", fake_result())
    check(r1["provider"] == "local" and "本地规则版" in r1["content"], "local 点评带标注")
    check("## 代码质量" in r1["content"] and "## 训练建议" in r1["content"], "四节结构")
    r2 = coach.review(store, cfg_local, problem, "acm", "def solve(nums, target):\n    return [0, 0]\n", fake_result())
    check(r2["cached"] is True, "同代码 hash 命中缓存")
    r3 = coach.review(store, cfg_local, problem, "acm", "def solve(nums, target):\n    return [1, 1]\n", fake_result())
    check(r3["cached"] is False, "代码变化不命中缓存")
    check(store.coach_calls_today() == 0, "local 不计模型调用")

    print("== http 路：同意门槛 / 指纹回写 / 每日上限")
    cfg_http = {**cfg, "coach_provider": "http"}
    try:
        coach.review(store, cfg_http, problem, "acm", "code-a", fake_result())
        check(False, "未同意应拒绝")
    except ValueError as exc:
        check("隐私" in str(exc), f"未同意拒绝并提示 {exc}")
    store.set_meta("coach_consent", "1")
    canned = '模型点评\n```json\n{"adjustments": {"focus_tags": ["哈希"]}, "fingers": ["pattern_miss"]}\n```'
    orig_complete = prov.HttpCoach.complete
    prov.HttpCoach.complete = lambda self, system, user, timeout=60: canned
    try:
        h1 = coach.review(store, cfg_http, problem, "acm", "code-b", fake_result())
        check(h1["provider"] == "http" and h1["cached"] is False, "http 点评成功")
        check(h1["fingers"] == ["pattern_miss"], "fingers 解析")
        fp = store.fingerprint_counts()
        check(any(f["tag"] == "pattern_miss" for f in fp), f"教练指纹回写 {fp}")
        check(store.coach_calls_today() == 1, "模型调用计数 1")
        h2 = coach.review(store, cfg_http, problem, "acm", "code-b", fake_result())
        check(h2["cached"] is True and store.coach_calls_today() == 1, "缓存命中不重复花钱")
        cfg_cap = {**cfg_http, "coach_max_per_day": 1}
        h3 = coach.review(store, cfg_cap, problem, "acm", "code-c", fake_result())
        check(h3["provider"] == "local" and "上限" in h3["note"], f"超上限降级 local {h3['note']}")
    finally:
        prov.HttpCoach.complete = orig_complete

    print("== 追问与评分（local）")
    iv_data = {"interview_id": 1, "problem_id": 1, "title": problem["title"],
               "pass_rate": 100.0, "runs": 1, "outline_text": "哈希表", "code": "x=1"}
    f1 = coach.followups(store, cfg_local, iv_data)
    check(len(f1["questions"]) == 3, f"3 个追问 {len(f1['questions'])}")
    f2 = coach.followups(store, cfg_local, iv_data)
    check(f2["cached"] is True, "追问缓存")
    s1 = coach.followup_score(store, cfg_local, {"answer": "", "question": "q"})
    check(s1["score"] == 0.0 and s1["provider"] == "local", "空回答 0 分")
    s2 = coach.followup_score(store, cfg_local, {"answer": "时间 O(n)，空间 O(n)，空数组返回 []", "question": "q"})
    check(s2["score"] == 80.0, "完整回答 80 分（规则版）")

    print("== apply 白名单")
    out = coach.apply(store, cfg, {"focus_tags": ["哈希", "双指针"], "daily_target": 4,
                                   "exam_cadence": "每周两场", "bogus": 9})
    check(set(out["applied"]) == {"focus_tags", "daily_target", "exam_cadence"}, f"白名单过滤 {out['applied']}")
    check(store.get_meta("coach_focus_tags") == '["哈希", "双指针"]', "focus_tags 写 meta")
    check(not out["config_changed"], "meta 字段不动 config")
    import hot100.config as config_mod
    fake_cfg = dict(DEFAULT_CONFIG)
    orig_load, orig_save = config_mod.load_config, config_mod.save_config
    config_mod.load_config = lambda: dict(fake_cfg)
    config_mod.save_config = lambda c: fake_cfg.update(c)
    try:
        out2 = coach.apply(store, cfg, {"max_new_per_day": 5, "deadline": "2026-12-31"})
        check(out2["config_changed"] and fake_cfg["max_new_per_day"] == 5, "config 字段写入")
        try:
            coach.apply(store, cfg, {"max_new_per_day": 99})
            check(False, "越界应拒绝")
        except ValueError:
            check(True, "max_new_per_day 越界拒绝")
    finally:
        config_mod.load_config, config_mod.save_config = orig_load, orig_save

    print("== status 不泄 key")
    st = coach.status(store, cfg_http)
    check(st["key_set"] and st["key_mask"] == "****efgh", "status 只回掩码")
    check("sk-abcd1234efgh" not in json.dumps(st, ensure_ascii=False), "status 无明文 key")
    secrets.secrets_path = orig_path

    print(f"\nP5 教练检查项：{CHECKS}，失败：{len(FAILS)}")
    for item in FAILS:
        print(f"  - {item}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())