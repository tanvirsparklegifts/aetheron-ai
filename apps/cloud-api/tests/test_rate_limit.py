import pytest
from fastapi import HTTPException

from app import main


def test_preview_rate_limit_rejects_requests_over_limit(monkeypatch) -> None:
    main._request_times.clear()
    monkeypatch.setattr(main, "RATE_LIMIT_REQUESTS", 2)
    monkeypatch.setattr(main, "monotonic", lambda: 100.0)
    try:
        main.enforce_preview_rate_limit("chat:203.0.113.10")
        main.enforce_preview_rate_limit("chat:203.0.113.10")
        with pytest.raises(HTTPException) as error:
            main.enforce_preview_rate_limit("chat:203.0.113.10")
        assert error.value.status_code == 429
    finally:
        main._request_times.clear()


def test_preview_rate_limit_expires_old_requests(monkeypatch) -> None:
    main._request_times.clear()
    now = [100.0]
    monkeypatch.setattr(main, "RATE_LIMIT_REQUESTS", 1)
    monkeypatch.setattr(main, "monotonic", lambda: now[0])
    try:
        main.enforce_preview_rate_limit("chat:203.0.113.11")
        now[0] += main.RATE_LIMIT_WINDOW + 0.1
        main.enforce_preview_rate_limit("chat:203.0.113.11")
    finally:
        main._request_times.clear()


def test_preview_rate_limit_isolated_by_client_key(monkeypatch) -> None:
    main._request_times.clear()
    monkeypatch.setattr(main, "RATE_LIMIT_REQUESTS", 1)
    monkeypatch.setattr(main, "monotonic", lambda: 200.0)
    try:
        main.enforce_preview_rate_limit("chat:203.0.113.12")
        main.enforce_preview_rate_limit("chat:203.0.113.13")
    finally:
        main._request_times.clear()
