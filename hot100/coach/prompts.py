"""教练 prompt 构造：题面/IO/约束 + 代码 + 运行指标 + 失败用例 + 指纹统计。"""
from __future__ import annotations

import json

SYSTEM = (
    "你是一位资深算法面试教练，负责复盘学员的刷题代码。要求：\n"
    "1. 用中文 markdown 输出，语气直接、具体、可执行，不空泛夸奖；\n"
    "2. 点评必须引用代码里的真实细节与给出的运行数据，不编造没看到的内容；\n"
    "3. 不要直接给出完整正确代码，指出方向与关键步骤即可；\n"
    "4. 训练建议恰好 3 条，每条一句话、可当天执行。"
)

REVIEW_SUFFIX = (
    "\n输出结构：\n## 代码质量\n（正确性/复杂度/风格/边界，引用具体行或变量）\n"
    "## 思路点评\n（对照题意评价解法方向）\n## 训练建议\n（恰好 3 条）\n"
    "最后可选输出一个 ```json 代码块：{\"adjustments\": {...}, \"fingers\": [...]}。\n"
    "adjustments 只允许字段：focus_tags(专题名数组)、daily_target(每日题数)、"
    "deadline(YYYY-MM-DD)、exam_cadence(考试频率建议文本)、max_new_per_day(1-12 整数)；"
    "没有充分依据就省略 adjustments。\n"
    "fingers 是失败归因标签数组，可选：boundary/complexity/api_misuse/format/"
    "wrong_answer/pattern_miss。"
)


def _clip(text: str, limit: int) -> str:
    text = text or ""
    return text if len(text) <= limit else text[:limit] + "\n…（已截断）"


def _problem_block(problem: dict) -> str:
    io = problem.get("io") or {}
    lines = [
        f"题目：#{problem['id']} {problem['title']}（{problem.get('difficulty', '')} · {problem.get('group', '')}）",
        "题意：\n" + _clip(problem.get("description") or "", 1500),
        "约束：\n" + "\n".join("- " + str(c) for c in (problem.get("constraints") or [])[:10]),
        "输入格式：\n" + "\n".join("- " + str(d) for d in (io.get("input_doc") or [])),
        "输出格式：\n" + "\n".join("- " + str(d) for d in (io.get("output_doc") or [])),
    ]
    return "\n".join(lines)


def _failed_block(failed: list[dict]) -> str:
    if not failed:
        return "失败用例：无（全部通过）。"
    lines = ["失败用例（编号 / 输入 / 错误摘要）："]
    for r in failed[:5]:
        lines.append(
            f"- 用例 {r.get('index')} [{r.get('status')}] 输入：{_clip(str(r.get('input') or ''), 200)}"
            + (f" 错误：{_clip(str(r.get('detail') or ''), 300)}" if r.get("detail") else "")
        )
    return "\n".join(lines)


def build_review(ctx: dict) -> tuple[str, str]:
    m = ctx.get("metrics") or {}
    counts = ctx.get("finger_counts") or []
    user = "\n\n".join([
        _problem_block(ctx["problem"]),
        f"代码模式：{ctx.get('mode')}（acm=完整程序含输入输出，core=力扣签名）",
        "学员代码：\n```python\n" + _clip(ctx.get("code") or "", 12000) + "\n```",
        f"本次运行：通过 {m.get('passed', '?')}/{m.get('total', '?')}，通过率 {m.get('pass_rate', '?')}%，"
        f"总耗时 {m.get('total_ms', '?')}ms，平均 {m.get('avg_ms', '?')}ms，最大 {m.get('max_ms', '?')}ms"
        + ("，判题超时被终止" if m.get("interrupted") else ""),
        _failed_block(ctx.get("failed") or []),
        "近 14 天失败指纹统计：" + (json.dumps(counts, ensure_ascii=False) if counts else "暂无"),
        REVIEW_SUFFIX,
    ])
    return SYSTEM, user


def build_report(ctx: dict) -> tuple[str, str]:
    kind = ctx.get("kind")
    if kind == "exam":
        data = ctx["data"]
        parts = [f"模拟考试复盘：得分 {data.get('score')}，总通过 {data.get('passed')}/{data.get('total')}，"
                 f"用时 {round((data.get('elapsed_sec') or 0) / 60)} 分钟"
                 + ("，超时提交" if data.get("late") else "")]
        for p in data.get("problems") or []:
            parts.append(
                f"### #{p['problem_id']} {p['title']}（{p.get('difficulty', '')}）\n"
                f"通过率 {p.get('pass_rate')}%（{p.get('passed')}/{p.get('total')}）\n"
                "代码：\n```python\n" + _clip(p.get("code") or "（未作答）", 6000) + "\n```")
        parts.append("输出：## 总体评价\n## 逐题点评\n## 训练建议\n（3 条）\n"
                     "最后可选 ```json {\"adjustments\": {...}}（字段同代码点评）。")
    else:
        data = ctx["data"]
        parts = [
            f"手撕面试复盘：#{data.get('problem_id')} {data.get('title')}",
            f"通过率 {data.get('pass_rate')}%（{data.get('passed')}/{data.get('total')}），"
            f"用时 {round((data.get('elapsed_sec') or 0) / 60)} 分钟，运行 {data.get('runs')} 次，"
            f"首跑 {data.get('first_run_sec')} 秒，印象分 {data.get('impression')}",
            "口述思路：\n" + _clip(data.get("outline_text") or "（未填写）", 800),
            "代码：\n```python\n" + _clip(data.get("code") or "", 8000) + "\n```",
            "追问记录：\n" + "\n".join(
                f"- 问：{q.get('q')} 答：{_clip(q.get('a') or '', 300)}（{q.get('score')} 分）"
                for q in (data.get("qa") or [])) or "（无追问记录）",
            "输出：## 面试官视角评价\n## 代码与思路\n## 训练建议\n（3 条）\n"
            "最后可选 ```json {\"adjustments\": {...}}。",
        ]
    return SYSTEM, "\n\n".join(parts)


def build_followups(ctx: dict) -> tuple[str, str]:
    data = ctx["data"]
    user = "\n\n".join([
        f"面试题目：#{data.get('problem_id')} {data.get('title')}",
        "学员口述思路：\n" + _clip(data.get("outline_text") or "", 600),
        "学员代码：\n```python\n" + _clip(data.get("code") or "", 6000) + "\n```",
        f"运行结果：通过率 {data.get('pass_rate')}%，运行 {data.get('runs')} 次。",
        "请以面试官身份提出恰好 3 个追问，分别覆盖：复杂度与优化空间、边界条件、"
        "题目变式（改条件/改数据结构）。每行一个，格式「1. 问题」，不要输出其他内容。",
    ])
    return SYSTEM, user


def build_followup_score(ctx: dict) -> tuple[str, str]:
    user = "\n\n".join([
        f"面试题目：{ctx.get('title', '')}",
        "学员代码：\n```python\n" + _clip(ctx.get("code") or "", 4000) + "\n```",
        f"面试官追问：{ctx.get('question')}",
        f"学员回答：{_clip(ctx.get('answer') or '', 1200)}",
        "请评估回答质量，只输出一个 ```json 代码块：{\"score\": 0到100整数, \"comment\": \"一句话点评\"}。"
        "评分依据：是否答到点上、复杂度表述是否准确、边界是否覆盖；空泛或答非所问给低分。",
    ])
    return SYSTEM, user