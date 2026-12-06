from fastapi.testclient import TestClient
import httpx

from app.main import app

client = TestClient(app)


class FakeResponse:
    def __init__(self, status_code=200, payload=None, content=b"[]"):
        self.status_code = status_code
        self._payload = payload if payload is not None else []
        self.content = content

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            request = httpx.Request("GET", "https://supabase.test/rest/v1/memories")
            response = httpx.Response(self.status_code, request=request)
            raise httpx.HTTPStatusError("upstream error", request=request, response=response)


def test_missing_supabase_configuration_fails_closed(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)

    response = client.get(
        "/api/v1/memories",
        headers={"Authorization": "Bearer caller-session"},
    )

    assert response.status_code == 503
    assert "not configured" in response.json()["detail"].lower()


def test_invalid_supabase_session_is_rejected_before_data_access(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://supabase.test")
    monkeypatch.setenv("SUPABASE_ANON_KEY", "public-anon-test-key")
    calls = []

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def get(self, url, headers):
            calls.append(("auth", url, headers))
            return FakeResponse(status_code=401, payload={"message": "expired"})

    monkeypatch.setattr("app.main.httpx.AsyncClient", FakeAsyncClient)

    response = client.get(
        "/api/v1/memories",
        headers={"Authorization": "Bearer expired-session"},
    )

    assert response.status_code == 401
    assert len(calls) == 1
    assert calls[0][0] == "auth"
    assert calls[0][2]["Authorization"] == "Bearer expired-session"


def test_caller_jwt_is_forwarded_to_rls_without_service_role(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://supabase.test")
    monkeypatch.setenv("SUPABASE_ANON_KEY", "public-anon-test-key")
    monkeypatch.setenv("SUPABASE_SERVICE_ROLE_KEY", "must-never-be-forwarded")
    calls = []

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def get(self, url, headers):
            calls.append(("auth", url, headers))
            return FakeResponse(payload={"id": "user-a"})

        async def request(self, method, url, headers, json=None):
            calls.append(("rest", method, url, headers, json))
            return FakeResponse(payload=[], content=b"[]")

    monkeypatch.setattr("app.main.httpx.AsyncClient", FakeAsyncClient)

    response = client.get(
        "/api/v1/memories",
        headers={"Authorization": "Bearer user-a-session"},
    )

    assert response.status_code == 200
    assert response.json() == {"memories": []}
    auth_call, rest_call = calls
    assert auth_call[2]["Authorization"] == "Bearer user-a-session"
    assert rest_call[1] == "GET"
    assert rest_call[2].endswith("/rest/v1/memories?select=id,memory,category,source,is_active,created_at,updated_at&order=updated_at.desc&limit=100")
    assert rest_call[3]["Authorization"] == "Bearer user-a-session"
    assert rest_call[3]["apikey"] == "public-anon-test-key"
    assert "must-never-be-forwarded" not in repr(rest_call[3])


def test_rls_forbidden_response_is_not_converted_to_success(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://supabase.test")
    monkeypatch.setenv("SUPABASE_ANON_KEY", "public-anon-test-key")

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def get(self, url, headers):
            return FakeResponse(payload={"id": "user-a"})

        async def request(self, method, url, headers, json=None):
            return FakeResponse(status_code=403)

    monkeypatch.setattr("app.main.httpx.AsyncClient", FakeAsyncClient)

    response = client.get(
        "/api/v1/memories",
        headers={"Authorization": "Bearer user-a-session"},
    )

    assert response.status_code == 403
    assert "not allowed" in response.json()["detail"].lower()
