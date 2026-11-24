"""本地规则版教练（最终兜底）：AST 统计 + 用例归因，零成本、永远可用。

输出头部明确标注「本地规则版」，与模型版区分。
"""
from __future__ import annotations

from .. import fingerprint

ADVICE = {
    "boundary": "先写空输入、单元素、极值三类用例再动手，今天挑 2 道旧题只补边界。",
    "complexity": "动手前先按数据规模估复杂度上限；把嵌套循环改成哈希/前缀和/双指针各练 1 题。",
    "api_misuse": "重读链表/树节点类的字段与构造方式，默写一遍 dummy 头节点与递归出口。",
    "format": "对照输出格式逐字符检查分隔符与空行，打印 repr 对比期望。",
    "wrong_answer": "重新逐句读题，手算样例 1 的每一步，确认状态定义与转移再写代码。",
    "pattern_miss": "把这类题的典型模式（滑窗/单调栈/区间 DP 等）各做一道基础题建立模板。",
}


def _signals_lines(signals: dict) -> list[str]:
    lines = [
        f"- 规模：{signals['lines']} 行，{signals['func_count']} 个函数，最长函数 {signals['max_func_lines']} 行",
        f"- 循环嵌套深度 {signals['max_loop_depth']}；排序：{'有' if signals['uses_sort'] else '无'}；"
        f"哈希结构：{'有' if signals['uses_hash'] else '无'}；递归：{'有' if signals['recursive'] else '无'}",
    ]
    if signals["max_func_lines"] > 60:
        lines.append("- 最长函数超过 60 行，建议拆分子函数，面试时更易口述。")
    if signals["max_loop_depth"] >= 3:
        lines.append("- 三层及以上循环通常意味着复杂度偏高，考虑降维（哈希/前缀和/单调结构）。")
    return lines


def render_review(ctx: dict) -> str:
    problem = ctx["problem"]
    m = ctx.get("metrics") or {}
    signals = fingerprint.ast_signals(ctx.get("code") or "")
    result = ctx.get("result")
    fingers = fingerprint.rule_fingers(problem, ctx.get("mode", "acm"), ctx.get("code") or "", result) if result else []
    tags = [f["tag"] for f in fingers]
    out = [
        "> **本地规则版 · 未配置模型**（设置里接入 DeepSeek/dsh 后可获得模型点评）",
        "",
        "## 代码质量",
        *_signals_lines(signals),
        f"- 运行：通过 {m.get('passed', '?')}/{m.get('total', '?')}（{m.get('pass_rate', '?')}%），"
        f"总耗时 {m.get('total_ms', '?')}ms，最大单用例 {m.get('max_ms', '?')}ms",
        "",
        "## 思路点评",
    ]
    if m.get("pass_rate", 0) >= 100:
        out.append("- 全部用例通过。方向正确；下一步关注复杂度是否最优、边界是否显式处理。")
    elif tags:
        for f in fingers:
            out.append(f"- **{fingerprint.TAG_LABEL.get(f['tag'], f['tag'])}**：{f['evidence']}")
    else:
        out.append("- 未全过且规则未能归因：建议手算失败样例，对照题意逐步检查。")
    out += ["", "## 训练建议"]
    advice = [ADVICE[t] for t in tags if t in ADVICE][:3]
    while len(advice) < 3:
        filler = [
            "限时 25 分钟重做本题，不看任何提示。",
            "把本题思路口述一遍（数据结构/复杂度/边界），录音回听。",
            "明天闭卷重写一遍，对比今天的代码差异。",
        ]
        for f in filler:
            if f not in advice:
                advice.append(f)
                break
    out += [f"{i}. {a}" for i, a in enumerate(advice[:3], 1)]
    return "\n".join(out)


def render_report(ctx: dict) -> str:
    data = ctx["data"]
    out = ["> **本地规则版 · 未配置模型**", ""]
    if ctx.get("kind") == "exam":
        out += ["## 总体评价",
                f"- 得分 {data.get('score')}，通过 {data.get('passed')}/{data.get('total')}，"
                f"用时 {round((data.get('elapsed_sec') or 0) / 60)} 分钟"
                + ("（超时提交）" if data.get("late") else ""),
                "", "## 逐题点评"]
        for p in data.get("problems") or []:
            rate = p.get("pass_rate")
            verdict = "全过，方向正确" if rate == 100 else (
                "部分通过：优先检查失败用例的边界与复杂度" if (rate or 0) > 0 else "未通过：先重读题意，手算样例")
            out.append(f"- #{p['problem_id']} {p['title']}：{rate}% —— {verdict}")
    else:
        out += ["## 面试官视角评价",
                f"- 通过率 {data.get('pass_rate')}%，运行 {data.get('runs')} 次，"
                f"首跑 {data.get('first_run_sec')} 秒，印象分 {data.get('impression')}",
                "- 一次成型（首跑即全过）是面试最强信号；运行次数多说明思路没先想清楚。",
                "", "## 代码与思路",
                "- 口述思路：" + ("已填写，建议对照代码检查是否一致" if (data.get("outline_text") or "").strip()
                                  else "未填写——面试必须先讲思路再动手"),
                "", "## 训练建议"]
    out += ["1. 失败题明天闭卷重做，先口述思路再写码。",
            "2. 每周至少一场限时考试，保持时间压力下的稳定性。",
            "3. 把失败归因记进备注，复习时先看归因再动手。"]
    return "\n".join(out)


def render_followups(ctx: dict) -> list[str]:
    return [
        "1. 你的解法时间/空间复杂度是多少？瓶颈在哪一步，能否优化？",
        "2. 空输入、单元素、全部相同/极值这些边界，你的代码分别会输出什么？",
        "3. 如果把数据规模放大 100 倍（或改成流式输入），你的解法要怎么改？",
    ]


def render_followup_score(answer: str) -> dict:
    text = (answer or "").strip()
    score = 80.0 if len(text) >= 20 else (40.0 if text else 0.0)
    return {"score": score, "comment": "本地规则版：按回答完整度粗评，配置模型后可获得语义评分。"}