"""教练服务编排：缓存 / 单飞 / 每日上限 / 同意门槛 / 指纹回写 / 调整应用。"""
from __future__ import annotations

import hashlib
import json
import re
import threading
from datetime import date

from .. import fingerprint, secrets
from ..store import Store
from . import local, prompts
from .provider import APPLY_FIELDS, CoachError, LocalCoach, dsh_available, parse_reply, resolve

_flight = threading.Lock()


def code_hash(code: str) -> str:
    return hashlib.sha256((code or "").encode("utf-8")).hexdigest()[:16]


def status(store: Store, cfg: dict) -> dict:
    key = secrets.get_api_key()
    try:
        provider = resolve(cfg, key)
        name = provider.name
    except CoachError:
        name = "local"
    return {
        "provider": name,
        "requested": cfg.get("coach_provider") or "auto",
        "key_set": bool(key),
        "key_mask": secrets.key_mask(key),
        "dsh_available": dsh_available(cfg),
        "consent": store.get_meta("coach_consent") == "1",
        "calls_today": store.coach_calls_today(),
        "max_per_day": int(cfg.get("coach_max_per_day") or 10),
        "base_url": cfg.get("coach_base_url") or "https://api.deepseek.com",
        "model": cfg.get("coach_model") or "deepseek-chat",
        "dsh_cmd": cfg.get("coach_dsh_cmd") or "dsh",
    }


def _pick_provider(store: Store, cfg: dict) -> tuple[object, str]:
    """返回 (provider, note)。非 local 需要同意 + 未超每日上限。"""
    provider = resolve(cfg)
    if provider.name == "local":
        return provider, ""
    if store.get_meta("coach_consent") != "1":
        raise ValueError("尚未确认教练隐私说明：代码与题面将发送到你配置的模型服务。请在设置里勾选同意。")
    cap = int(cfg.get("coach_max_per_day") or 10)
    if store.coach_calls_today() >= cap:
        return LocalCoach(), f"今日模型调用已达上限（{cap} 次），本次使用本地规则版。"
    return provider, ""


def _cached_or_call(store: Store, cfg: dict, kind: str, ref_key: str,
                    ctx: dict, local_render) -> dict:
    hit = store.coach_review_get(kind, ref_key)
    if hit:
        return {
            "content": hit["content"],
            "adjustments": json.loads(hit["adjustments"]) if hit["adjustments"] else None,
            "fingers": json.loads(hit["fingers"]) if hit["fingers"] else [],
            "provider": hit["provider"], "model": hit["model"], "cached": True, "note": "",
        }
    provider, note = _pick_provider(store, cfg)
    if provider.name == "local":
        content = local_render(ctx)
        parsed = {"content": content, "adjustments": None, "fingers": []}
        model = "local-rules"
    else:
        if kind == "review":
            system, user = prompts.build_review(ctx)
        else:
            system, user = prompts.build_report(ctx)
        if not _flight.acquire(blocking=False):
            raise CoachError("教练正忙（已有一个请求在跑），稍后再试。")
        try:
            text = provider.complete(system, user, int(cfg.get("coach_timeout") or 60))
        finally:
            _flight.release()
        parsed = parse_reply(text)
        model = cfg.get("coach_model") or "deepseek-chat" if provider.name == "http" else "dsh"
    store.coach_review_put(kind, ref_key, model, provider.name,
                           parsed["content"], parsed["adjustments"], parsed["fingers"])
    pid = (ctx.get("problem") or {}).get("id") or ctx.get("problem_id")
    if pid and parsed["fingers"]:
        for tag in parsed["fingers"]:
            store.fingerprint_add(int(pid), tag, "教练归因", "coach")
    return {**parsed, "provider": provider.name, "model": model, "cached": False, "note": note}


# ---------------------------------------------------------------- 对外能力
def review(store: Store, cfg: dict, problem: dict, mode: str, code: str, result: dict) -> dict:
    """代码点评。result 为本次判题结果（含 metrics/results），由服务端现跑保证真实。"""
    ref_key = f"{problem['id']}:{mode}:{code_hash(code)}"
    failed = [r for r in (result.get("results") or []) if r.get("status") != "pass"]
    ctx = {
        "problem": problem, "mode": mode, "code": code,
        "metrics": result.get("metrics") or {}, "failed": failed, "result": result,
        "finger_counts": store.fingerprint_counts(14),
    }
    out = _cached_or_call(store, cfg, "review", ref_key, ctx, local.render_review)
    out["problem_id"] = problem["id"]
    out["mode"] = mode
    return out


def report(store: Store, cfg: dict, kind: str, data: dict) -> dict:
    if kind not in ("exam", "interview"):
        raise ValueError("kind 只能是 exam 或 interview")
    rid = data.get("exam_id") if kind == "exam" else data.get("interview_id")
    ctx = {"kind": kind, "data": data,
           "problem_id": data.get("problem_id") if kind == "interview" else None}
    return _cached_or_call(store, cfg, kind, f"{kind}:{rid}", ctx, local.render_report)


def followups(store: Store, cfg: dict, data: dict) -> dict:
    ref_key = f"interview:{data.get('interview_id')}"
    hit = store.coach_review_get("followups", ref_key)
    if hit:
        return {"questions": json.loads(hit["content"]), "provider": hit["provider"], "cached": True}
    provider, note = _pick_provider(store, cfg)
    if provider.name == "local":
        questions = local.render_followups({"data": data})
        model = "local-rules"
    else:
        system, user = prompts.build_followups({"data": data})
        if not _flight.acquire(blocking=False):
            raise CoachError("教练正忙，稍后再试。")
        try:
            text = provider.complete(system, user, int(cfg.get("coach_timeout") or 60))
        finally:
            _flight.release()
        questions = [ln.strip() for ln in text.splitlines() if re.match(r"^\s*[1-3][\.、]", ln)][:3]
        if not questions:
            questions = [text.strip()] if text.strip() else local.render_followups({"data": data})
        model = cfg.get("coach_model") or "deepseek-chat" if provider.name == "http" else "dsh"
    store.coach_review_put("followups", ref_key, model, provider.name,
                           json.dumps(questions, ensure_ascii=False), None, [])
    return {"questions": questions, "provider": provider.name, "cached": False, "note": note}


def followup_score(store: Store, cfg: dict, ctx: dict) -> dict:
    """追问评分：模型可用走语义评分，否则规则版。失败一律降级，不阻塞面试流程。"""
    try:
        provider, _ = _pick_provider(store, cfg)
    except (CoachError, ValueError):
        provider = LocalCoach()
    if provider.name == "local":
        return {**local.render_followup_score(ctx.get("answer") or ""), "provider": "local"}
    ref_key = f"qa:{ctx.get('interview_id')}:{code_hash(str(ctx.get('question')) + str(ctx.get('answer')))}"
    hit = store.coach_review_get("followup_score", ref_key)
    if hit:
        obj = json.loads(hit["content"])
        return {**obj, "provider": hit["provider"], "cached": True}
    system, user = prompts.build_followup_score(ctx)
    if not _flight.acquire(blocking=False):
        return {**local.render_followup_score(ctx.get("answer") or ""), "provider": "local"}
    try:
        text = provider.complete(system, user, int(cfg.get("coach_timeout") or 60))
    except CoachError:
        return {**local.render_followup_score(ctx.get("answer") or ""), "provider": "local"}
    finally:
        _flight.release()
    parsed = parse_reply(text)
    score, comment = None, ""
    for block in re.finditer(r"\{[\s\S]*?\}", parsed["content"] + " " + text):
        try:
            obj = json.loads(block.group(0))
        except ValueError:
            continue
        if isinstance(obj, dict) and "score" in obj:
            score = float(obj["score"])
            comment = str(obj.get("comment") or "")
            break
    if score is None:
        return {**local.render_followup_score(ctx.get("answer") or ""), "provider": "local"}
    score = max(0.0, min(100.0, score))
    store.coach_review_put("followup_score", ref_key,
                           cfg.get("coach_model") or "dsh", provider.name,
                           json.dumps({"score": score, "comment": comment}, ensure_ascii=False), None, [])
    return {"score": score, "comment": comment, "provider": provider.name, "cached": False}


def apply(store: Store, cfg: dict, fields: dict) -> dict:
    """把教练调整建议写入配置/meta（白名单，前端逐字段确认后才调用）。"""
    from ..config import load_config, save_config

    applied: dict = {}
    config_changes: dict = {}
    for key in APPLY_FIELDS:
        if key not in fields:
            continue
        value = fields[key]
        if key == "deadline":
            value = str(value)
            date.fromisoformat(value)  # 校验格式
            config_changes["deadline"] = value
        elif key == "max_new_per_day":
            value = int(value)
            if not 1 <= value <= 12:
                raise ValueError("max_new_per_day 应在 1–12 之间")
            config_changes["max_new_per_day"] = value
        elif key == "daily_target":
            value = int(value)
            if not 1 <= value <= 20:
                raise ValueError("daily_target 应在 1–20 之间")
            store.set_meta("coach_daily_target", str(value))
        elif key == "focus_tags":
            if not isinstance(value, list):
                raise ValueError("focus_tags 应为数组")
            store.set_meta("coach_focus_tags", json.dumps([str(v) for v in value][:8], ensure_ascii=False))
        elif key == "exam_cadence":
            store.set_meta("coach_exam_cadence", str(value)[:200])
        applied[key] = value
    if config_changes:
        fresh = load_config()
        fresh.update(config_changes)
        save_config(fresh)
        cfg.update(config_changes)
    return {"applied": applied, "config_changed": bool(config_changes)}