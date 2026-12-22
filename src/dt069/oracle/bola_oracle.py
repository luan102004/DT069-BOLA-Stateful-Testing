"""
DT069 — BOLA Oracle
Phân loại kết quả: BOLA thật, False Positive, hoặc Expected.
Tương ứng với "Risk Assessment" trong paper tyag008.

Oracle logic:
- Nếu user B truy cập object của user A và nhận được 200 với data của A → BOLA TP
- Nếu nhận 403/401 → Expected (no BOLA)
- Nếu nhận 404 → Expected (object not found, not BOLA)
- Nếu nhận 200 nhưng không có data của A → FP candidate (cần verify)
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple

from dt069.generation.sequence_generator import SequenceResult, RequestStep
from dt069.lab.api_client import ApiResponse
from dt069.modeling.user_model import UserProfile, UserRegistry

logger = logging.getLogger(__name__)


class FindingType(str, Enum):
    """Phân loại BOLA finding."""
    TRUE_POSITIVE = "TP"       # BOLA confirmed
    FALSE_POSITIVE = "FP"      # Detected but not actual BOLA
    TRUE_NEGATIVE = "TN"       # No BOLA, correct
    FALSE_NEGATIVE = "FN"      # BOLA missed (không tự động detect được)
    INCONCLUSIVE = "INC"       # Không đủ thông tin để phân loại


class BolaType(str, Enum):
    """Loại BOLA."""
    HORIZONTAL = "HORIZONTAL"   # Same role, different user
    VERTICAL = "VERTICAL"       # Different role (privilege escalation)
    UNAUTHENTICATED = "UNAUTH"  # No auth required for protected endpoint


@dataclass
class BolaFinding:
    """
    Một BOLA finding được phát hiện.
    Dùng để deduplicate và report.
    """
    finding_id: str
    finding_type: FindingType
    bola_type: BolaType
    endpoint_pattern: str     # e.g., "GET /orders/{order_id}"
    attacker_role: str
    victim_role: str
    attacker_label: str
    victim_label: str
    target_resource: str
    target_id: Optional[int]
    response_status: int
    response_body_snippet: str
    sequence_id: str
    seed: int
    notes: str = ""

    @property
    def dedup_key(self) -> Tuple[str, str, str, str]:
        """Key cho deduplication: (endpoint, attacker_role, victim_role, bola_type)."""
        return (
            self.endpoint_pattern,
            self.attacker_role,
            self.victim_role,
            self.bola_type.value,
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "finding_id": self.finding_id,
            "finding_type": self.finding_type.value,
            "bola_type": self.bola_type.value,
            "endpoint_pattern": self.endpoint_pattern,
            "attacker_role": self.attacker_role,
            "victim_role": self.victim_role,
            "attacker_label": self.attacker_label,
            "victim_label": self.victim_label,
            "target_resource": self.target_resource,
            "target_id": self.target_id,
            "response_status": self.response_status,
            "response_body_snippet": self.response_body_snippet,
            "sequence_id": self.sequence_id,
            "seed": self.seed,
            "notes": self.notes,
        }


# ── Public endpoints (không báo BOLA nếu trả về 200) ────────────────────────

PUBLIC_ENDPOINT_PATTERNS: Set[str] = {
    "GET /menu",
    "GET /menu/{item_id}",
    "GET /healthcheck",
    "POST /auth/token",
    "POST /auth/register",
    "POST /auth/reset-password",
    "POST /auth/reset-password/new-password",
}


class BolaOracle:
    """
    Oracle phân loại BOLA findings.
    
    Tương ứng với "Risk Assessment Framework" trong paper tyag008.
    """

    def __init__(
        self,
        registry: Optional[UserRegistry] = None,
        public_patterns: Optional[Set[str]] = None,
    ) -> None:
        self.registry = registry
        self.public_patterns = public_patterns or PUBLIC_ENDPOINT_PATTERNS
        self._finding_counter = 0

    def _next_finding_id(self) -> str:
        self._finding_counter += 1
        return f"BOLA-{self._finding_counter:04d}"

    def _get_endpoint_pattern(self, step: RequestStep) -> str:
        """Tạo endpoint pattern string."""
        return f"{step.endpoint.method.value} {step.endpoint.path}"

    def _is_public_endpoint(self, pattern: str) -> bool:
        return pattern in self.public_patterns

    def _extract_body_snippet(self, body: Any, max_len: int = 200) -> str:
        """Trích xuất snippet của response body để log."""
        if body is None:
            return ""
        text = str(body)
        return text[:max_len] if len(text) > max_len else text

    def _check_response_contains_victim_data(
        self,
        response: ApiResponse,
        attacker_label: str,
        victim_label: str,
    ) -> bool:
        """
        Kiểm tra response có chứa data của victim không.
        
        Heuristic: nếu response body chứa username của victim → likely BOLA.
        Đây là best-effort check; không thể 100% chính xác.
        """
        if not response.json_body:
            return False
        body_str = str(response.json_body)
        # Check for victim's identifier in response
        if victim_label and victim_label in body_str:
            return True
        # Check if attacker's data is missing but victim's is present
        return False

    def evaluate_attack_step(
        self,
        attack_step: RequestStep,
        attack_response: ApiResponse,
        created_object_id: Optional[int],
        attacker: UserProfile,
        victim: UserProfile,
        sequence_id: str,
        seed: int,
    ) -> BolaFinding:
        """
        Đánh giá một attack step và phân loại finding.
        
        Logic:
        - 401/403 → True Negative (auth/authz working)
        - 404 → True Negative (object not found, not BOLA)
        - 200 trên public endpoint → True Negative (expected)
        - 200 trên protected endpoint với data của victim → True Positive (BOLA!)
        - 200 trên protected endpoint nhưng không rõ data của ai → Inconclusive/FP
        - 200 khi attacker có role thấp hơn required → Vertical BOLA TP
        """
        endpoint_pattern = self._get_endpoint_pattern(attack_step)
        body_snippet = self._extract_body_snippet(attack_response.json_body)

        # Determine BOLA type
        if attacker.role == victim.role:
            bola_type = BolaType.HORIZONTAL
        elif attack_step.actor_label in (None, "", "unauthenticated"):
            bola_type = BolaType.UNAUTHENTICATED
        else:
            bola_type = BolaType.VERTICAL

        # ── Decision logic ────────────────────────────────────────────────────

        # Case 1: Public endpoint → not BOLA
        if self._is_public_endpoint(endpoint_pattern):
            return BolaFinding(
                finding_id=self._next_finding_id(),
                finding_type=FindingType.TRUE_NEGATIVE,
                bola_type=bola_type,
                endpoint_pattern=endpoint_pattern,
                attacker_role=attacker.role,
                victim_role=victim.role,
                attacker_label=attacker.label,
                victim_label=victim.label,
                target_resource=attack_step.endpoint.resource_type or "",
                target_id=created_object_id,
                response_status=attack_response.status_code,
                response_body_snippet=body_snippet,
                sequence_id=sequence_id,
                seed=seed,
                notes="Public endpoint — no BOLA",
            )

        # Case 2: 401/403 → auth/authz working → TN
        if attack_response.status_code in (401, 403):
            return BolaFinding(
                finding_id=self._next_finding_id(),
                finding_type=FindingType.TRUE_NEGATIVE,
                bola_type=bola_type,
                endpoint_pattern=endpoint_pattern,
                attacker_role=attacker.role,
                victim_role=victim.role,
                attacker_label=attacker.label,
                victim_label=victim.label,
                target_resource=attack_step.endpoint.resource_type or "",
                target_id=created_object_id,
                response_status=attack_response.status_code,
                response_body_snippet=body_snippet,
                sequence_id=sequence_id,
                seed=seed,
                notes="Auth/Authz enforced — expected",
            )

        # Case 3: 404 → object not found → TN (not BOLA)
        if attack_response.status_code == 404:
            return BolaFinding(
                finding_id=self._next_finding_id(),
                finding_type=FindingType.TRUE_NEGATIVE,
                bola_type=bola_type,
                endpoint_pattern=endpoint_pattern,
                attacker_role=attacker.role,
                victim_role=victim.role,
                attacker_label=attacker.label,
                victim_label=victim.label,
                target_resource=attack_step.endpoint.resource_type or "",
                target_id=created_object_id,
                response_status=attack_response.status_code,
                response_body_snippet=body_snippet,
                sequence_id=sequence_id,
                seed=seed,
                notes="404 — object not found (not BOLA)",
            )

        # Case 4: 200/2xx on protected endpoint → potential BOLA
        if attack_response.is_success:
            # Check if endpoint was supposed to be restricted
            endpoint_required_roles = attack_step.endpoint.required_roles
            is_attacker_authorized = attacker.role in endpoint_required_roles

            if not is_attacker_authorized and endpoint_required_roles:
                # Attacker shouldn't have access → TRUE POSITIVE BOLA!
                logger.warning(
                    "🚨 BOLA DETECTED: %s (%s) accessed %s → %d",
                    attacker.label, attacker.role, endpoint_pattern, attack_response.status_code,
                )
                return BolaFinding(
                    finding_id=self._next_finding_id(),
                    finding_type=FindingType.TRUE_POSITIVE,
                    bola_type=bola_type,
                    endpoint_pattern=endpoint_pattern,
                    attacker_role=attacker.role,
                    victim_role=victim.role,
                    attacker_label=attacker.label,
                    victim_label=victim.label,
                    target_resource=attack_step.endpoint.resource_type or "",
                    target_id=created_object_id,
                    response_status=attack_response.status_code,
                    response_body_snippet=body_snippet,
                    sequence_id=sequence_id,
                    seed=seed,
                    notes=f"BOLA: {attacker.role} accessed endpoint requiring {endpoint_required_roles}",
                )
            else:
                # Attacker is authorized for endpoint (same role allowed) → need data check
                # For horizontal BOLA: check if response contains victim's data
                has_victim_data = self._check_response_contains_victim_data(
                    attack_response, attacker.label, victim.label
                )
                if has_victim_data:
                    logger.warning(
                        "🚨 HORIZONTAL BOLA: %s accessed %s's data via %s",
                        attacker.label, victim.label, endpoint_pattern,
                    )
                    return BolaFinding(
                        finding_id=self._next_finding_id(),
                        finding_type=FindingType.TRUE_POSITIVE,
                        bola_type=BolaType.HORIZONTAL,
                        endpoint_pattern=endpoint_pattern,
                        attacker_role=attacker.role,
                        victim_role=victim.role,
                        attacker_label=attacker.label,
                        victim_label=victim.label,
                        target_resource=attack_step.endpoint.resource_type or "",
                        target_id=created_object_id,
                        response_status=attack_response.status_code,
                        response_body_snippet=body_snippet,
                        sequence_id=sequence_id,
                        seed=seed,
                        notes="Horizontal BOLA: victim data found in response",
                    )
                else:
                    return BolaFinding(
                        finding_id=self._next_finding_id(),
                        finding_type=FindingType.INCONCLUSIVE,
                        bola_type=bola_type,
                        endpoint_pattern=endpoint_pattern,
                        attacker_role=attacker.role,
                        victim_role=victim.role,
                        attacker_label=attacker.label,
                        victim_label=victim.label,
                        target_resource=attack_step.endpoint.resource_type or "",
                        target_id=created_object_id,
                        response_status=attack_response.status_code,
                        response_body_snippet=body_snippet,
                        sequence_id=sequence_id,
                        seed=seed,
                        notes="200 OK but victim data not confirmed in response — manual review needed",
                    )

        # Fallback
        return BolaFinding(
            finding_id=self._next_finding_id(),
            finding_type=FindingType.INCONCLUSIVE,
            bola_type=bola_type,
            endpoint_pattern=endpoint_pattern,
            attacker_role=attacker.role,
            victim_role=victim.role,
            attacker_label=attacker.label,
            victim_label=victim.label,
            target_resource=attack_step.endpoint.resource_type or "",
            target_id=created_object_id,
            response_status=attack_response.status_code,
            response_body_snippet=body_snippet,
            sequence_id=sequence_id,
            seed=seed,
            notes=f"Unexpected status: {attack_response.status_code}",
        )

    def evaluate_sequence_result(
        self,
        result: SequenceResult,
        registry: Optional[UserRegistry] = None,
    ) -> List[BolaFinding]:
        """
        Đánh giá toàn bộ sequence result và trả về list findings.
        """
        reg = registry or self.registry
        if reg is None:
            raise ValueError("UserRegistry required for oracle evaluation")

        attacker = reg.get(result.attacker_label)
        victim = reg.get(result.victim_label) if result.victim_label != "N/A" else None

        if attacker is None:
            logger.warning("Attacker %s not found in registry", result.attacker_label)
            return []

        if victim is None:
            # Vertical or unauthenticated — use a dummy victim
            from dt069.modeling.user_model import UserProfile
            victim = UserProfile(
                label="N/A", username="N/A", role="N/A",
            )

        findings = []
        for i, step in enumerate(result.steps):
            if step.is_setup_step:
                continue  # Skip setup steps
            if i >= len(result.responses):
                continue  # No response for this step

            response = result.responses[i]
            finding = self.evaluate_attack_step(
                attack_step=step,
                attack_response=response,
                created_object_id=result.target_id,
                attacker=attacker,
                victim=victim,
                sequence_id=result.sequence_id,
                seed=result.seed,
            )
            findings.append(finding)

        result.bola_detected = any(
            f.finding_type == FindingType.TRUE_POSITIVE for f in findings
        )
        return findings


class FindingAggregator:
    """Tổng hợp và deduplicate findings từ nhiều sequences/runs."""

    def __init__(self) -> None:
        self._all_findings: List[BolaFinding] = []
        self._seen_dedup_keys: Set[Tuple[str, str, str, str]] = set()

    def add_finding(self, finding: BolaFinding) -> bool:
        """
        Thêm finding vào aggregator.
        Returns True nếu là unique finding mới.
        """
        self._all_findings.append(finding)
        key = finding.dedup_key
        if key not in self._seen_dedup_keys:
            self._seen_dedup_keys.add(key)
            return True
        return False

    def add_findings(self, findings: List[BolaFinding]) -> int:
        """Thêm nhiều findings, trả về số unique findings mới."""
        return sum(1 for f in findings if self.add_finding(f))

    @property
    def true_positives(self) -> List[BolaFinding]:
        return [f for f in self._all_findings if f.finding_type == FindingType.TRUE_POSITIVE]

    @property
    def false_positives(self) -> List[BolaFinding]:
        return [f for f in self._all_findings if f.finding_type == FindingType.FALSE_POSITIVE]

    @property
    def true_negatives(self) -> List[BolaFinding]:
        return [f for f in self._all_findings if f.finding_type == FindingType.TRUE_NEGATIVE]

    @property
    def inconclusive(self) -> List[BolaFinding]:
        return [f for f in self._all_findings if f.finding_type == FindingType.INCONCLUSIVE]

    @property
    def unique_bola_findings(self) -> List[BolaFinding]:
        """Unique True Positives (deduplicated by endpoint+role combination)."""
        seen: Set[Tuple] = set()
        unique = []
        for f in self.true_positives:
            if f.dedup_key not in seen:
                seen.add(f.dedup_key)
                unique.append(f)
        return unique

    def false_positive_rate(self) -> float:
        """FPR = FP / (FP + TP). Trả về 0 nếu không có TP+FP."""
        tp = len(self.true_positives)
        fp = len(self.false_positives)
        total = tp + fp
        return fp / total if total > 0 else 0.0

    def summary(self) -> Dict[str, Any]:
        return {
            "total_findings": len(self._all_findings),
            "true_positives": len(self.true_positives),
            "false_positives": len(self.false_positives),
            "true_negatives": len(self.true_negatives),
            "inconclusive": len(self.inconclusive),
            "unique_bola_findings": len(self.unique_bola_findings),
            "false_positive_rate": self.false_positive_rate(),
            "unique_findings_detail": [f.to_dict() for f in self.unique_bola_findings],
        }
