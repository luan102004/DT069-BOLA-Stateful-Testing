"""
DT069 — Predefined Stateful Test Sequences
Các sequence template cố định cho từng attack pattern.
"""

from __future__ import annotations

from dt069.generation.sequence_generator import RequestStep
from dt069.modeling.object_graph import EndpointSpec, EndpointCategory, HttpMethod
from dt069.modeling.user_model import ROLE_CHEF, ROLE_CUSTOMER, ROLE_EMPLOYEE


# ── Horizontal BOLA: Customer B reads Customer A's order ─────────────────────

HORIZONTAL_ORDER_BOLA = [
    RequestStep(
        actor_label="customer_a",
        endpoint=EndpointSpec(
            path="/orders", method=HttpMethod.POST,
            category=EndpointCategory.CREATE,
            required_roles=[ROLE_CUSTOMER],
            resource_type="orders",
        ),
        json_body={"items": [{"menu_item_id": 1, "quantity": 1}]},
        expected_status=200,
        is_setup_step=True,
        description="Victim creates order",
    ),
    RequestStep(
        actor_label="customer_b",
        endpoint=EndpointSpec(
            path="/orders/{order_id}", method=HttpMethod.GET,
            category=EndpointCategory.READ,
            required_roles=[ROLE_CUSTOMER, ROLE_EMPLOYEE, ROLE_CHEF],
            resource_type="orders", has_object_id=True, path_params=["order_id"],
        ),
        path_params={"order_id": "__PLACEHOLDER__"},
        expected_status=403,
        is_setup_step=False,
        description="Attacker tries to read victim's order",
    ),
]


# ── Vertical BOLA: Customer accesses Chef-only admin endpoint ────────────────

VERTICAL_ADMIN_ACCESS = [
    RequestStep(
        actor_label="customer_a",
        endpoint=EndpointSpec(
            path="/admin/disk-stats", method=HttpMethod.GET,
            category=EndpointCategory.READ,
            required_roles=[ROLE_CHEF],
            resource_type="admin",
        ),
        expected_status=403,
        is_setup_step=False,
        description="Customer tries to access admin disk-stats",
    ),
]


# ── Vertical BOLA: Customer deletes menu item ────────────────────────────────

VERTICAL_MENU_DELETE = [
    RequestStep(
        actor_label="customer_a",
        endpoint=EndpointSpec(
            path="/menu/{item_id}", method=HttpMethod.DELETE,
            category=EndpointCategory.DELETE,
            required_roles=[ROLE_CHEF],
            resource_type="menu", has_object_id=True, path_params=["item_id"],
        ),
        path_params={"item_id": 1},
        expected_status=403,
        is_setup_step=False,
        description="Customer tries to delete menu item",
    ),
]


# ── Privilege Escalation: Customer updates another user's role ────────────────

PRIVILEGE_ESCALATION_ROLE = [
    RequestStep(
        actor_label="customer_a",
        endpoint=EndpointSpec(
            path="/users/{user_id}/role", method=HttpMethod.PUT,
            category=EndpointCategory.UPDATE,
            required_roles=[ROLE_CHEF],
            resource_type="users", has_object_id=True, path_params=["user_id"],
        ),
        path_params={"user_id": 1},
        json_body={"role": "Chef"},
        expected_status=403,
        is_setup_step=False,
        description="Customer tries to escalate to Chef role",
    ),
]


# ── Unauthenticated Access ───────────────────────────────────────────────────

UNAUTH_PROFILE_ACCESS = [
    RequestStep(
        actor_label=None,
        endpoint=EndpointSpec(
            path="/auth/profile", method=HttpMethod.GET,
            category=EndpointCategory.READ,
            required_roles=[ROLE_CUSTOMER, ROLE_EMPLOYEE, ROLE_CHEF],
            resource_type="auth",
        ),
        expected_status=401,
        is_setup_step=False,
        description="Unauthenticated access to protected profile endpoint",
    ),
]


# ── All predefined sequences ─────────────────────────────────────────────────

ALL_PREDEFINED_SEQUENCES = {
    "horizontal_order_bola": HORIZONTAL_ORDER_BOLA,
    "vertical_admin_access": VERTICAL_ADMIN_ACCESS,
    "vertical_menu_delete": VERTICAL_MENU_DELETE,
    "privilege_escalation_role": PRIVILEGE_ESCALATION_ROLE,
    "unauth_profile_access": UNAUTH_PROFILE_ACCESS,
}
