"""Agent 教练（P5 / DESIGN_v3 §6）：dsh → HTTP(DeepSeek) → 本地规则三层后端。"""
from .provider import CoachError, LocalCoach, resolve  # noqa: F401
from .service import apply, followup_score, followups, report, review, status  # noqa: F401