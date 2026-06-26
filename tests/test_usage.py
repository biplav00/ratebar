from ratebar import usage, fetcher_live
from ratebar.types import UsageSnapshot, Status

_LIVE = UsageSnapshot(47.0, 12.0, None, None)


def test_get_ok(monkeypatch):
    monkeypatch.setattr(usage, "fetch_live", lambda: _LIVE)
    result = usage.get()
    assert result.status is Status.OK
    assert result.snapshot is _LIVE


def test_get_no_token(monkeypatch):
    def boom():
        raise fetcher_live.NoToken("not signed in")

    monkeypatch.setattr(usage, "fetch_live", boom)
    result = usage.get()
    assert result.status is Status.NO_TOKEN
    assert result.snapshot is None


def test_get_unreachable(monkeypatch):
    def boom():
        raise RuntimeError("endpoint down")

    monkeypatch.setattr(usage, "fetch_live", boom)
    assert usage.get().status is Status.UNREACHABLE
