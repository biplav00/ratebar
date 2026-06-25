"""The app's decision layer, pure and AppKit-free. `decide()` maps a fetch
result + the last good snapshot to a DisplayState describing exactly what every
widget should show (menu title/colour, badge, "updated" line, per-window rows).
app.py just blits the result onto AppKit; the interesting logic lives here so a
test can assert on it without launching NSApplication."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Optional

from . import render
from .types import Status, UsageResult, UsageSnapshot

_GREEN = (0.20, 0.78, 0.35)
_GRAY = (0.6, 0.6, 0.6)
# ponytail: fixed cap — past this, stale numbers are misleading, show nothing.
_STALE_MAX = timedelta(minutes=30)


@dataclass(frozen=True)
class WindowRow:
    name: str
    pct_text: str        # "42%" or "—"
    fraction: float      # 0..1 for the bar
    color: tuple         # rgb 0..1
    reset: str           # reset_label or "—"


@dataclass(frozen=True)
class DisplayState:
    menu_title: str      # status-item title, e.g. " 42%" / " —"
    menu_color: tuple    # ring colour
    menu_pct: float      # ring fill (0..100)
    disabled: bool       # grey the whole status item
    badge_text: str      # "● live" / "● stale" / "● sign in" / "● no data"
    badge_color: tuple
    updated: str         # "Updated 3:04 PM" / "Last updated …" / "—"
    windows: List[WindowRow]


_BLANK_ROWS = [
    WindowRow("5-hour window", "—", 0.0, _GRAY, "—"),
    WindowRow("Weekly", "—", 0.0, _GRAY, "—"),
]


def _rows(snap: UsageSnapshot) -> List[WindowRow]:
    def row(name, pct, reset):
        return WindowRow(name, f"{pct:.0f}%", pct / 100.0,
                         render.severity_color(pct), render.reset_label(reset))
    return [row("5-hour window", snap.five_hour_pct, snap.five_hour_resets_at),
            row("Weekly", snap.weekly_pct, snap.weekly_resets_at)]


def _unavailable(badge: str) -> DisplayState:
    return DisplayState(" —", _GRAY, 0.0, True, badge, _GRAY, "—", _BLANK_ROWS)


def decide(result: UsageResult, prev_snapshot: Optional[UsageSnapshot],
           prev_time: Optional[datetime], now: datetime) -> DisplayState:
    if result.status is Status.OK:
        snap = result.snapshot
        fh = snap.five_hour_pct
        return DisplayState(
            menu_title=f" {fh:.0f}%",
            menu_color=render.severity_color(fh),
            menu_pct=fh,
            disabled=False,
            badge_text="● live",
            badge_color=_GREEN,
            updated="Updated " + now.strftime("%-I:%M %p"),
            windows=_rows(snap),
        )

    if result.status is Status.NO_TOKEN:
        return _unavailable("● sign in")

    # UNREACHABLE: keep the last numbers (dimmed) if recent, else show nothing.
    if (prev_snapshot is not None and prev_time is not None
            and now - prev_time <= _STALE_MAX):
        fh = prev_snapshot.five_hour_pct
        return DisplayState(
            menu_title=f" {fh:.0f}%",
            menu_color=_GRAY,
            menu_pct=fh,
            disabled=True,
            badge_text="● stale",
            badge_color=_GRAY,
            updated="Last updated " + prev_time.strftime("%-I:%M %p"),
            windows=_rows(prev_snapshot),
        )
    return _unavailable("● no data")
