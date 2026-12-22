"""
DT069 — Delta Debugger (Sequence Minimizer)
Rút gọn failing test sequence xuống dạng tối thiểu tái hiện được.

Dựa trên Delta Debugging (Zeller 1999):
- Chia sequence thành halves
- Thử loại bỏ từng nửa
- Giữ nửa vẫn reproduce lỗi
- Lặp cho đến khi không thể rút gọn thêm

Input: Sequence đầy đủ đã được xác nhận là BOLA
Output: Sequence tối thiểu vẫn reproduce BOLA
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Callable, List, Optional, Tuple

from dt069.generation.sequence_generator import RequestStep, SequenceResult
from dt069.lab.api_client import ApiClient, ApiResponse
from dt069.oracle.bola_oracle import BolaFinding, BolaOracle, FindingType

logger = logging.getLogger(__name__)

MAX_ITERATIONS = 15  # Giới hạn số vòng lặp delta debugging


@dataclass
class MinimizationResult:
    """Kết quả của delta debugging."""
    original_length: int
    minimized_length: int
    minimized_steps: List[RequestStep]
    reduction_ratio: float  # 1 - (minimized/original)
    iterations_used: int
    reproduced_bola: bool
    notes: str = ""

    @property
    def reduced_by_percent(self) -> float:
        return self.reduction_ratio * 100


class DeltaDebugger:
    """
    Delta Debugger cho test sequences.
    
    Chiến lược:
    1. Xác nhận sequence gốc reproduce BOLA (precondition)
    2. Thử loại bỏ từng nửa của attack steps (giữ setup steps)
    3. Nếu vẫn reproduce → giữ nửa đó và tiếp tục
    4. Nếu không reproduce → thử nửa kia
    5. Lặp cho đến khi còn 1 step hoặc không thể rút thêm
    """

    def __init__(
        self,
        client: ApiClient,
        oracle: BolaOracle,
        attacker_label: str,
        victim_label: str,
        attacker_role: str,
        victim_role: str,
        max_iterations: int = MAX_ITERATIONS,
    ) -> None:
        self.client = client
        self.oracle = oracle
        self.attacker_label = attacker_label
        self.victim_label = victim_label
        self.attacker_role = attacker_role
        self.victim_role = victim_role
        self.max_iterations = max_iterations

    def _execute_steps(
        self,
        steps: List[RequestStep],
    ) -> Tuple[List[ApiResponse], Optional[int]]:
        """Chạy một list steps và trả về (responses, created_object_id)."""
        responses: List[ApiResponse] = []
        created_id: Optional[int] = None

        for step in steps:
            # Resolve path params
            resolved_path = step.endpoint.path
            if created_id is not None:
                for k in step.path_params:
                    if step.path_params[k] == "__PLACEHOLDER__":
                        step.path_params[k] = created_id
                for k, v in step.path_params.items():
                    resolved_path = resolved_path.replace(f"{{{k}}}", str(v))

            resp = self.client.request(
                method=step.endpoint.method.value,
                path=resolved_path,
                auth_label=step.actor_label,
                json=step.json_body,
            )
            responses.append(resp)

            if step.is_setup_step and resp.is_success and resp.json_body:
                obj_id = self._extract_id(resp.json_body)
                if obj_id is not None:
                    created_id = obj_id

        return responses, created_id

    def _extract_id(self, body: Any) -> Optional[int]:
        if isinstance(body, dict):
            for key in ("id", "order_id", "item_id", "user_id"):
                if key in body and isinstance(body[key], int):
                    return body[key]
        return None

    def _reproduces_bola(
        self,
        steps: List[RequestStep],
    ) -> bool:
        """Kiểm tra sequence có reproduce BOLA không."""
        if not steps:
            return False

        responses, created_id = self._execute_steps(steps)

        # Check attack steps (non-setup)
        attack_steps = [(i, s) for i, s in enumerate(steps) if not s.is_setup_step]
        if not attack_steps:
            return False

        from dt069.modeling.user_model import UserProfile
        for i, step in attack_steps:
            if i >= len(responses):
                continue
            resp = responses[i]

            attacker = UserProfile(
                label=self.attacker_label, username=self.attacker_label,
                role=self.attacker_role,
            )
            victim = UserProfile(
                label=self.victim_label, username=self.victim_label,
                role=self.victim_role,
            )
            finding = self.oracle.evaluate_attack_step(
                attack_step=step,
                attack_response=resp,
                created_object_id=created_id,
                attacker=attacker,
                victim=victim,
                sequence_id="MINIMIZE",
                seed=0,
            )
            if finding.finding_type == FindingType.TRUE_POSITIVE:
                return True
        return False

    def minimize(
        self,
        original_steps: List[RequestStep],
    ) -> MinimizationResult:
        """
        Chạy delta debugging trên original_steps.
        
        Returns:
            MinimizationResult với sequence tối thiểu
        """
        # Separate setup steps and attack steps
        setup_steps = [s for s in original_steps if s.is_setup_step]
        attack_steps = [s for s in original_steps if not s.is_setup_step]
        original_length = len(original_steps)

        logger.info(
            "Starting delta debugging: %d total steps (%d setup, %d attack)",
            original_length, len(setup_steps), len(attack_steps),
        )

        # Verify precondition: original sequence reproduces BOLA
        if not self._reproduces_bola(original_steps):
            logger.warning("Original sequence does not reproduce BOLA — cannot minimize")
            return MinimizationResult(
                original_length=original_length,
                minimized_length=original_length,
                minimized_steps=original_steps,
                reduction_ratio=0.0,
                iterations_used=0,
                reproduced_bola=False,
                notes="Original sequence does not reproduce BOLA",
            )

        current_attack = list(attack_steps)
        iterations = 0

        while iterations < self.max_iterations and len(current_attack) > 1:
            iterations += 1
            improved = False
            mid = len(current_attack) // 2

            # Try removing first half
            candidate = current_attack[mid:]
            test_steps = setup_steps + candidate
            if self._reproduces_bola(test_steps):
                current_attack = candidate
                improved = True
                logger.debug(
                    "Iter %d: removed first half → %d attack steps remain",
                    iterations, len(current_attack),
                )
                continue

            # Try removing second half
            candidate = current_attack[:mid]
            test_steps = setup_steps + candidate
            if self._reproduces_bola(test_steps):
                current_attack = candidate
                improved = True
                logger.debug(
                    "Iter %d: removed second half → %d attack steps remain",
                    iterations, len(current_attack),
                )
                continue

            if not improved:
                # Cannot reduce further
                break

        minimized_steps = setup_steps + current_attack
        minimized_length = len(minimized_steps)
        reduction_ratio = 1 - (minimized_length / max(original_length, 1))
        reproduced = self._reproduces_bola(minimized_steps)

        logger.info(
            "Delta debugging complete: %d → %d steps (%.1f%% reduction, %d iterations)",
            original_length, minimized_length, reduction_ratio * 100, iterations,
        )

        return MinimizationResult(
            original_length=original_length,
            minimized_length=minimized_length,
            minimized_steps=minimized_steps,
            reduction_ratio=reduction_ratio,
            iterations_used=iterations,
            reproduced_bola=reproduced,
            notes=f"Delta debugging: {iterations} iterations",
        )
