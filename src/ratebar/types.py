# src/ratebar/types.py
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


@dataclass(frozen=True)
class UsageSnapshot:
    five_hour_pct: float            # 0–100
    weekly_pct: float               # 0–100
    five_hour_resets_at: Optional[datetime]
    weekly_resets_at: Optional[datetime]


class Status(Enum):
    OK = "ok"                  # snapshot fetched
    NO_TOKEN = "no_token"      # not signed in to Claude Code
    UNREACHABLE = "unreachable"  # offline / endpoint changed / HTTP error


@dataclass(frozen=True)
class UsageResult:
    """Outcome of a fetch attempt, tagged with why it failed so the UI can
    say something useful instead of a single undiagnosable "no data"."""
    status: Status
    snapshot: Optional[UsageSnapshot] = None
