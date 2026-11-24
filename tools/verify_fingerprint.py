"""P5 验收（一）：失败指纹规则、判重、迁移排题与 tag 连击（临时库，不碰真实 state.db）。

用法：python -m tools.verify_fingerprint
"""
from __future__ import annotations

import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hot100 import fingerprint, planner, problem_source  # noqa: E402
from hot100.store import Store, now_iso  # noqa: E402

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


def row(index, status, inp="nums = [1,2,3]", expected="[3]", actual="[0]", detail="", ms=1.0):
    return {"index": index, "status": status, "ok": status == "pass", "input": inp,
            "expected": expected, "actual": actual, "detail": detail, "ms": ms}


def result(rows, **over):
    passed = sum(1 for r in rows if r["status"] == "pass")
    times = [r["ms"] for r in rows if r["status"] in ("pass", "fail")]
    m = {"total": len(rows), "passed": passed, "failed": sum(1 for r in rows if r["status"] == "fail"),
         "errors": sum(1 for r in rows if r["status"] in ("error", "timeout")),
         "pass_rate": round(passed * 100 / len(rows), 1) if rows else 0,
         "avg_ms": round(sum(times) / len(times), 1) if times else 0,
         "max_ms": max(times) if times else 0, "total_ms": sum(times), "interrupted": False}
    m.update(over)
    return {"results": rows, "metrics": m}


def tags(fingers):
    return {f["tag"] for f in fingers}


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="hot100-fp-"))
    store = Store(tmp / "state.db")
    problem = {"id": 1, "group": "哈希", "topics": ["哈希表"]}

    print("== AST 信号")
    code = "def f(n):\n    for i in range(n):\n        for j in range(n):\n            for k in range(n):\n                pass\n    return sorted(n)\n"
    s = fingerprint.ast_signals(code)
    check(s["max_loop_depth"] == 3 and s["uses_sort"], f"三层循环+排序 {s}")
    rec = fingerprint.ast_signals("def g(n):\n    return g(n-1)\n")
    check(rec["recursive"], "递归识别")
    check(fingerprint.ast_signals("def broken(:")["max_loop_depth"] == 0, "语法错误返回空信号")

    print("== 规则归因")
    check(fingerprint.rule_fingers(problem, "acm", "", result([row(1, "pass")])) == [], "全过无指纹")
    f = fingerprint.rule_fingers(problem, "acm", "", result([row(1, "fail", inp="[]", expected="[]")]))
    check("boundary" in tags(f), f"空输入失败 → boundary {tags(f)}")
    f = fingerprint.rule_fingers(problem, "acm", "", result([row(1, "timeout", ms=0)]))
    check("complexity" in tags(f), f"超时 → complexity {tags(f)}")
    f = fingerprint.rule_fingers(problem, "acm", "", result(
        [row(1, "pass", ms=1), row(2, "fail", ms=50)], avg_ms=5, max_ms=50))
    check("complexity" in tags(f), f"max>5×avg → complexity {tags(f)}")
    f = fingerprint.rule_fingers(problem, "acm", "", result(
        [row(1, "error", detail="AttributeError: 'NoneType' object has no attribute 'next'")]))
    check("api_misuse" in tags(f), f"节点报错 → api_misuse {tags(f)}")
    f = fingerprint.rule_fingers(problem, "acm", "", result(
        [row(1, "fail", expected="[1,2]", actual="[1, 2]")]))
    check("format" in tags(f), f"仅空白差异 → format {tags(f)}")
    f = fingerprint.rule_fingers(problem, "acm", "", result(
        [row(1, "fail", expected="[3]", actual="[9]")]))
    check("wrong_answer" in tags(f), f"一般答案错 → wrong_answer {tags(f)}")

    print("== 写入与判重")
    r = result([row(1, "fail", inp="[]", expected="[]")])
    t1 = fingerprint.record_run_fingers(store, problem, "acm", "", r)
    t2 = fingerprint.record_run_fingers(store, problem, "acm", "", r)
    check(t1 == ["boundary"] and t2 == ["boundary"], "两次都返回 boundary")
    counts = store.fingerprint_counts()
    check(counts == [{"tag": "boundary", "n": 1}], f"同题同 tag 同日只记一条 {counts}")

    print("== 迁移排题")
    problems = [
        {"id": 1, "order": 0, "group": "哈希", "topics": ["哈希表"]},
        {"id": 2, "order": 1, "group": "哈希", "topics": ["哈希表"]},
        {"id": 3, "order": 2, "group": "链表", "topics": ["链表"]},
    ]
    store.sync_problems(problems)
    store.fingerprint_add(1, "complexity", "慢", "rule")
    cand = fingerprint.transfer_candidate(store, problems, "2099-01-01")
    check(cand == 2, f"失败集中专题挑同组未完成题（实际 {cand}）")
    cfg = {"deadline": "2099-01-10", "session_start": "19:30", "session_end": "23:00",
           "new_slot_minutes": 25, "review_slot_minutes": 15,
           "max_reviews_per_day": 2, "max_new_per_day": 7}
    summary = planner.ensure_day(store, problems, cfg, "2099-01-01")
    kinds = {(r["problem_id"], r["kind"]) for r in summary["items"]}
    check((2, "extra") in kinds, f"ensure_day 自动插入迁移 extra {kinds}")
    again = planner.ensure_day(store, problems, cfg, "2099-01-01")
    check(sum(1 for r in again["items"] if r["kind"] == "extra") == 1, "已有计划不重复插入")

    print("== tag 连击（用真实题库同组题）")
    core = problem_source.core().all()
    groups: dict[str, list] = {}
    for p in core:
        groups.setdefault(p["group"], []).append(p)
    pair = next((ps for ps in groups.values() if len(ps) >= 2), None)
    check(pair is not None, "找到同组题对")
    if pair:
        a, b = pair[0], pair[1]
        with store.conn() as c:
            c.execute(
                "INSERT INTO code_runs(problem_id, mode, passed, total, errors, pass_rate, total_ms, created_at) "
                "VALUES (?, 'acm', 3, 3, 0, 100, 5, ?)", (a["id"], now_iso()))
        check(fingerprint.tag_streak_ok(store, b), "同组上一题全过 → 连击成立")
        other = next(p for p in core if p["group"] != a["group"]
                     and not set(p.get("topics") or []) & set(a.get("topics") or []))
        check(not fingerprint.tag_streak_ok(store, other), "不同组不同标签 → 不成立")
        with store.conn() as c:
            c.execute("UPDATE code_runs SET created_at=?",
                      ((datetime.now() - timedelta(days=8)).isoformat(sep=" "),))
        check(not fingerprint.tag_streak_ok(store, b), "超过 7 天 → 不成立")

    print(f"\nP5 指纹检查项：{CHECKS}，失败：{len(FAILS)}")
    for item in FAILS:
        print(f"  - {item}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())