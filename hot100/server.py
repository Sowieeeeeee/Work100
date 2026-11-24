"""本地 HTTP 服务：仪表盘 API、计时状态与桌面提醒调度。"""
from __future__ import annotations

import ast
import html
import json
import logging
import random
import re
import socket
import threading
import webbrowser
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import coach, dashboard, fingerprint, judge, materials, motivation, notify, official, online_draw, planner, problem_source, secrets
from .bank import BANK
from .config import ROOT, load_config, save_config
from .store import COMPLETE, RESULT_LABEL, Store

log = logging.getLogger("hot100")

WEEK = "一二三四五六日"
CONFIG_FIELDS = (
    "deadline", "session_start", "session_end", "new_slot_minutes",
    "review_slot_minutes", "max_reviews_per_day", "max_new_per_day",
    "port", "notify", "open_dashboard",
    "coach_provider", "coach_base_url", "coach_model", "coach_timeout",
    "coach_dsh_cmd", "coach_dsh_args", "coach_max_per_day",
)


# ---------------------------------------------------------------- Markdown
def _link(match: re.Match) -> str:
    text, href = match.group(1), match.group(2)
    if href.startswith("../"):
        return text
    if href.startswith(("http://", "https://")):
        return f'<a href="{href}" target="_blank" rel="noreferrer">{text}</a>'
    return text


def inline_md(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", _link, text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", text)
    return text


def markdown_to_html(text: str) -> str:
    out: list[str] = []
    code: list[str] | None = None
    in_list = False
    in_olist = False
    para: list[str] = []

    def flush_para() -> None:
        if para:
            out.append("<p>" + inline_md(" ".join(para)) + "</p>")
            para.clear()

    def close_list() -> None:
        nonlocal in_list, in_olist
        if in_list:
            out.append("</ul>")
            in_list = False
        if in_olist:
            out.append("</ol>")
            in_olist = False

    for raw in text.splitlines():
        line = raw.rstrip()
        if line.strip().startswith("```"):
            if code is None:
                flush_para()
                close_list()
                code = []
            else:
                out.append("<pre><code>" + html.escape("\n".join(code)) + "</code></pre>")
                code = None
            continue
        if code is not None:
            code.append(raw)
            continue
        if not line.strip():
            flush_para()
            close_list()
            continue
        heading = re.match(r"^(#{1,3})\s+(.*)$", line)
        if heading:
            flush_para()
            close_list()
            level = len(heading.group(1))
            out.append(f"<h{level}>{inline_md(heading.group(2))}</h{level}>")
            continue
        if line.lstrip().startswith("- "):
            flush_para()
            if in_olist:
                close_list()
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append("<li>" + inline_md(line.lstrip()[2:]) + "</li>")
            continue
        ordered = re.match(r"^\s*\d+[\.、]\s+(.*)$", line)
        if ordered:
            flush_para()
            if in_list:
                close_list()
            if not in_olist:
                out.append("<ol>")
                in_olist = True
            out.append("<li>" + inline_md(ordered.group(1)) + "</li>")
            continue
        close_list()
        para.append(line.strip())
    flush_para()
    close_list()
    return "\n".join(out)


# ---------------------------------------------------------------- 应用
class App:
    def __init__(self) -> None:
        self.cfg = load_config()
        data = materials.load_problems()
        self.problems: list[dict] = data["problems"]
        self.by_id: dict[int, dict] = {p["id"]: p for p in self.problems}
        self.store = Store()
        self.store.sync_problems(self.problems)
        materials.ensure_all(create_solutions=True)
        online_draw.load_into_source()
        self.port = int(self.cfg["port"])
        self.lock = threading.Lock()

    # ---- 基础
    def reload_config(self) -> dict:
        self.cfg = load_config()
        return self.cfg

    def summary(self, day: str | None = None) -> dict:
        day = day or date.today().isoformat()
        return planner.ensure_day(self.store, self.problems, self.cfg, day)

    def problem_brief(self, pid: int) -> dict:
        p = self.by_id.get(pid, {})
        return {
            "id": pid,
            "title": p.get("title", f"题目 {pid}"),
            "slug": p.get("slug", ""),
            "difficulty": p.get("difficulty", ""),
            "group": p.get("group", ""),
        }

    def resolve_item(self, payload: dict):
        item_id = payload.get("item_id")
        if item_id:
            row = self.store.plan_item(int(item_id))
            if row:
                return row
        pid = payload.get("problem_id")
        if pid:
            for row in self.store.plan(date.today().isoformat()):
                if row["problem_id"] == int(pid):
                    return row
        return None

    def resolve_problem(self, payload: dict) -> dict | None:
        pid = payload.get("problem_id")
        if pid:
            return self.by_id.get(int(pid))
        row = self.resolve_item(payload)
        return self.by_id.get(row["problem_id"]) if row else None

    # ---- 状态
    def state(self) -> dict:
        day = date.today().isoformat()
        summary = self.summary(day)
        problem_rows = self.store.problems()
        active = self.store.active_session()
        items = []
        for row in summary["items"]:
            pid = row["problem_id"]
            brief = self.problem_brief(pid)
            pstate = problem_rows.get(pid)
            session = self.store.last_session_for_item(row["id"])
            limit = self.cfg["new_slot_minutes"] if row["kind"] in ("new", "extra") else self.cfg["review_slot_minutes"]
            items.append({
                **brief,
                "problem_id": pid,
                "item_id": row["id"],
                "id": row["id"],
                "kind": row["kind"],
                "slot": row["slot"],
                "planned_start": row["planned_start"],
                "planned_end": row["planned_end"],
                "status": row["status"],
                "hints_used": pstate["hints_used"] if pstate else 0,
                "viewed_reference": bool(pstate["viewed_reference"]) if pstate else False,
                "review_dates": self.store.review_dates(pid),
                "limit_minutes": limit,
                "note": (session["note"] if session else "") or ((pstate["note"] if pstate else "") or ""),
                "session": dict(session) if session else None,
            })
        items.sort(key=lambda i: (i["slot"], i["item_id"]))

        recent = []
        for row in self.store.latest_sessions(8):
            brief = self.problem_brief(row["problem_id"])
            recent.append({
                **brief,
                "problem_id": row["problem_id"],
                "day": row["day"],
                "kind": row["kind"],
                "result": row["result"],
                "elapsed_sec": row["elapsed_sec"],
                "ended_at": row["ended_at"],
            })

        new_count = sum(1 for i in items if i["kind"] == "new")
        review_count = sum(1 for i in items if i["kind"] == "review")
        extra_count = sum(1 for i in items if i["kind"] == "extra")
        planned = (new_count + extra_count) * self.cfg["new_slot_minutes"] + review_count * self.cfg["review_slot_minutes"]
        today = date.today()
        mot = motivation.motivation_state(self.store)
        mot["today"]["planned"] = len(items)
        return {
            "day": day,
            "day_week": f"{day} 周{WEEK[today.weekday()]}",
            "deadline": self.cfg["deadline"],
            "days_left": summary["days_left"],
            "target_new": summary["target_new"],
            "review_backlog": summary["review_backlog"],
            "warnings": summary["warnings"],
            "progress": summary["progress"],
            "items": items,
            "current_item_id": active["plan_item_id"] if active and active["plan_item_id"] else None,
            "current_session_id": active["id"] if active else None,
            "recent": recent,
            "planned_minutes": planned,
            "session_start": self.cfg["session_start"],
            "session_end": self.cfg["session_end"],
            "now": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "motivation": mot,
            "config": {k: self.cfg.get(k) for k in CONFIG_FIELDS},
        }

    def badge_list(self) -> dict:
        return {"badges": motivation.badges(self.store)}

    # ---- 动作
    def start(self, payload: dict) -> dict:
        item = self.resolve_item(payload)
        if not item:
            raise ValueError("找不到今天的计划项，请先重排计划")
        limit = self.cfg["new_slot_minutes"] if item["kind"] in ("new", "extra") else self.cfg["review_slot_minutes"]
        result = self.store.start_item(item["id"], limit)
        return {"item_id": item["id"], **result}

    def finish(self, payload: dict) -> dict:
        item = self.resolve_item(payload)
        if not item:
            raise ValueError("找不到今天的计划项")
        result = payload.get("result", "")
        if result not in RESULT_LABEL:
            raise ValueError("未知完成状态")
        limit = self.cfg["new_slot_minutes"] if item["kind"] in ("new", "extra") else self.cfg["review_slot_minutes"]
        detail = self.store.finish_item(item["id"], result, str(payload.get("note", "")), limit)
        award_kind = None
        if item["kind"] in ("new", "extra"):
            award_kind = {"done": "ac_new", "hinted": "ac_hinted", "rewritten": "ac_rewritten"}.get(detail["result"])
        elif item["kind"] == "review" and detail["result"] != "unfinished":
            award_kind = "review_done"
        xp = motivation.award(self.store, award_kind, item["id"]) if award_kind else {"xp_gained": 0, "new_badges": []}
        return {"item_id": item["id"], **detail, **xp}

    def hint(self, payload: dict) -> dict:
        problem = self.resolve_problem(payload)
        if not problem:
            raise ValueError("找不到对应题目")
        entry = BANK.get(problem["id"])
        if not entry or not entry["hints"]:
            raise ValueError("这道题没有准备提示")
        level = max(1, min(len(entry["hints"]), int(payload.get("level", 1))))
        self.store.mark_hint(problem["id"], level)
        return {
            "problem_id": problem["id"],
            "level": level,
            "total": len(entry["hints"]),
            "hint": entry["hints"][level - 1],
        }

    def reference(self, payload: dict) -> dict:
        problem = self.resolve_problem(payload)
        if not problem:
            raise ValueError("找不到对应题目")
        paths = materials.problem_paths(problem["id"], problem["slug"])
        if not paths["reference"].exists():
            materials.ensure_problem(problem, create_solution=False)
        self.store.mark_reference(problem["id"])
        return {
            "problem_id": problem["id"],
            "code": paths["reference"].read_text(encoding="utf-8"),
        }

    def check(self, payload: dict) -> dict:
        """兼容旧入口：按最近使用的模式跑全部官方用例。"""
        problem = self.resolve_problem(payload)
        if not problem:
            raise ValueError("找不到对应题目")
        mode = payload.get("mode") or self.store.last_mode(problem["id"])
        return self.run({**payload, "mode": mode})

    def _ensure_code_file(self, problem: dict, mode: str):
        paths = materials.problem_paths(problem["id"], problem["slug"])
        path = paths["core"] if mode == "core" else paths["solution"]
        if not path.exists():
            materials.ensure_problem(problem, create_solution=True)
        return path

    def code(self, pid: int, mode: str | None = None) -> dict:
        """读取整份可编辑代码（ACM 完整程序 / 核心代码脚手架）。"""
        problem = self.by_id.get(pid)
        if not problem:
            raise ValueError("找不到题目")
        mode = mode if mode in judge.MODES else self.store.last_mode(pid)
        path = self._ensure_code_file(problem, mode)
        cases = official.official_cases(problem)
        preview = [
            {
                "index": c["index"],
                "input": c["input_acm"] if mode == "acm" else c["input_lc"],
                "expected": c["expected_acm"] if mode == "acm" else c["expected_lc"],
                "note": c.get("note", ""),
                "source": c["source"],
            }
            for c in cases
        ]
        best = self.store.best_run(pid, mode)
        return {
            "problem_id": pid,
            "title": problem["title"],
            "mode": mode,
            "file": str(path.relative_to(ROOT)).replace("\\", "/"),
            "code": path.read_text(encoding="utf-8"),
            "cases": preview,
            "best": {
                "pass_rate": best["pass_rate"],
                "passed": best["passed"],
                "total": best["total"],
                "runs": self.store.run_count(pid, mode),
            } if best else None,
        }

    def save_code(self, payload: dict) -> dict:
        """整份文件写回：main、辅助函数、签名都允许用户删改，只校验语法。"""
        problem = self.resolve_problem(payload)
        if not problem:
            raise ValueError("找不到对应题目")
        mode = payload.get("mode") or self.store.last_mode(problem["id"])
        if mode not in judge.MODES:
            raise ValueError(f"未知模式 {mode}")
        code = payload.get("code")
        if not isinstance(code, str):
            raise ValueError("代码必须是字符串")
        if len(code) > 200_000:
            raise ValueError("代码太长")
        code = code.replace("\r\n", "\n").replace("\r", "\n")
        try:
            ast.parse(code)
        except SyntaxError as exc:
            raise ValueError(f"语法错误：第 {exc.lineno or '?'} 行 {exc.msg}") from exc
        path = self._ensure_code_file(problem, mode)
        tmp = path.parent / (path.name + ".tmp")
        tmp.write_text(code, encoding="utf-8", newline="\n")
        tmp.replace(path)
        self.store.set_mode(problem["id"], mode)
        return {
            "problem_id": problem["id"],
            "mode": mode,
            "file": str(path.relative_to(ROOT)).replace("\\", "/"),
        }

    def precompile(self, payload: dict) -> dict:
        code = payload.get("code")
        if not isinstance(code, str):
            raise ValueError("代码必须是字符串")
        # 语法错误是正常诊断结果，不是接口失败：ok 恒为 True，诊断放在 compile 里。
        return {"compile": judge.precompile(code.replace("\r\n", "\n"), "<editor>")}

    def run(self, payload: dict) -> dict:
        problem = self.resolve_problem(payload)
        if not problem:
            raise ValueError("找不到对应题目")
        mode = payload.get("mode") or self.store.last_mode(problem["id"])
        if mode not in judge.MODES:
            raise ValueError(f"未知模式 {mode}")
        if isinstance(payload.get("code"), str):
            self.save_code({**payload, "mode": mode})
        path = self._ensure_code_file(problem, mode)
        code = path.read_text(encoding="utf-8")
        try:
            result = judge.run(problem, mode, code, str(path))
        except SyntaxError as exc:
            raise ValueError(f"语法错误：第 {exc.lineno or '?'} 行 {exc.msg}") from exc
        self.store.record_run(problem["id"], mode, result["metrics"])
        self.store.set_mode(problem["id"], mode)
        best = self.store.best_run(problem["id"], mode)
        xp = {"xp_gained": 0, "new_badges": []}
        fingers: list[str] = []
        if result["metrics"]["pass_rate"] >= 100:
            if payload.get("context") == "free":
                xp = motivation.award(self.store, "topic_ac", problem["id"])
            # 同专题连续 2 次全过 → +15 XP（DESIGN_v3 §7.1，按题判重）。
            if fingerprint.tag_streak_ok(self.store, problem):
                bonus = motivation.award(self.store, "tag_streak", problem["id"])
                xp = {"xp_gained": xp["xp_gained"] + bonus["xp_gained"],
                      "new_badges": xp["new_badges"] + bonus["new_badges"]}
        else:
            fingers = fingerprint.record_run_fingers(self.store, problem, mode, code, result)
        return {
            "problem_id": problem["id"],
            "mode": mode,
            "file": str(path.relative_to(ROOT)).replace("\\", "/"),
            **result,
            "best": {
                "pass_rate": best["pass_rate"],
                "passed": best["passed"],
                "total": best["total"],
                "runs": self.store.run_count(problem["id"], mode),
            } if best else None,
            "fingers": fingers,
            **xp,
        }

    def run_detached(self, problem: dict, mode: str, code: str) -> dict:
        """考试/面试判题：不落盘、不记 code_runs、不切模式（DESIGN_v3 §2.3）。"""
        if mode not in judge.MODES:
            raise ValueError(f"未知模式 {mode}")
        if not isinstance(code, str):
            raise ValueError("代码必须是字符串")
        code = code.replace("\r\n", "\n").replace("\r", "\n")
        try:
            ast.parse(code)
        except SyntaxError as exc:
            raise ValueError(f"语法错误：第 {exc.lineno or '?'} 行 {exc.msg}") from exc
        # 池题没有 BANK 参考解，禁用 oracle（否则 KeyError）；主题库题照常补全（DESIGN_v3 §2.3）。
        allow_oracle = problem["id"] in BANK
        cases = official.official_cases(problem, allow_oracle=allow_oracle)
        result = judge.run_cases(problem, mode, code, "<detached>", cases)
        # 剥离期望输出，防止考试/面试链路某天把整份 result 透传出去（安全兜底）。
        for row in result["results"]:
            for key in ("expected", "expected_acm", "expected_lc"):
                row.pop(key, None)
        return result

    def reset_code(self, payload: dict) -> dict:
        """把当前模式的文件恢复为预生成模板。"""
        problem = self.resolve_problem(payload)
        if not problem:
            raise ValueError("找不到对应题目")
        mode = payload.get("mode") or self.store.last_mode(problem["id"])
        if mode not in judge.MODES:
            raise ValueError(f"未知模式 {mode}")
        path = self._ensure_code_file(problem, mode)
        text = materials.generate_core(problem) if mode == "core" else materials.generate_practice(problem)
        tmp = path.parent / (path.name + ".tmp")
        tmp.write_text(text, encoding="utf-8", newline="\n")
        tmp.replace(path)
        return {"problem_id": problem["id"], "mode": mode, "code": text}

    def statement(self, pid: int) -> dict:
        problem = self.by_id.get(pid)
        if not problem:
            raise ValueError("找不到题目")
        paths = materials.problem_paths(pid, problem["slug"])
        if not paths["statement"].exists():
            materials.ensure_problem(problem, create_solution=False)
        return {
            "problem_id": pid,
            "title": problem["title"],
            "html": markdown_to_html(paths["statement"].read_text(encoding="utf-8")),
        }

    def update_config(self, payload: dict) -> dict:
        cfg = load_config()
        for key in CONFIG_FIELDS:
            if key not in payload:
                continue
            value = payload[key]
            if key in {"new_slot_minutes", "review_slot_minutes", "max_reviews_per_day",
                       "max_new_per_day", "port", "coach_timeout", "coach_max_per_day"}:
                cfg[key] = int(value)
            elif key in {"notify", "open_dashboard"}:
                cfg[key] = bool(value)
            else:
                cfg[key] = str(value)
        _validate_config(cfg)
        save_config(cfg)
        self.cfg = cfg
        return {"config": {k: cfg.get(k) for k in CONFIG_FIELDS}}

    def replan(self, payload: dict) -> dict:
        day = payload.get("day") or date.today().isoformat()
        planner.rebuild_day(self.store, self.problems, self.cfg, day)
        return {"day": day}

    def topics(self, tag: str) -> dict:
        """专题视图：tag=group（studyplan 分组）| official（官方标签，多标签题重复出现）。"""
        state = self.store.problems()

        def brief(p: dict) -> dict:
            row = state.get(p["id"])
            return {
                "id": p["id"], "title": p["title"], "difficulty": p["difficulty"],
                "group": p["group"], "status": row["status"] if row else "todo",
            }

        if tag == "official":
            buckets: dict[str, list[dict]] = {}
            for p in self.problems:
                for t in p.get("topics") or []:
                    buckets.setdefault(t, []).append(brief(p))
            view = "official"
        else:
            buckets = {}
            for p in self.problems:
                buckets.setdefault(p["group"], []).append(brief(p))
            view = "group"
        topics = [
            {
                "name": name, "count": len(ps),
                "done": sum(1 for b in ps if b["status"] in COMPLETE),
                "problems": ps,
            }
            for name, ps in sorted(
                buckets.items(),
                key=lambda kv: (-sum(1 for b in kv[1] if b["status"] in COMPLETE), kv[0]),
            )
        ]
        return {"view": view, "topics": topics}

    def plan_add(self, payload: dict) -> dict:
        pid = int(payload.get("problem_id"))
        day = payload.get("day") or date.today().isoformat()
        planner.ensure_day(self.store, self.problems, self.cfg, day)
        planner.add_extra_item(self.store, self.problems, self.cfg, day, pid)
        return {"day": day}

    def week(self) -> dict:
        return {"days": self.store.activity_by_day()}

    # ---- 模拟考试（P3） ----
    def _exam_running(self, exam_id) -> dict:
        exam = self.store.exam_get(int(exam_id))
        if not exam:
            raise ValueError("考试不存在")
        if exam["status"] != "running":
            raise ValueError("考试已结束")
        return exam

    def _exam_statement(self, problem: dict) -> str:
        io = problem["io"]
        lines = [
            f"# {problem['id']}. {problem['title']}", "",
            f"{problem.get('difficulty', '')} · 精选题库", "",
            "## 题意", "", problem.get("description") or "题面见力扣原题链接。", "",
            "## 约束", "",
        ]
        lines += [f"- {c}" for c in (problem.get("constraints") or ["见力扣原题链接。"])]
        lines += ["", "## 输入格式", ""] + [f"- {d}" for d in io["input_doc"]]
        for i, s in enumerate((io.get("samples") or [])[:2], 1):
            lines += ["", f"## 样例输入 {i}", "", materials.code_fence(s["input"])]
        return markdown_to_html("\n".join(lines))

    def exam_start(self, payload: dict) -> dict:
        medium = min(3, max(1, int(payload.get("medium", 2))))
        hard = min(2, max(0, int(payload.get("hard", 1))))
        minutes = min(120, max(30, int(payload.get("minutes", 60))))
        source = payload.get("source", "pool")
        recent = self.store.exam_recent_problem_ids(10)
        if source == "online":
            # 全题库在线兜底（DESIGN_v3 §3.3）：同一套入池闸门，失败明确报错。
            chosen = []
            exclude = set(recent)
            for cn, count in (("中等", medium), ("困难", hard)):
                for _ in range(count):
                    problem = online_draw.draw(cn, exclude)
                    exclude.add(problem["id"])
                    chosen.append(problem)
        else:
            pool = [p for p in problem_source.pool().all() if p.get("id")]
            pool = [p for p in pool if p["id"] not in recent]
            mediums = [p for p in pool if p.get("difficulty") == "中等"]
            hards = [p for p in pool if p.get("difficulty") == "困难"]
            random.shuffle(mediums)
            random.shuffle(hards)
            chosen = mediums[:medium] + hards[:hard]
            if len(chosen) < medium + hard:
                rest = [p for p in pool if p not in chosen]
                random.shuffle(rest)
                chosen += rest[: (medium + hard) - len(chosen)]
        if not chosen:
            raise ValueError("精选题库为空，请先运行 tools/build_exam_pool.py 建池")
        deadline = (datetime.now() + timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M:%S")
        exam_id = self.store.exam_create(payload.get("source", "pool"), minutes, deadline, [p["id"] for p in chosen])
        problems = [{
            "id": p["id"], "title": p["title"], "difficulty": p.get("difficulty", ""),
            "statement_html": self._exam_statement(p),
            "input_preview": [s["input"] for s in (p["io"].get("samples") or [])[:2]],
        } for p in chosen]
        return {"exam_id": exam_id, "deadline": deadline, "minutes": minutes, "problems": problems}

    def exam_run(self, payload: dict) -> dict:
        exam = self._exam_running(payload.get("exam_id"))
        pid = int(payload.get("problem_id"))
        code = payload.get("code")
        if not isinstance(code, str):
            raise ValueError("代码必须是字符串")
        problem = problem_source.find_problem(pid)
        if not problem:
            raise ValueError("找不到题目")
        result = self.run_detached(problem, "core", code)
        m = result["metrics"]
        self.store.exam_answer_upsert(exam["id"], pid, "core", code, m["passed"], m["total"], m["pass_rate"])
        failed = [r["index"] for r in result["results"] if r["status"] != "pass"]
        return {"problem_id": pid, "passed": m["passed"], "total": m["total"],
                "pass_rate": m["pass_rate"], "failed_indexes": failed}

    def exam_save(self, payload: dict) -> dict:
        exam = self._exam_running(payload.get("exam_id"))
        pid = int(payload.get("problem_id"))
        code = payload.get("code") or ""
        self.store.exam_answer_draft(exam["id"], pid, code)
        return {"ok": True}

    def exam_submit(self, payload: dict) -> dict:
        exam = self._exam_running(payload.get("exam_id"))
        problem_ids = json.loads(exam["problem_ids"])
        answers = {int(a.get("problem_id")): (a.get("code") or "") for a in (payload.get("answers") or [])}
        total = passed = 0
        per = []
        for pid in problem_ids:
            problem = problem_source.find_problem(pid)
            if not problem:
                continue
            code = answers.get(pid) or self.store.exam_answer_code(exam["id"], pid)
            result = self.run_detached(problem, "core", code)
            m = result["metrics"]
            total += m["total"]
            passed += m["passed"]
            per.append({"problem_id": pid, "passed": m["passed"], "total": m["total"], "pass_rate": m["pass_rate"]})
            self.store.exam_answer_upsert(exam["id"], pid, "core", code, m["passed"], m["total"], m["pass_rate"])
            self.store.pool_progress_upsert(pid, m["pass_rate"])
        # score = 各题 pass_rate 的均值（DESIGN_v3 §3.4：score = 三题 pass_rate 均值）。
        score = round(sum(p["pass_rate"] for p in per) / len(per), 1) if per else 0.0
        deadline = datetime.fromisoformat(exam["deadline"])
        late = 1 if datetime.now() > deadline + timedelta(seconds=30) else 0
        created = datetime.fromisoformat(exam["created_at"])
        elapsed = int((datetime.now() - created).total_seconds())
        self.store.exam_finish(exam["id"], score, passed, total, elapsed, late)
        xp = motivation.award(self.store, "exam_pass", exam["id"]) if score >= 60 else {"xp_gained": 0, "new_badges": []}
        return {"exam_id": exam["id"], "score": score, "passed": passed, "total": total,
                "late": late, "problems": per, **xp}

    def exam_abandon(self, payload: dict) -> dict:
        exam = self._exam_running(payload.get("exam_id"))
        self.store.exam_finish(exam["id"], None, None, None, None, 0, status="abandoned")
        return {"exam_id": exam["id"], "status": "abandoned"}

    def exam_report(self, exam_id: int) -> dict:
        exam = self.store.exam_get(int(exam_id))
        if not exam or exam["status"] != "finished":
            raise ValueError("考试不存在或尚未提交")
        answers = self.store.exam_answers(int(exam_id))
        problem_ids = json.loads(exam["problem_ids"])
        per = []
        for pid in problem_ids:
            problem = problem_source.find_problem(pid)
            row = next((a for a in answers if a["problem_id"] == pid), None)
            per.append({
                "problem_id": pid,
                "title": problem["title"] if problem else f"题目 {pid}",
                "difficulty": problem.get("difficulty", "") if problem else "",
                "passed": row["passed"] if row else None,
                "total": row["total"] if row else None,
                "pass_rate": row["pass_rate"] if row else None,
                "code": row["code"] if row else "",
            })
        return {
            "exam_id": exam["id"], "created_at": exam["created_at"], "deadline": exam["deadline"],
            "score": exam["score"], "passed": exam["passed"], "total": exam["total"],
            "elapsed_sec": exam["elapsed_sec"], "late": exam["late"], "problems": per,
        }

    def exam_history(self) -> dict:
        return {"exams": [dict(r) for r in self.store.exam_history()]}

    # ---- 手撕面试（P4） ----
    def _interview_running(self, interview_id) -> dict:
        row = self.store.interview_get(int(interview_id))
        if not row:
            raise ValueError("面试不存在")
        if row["status"] != "running":
            raise ValueError("面试已结束")
        return row

    @staticmethod
    def _impression(outline_text: str | None, pass_rate: float, runs: int, qa_scores: list[float]) -> float:
        # 0.3 口述完整度 + 0.4 一次成型 + 0.3 追问应答（DESIGN_v3 §7.2，离线规则版）。
        outline_len = len((outline_text or "").strip())
        outline_score = 100.0 if outline_len >= 60 else round(outline_len / 60 * 100, 1)
        if pass_rate >= 100 and runs <= 1:
            one_shot = 100.0
        elif pass_rate >= 100:
            one_shot = 80.0
        elif pass_rate >= 50:
            one_shot = 55.0
        else:
            one_shot = 20.0
        qa_score = round(sum(qa_scores) / len(qa_scores), 1) if qa_scores else 50.0
        return round(0.3 * outline_score + 0.4 * one_shot + 0.3 * qa_score, 1)

    def interview_start(self, payload: dict) -> dict:
        minutes = min(90, max(15, int(payload.get("minutes", 35))))
        difficulty = payload.get("difficulty", "mixed")
        recent = self.store.interview_recent_problem_ids(10)
        pool = [p for p in problem_source.all_problems() if p.get("id") and p["id"] not in recent]
        if difficulty in ("easy", "medium", "hard"):
            cn = {"easy": "简单", "medium": "中等", "hard": "困难"}[difficulty]
            same = [p for p in pool if p.get("difficulty") == cn]
            if same:
                pool = same
        if not pool:
            raise ValueError("题库为空，无法开始面试")
        problem = random.choice(pool)
        deadline = (datetime.now() + timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M:%S")
        interview_id = self.store.interview_create(problem["id"], "core", minutes, deadline)
        md = materials.generate_statement(problem, "", with_reference=False)
        return {
            "interview_id": interview_id, "deadline": deadline, "minutes": minutes,
            "problem": {
                "id": problem["id"], "title": problem["title"],
                "difficulty": problem.get("difficulty", ""),
                "statement_html": markdown_to_html(md),
            },
        }

    def interview_outline(self, payload: dict) -> dict:
        iv = self._interview_running(payload.get("interview_id"))
        outline = payload.get("outline_text") or ""
        sec = int(payload.get("outline_sec") or 0)
        self.store.interview_set_outline(iv["id"], outline, sec)
        return {"interview_id": iv["id"], "outline_locked": True}

    def interview_run(self, payload: dict) -> dict:
        iv = self._interview_running(payload.get("interview_id"))
        code = payload.get("code")
        if not isinstance(code, str):
            raise ValueError("代码必须是字符串")
        problem = problem_source.find_problem(iv["problem_id"])
        if not problem:
            raise ValueError("找不到题目")
        result = self.run_detached(problem, iv["mode"], code)
        # first_run_sec = 从面试开始到首次运行的秒数（「首跑时间」，不是判题耗时）。
        first_sec = int((datetime.now() - datetime.fromisoformat(iv["created_at"])).total_seconds()) if iv["first_run_sec"] is None else None
        m = result["metrics"]
        self.store.interview_record_run(iv["id"], code, m["passed"], m["total"], m["pass_rate"], first_sec)
        failed = [r["index"] for r in result["results"] if r["status"] != "pass"]
        return {"problem_id": iv["problem_id"], "passed": m["passed"], "total": m["total"],
                "pass_rate": m["pass_rate"], "failed_indexes": failed}

    def interview_submit(self, payload: dict) -> dict:
        iv = self._interview_running(payload.get("interview_id"))
        code = payload.get("code") or ""
        problem = problem_source.find_problem(iv["problem_id"])
        if not problem:
            raise ValueError("找不到题目")
        result = self.run_detached(problem, iv["mode"], code)
        m = result["metrics"]
        created = datetime.fromisoformat(iv["created_at"])
        elapsed = int((datetime.now() - created).total_seconds())
        qa_scores = [float(r["score"]) for r in self.store.interview_qa_list(iv["id"]) if r["score"] is not None]
        impression = self._impression(iv["outline_text"], m["pass_rate"], iv["runs"] + 1, qa_scores)
        self.store.interview_finish(iv["id"], code, m["passed"], m["total"], m["pass_rate"], elapsed, impression)
        xp = motivation.award(self.store, "interview_done", iv["id"])
        return {
            "interview_id": iv["id"], "passed": m["passed"], "total": m["total"],
            "pass_rate": m["pass_rate"], "elapsed_sec": elapsed,
            "impression": impression, "runs": iv["runs"] + 1,
            "first_run_sec": iv["first_run_sec"], **xp,
        }

    def interview_abandon(self, payload: dict) -> dict:
        iv = self._interview_running(payload.get("interview_id"))
        self.store.interview_finish(iv["id"], iv["code"], None, None, None, None, None, status="abandoned")
        return {"interview_id": iv["id"], "status": "abandoned"}

    def interview_followup(self, payload: dict) -> dict:
        iv = self.store.interview_get(int(payload.get("interview_id")))
        if not iv or iv["status"] != "finished":
            raise ValueError("面试不存在或尚未结束")
        answer = payload.get("answer") or ""
        question = payload.get("question") or "请讲一下你的时间/空间复杂度，以及边界条件怎么处理？"
        problem = problem_source.find_problem(iv["problem_id"])
        # 模型可用走语义评分；任何失败都降级为规则版，不阻塞面试流程。
        scored = coach.followup_score(self.store, self.cfg, {
            "interview_id": iv["id"],
            "title": problem["title"] if problem else "",
            "code": iv["code"], "question": question, "answer": answer,
        })
        score = float(scored["score"])
        self.store.interview_qa_add(iv["id"], question, answer, score)
        return {"interview_id": iv["id"], "score": score,
                "comment": scored.get("comment", ""), "provider": scored.get("provider", "local")}

    def interview_report(self, interview_id: int) -> dict:
        iv = self.store.interview_get(int(interview_id))
        if not iv or iv["status"] != "finished":
            raise ValueError("面试不存在或尚未结束")
        problem = problem_source.find_problem(iv["problem_id"])
        return {
            "interview_id": iv["id"], "created_at": iv["created_at"], "deadline": iv["deadline"],
            "problem_id": iv["problem_id"],
            "title": problem["title"] if problem else f"题目 {iv['problem_id']}",
            "passed": iv["passed"], "total": iv["total"], "pass_rate": iv["pass_rate"],
            "elapsed_sec": iv["elapsed_sec"], "runs": iv["runs"], "first_run_sec": iv["first_run_sec"],
            "outline_text": iv["outline_text"], "impression": iv["impression"],
            "code": iv["code"], "qa": [dict(r) for r in self.store.interview_qa_list(int(interview_id))],
        }

    def interview_history(self) -> dict:
        return {"interviews": [dict(r) for r in self.store.interview_history()]}

    # ---- Agent 教练（P5 / DESIGN_v3 §6） ----
    def coach_config_get(self) -> dict:
        return coach.status(self.store, self.cfg)

    def coach_config_set(self, payload: dict) -> dict:
        # key 只写字段：空串=保持原值，"__clear__"=清除；任何响应只回掩码。
        if "api_key" in payload:
            raw = payload.get("api_key")
            if not isinstance(raw, str) or len(raw) > 200:
                raise ValueError("api_key 必须是字符串（≤200 字符）")
            key = raw.strip()
            if key == "__clear__":
                secrets.set_api_key("")
            elif key:
                secrets.set_api_key(key)
        if "consent" in payload:
            self.store.set_meta("coach_consent", "1" if payload["consent"] else "0")
        return coach.status(self.store, self.cfg)

    def coach_review(self, payload: dict) -> dict:
        pid = int(payload.get("problem_id") or 0)
        problem = problem_source.find_problem(pid)
        if not problem:
            raise ValueError("找不到题目")
        mode = payload.get("mode") or self.store.last_mode(pid)
        if mode not in judge.MODES:
            raise ValueError(f"未知模式 {mode}")
        code = payload.get("code")
        if not isinstance(code, str) or not code.strip():
            raise ValueError("请先写代码再请教练点评")
        if len(code) > 200_000:
            raise ValueError("代码太长")
        # 现跑一遍保证点评基于真实运行数据（不落盘、不写 code_runs）。
        result = self.run_detached(problem, mode, code)
        out = coach.review(self.store, self.cfg, problem, mode, code, result)
        out["content_html"] = markdown_to_html(out["content"])
        out["metrics"] = result["metrics"]
        return out

    def coach_report(self, payload: dict) -> dict:
        kind = payload.get("kind")
        rid = int(payload.get("id") or 0)
        if kind == "exam":
            data = self.exam_report(rid)
        elif kind == "interview":
            data = self.interview_report(rid)
        else:
            raise ValueError("kind 只能是 exam 或 interview")
        out = coach.report(self.store, self.cfg, kind, data)
        out["content_html"] = markdown_to_html(out["content"])
        return out

    def coach_followups(self, payload: dict) -> dict:
        data = self.interview_report(int(payload.get("interview_id") or 0))
        return coach.followups(self.store, self.cfg, data)

    def coach_apply(self, payload: dict) -> dict:
        fields = payload.get("fields")
        if not isinstance(fields, dict) or not fields:
            raise ValueError("fields 应为非空对象")
        out = coach.apply(self.store, self.cfg, fields)
        note = ""
        if out["config_changed"]:
            try:
                planner.rebuild_day(self.store, self.problems, self.cfg, date.today().isoformat())
            except ValueError as exc:
                note = f"配置已保存，但今天重排被跳过：{exc}"
        return {**out, "note": note}

    def reports(self) -> dict:
        reviews = []
        for r in self.store.coach_review_list():
            row = dict(r)
            row["content_html"] = markdown_to_html(row["content"])
            row["adjustments"] = json.loads(row["adjustments"]) if row["adjustments"] else None
            reviews.append(row)
        return {
            "reviews": reviews,
            "exams": [dict(r) for r in self.store.exam_history()],
            "interviews": [dict(r) for r in self.store.interview_history()],
            "fingers": self.store.fingerprint_counts(14),
            "tag_labels": fingerprint.TAG_LABEL,
            "week": self.store.activity_by_day(),
        }


def _validate_config(cfg: dict) -> None:
    try:
        date.fromisoformat(cfg["deadline"])
    except (KeyError, ValueError) as exc:
        raise ValueError("截止日期格式应为 YYYY-MM-DD") from exc
    for key in ("session_start", "session_end"):
        try:
            datetime.strptime(cfg[key], "%H:%M")
        except (KeyError, ValueError) as exc:
            raise ValueError("时间格式应为 HH:MM") from exc
    if cfg["session_end"] <= cfg["session_start"]:
        raise ValueError("结束时间必须晚于开始时间")
    if not 5 <= int(cfg["new_slot_minutes"]) <= 60:
        raise ValueError("新题分钟数应在 5–60 之间")
    if not 5 <= int(cfg["review_slot_minutes"]) <= 45:
        raise ValueError("复习分钟数应在 5–45 之间")
    if not 1 <= int(cfg["max_new_per_day"]) <= 12:
        raise ValueError("每日新题上限应在 1–12 之间")
    if not 0 <= int(cfg["max_reviews_per_day"]) <= 5:
        raise ValueError("每日复习上限应在 0–5 之间")
    if not 1024 <= int(cfg["port"]) <= 65535:
        raise ValueError("端口应在 1024–65535 之间")


# ---------------------------------------------------------------- 提醒调度
class Scheduler(threading.Thread):
    def __init__(self, app: App):
        super().__init__(daemon=True, name="hot100-scheduler")
        self.app = app
        self.stop = threading.Event()

    def run(self) -> None:
        while not self.stop.is_set():
            try:
                self.tick()
            except Exception:
                log.exception("提醒调度出错")
            self.stop.wait(20)

    def tick(self) -> None:
        app = self.app
        cfg = app.reload_config()
        now = datetime.now()
        day = now.date()
        day_key = day.isoformat()
        store = app.store

        summary = planner.ensure_day(store, app.problems, cfg, day_key)
        start = planner.at_time(day, cfg["session_start"])
        end = planner.at_time(day, cfg["session_end"])
        url = f"http://127.0.0.1:{app.port}/"

        # 自动打开仪表盘独立于桌面提醒开关
        if start <= now < end and cfg.get("open_dashboard"):
            open_key = f"open:{day_key}"
            if not store.notification_sent(open_key):
                try:
                    webbrowser.open(url)
                except Exception:
                    log.exception("打开仪表盘失败")
                store.mark_notification(open_key)

        if not cfg.get("notify"):
            return

        # 时段开始时提醒一次
        if start <= now < end:
            key = f"session:{day_key}"
            if not store.notification_sent(key):
                items = summary["items"]
                new_count = sum(1 for i in items if i["kind"] == "new")
                review_count = sum(1 for i in items if i["kind"] == "review")
                minutes = new_count * cfg["new_slot_minutes"] + review_count * cfg["review_slot_minutes"]
                notify.send(
                    "今晚训练开始",
                    f"新题 {new_count} 道，复习 {review_count} 道，预计 {minutes} 分钟。打开仪表盘开始第一题。",
                    url,
                )
                store.mark_notification(key)

        active = store.active_session()

        # 到点提醒：没有正在计时的题时，提醒下一题
        if start <= now < end and not active:
            for item in summary["items"]:
                if item["status"] not in ("pending",):
                    continue
                slot_start, slot_end = planner.item_times(item, cfg)
                if slot_start <= now < slot_end and (now - slot_start).total_seconds() <= 8 * 60:
                    if item["slot"] == 0 and (now - start).total_seconds() <= 8 * 60:
                        continue  # 开场提醒已覆盖第一题
                    key = f"slot:{day_key}:{item['id']}"
                    if not store.notification_sent(key):
                        title = f"{item['planned_start']} · {app.problem_brief(item['problem_id'])['title']}"
                        kind = "新题" if item["kind"] == "new" else "复习"
                        notify.send(title, f"{kind}时间到了，打开仪表盘开始计时。", url)
                        store.mark_notification(key)
                    break

        # 正在计时的题：15 分钟提示与超时提醒
        if active:
            started = datetime.fromisoformat(active["started_at"])
            elapsed = (now - started).total_seconds()
            if elapsed >= 15 * 60 and not active["hints_used"] and not active["viewed_reference"]:
                key = f"hint:{active['id']}"
                if not store.notification_sent(key):
                    notify.send(
                        "已经 15 分钟",
                        "卡住就看提示：先想清楚状态定义和边界，再动手写。",
                        url,
                    )
                    store.mark_notification(key)
            if elapsed >= active["limit_minutes"] * 60:
                key = f"timeup:{active['id']}"
                if not store.notification_sent(key):
                    notify.send(
                        "时间到",
                        f"这题已计时 {active['limit_minutes']} 分钟。可以先标记状态，明天优先重排。",
                        url,
                    )
                    store.mark_notification(key)

        # 收尾提醒
        if end <= now <= end + timedelta(minutes=30):
            key = f"end:{day_key}"
            if not store.notification_sent(key):
                done = sum(1 for i in summary["items"] if i["status"] == "done")
                notify.send("今晚收尾", f"今天已完成 {done} 道。记得在仪表盘标记未完成的题。", url)
                store.mark_notification(key)


# ---------------------------------------------------------------- HTTP
class Handler(BaseHTTPRequestHandler):
    app: App
    server_version = "Hot100Trainer/1.0"

    def log_message(self, fmt: str, *args) -> None:
        log.debug("%s - %s", self.address_string(), fmt % args)

    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _json(self, data: dict, code: int = 200) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self._send(code, raw, "application/json; charset=utf-8")

    def _html(self, text: str, code: int = 200) -> None:
        self._send(code, text.encode("utf-8"), "text/html; charset=utf-8")

    def _error(self, message: str, code: int = 400) -> None:
        self._json({"ok": False, "error": message}, code)

    def _origin_ok(self) -> bool:
        """阻止浏览器跨站请求打到本地服务（本地服务能执行任意 Python）。"""
        host = (self.headers.get("Host") or "").partition(":")[0].strip().lower()
        if host and host not in ("127.0.0.1", "localhost"):
            return False
        origin = self.headers.get("Origin")
        if origin:
            try:
                oh = (urlparse(origin).hostname or "").lower()
            except ValueError:
                return False
            if oh not in ("127.0.0.1", "localhost"):
                return False
        return True

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if not self._origin_ok():
                self._error("跨站请求被拒绝", 403)
                return
            if path in ("/", "/index.html"):
                self._html(dashboard.page())
            elif path == "/api/state":
                self._json({"ok": True, "state": self.app.state()})
            elif path == "/api/badges":
                self._json({"ok": True, **self.app.badge_list()})
            elif path == "/api/topics":
                tag = (parse_qs(parsed.query).get("tag") or ["group"])[0]
                self._json({"ok": True, **self.app.topics(tag)})
            elif path == "/api/week":
                self._json({"ok": True, **self.app.week()})
            elif path == "/api/coach/config":
                self._json({"ok": True, **self.app.coach_config_get()})
            elif path == "/api/reports":
                self._json({"ok": True, **self.app.reports()})
            elif path == "/api/exam/history":
                self._json({"ok": True, **self.app.exam_history()})
            elif path == "/api/exam":
                eid = int((parse_qs(parsed.query).get("id") or ["0"])[0])
                self._json({"ok": True, **self.app.exam_report(eid)})
            elif path == "/api/interview/history":
                self._json({"ok": True, **self.app.interview_history()})
            elif path == "/api/interview":
                iid = int((parse_qs(parsed.query).get("id") or ["0"])[0])
                self._json({"ok": True, **self.app.interview_report(iid)})
            elif path == "/api/statement":
                query = parse_qs(parsed.query)
                pid = int((query.get("id") or ["0"])[0])
                self._json({"ok": True, **self.app.statement(pid)})
            elif path == "/api/code":
                query = parse_qs(parsed.query)
                pid = int((query.get("id") or ["0"])[0])
                mode = (query.get("mode") or [None])[0]
                self._json({"ok": True, **self.app.code(pid, mode)})
            elif path == "/health":
                self._send(200, b"ok", "text/plain; charset=utf-8")
            elif path == "/favicon.ico":
                self._send(204, b"", "image/x-icon")
            else:
                self._error("未知路径", 404)
        except ValueError as exc:
            self._error(str(exc), 400)
        except Exception as exc:  # pragma: no cover - 兜底
            log.exception("GET %s 失败", path)
            self._error(f"服务端错误：{exc}", 500)

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if not self._origin_ok():
            self._error("跨站请求被拒绝", 403)
            return
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if ctype != "application/json":
            self._error("Content-Type 必须是 application/json", 400)
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if length > 2_000_000:
                raise ValueError("请求体过大")
            raw = self.rfile.read(length) if length else b"{}"
            payload = json.loads(raw.decode("utf-8") or "{}")
            if not isinstance(payload, dict):
                raise ValueError("请求体应为 JSON 对象")
        except (ValueError, json.JSONDecodeError) as exc:
            self._error(f"请求格式错误：{exc}", 400)
            return
        try:
            if path in ("/api/run", "/api/check", "/api/precompile"):
                # 判题最长约 30 秒，不占用全局锁，避免阻塞仪表盘的状态轮询。
                if path == "/api/precompile":
                    data = self.app.precompile(payload)
                elif path == "/api/check":
                    data = self.app.check(payload)
                else:
                    data = self.app.run(payload)
                self._json({"ok": True, **data})
                return
            if path in ("/api/exam/run", "/api/exam/submit"):
                # 考试判题同样不占用全局锁。
                if path == "/api/exam/run":
                    data = self.app.exam_run(payload)
                else:
                    data = self.app.exam_submit(payload)
                self._json({"ok": True, **data})
                return
            if path in ("/api/interview/run", "/api/interview/submit"):
                if path == "/api/interview/run":
                    data = self.app.interview_run(payload)
                else:
                    data = self.app.interview_submit(payload)
                self._json({"ok": True, **data})
                return
            if path in ("/api/coach/review", "/api/coach/report", "/api/coach/followups"):
                # 教练请求含判题（≤30s）+ 模型调用（≤60s），不占用全局锁。
                if path == "/api/coach/review":
                    data = self.app.coach_review(payload)
                elif path == "/api/coach/report":
                    data = self.app.coach_report(payload)
                else:
                    data = self.app.coach_followups(payload)
                self._json({"ok": True, **data})
                return
            with self.app.lock:
                if path == "/api/start":
                    data = self.app.start(payload)
                elif path == "/api/finish":
                    data = self.app.finish(payload)
                elif path == "/api/hint":
                    data = self.app.hint(payload)
                elif path == "/api/reference":
                    data = self.app.reference(payload)
                elif path == "/api/code":
                    data = self.app.save_code(payload)
                elif path == "/api/reset_code":
                    data = self.app.reset_code(payload)
                elif path == "/api/config":
                    data = self.app.update_config(payload)
                elif path == "/api/replan":
                    data = self.app.replan(payload)
                elif path == "/api/plan/add":
                    data = self.app.plan_add(payload)
                elif path == "/api/exam/start":
                    data = self.app.exam_start(payload)
                elif path == "/api/exam/save":
                    data = self.app.exam_save(payload)
                elif path == "/api/exam/abandon":
                    data = self.app.exam_abandon(payload)
                elif path == "/api/interview/start":
                    data = self.app.interview_start(payload)
                elif path == "/api/interview/outline":
                    data = self.app.interview_outline(payload)
                elif path == "/api/interview/abandon":
                    data = self.app.interview_abandon(payload)
                elif path == "/api/interview/followup":
                    data = self.app.interview_followup(payload)
                elif path == "/api/coach/config":
                    data = self.app.coach_config_set(payload)
                elif path == "/api/coach/apply":
                    data = self.app.coach_apply(payload)
                else:
                    self._error("未知路径", 404)
                    return
            self._json({"ok": True, **data})
        except ValueError as exc:
            self._error(str(exc), 400)
        except Exception as exc:  # pragma: no cover - 兜底
            log.exception("POST %s 失败", path)
            self._error(f"服务端错误：{exc}", 500)


def port_open(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.4):
            return True
    except OSError:
        return False


def serve(port: int | None = None, open_browser: bool | None = None) -> int:
    app = App()
    cfg = app.cfg
    port = int(port or cfg["port"])
    app.port = port
    url = f"http://127.0.0.1:{port}/"
    if port_open(port):
        log.info("服务已在运行：%s", url)
        if open_browser if open_browser is not None else cfg.get("open_dashboard"):
            webbrowser.open(url)
        log.info("训练器已在运行：%s", url)
        return 0

    handler = type("BoundHandler", (Handler,), {"app": app})
    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", port), handler)
    except OSError as exc:
        log.error("无法监听端口 %s：%s", port, exc)
        log.error("无法监听端口 %s：%s", port, exc)
        return 1
    httpd.daemon_threads = True
    Scheduler(app).start()
    if open_browser if open_browser is not None else cfg.get("open_dashboard"):
        try:
            webbrowser.open(url)
        except Exception:
            log.exception("打开浏览器失败")
    log.info("Hot100 训练台：%s（Ctrl+C 停止）", url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0
