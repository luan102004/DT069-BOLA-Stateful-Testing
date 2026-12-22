"""
Unit tests cho BolaOracle — BOLA detection logic.
Chạy được offline (không cần API server).
"""

import pytest
from unittest.mock import MagicMock

from dt069.oracle.bola_oracle import (
    BolaFinding, BolaOracle, BolaType, FindingAggregator, FindingType,
    PUBLIC_ENDPOINT_PATTERNS,
)
from dt069.modeling.user_model import (
    ROLE_CHEF, ROLE_CUSTOMER, ROLE_EMPLOYEE,
    UserProfile, UserRegistry,
)
from dt069.modeling.object_graph import EndpointSpec, EndpointCategory, HttpMethod
from dt069.generation.sequence_generator import RequestStep
from dt069.lab.api_client import ApiResponse


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def customer_a() -> UserProfile:
    return UserProfile(label="customer_a", username="customer_a", role=ROLE_CUSTOMER)


@pytest.fixture
def customer_b() -> UserProfile:
    return UserProfile(label="customer_b", username="customer_b", role=ROLE_CUSTOMER)


@pytest.fixture
def chef() -> UserProfile:
    return UserProfile(label="chef", username="chef_admin", role=ROLE_CHEF)


@pytest.fixture
def registry(customer_a, customer_b, chef) -> UserRegistry:
    reg = UserRegistry()
    reg.register(customer_a)
    reg.register(customer_b)
    reg.register(chef)
    return reg


@pytest.fixture
def oracle(registry) -> BolaOracle:
    return BolaOracle(registry=registry)


def _make_order_endpoint() -> EndpointSpec:
    return EndpointSpec(
        path="/orders/{order_id}",
        method=HttpMethod.GET,
        category=EndpointCategory.READ,
        required_roles=[ROLE_CUSTOMER, ROLE_EMPLOYEE, ROLE_CHEF],
        resource_type="orders",
        has_object_id=True,
        path_params=["order_id"],
    )


def _make_menu_public_endpoint() -> EndpointSpec:
    return EndpointSpec(
        path="/menu/{item_id}",
        method=HttpMethod.GET,
        category=EndpointCategory.READ,
        required_roles=[],
        resource_type="menu",
        has_object_id=True,
    )


def _make_admin_endpoint() -> EndpointSpec:
    return EndpointSpec(
        path="/admin/disk-stats",
        method=HttpMethod.GET,
        category=EndpointCategory.READ,
        required_roles=[ROLE_CHEF],
        resource_type="admin",
    )


def _make_api_response(status_code: int, body=None) -> ApiResponse:
    return ApiResponse(
        status_code=status_code,
        json_body=body,
        headers={},
        elapsed_ms=50.0,
        url="http://127.0.0.1:8091/test",
        method="GET",
    )


def _make_attack_step(endpoint: EndpointSpec, actor: str) -> RequestStep:
    return RequestStep(
        actor_label=actor,
        endpoint=endpoint,
        is_setup_step=False,
        description="test attack step",
    )


# ── Tests: Oracle Decision Logic ─────────────────────────────────────────────

class TestOracleDecisionLogic:
    """Test oracle phân loại findings đúng."""

    def test_403_is_true_negative(self, oracle, customer_a, customer_b):
        """403 → auth enforced → TN."""
        step = _make_attack_step(_make_order_endpoint(), "customer_b")
        resp = _make_api_response(403, {"detail": "Not authorized"})

        finding = oracle.evaluate_attack_step(
            step, resp, created_object_id=1,
            attacker=customer_b, victim=customer_a,
            sequence_id="TEST-001", seed=42,
        )
        assert finding.finding_type == FindingType.TRUE_NEGATIVE

    def test_401_is_true_negative(self, oracle, customer_a, customer_b):
        """401 → unauthenticated → TN."""
        step = _make_attack_step(_make_order_endpoint(), "customer_b")
        resp = _make_api_response(401, {"detail": "Not authenticated"})

        finding = oracle.evaluate_attack_step(
            step, resp, created_object_id=1,
            attacker=customer_b, victim=customer_a,
            sequence_id="TEST-002", seed=42,
        )
        assert finding.finding_type == FindingType.TRUE_NEGATIVE

    def test_404_is_true_negative(self, oracle, customer_a, customer_b):
        """404 → object not found → TN (not BOLA)."""
        step = _make_attack_step(_make_order_endpoint(), "customer_b")
        resp = _make_api_response(404, {"detail": "Order not found"})

        finding = oracle.evaluate_attack_step(
            step, resp, created_object_id=9999,
            attacker=customer_b, victim=customer_a,
            sequence_id="TEST-003", seed=42,
        )
        assert finding.finding_type == FindingType.TRUE_NEGATIVE

    def test_public_endpoint_200_is_true_negative(self, oracle, customer_a, customer_b):
        """Public endpoint (GET /menu/{item_id}) → 200 is not BOLA."""
        step = _make_attack_step(_make_menu_public_endpoint(), "customer_b")
        resp = _make_api_response(200, {"id": 1, "name": "Burger"})

        finding = oracle.evaluate_attack_step(
            step, resp, created_object_id=1,
            attacker=customer_b, victim=customer_a,
            sequence_id="TEST-004", seed=42,
        )
        assert finding.finding_type == FindingType.TRUE_NEGATIVE

    def test_vertical_bola_customer_accesses_admin(self, oracle, customer_a, chef):
        """Customer accesses Chef-only endpoint → 200 = BOLA TP."""
        step = _make_attack_step(_make_admin_endpoint(), "customer_a")
        resp = _make_api_response(200, {"disk_usage": "50%"})

        finding = oracle.evaluate_attack_step(
            step, resp, created_object_id=None,
            attacker=customer_a, victim=chef,
            sequence_id="TEST-005", seed=42,
        )
        assert finding.finding_type == FindingType.TRUE_POSITIVE
        assert finding.bola_type == BolaType.VERTICAL

    def test_horizontal_bola_victim_data_found(self, oracle, customer_a, customer_b):
        """Customer_B accesses Customer_A's order, response contains A's data → horizontal BOLA TP."""
        step = _make_attack_step(_make_order_endpoint(), "customer_b")
        resp = _make_api_response(200, {
            "id": 1, "customer_id": 100, "items": [],
            "username": "customer_a",  # Victim's username in response!
        })

        finding = oracle.evaluate_attack_step(
            step, resp, created_object_id=1,
            attacker=customer_b, victim=customer_a,
            sequence_id="TEST-006", seed=42,
        )
        assert finding.finding_type == FindingType.TRUE_POSITIVE
        assert finding.bola_type == BolaType.HORIZONTAL


# ── Tests: Finding Aggregator ─────────────────────────────────────────────────

class TestFindingAggregator:
    """Test deduplication và aggregation."""

    def _make_tp_finding(self, endpoint: str, attacker_role: str, victim_role: str, bola_type: str) -> BolaFinding:
        return BolaFinding(
            finding_id="F-001",
            finding_type=FindingType.TRUE_POSITIVE,
            bola_type=BolaType(bola_type),
            endpoint_pattern=endpoint,
            attacker_role=attacker_role,
            victim_role=victim_role,
            attacker_label="attacker",
            victim_label="victim",
            target_resource="orders",
            target_id=1,
            response_status=200,
            response_body_snippet="...",
            sequence_id="SEQ-001",
            seed=42,
        )

    def test_dedup_same_finding(self):
        """Same endpoint+role combo → only 1 unique finding."""
        agg = FindingAggregator()
        f1 = self._make_tp_finding("GET /orders/{order_id}", ROLE_CUSTOMER, ROLE_CUSTOMER, "HORIZONTAL")
        f2 = self._make_tp_finding("GET /orders/{order_id}", ROLE_CUSTOMER, ROLE_CUSTOMER, "HORIZONTAL")

        agg.add_finding(f1)
        agg.add_finding(f2)

        assert len(agg.true_positives) == 2       # Total raw
        assert len(agg.unique_bola_findings) == 1  # Unique (deduped)

    def test_different_endpoints_are_unique(self):
        """Different endpoints → separate unique findings."""
        agg = FindingAggregator()
        f1 = self._make_tp_finding("GET /orders/{order_id}", ROLE_CUSTOMER, ROLE_CUSTOMER, "HORIZONTAL")
        f2 = self._make_tp_finding("GET /admin/disk-stats", ROLE_CUSTOMER, ROLE_CHEF, "VERTICAL")

        agg.add_finding(f1)
        agg.add_finding(f2)

        assert len(agg.unique_bola_findings) == 2

    def test_fpr_calculation(self):
        """FPR = FP / (FP+TP)."""
        agg = FindingAggregator()
        tp = self._make_tp_finding("GET /orders/{order_id}", ROLE_CUSTOMER, ROLE_CUSTOMER, "HORIZONTAL")
        fp = BolaFinding(
            finding_id="F-FP",
            finding_type=FindingType.FALSE_POSITIVE,
            bola_type=BolaType.HORIZONTAL,
            endpoint_pattern="GET /other",
            attacker_role=ROLE_CUSTOMER,
            victim_role=ROLE_CUSTOMER,
            attacker_label="a", victim_label="b",
            target_resource="other", target_id=1,
            response_status=200, response_body_snippet="",
            sequence_id="SEQ-FP", seed=42,
        )
        agg.add_finding(tp)
        agg.add_finding(fp)

        assert agg.false_positive_rate() == pytest.approx(0.5)

    def test_empty_aggregator_fpr_zero(self):
        """No findings → FPR = 0."""
        agg = FindingAggregator()
        assert agg.false_positive_rate() == 0.0


# ── Tests: User Model ────────────────────────────────────────────────────────

class TestUserModel:
    """Test user registry và BOLA pair generation."""

    def test_horizontal_pairs(self, registry):
        """Customers should generate horizontal BOLA pairs."""
        pairs = registry.horizontal_bola_pairs()
        # At least customer_a↔customer_b
        customer_pairs = [
            (a.label, v.label) for a, v in pairs
            if a.role == ROLE_CUSTOMER and v.role == ROLE_CUSTOMER
        ]
        assert ("customer_b", "customer_a") in customer_pairs
        assert ("customer_a", "customer_b") in customer_pairs

    def test_vertical_pairs(self, registry):
        """Customers should have vertical BOLA pairs for Employee/Chef."""
        pairs = registry.vertical_bola_pairs()
        customer_targets = [
            (a.label, target) for a, target in pairs
            if a.label == "customer_a"
        ]
        target_roles = [t for _, t in customer_targets]
        assert ROLE_EMPLOYEE in target_roles
        assert ROLE_CHEF in target_roles

    def test_owned_object_tracking(self, customer_a):
        """User can track owned objects."""
        customer_a.add_owned_object("orders", 42)
        customer_a.add_owned_object("orders", 99)
        assert customer_a.get_owned_ids("orders") == [42, 99]
        assert customer_a.get_owned_ids("menu") == []
