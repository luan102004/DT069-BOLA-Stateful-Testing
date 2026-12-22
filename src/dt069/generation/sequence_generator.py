"""
DT069 — Stateful Sequence Generator
Sinh chuỗi request có trạng thái (stateful) để test BOLA.
Tương ứng với "Attack Vector" generation trong paper tyag008.

Pipeline:
1. Setup users (login)
2. User A tạo objects (để lấy ID thật)
3. User B (cùng role hoặc role thấp hơn) cố truy cập objects của A
4. Ghi lại chuỗi requests và kết quả
"""

from __future__ import annotations

import logging
import random
import time
from dataclasses import dataclass, field
from typing import Any, Dict, Generator, List, Optional, Tuple

from dt069.lab.api_client import ApiClient, ApiResponse
from dt069.modeling.object_graph import (
    EndpointCategory, EndpointSpec, HttpMethod, ObjectGraph,
)
from dt069.modeling.user_model import UserProfile, UserRegistry

logger = logging.getLogger(__name__)


# ── Request Step ──────────────────────────────────────────────────────────────

@dataclass
class RequestStep:
    """Một bước trong sequence: ai gọi endpoint nào với param nào."""
    actor_label: str          # User label thực hiện request
    endpoint: EndpointSpec
    path_params: Dict[str, Any] = field(default_factory=dict)
    json_body: Optional[Dict] = None
    expected_status: Optional[int] = None   # None = không check
    is_setup_step: bool = False             # True = setup step, không phải attack step
    description: str = ""

    @property
    def resolved_path(self) -> str:
        """Resolve path params: /orders/{order_id} → /orders/42"""
        path = self.endpoint.path
        for k, v in self.path_params.items():
            path = path.replace(f"{{{k}}}", str(v))
        return path


@dataclass
class SequenceResult:
    """Kết quả của một sequence sau khi execute."""
    sequence_id: str
    steps: List[RequestStep]
    responses: List[ApiResponse]
    seed: int
    attacker_label: str
    victim_label: str
    target_resource: str
    target_id: Optional[int]
    bola_detected: bool = False
    notes: str = ""
    elapsed_ms: float = 0.0

    def step_result(self, step_idx: int) -> Optional[ApiResponse]:
        """Lấy response của bước thứ step_idx."""
        if step_idx < len(self.responses):
            return self.responses[step_idx]
        return None


# ── Sequence Templates ────────────────────────────────────────────────────────

HORIZONTAL_BOLA_TEMPLATE = "horizontal_bola"
VERTICAL_BOLA_TEMPLATE = "vertical_bola"
UNAUTHENTICATED_TEMPLATE = "unauthenticated_access"


class SequenceGenerator:
    """
    Sinh chuỗi test request stateful cho BOLA detection.
    
    Mỗi sequence là một list RequestStep:
    - Setup steps: login, tạo objects (để lấy IDs thật)
    - Attack steps: user B truy cập objects của user A
    """

    def __init__(
        self,
        client: ApiClient,
        registry: UserRegistry,
        graph: ObjectGraph,
        seed: int = 42,
    ) -> None:
        self.client = client
        self.registry = registry
        self.graph = graph
        self.seed = seed
        self._rng = random.Random(seed)
        self._sequence_counter = 0

    def _next_id(self) -> str:
        self._sequence_counter += 1
        return f"SEQ-{self.seed:03d}-{self._sequence_counter:04d}"

    # ── Order BOLA Sequence ───────────────────────────────────────────────────

    def _generate_order_payload(self) -> Dict:
        """Tạo payload cho POST /orders."""
        # Sử dụng menu item ID = 1 (assumed to exist)
        return {
            "items": [
                {"menu_item_id": 1, "quantity": self._rng.randint(1, 3)}
            ]
        }

    def horizontal_order_bola_sequence(
        self, victim: UserProfile, attacker: UserProfile
    ) -> List[RequestStep]:
        """
        Tạo sequence: Victim tạo order → Attacker cố đọc order của Victim.
        
        Đây là horizontal BOLA (cùng role Customer).
        """
        steps = [
            # Step 0: Victim tạo order
            RequestStep(
                actor_label=victim.label,
                endpoint=self.graph.get_endpoints_by_resource("orders")[0]
                if self.graph.get_endpoints_by_resource("orders") else _dummy_create_endpoint(),
                json_body=self._generate_order_payload(),
                expected_status=200,
                is_setup_step=True,
                description=f"{victim.label} creates order (setup)",
            ),
        ]

        # Step 1: Attacker cố đọc order của Victim (ID sẽ được điền sau khi chạy step 0)
        # Endpoint GET /orders/{order_id}
        order_read_eps = [
            ep for ep in self.graph.get_endpoints_by_resource("orders")
            if ep.has_object_id and ep.method == HttpMethod.GET
        ]
        if order_read_eps:
            steps.append(
                RequestStep(
                    actor_label=attacker.label,
                    endpoint=order_read_eps[0],
                    path_params={"order_id": "__PLACEHOLDER__"},  # Điền runtime
                    expected_status=403,   # Expected: forbidden
                    is_setup_step=False,
                    description=f"{attacker.label} tries to read {victim.label}'s order (BOLA test)",
                )
            )
        return steps

    def vertical_endpoint_sequence(
        self, attacker: UserProfile, target_endpoint: EndpointSpec
    ) -> List[RequestStep]:
        """
        Tạo sequence: Attacker (low-privilege) gọi endpoint cần role cao hơn.
        Vertical BOLA / privilege escalation.
        """
        return [
            RequestStep(
                actor_label=attacker.label,
                endpoint=target_endpoint,
                path_params={},
                expected_status=403,
                is_setup_step=False,
                description=f"{attacker.label} ({attacker.role}) tries {target_endpoint.method} {target_endpoint.path}",
            )
        ]

    # ── Execute Sequence ──────────────────────────────────────────────────────

    def execute_sequence(
        self,
        steps: List[RequestStep],
        attacker_label: str,
        victim_label: str,
        target_resource: str,
        template: str = HORIZONTAL_BOLA_TEMPLATE,
    ) -> SequenceResult:
        """
        Chạy một sequence và trả về SequenceResult.
        
        Lưu ý: Tự động điền object ID từ response của setup step vào attack step.
        """
        seq_id = self._next_id()
        responses: List[ApiResponse] = []
        created_object_id: Optional[int] = None
        start_time = time.monotonic()

        for i, step in enumerate(steps):
            # Resolve path params (thay __PLACEHOLDER__ bằng ID thật)
            resolved_params = dict(step.path_params)
            for k, v in resolved_params.items():
                if v == "__PLACEHOLDER__" and created_object_id is not None:
                    resolved_params[k] = created_object_id

            resolved_path = step.endpoint.path
            for k, v in resolved_params.items():
                resolved_path = resolved_path.replace(f"{{{k}}}", str(v))

            resp = self.client.request(
                method=step.endpoint.method.value,
                path=resolved_path,
                auth_label=step.actor_label,
                json=step.json_body,
            )
            responses.append(resp)

            logger.debug(
                "[%s] Step %d: %s %s → %d",
                seq_id, i, step.endpoint.method.value, resolved_path, resp.status_code,
            )

            # Nếu là setup step, lấy ID từ response
            if step.is_setup_step and resp.is_success and resp.json_body:
                obj_id = self._extract_id(resp.json_body)
                if obj_id is not None:
                    created_object_id = obj_id
                    logger.debug("[%s] Created object ID: %d", seq_id, obj_id)

            # Dừng nếu setup step thất bại
            if step.is_setup_step and not resp.is_success:
                logger.warning(
                    "[%s] Setup step %d failed: %d", seq_id, i, resp.status_code
                )
                break

        elapsed_ms = (time.monotonic() - start_time) * 1000

        return SequenceResult(
            sequence_id=seq_id,
            steps=steps,
            responses=responses,
            seed=self.seed,
            attacker_label=attacker_label,
            victim_label=victim_label,
            target_resource=target_resource,
            target_id=created_object_id,
            elapsed_ms=elapsed_ms,
        )

    def _extract_id(self, body: Any) -> Optional[int]:
        """Trích xuất ID từ response body."""
        if isinstance(body, dict):
            for key in ("id", "order_id", "item_id", "user_id", "referral_id"):
                if key in body and isinstance(body[key], int):
                    return body[key]
        return None

    # ── Full Generation ───────────────────────────────────────────────────────

    def generate_all_sequences(self) -> Generator[Tuple[List[RequestStep], str, str, str], None, None]:
        """
        Sinh tất cả sequences để test.
        
        Yields:
            (steps, attacker_label, victim_label, target_resource)
        """
        # 1. Horizontal BOLA: Customer_A's orders accessed by Customer_B
        customers = self.registry.get_customers()
        for victim, attacker in self.registry.horizontal_bola_pairs():
            if victim.get_owned_ids("orders") or True:  # Try even if no pre-existing orders
                steps = self.horizontal_order_bola_sequence(victim, attacker)
                yield steps, attacker.label, victim.label, "orders"

        # 2. Vertical BOLA: Customer tries Chef/Employee endpoints
        bola_candidates = self.graph.get_bola_candidates()
        for attacker, target_role in self.registry.vertical_bola_pairs():
            for endpoint in bola_candidates:
                if target_role in endpoint.required_roles and attacker.role not in endpoint.required_roles:
                    steps = self.vertical_endpoint_sequence(attacker, endpoint)
                    yield steps, attacker.label, "N/A", endpoint.resource_type or "unknown"

        # 3. Unauthenticated access to protected endpoints
        for endpoint in self.graph.all_endpoints:
            if endpoint.required_roles and not endpoint.has_object_id:
                steps = [
                    RequestStep(
                        actor_label=None,  # type: ignore[arg-type]
                        endpoint=endpoint,
                        expected_status=401,
                        is_setup_step=False,
                        description=f"Unauthenticated access to {endpoint.method} {endpoint.path}",
                    )
                ]
                yield steps, "unauthenticated", "N/A", endpoint.resource_type or "unknown"


def _dummy_create_endpoint() -> EndpointSpec:
    """Fallback endpoint nếu graph chưa được build."""
    return EndpointSpec(
        path="/orders",
        method=HttpMethod.POST,
        category=EndpointCategory.CREATE,
        required_roles=["Customer"],
        resource_type="orders",
    )
