"""在线兜底抽题（DESIGN_v3 §3.3）：全题库随机抽 → 同一套入池闸门 → 本地缓存。

抽到的题与精选题池走完全相同的闸门（io 白名单 / 片段可编译 / 期望只取题面原文），
原始数据与题目结构缓存进 data/online_cache.json（gitignore），并注册进
problem_source 的在线 overlay，判题链路才能按 slug 找到原始数据。
"""
from __future__ import annotations

import json
import random

from . import problem_source
from .config import DATA

CACHE = DATA / "online_cache.json"
DIFF_EN = {"简单": "EASY", "中等": "MEDIUM", "困难": "HARD"}


def _load_cache() -> dict:
    try:
        data = json.loads(CACHE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_cache(cache: dict) -> None:
    tmp = CACHE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(cache, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(CACHE)


def load_into_source() -> int:
    """服务启动时把缓存里的在线题注册进题源 overlay。"""
    n = 0
    for entry in _load_cache().values():
        problem, raw = entry.get("problem"), entry.get("raw")
        if problem and raw:
            problem_source.register_online(problem, raw)
            n += 1
    return n


def _problem_from_raw(pid: int, slug: str, raw: dict, io: dict, order: int) -> dict:
    from tools import build_exam_pool as bp

    content = raw.get("translatedContent") or ""
    topics = [t.get("translatedName") or t.get("name") for t in raw.get("topicTags", []) if t]
    return {
        "id": pid, "slug": slug,
        "title": (raw.get("translatedTitle") or "").strip() or slug,
        "title_en": "",
        "difficulty": bp.DIFF_CN.get(raw.get("difficulty", ""), "中等"),
        "group": topics[0] if topics else "精选题库",
        "group_order": 0, "order": order,
        "link": f"https://leetcode.cn/problems/{slug}/",
        "description": bp.description_of(content),
        "constraints": bp.constraints_of(content),
        "topics": topics, "io": io,
    }


def draw(difficulty_cn: str, exclude: set[int], tries: int = 8) -> dict:
    """随机抽一道通过闸门的题；失败抛 ValueError（提示可切精选池）。"""
    from tools import build_exam_pool as bp

    diff = DIFF_EN.get(difficulty_cn)
    if not diff:
        raise ValueError(f"未知难度 {difficulty_cn}")
    cache = _load_cache()
    last = ""
    for _ in range(tries):
        try:
            head = bp._gql(bp.PROBLEMSET_QUERY, {
                "categorySlug": "", "skip": 0, "limit": 1,
                "filters": {"difficulty": diff},
            }, "problemsetQuestionList")["data"]["problemsetQuestionList"]
            total = int(head.get("total") or 0)
            if total <= 0:
                raise RuntimeError("题库总数为 0")
            skip = random.randrange(total)
            page = bp._gql(bp.PROBLEMSET_QUERY, {
                "categorySlug": "", "skip": skip, "limit": 1,
                "filters": {"difficulty": diff},
            }, "problemsetQuestionList")["data"]["problemsetQuestionList"]
            questions = (page or {}).get("questions") or []
        except Exception as exc:  # noqa: BLE001 - 网络失败换下一次
            last = f"网络/接口错误：{exc}"
            continue
        for q in questions:
            slug = q.get("titleSlug")
            pid = int(q.get("frontendQuestionId") or 0)
            if not slug or q.get("paidOnly") or pid in exclude:
                continue
            entry = cache.get(slug)
            if entry:
                raw = entry["raw"]
            else:
                try:
                    fetched = bp.fetch_question(slug, retries=1)
                except RuntimeError as exc:
                    last = str(exc)
                    continue
                raw = {
                    "metaData": fetched["metaData"],
                    "codeSnippets": fetched["codeSnippets"],
                    "translatedContent": fetched.get("translatedContent") or "",
                    "translatedTitle": fetched.get("translatedTitle") or "",
                    "exampleTestcases": fetched.get("exampleTestcases") or "",
                    "topicTags": fetched.get("topicTags") or [],
                    "difficulty": fetched["difficulty"],
                    "questionFrontendId": fetched["questionFrontendId"],
                }
            problem_source.register_online_raw(slug, raw)
            problem, reason = bp.gate(pid, slug, raw)
            if problem is None:
                last = reason
                continue
            full = _problem_from_raw(pid, slug, raw, problem["io"], 0)
            cache[slug] = {"raw": raw, "problem": full}
            _save_cache(cache)
            problem_source.register_online(full, raw)
            return full
    raise ValueError(f"在线抽题失败（{tries} 次尝试）：{last or '无可用题'}。可切换「精选池」离线考试。")