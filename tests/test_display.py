from datetime import datetime, timedelta

from ratebar import display
from ratebar.types import UsageSnapshot, UsageResult, Status

_NOW = datetime(2026, 6, 25, 15, 0, 0)  # naive local, same clock as _last_time
_SNAP = UsageSnapshot(90.0, 40.0, None, None)


def test_ok_is_live_and_colored():
    state = display.decide(UsageResult(Status.OK, _SNAP), None, None, _NOW)
    assert state.badge_text == "● live"
    assert state.disabled is False
    assert state.menu_title == " 90%"
    assert state.windows[0].pct_text == "90%"
    assert state.windows[0].color == (1.0, 0.23, 0.19)  # red, >=85


def test_no_token_blanks_and_prompts_signin():
    state = display.decide(UsageResult(Status.NO_TOKEN), None, None, _NOW)
    assert state.badge_text == "● sign in"
    assert state.disabled is True
    assert state.menu_title == " —"
    assert all(r.pct_text == "—" for r in state.windows)


def test_unreachable_keeps_recent_snapshot_as_stale():
    state = display.decide(
        UsageResult(Status.UNREACHABLE), _SNAP, _NOW - timedelta(minutes=5), _NOW
    )
    assert state.badge_text == "● stale"
    assert state.disabled is True
    assert state.windows[0].pct_text == "90%"  # last numbers kept


def test_unreachable_drops_old_snapshot_to_no_data():
    state = display.decide(
        UsageResult(Status.UNREACHABLE), _SNAP, _NOW - timedelta(hours=2), _NOW
    )
    assert state.badge_text == "● no data"


def test_unreachable_with_no_history_is_no_data():
    state = display.decide(UsageResult(Status.UNREACHABLE), None, None, _NOW)
    assert state.badge_text == "● no data"
