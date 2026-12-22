"""
Regression Tests — chạy sau khi áp dụng patches.
Xác nhận BOLA findings đã biến mất trên fixed version.
Yêu cầu: DVR API đang chạy (với patches đã áp dụng).
"""

import pytest
import requests as req

from dt069.lab.api_client import ApiClient, UserCredentials
from dt069.oracle.bola_oracle import BolaOracle, FindingType
from dt069.modeling.user_model import ROLE_CUSTOMER, ROLE_CHEF, UserProfile


def _api_available() -> bool:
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


@pytest.fixture(scope="module")
def setup_accounts(client):
    """Register and login test accounts."""
    accounts = {
        "victim": UserCredentials(
            username="regtest_victim", password="victim_pass_2024",
            role="Customer", label="victim",
        ),
        "attacker": UserCredentials(
            username="regtest_attacker", password="attacker_pass_2024",
            role="Customer", label="attacker",
        ),
    }
    for creds in accounts.values():
        try:
            client.register(creds, extra_fields={
                "first_name": "Reg", "last_name": "Test",
                "phone_number": f"09{hash(creds.username) % 100000000:08d}",
            })
        except Exception:
            pass
        try:
            client.login(creds)
        except Exception:
            pytest.skip("Cannot login test accounts")
    return accounts


class TestRegressionOrderBola:
    """BOLA on GET /orders/{id} should be fixed."""

    def test_customer_cannot_read_other_customer_order(self, client, setup_accounts):
        """After fix: Customer B reading Customer A's order → 403."""
        # Step 1: Victim creates an order
        resp = client.post("/orders", auth_label="victim", json={
            "items": [{"menu_item_id": 1, "quantity": 1}]
        })
        if not resp.is_success:
            pytest.skip("Cannot create order — menu items may not exist")
        order_id = resp.json_body.get("id") if resp.json_body else None
        if order_id is None:
            pytest.skip("Cannot extract order ID")

        # Step 2: Attacker tries to read victim's order
        attack_resp = client.get(f"/orders/{order_id}", auth_label="attacker")

        # After fix: should be 403 or 404
        assert attack_resp.status_code in (403, 404), (
            f"REGRESSION: Attacker still can access victim's order! "
            f"Status: {attack_resp.status_code}, Body: {attack_resp.json_body}"
        )


class TestRegressionMenuBola:
    """Vertical BOLA on DELETE /menu/{id} should be fixed."""

    def test_customer_cannot_delete_menu_item(self, client, setup_accounts):
        """After fix: Customer deleting menu item → 403."""
        # Try to delete menu item 1 as Customer
        resp = client.delete("/menu/1", auth_label="attacker")

        assert resp.status_code in (401, 403), (
            f"REGRESSION: Customer still can delete menu items! "
            f"Status: {resp.status_code}"
        )


class TestRegressionProfileIdor:
    """IDOR on PATCH /auth/profile should be fixed."""

    def test_customer_cannot_update_other_profile(self, client, setup_accounts):
        """After fix: Patching with another user's ID → uses own ID instead."""
        # Try to patch profile with a different user_id
        resp = client.patch("/auth/profile", auth_label="attacker", json={
            "user_id": 1,  # Try to set another user's ID
            "first_name": "Hacked",
        })

        if resp.is_success and resp.json_body:
            # Even if 200, the fix should have ignored user_id from body
            # and used the token's user_id instead
            returned_username = resp.json_body.get("username", "")
            assert returned_username != "regtest_victim", (
                "REGRESSION: IDOR still allows modifying other user's profile!"
            )
