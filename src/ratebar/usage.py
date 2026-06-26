from __future__ import annotations

from .fetcher_live import fetch_live, NoToken
from .types import UsageResult, Status


def get() -> UsageResult:
    """Fetch the official usage snapshot, tagged with why it failed
    (no token vs offline/endpoint-changed). Never raises."""
    try:
        return UsageResult(Status.OK, fetch_live())
    except NoToken:
        return UsageResult(Status.NO_TOKEN)
    except Exception:
        return UsageResult(Status.UNREACHABLE)
