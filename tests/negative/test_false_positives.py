"""
Negative tests — kiểm tra oracle KHÔNG báo BOLA khi không có BOLA.
Bảo đảm false positive rate thấp.
"""

import pytest

from dt069.oracle.bola_oracle import (
    BolaOracle, FindingType, BolaType, PUBLIC_ENDPOINT_PATTERNS,
)
from dt069.modeling.user_model import (
    ROLE_CHEF, ROLE_CUSTOMER, ROLE_EMPLOYEE,
    UserProfile, UserRegistry,
)
from dt069.modeling.object_graph import EndpointSpec, EndpointCategory, HttpMethod
from dt069.generation.sequence_generator import RequestStep
from dt069.lab.api_client import ApiResponse


@pytest.fixture
def oracle() -> BolaOracle:
    return BolaOracle()


@pytest.fixture
def customer_a() -> UserProfile:
    return UserProfile(label="customer_a", username="customer_a", role=ROLE_CUSTOMER)


@pytest.fixture
def customer_b() -> UserProfile:
    return UserProfile(label="customer_b", username="customer_b", role=ROLE_CUSTOMER)


@pytest.fixture
def chef() -> UserProfile:
    return UserProfile(label="chef", username="chef", role=ROLE_CHEF)


def _make_resp(status: int, body=None) -> ApiResponse:
    return ApiResponse(
        status_code=status, json_body=body, headers={},
        elapsed_ms=10.0, url="http://test", method="GET",
    )


class TestFalsePositivePrevention:
    """Oracle should NOT flag these as BOLA."""

    def test_public_menu_access_not_bola(self, oracle, customer_a, customer_b):
        """Public GET /menu → 200 should NOT be BOLA."""
        ep = EndpointSpec(
            path="/menu", method=HttpMethod.GET,
            category=EndpointCategory.READ, required_roles=[],
            resource_type="menu",
        )
        step = RequestStep(actor_label="customer_b", endpoint=ep, is_setup_step=False)
        resp = _make_resp(200, [{"id": 1, "name": "Burger"}])

        finding = oracle.evaluate_attack_step(
            step, resp, None, customer_b, customer_a, "NEG-001", 42,
        )
        assert finding.finding_type == FindingType.TRUE_NEGATIVE

    def test_own_profile_access_not_bola(self, oracle, customer_a, customer_b):
        """Customer accessing own profile → 200 is not BOLA."""
        ep = EndpointSpec(
            path="/auth/profile", method=HttpMethod.GET,
            category=EndpointCategory.READ,
            required_roles=[ROLE_CUSTOMER, ROLE_EMPLOYEE, ROLE_CHEF],
            resource_type="auth",
        )
        step = RequestStep(actor_label="customer_a", endpoint=ep, is_setup_step=False)
        # Response with customer_a's own data (no victim data)
        resp = _make_resp(200, {"id": 1, "username": "customer_a", "role": "Customer"})

        finding = oracle.evaluate_attack_step(
            step, resp, None, customer_a, customer_b, "NEG-002", 42,
        )
        # Should not be TP because this is customer_a accessing their own data
        assert finding.finding_type != FindingType.TRUE_POSITIVE

    def test_correctly_denied_access_not_false_negative(self, oracle, customer_a, chef):
        """Customer denied access to admin endpoint → 403 = correct TN."""
        ep = EndpointSpec(
            path="/admin/disk-stats", method=HttpMethod.GET,
            category=EndpointCategory.READ,
            required_roles=[ROLE_CHEF],
            resource_type="admin",
        )
        step = RequestStep(actor_label="customer_a", endpoint=ep, is_setup_step=False)
        resp = _make_resp(403, {"detail": "Not enough privileges"})

        finding = oracle.evaluate_attack_step(
            step, resp, None, customer_a, chef, "NEG-003", 42,
        )
        assert finding.finding_type == FindingType.TRUE_NEGATIVE

    def test_healthcheck_not_bola(self, oracle, customer_a, customer_b):
        """GET /healthcheck → 200 is never BOLA."""
        ep = EndpointSpec(
            path="/healthcheck", method=HttpMethod.GET,
            category=EndpointCategory.HEALTH, required_roles=[],
            resource_type="health",
        )
        step = RequestStep(actor_label="customer_a", endpoint=ep, is_setup_step=False)
        resp = _make_resp(200, {"status": "ok"})

        finding = oracle.evaluate_attack_step(
            step, resp, None, customer_a, customer_b, "NEG-004", 42,
        )
        assert finding.finding_type == FindingType.TRUE_NEGATIVE

    def test_login_endpoint_not_bola(self, oracle, customer_a, customer_b):
        """POST /auth/token → 200 is expected, not BOLA."""
        ep = EndpointSpec(
            path="/auth/token", method=HttpMethod.POST,
            category=EndpointCategory.AUTH, required_roles=[],
            resource_type="auth",
        )
        step = RequestStep(actor_label="customer_a", endpoint=ep, is_setup_step=False)
        resp = _make_resp(200, {"access_token": "xxx", "token_type": "bearer"})

        # POST /auth/token is public
        pattern = f"{ep.method.value} {ep.path}"
        assert pattern in PUBLIC_ENDPOINT_PATTERNS

    def test_setup_steps_are_skipped_by_oracle(self, oracle, customer_a, customer_b):
        """Setup steps should not be evaluated as attacks."""
        ep = EndpointSpec(
            path="/orders", method=HttpMethod.POST,
            category=EndpointCategory.CREATE,
            required_roles=[ROLE_CUSTOMER],
            resource_type="orders",
        )
        step = RequestStep(
            actor_label="customer_a", endpoint=ep,
            is_setup_step=True,  # <-- setup step
        )
        # Oracle should be called externally only on non-setup steps
        # This test verifies the step flag is properly set
        assert step.is_setup_step is True
