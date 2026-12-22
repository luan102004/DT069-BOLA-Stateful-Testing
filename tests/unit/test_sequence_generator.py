"""
Unit tests cho SequenceGenerator và ObjectGraph.
Chạy được offline (không cần API server).
"""

import pytest
from unittest.mock import MagicMock, patch

from dt069.generation.sequence_generator import (
    RequestStep, SequenceGenerator, SequenceResult,
    HORIZONTAL_BOLA_TEMPLATE, VERTICAL_BOLA_TEMPLATE,
)
from dt069.modeling.object_graph import (
    EndpointSpec, EndpointCategory, HttpMethod,
    ObjectGraph, DependencyEdge, build_dvr_graph,
)
from dt069.modeling.user_model import (
    ROLE_CHEF, ROLE_CUSTOMER, ROLE_EMPLOYEE,
    UserProfile, UserRegistry,
)
from dt069.lab.api_client import ApiClient, ApiResponse


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def registry() -> UserRegistry:
    reg = UserRegistry()
    reg.register(UserProfile(label="customer_a", username="ca", role=ROLE_CUSTOMER))
    reg.register(UserProfile(label="customer_b", username="cb", role=ROLE_CUSTOMER))
    reg.register(UserProfile(label="chef", username="chef", role=ROLE_CHEF))
    reg.register(UserProfile(label="employee", username="emp", role=ROLE_EMPLOYEE))
    return reg


@pytest.fixture
def dvr_graph() -> ObjectGraph:
    return build_dvr_graph()


# ── Tests: ObjectGraph ────────────────────────────────────────────────────────

class TestObjectGraph:
    """Test object dependency graph."""

    def test_dvr_graph_has_endpoints(self, dvr_graph):
        """DVR graph should have all major endpoints."""
        assert len(dvr_graph.all_endpoints) >= 15

    def test_dvr_graph_bola_candidates(self, dvr_graph):
        """BOLA candidates = endpoints with object ID + auth required."""
        candidates = dvr_graph.get_bola_candidates()
        assert len(candidates) >= 3  # orders/{id}, users/{id}/role, etc.

    def test_dvr_graph_has_resource_groups(self, dvr_graph):
        """Graph should group endpoints by resource type."""
        assert "orders" in dvr_graph.resource_types
        assert "menu" in dvr_graph.resource_types
        assert "auth" in dvr_graph.resource_types

    def test_create_read_pairs(self, dvr_graph):
        """Should find create→read pairs for BOLA sequence generation."""
        pairs = dvr_graph.get_create_read_pairs()
        # At least orders: POST /orders → GET /orders/{id}
        assert len(pairs) >= 1

    def test_endpoints_with_object_id(self, dvr_graph):
        """Endpoints with object IDs in path should be identified."""
        eps = dvr_graph.get_endpoints_with_object_id()
        paths = [e.path for e in eps]
        assert any("{order_id}" in p for p in paths)

    def test_serialization_roundtrip(self, dvr_graph, tmp_path):
        """Graph can be serialized to JSON."""
        out_file = tmp_path / "graph.json"
        dvr_graph.save(out_file)
        assert out_file.exists()
        import json
        data = json.loads(out_file.read_text())
        assert "endpoints" in data
        assert "bola_candidates" in data


# ── Tests: RequestStep ────────────────────────────────────────────────────────

class TestRequestStep:
    """Test request step resolution."""

    def test_resolve_path_params(self):
        ep = EndpointSpec(
            path="/orders/{order_id}",
            method=HttpMethod.GET,
            category=EndpointCategory.READ,
            required_roles=[ROLE_CUSTOMER],
            path_params=["order_id"],
            has_object_id=True,
            resource_type="orders",
        )
        step = RequestStep(
            actor_label="customer_a",
            endpoint=ep,
            path_params={"order_id": 42},
        )
        assert step.resolved_path == "/orders/42"

    def test_placeholder_path(self):
        ep = EndpointSpec(
            path="/orders/{order_id}",
            method=HttpMethod.GET,
            category=EndpointCategory.READ,
            required_roles=[ROLE_CUSTOMER],
            has_object_id=True,
            resource_type="orders",
        )
        step = RequestStep(
            actor_label="customer_b",
            endpoint=ep,
            path_params={"order_id": "__PLACEHOLDER__"},
        )
        assert "__PLACEHOLDER__" in step.resolved_path


# ── Tests: SequenceGenerator ─────────────────────────────────────────────────

class TestSequenceGenerator:
    """Test sequence generation logic."""

    def test_horizontal_sequence_has_setup_and_attack(self, registry, dvr_graph):
        client = MagicMock(spec=ApiClient)
        gen = SequenceGenerator(client=client, registry=registry, graph=dvr_graph, seed=42)
        victim = registry.get("customer_a")
        attacker = registry.get("customer_b")

        steps = gen.horizontal_order_bola_sequence(victim, attacker)

        setup_steps = [s for s in steps if s.is_setup_step]
        attack_steps = [s for s in steps if not s.is_setup_step]
        assert len(setup_steps) >= 1  # At least 1 create step
        assert len(attack_steps) >= 1  # At least 1 attack step

    def test_vertical_sequence(self, registry, dvr_graph):
        client = MagicMock(spec=ApiClient)
        gen = SequenceGenerator(client=client, registry=registry, graph=dvr_graph, seed=42)

        admin_ep = EndpointSpec(
            path="/admin/disk-stats", method=HttpMethod.GET,
            category=EndpointCategory.READ, required_roles=[ROLE_CHEF],
            resource_type="admin",
        )
        customer = registry.get("customer_a")
        steps = gen.vertical_endpoint_sequence(customer, admin_ep)

        assert len(steps) == 1
        assert not steps[0].is_setup_step
        assert steps[0].expected_status == 403

    def test_seed_determinism(self, registry, dvr_graph):
        """Same seed → same sequence order."""
        client = MagicMock(spec=ApiClient)
        gen1 = SequenceGenerator(client=client, registry=registry, graph=dvr_graph, seed=42)
        gen2 = SequenceGenerator(client=client, registry=registry, graph=dvr_graph, seed=42)

        seqs1 = list(gen1.generate_all_sequences())
        seqs2 = list(gen2.generate_all_sequences())

        # Same number of sequences
        assert len(seqs1) == len(seqs2)
