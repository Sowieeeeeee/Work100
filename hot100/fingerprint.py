"""失败指纹（DESIGN_v3 §7.1）：把每次失败归因成可统计的 tag。

两条路：
- 规则路（离线，永远可用）：从判题结果 + AST 信号推断 boundary/complexity/
  api_misuse/format/wrong_answer；
- 模型路：教练在 JSON 片段里回 fingers（pattern_miss 等），source='coach'。

指纹驱动两件事：
1. 排题升级：近 7 天失败集中的专题，自动挑一道未完成的同组题插今日 extra 位；
2. 同 tag 连续 2 次通过 → +15 XP（tag_streak，按题判重）。
"""
from __future__ import annotations

import ast
import re
from datetime import datetime, timedelta

from .store import COMPLETE, Store

TAG_LABEL = {
    "boundary": "边界遗漏",
    "complexity": "复杂度超标",
    "api_misuse": "节点/接口误用",
    "format": "输出格式",
    "wrong_answer": "思路偏差",
    "pattern_miss": "模式识别（教练）",
}
RULE_TAGS = ("boundary", "complexity", "api_misuse", "format", "wrong_answer")


# ---------------------------------------------------------------- AST 信号
def ast_signals(code: str) -> dict:
    """静态统计：循环嵌套、排序、递归、函数规模。语法错误时返回空信号。"""
    out = {
        "max_loop_depth": 0, "uses_sort": False, "recursive": False,
        "func_count": 0, "max_func_lines": 0, "uses_hash": False, "lines": len(code.splitlines()),
    }
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return out

    def walk_loops(node, depth: int) -> None:
        for child in ast.iter_child_nodes(node):
            d = depth
            if isinstance(child, (ast.For, ast.While, ast.AsyncFor)):
                d = depth + 1
                out["max_loop_depth"] = max(out["max_loop_depth"], d)
            walk_loops(child, d)

    walk_loops(tree, 0)
    funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    out["func_count"] = len(funcs)
    for fn in funcs:
        end = getattr(fn, "end_lineno", fn.lineno) or fn.lineno
        out["max_func_lines"] = max(out["max_func_lines"], end - fn.lineno + 1)
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    out["uses_sort"] = "sorted" in names or "sort" in attrs
    out["uses_hash"] = bool(names & {"dict", "set", "defaultdict", "Counter"}) or "get" in attrs
    for fn in funcs:
        for node in ast.walk(fn):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == fn.name:
                out["recursive"] = True
    return out


# ---------------------------------------------------------------- 规则归因
_EMPTY_INPUT = re.compile(r"\[\s*\]|\[\s*0\s*\]|\[\s*1\s*\]|\"\"|''|\bnull\b|\bNone\b")


def _looks_edge(row: dict) -> bool:
    text = (row.get("input") or "").strip()
    expected = (row.get("expected") or "").strip()
    if len(text) <= 12 or _EMPTY_INPUT.search(text):
        return True
    return expected in ("", "[]", "0", "null", "None", '""', "-1")


def _norm(text: str) -> str:
    return re.sub(r"\s+", "", text or "")


def rule_fingers(problem: dict, mode: str, code: str, result: dict) -> list[dict]:
    """从一次未全过的判题结果推断失败指纹；全过时返回空列表。"""
    metrics = result.get("metrics") or {}
    rows = result.get("results") or []
    if metrics.get("pass_rate", 0) >= 100 or not rows:
        return []
    bad = [r for r in rows if r.get("status") != "pass"]
    if not bad:
        return []
    fingers: list[dict] = []
    signals = ast_signals(code)

    edge = [r for r in bad if _looks_edge(r)]
    if edge and len(edge) * 2 >= len(bad):
        fingers.append({
            "tag": "boundary",
            "evidence": "失败集中在空/单元素/极值用例：" + ",".join(str(r.get("index")) for r in edge[:6]),
        })

    timeouts = [r for r in bad if r.get("status") == "timeout"]
    avg, mx = metrics.get("avg_ms") or 0, metrics.get("max_ms") or 0
    slow = avg > 0 and mx > 5 * avg
    nested_sort = signals["max_loop_depth"] >= 3 and signals["uses_sort"]
    if timeouts or slow or nested_sort:
        why = []
        if timeouts:
            why.append("用例超时 " + ",".join(str(r.get("index")) for r in timeouts[:4]))
        if slow:
            why.append(f"最大耗时 {mx}ms 超过均值 {avg}ms 的 5 倍")
        if nested_sort:
            why.append(f"循环嵌套 {signals['max_loop_depth']} 层且使用排序")
        fingers.append({"tag": "complexity", "evidence": "；".join(why)})

    api = [r for r in bad if re.search(
        r"ListNode|TreeNode|Node|NoneType|attribute|AttributeError", str(r.get("detail") or ""))]
    if api:
        fingers.append({
            "tag": "api_misuse",
            "evidence": "节点/属性报错：" + ",".join(str(r.get("index")) for r in api[:4]),
        })

    fmt = [r for r in bad if r.get("status") == "fail"
           and _norm(r.get("actual")) == _norm(r.get("expected")) and _norm(r.get("actual"))]
    if fmt:
        fingers.append({
            "tag": "format",
            "evidence": "输出仅空白/分隔差异：" + ",".join(str(r.get("index")) for r in fmt[:4]),
        })

    covered = {id(r) for group in (edge, timeouts, api, fmt) for r in group}
    rest = [r for r in bad if r.get("status") == "fail" and id(r) not in covered]
    if rest:
        fingers.append({
            "tag": "wrong_answer",
            "evidence": "答案错误用例：" + ",".join(str(r.get("index")) for r in rest[:6]),
        })
    return fingers


def record_run_fingers(store: Store, problem: dict, mode: str, code: str, result: dict) -> list[str]:
    """练习运行未全过时写入规则指纹（同题同 tag 同日只记一条）。"""
    fingers = rule_fingers(problem, mode, code, result)
    for f in fingers:
        store.fingerprint_add(problem["id"], f["tag"], f["evidence"][:400], "rule")
    return [f["tag"] for f in fingers]


# ---------------------------------------------------------------- 调度升级
def transfer_candidate(store: Store, problems: list[dict], day: str) -> int | None:
    """近 7 天失败指纹 ≥2 的专题里，挑一道未完成、今天没排的同组题。"""
    counts = store.fingerprint_problem_counts(days=7)
    if not counts:
        return None
    by_id = {p["id"]: p for p in problems}
    group_score: dict[str, int] = {}
    for pid, n in counts.items():
        p = by_id.get(pid)
        if p and n >= 2:
            group_score[p["group"]] = group_score.get(p["group"], 0) + n
    if not group_score:
        return None
    best = max(group_score, key=lambda g: group_score[g])
    state = store.problems()
    for p in sorted((p for p in problems if p["group"] == best), key=lambda x: x["order"]):
        # 迁移 = 换一道同组题练；失败题本身由 retry 机制重排，不占迁移位。
        if p["id"] in counts:
            continue
        row = state.get(p["id"])
        if row and row["status"] in COMPLETE:
            continue
        if store.has_plan_for(day, p["id"]):
            continue
        return p["id"]
    return None


def tag_streak_ok(store: Store, problem: dict) -> bool:
    """上一次全过运行（7 天内、别的题）与本题同组或同标签 → 连续 2 次通过。"""
    prev = store.last_full_run(exclude_pid=problem["id"])
    if not prev:
        return False
    try:
        created = datetime.fromisoformat(prev["created_at"])
    except (TypeError, ValueError):
        return False
    if datetime.now() - created > timedelta(days=7):
        return False
    from . import problem_source

    other = problem_source.find_problem(prev["problem_id"])
    if not other:
        return False
    if other.get("group") and other["group"] == problem.get("group"):
        return True
    topics = set(problem.get("topics") or [])
    return bool(topics & set(other.get("topics") or []))