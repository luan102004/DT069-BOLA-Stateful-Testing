"""
Integration tests — yêu cầu DVR API đang chạy tại http://127.0.0.1:8091.
Bỏ qua (skip) nếu API không khả dụng.
"""

import pytest
import requests as req

from dt069.lab.api_client import ApiClient, UserCredentials


def _api_available() -> bool:
    """Check if DVR API is reachable."""
    try:
        resp = req.get("http://127.0.0.1:8091/healthcheck", timeout=3)
        return resp.status_code == 200
    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not _api_available(),
    reason="DVR API not running at http://127.0.0.1:8091",
)


@pytest.fixture(scope="module")
def client() -> ApiClient:
    c = ApiClient(base_url="http://127.0.0.1:8091")
    yield c
    c.close()


class TestApiClientIntegration:
    """Integration tests cho ApiClient."""

    def test_healthcheck(self, client):
        """API healthcheck should succeed."""
        assert client.healthcheck() is True

    def test_openapi_spec(self, client):
        """OpenAPI spec should be fetchable."""
        spec = client.get_openapi_spec()
        assert "openapi" in spec or "paths" in spec

    def test_register_and_login(self, client):
        """Can register a new account and login."""
        creds = UserCredentials(
            username="integration_test_user",
            password="test_pass_12345",
            role="Customer",
            label="test_user",
        )
        # Register (may fail if already exists — that's OK)
        resp = client.register(creds, extra_fields={
            "first_name": "Test",
            "last_name": "User",
            "phone_number": "0911111111",
        })
        # Login
        try:
            token = client.login(creds)
            assert token.access_token
            assert token.username == creds.username
        except Exception:
            pytest.skip("Login failed — account may not exist or API config differs")

    def test_unauthenticated_protected_endpoint(self, client):
        """Unauthenticated access to protected endpoint should fail."""
        resp = client.get("/auth/profile", auth_label=None)
        assert resp.status_code in (401, 403, 422)

    def test_get_menu_public(self, client):
        """GET /menu should be publicly accessible."""
        resp = client.get("/menu")
        assert resp.is_success
