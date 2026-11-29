from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)

PAGES_ORIGIN = "https://tanvirsparklegifts.github.io"
UNTRUSTED_ORIGIN = "https://attacker.example"


def test_pages_origin_is_allowed_for_preflight_requests():
    response = client.options(
        "/health",
        headers={
            "Origin": PAGES_ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type,idempotency-key",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == PAGES_ORIGIN
    assert "POST" in response.headers["access-control-allow-methods"]
    allowed_headers = response.headers["access-control-allow-headers"].lower()
    assert "authorization" in allowed_headers
    assert "content-type" in allowed_headers
    assert "idempotency-key" in allowed_headers
    assert response.headers.get("access-control-allow-credentials") in (None, "false")


def test_untrusted_origin_is_rejected_for_preflight_requests():
    response = client.options(
        "/health",
        headers={
            "Origin": UNTRUSTED_ORIGIN,
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_pages_origin_is_reflected_on_actual_api_response():
    response = client.get("/health", headers={"Origin": PAGES_ORIGIN})

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == PAGES_ORIGIN


def test_untrusted_origin_is_not_reflected_on_actual_api_response():
    response = client.get("/health", headers={"Origin": UNTRUSTED_ORIGIN})

    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers
