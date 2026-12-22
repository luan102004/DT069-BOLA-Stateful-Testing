"""
DT069 — Object Dependency Graph
Mô hình đồ thị phụ thuộc giữa endpoints (tạo → đọc → sửa → xóa).
Tương ứng với "Reader Layer" trong paper tyag008: map các access paths.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

logger = logging.getLogger(__name__)


class HttpMethod(str, Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"


class EndpointCategory(str, Enum):
    """Phân loại endpoint theo chức năng (CRUD)."""
    CREATE = "CREATE"     # POST
    READ = "READ"         # GET
    UPDATE = "UPDATE"     # PUT/PATCH
    DELETE = "DELETE"     # DELETE
    AUTH = "AUTH"         # Login/register
    HEALTH = "HEALTH"     # Healthcheck/debug


@dataclass
class EndpointSpec:
    """
    Đặc tả của một API endpoint.
    
    Tương ứng với "Reader" trong paper: interface tiếp nhận credential/request.
    """
    path: str                          # e.g., "/orders/{order_id}"
    method: HttpMethod
    category: EndpointCategory
    required_roles: List[str]          # Roles allowed to access (empty = public)
    path_params: List[str] = field(default_factory=list)  # e.g., ["order_id"]
    resource_type: Optional[str] = None  # e.g., "orders", "menu", "users"
    has_object_id: bool = False        # Endpoint có object ID trong path không?
    description: str = ""
    tags: List[str] = field(default_factory=list)

    @property
    def path_pattern(self) -> str:
        """Path với params, ví dụ /orders/{order_id}."""
        return self.path

    @property
    def is_public(self) -> bool:
        return len(self.required_roles) == 0

    def __hash__(self) -> int:
        return hash((self.path, self.method))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, EndpointSpec):
            return False
        return self.path == other.path and self.method == other.method

    def __repr__(self) -> str:
        roles = "|".join(self.required_roles) or "public"
        return f"Endpoint({self.method.value} {self.path} [{roles}])"


@dataclass
class DependencyEdge:
    """Cạnh trong đồ thị phụ thuộc: endpoint A phải được gọi trước endpoint B."""
    source: EndpointSpec    # Phải gọi trước
    target: EndpointSpec    # Gọi sau
    dependency_type: str    # "creates_id_for", "requires_auth", "same_resource"
    shared_param: Optional[str] = None  # Parameter được share


class ObjectGraph:
    """
    Đồ thị phụ thuộc giữa các endpoints của DVR API.
    
    Paper taxonomy ánh xạ:
    - Nodes = EndpointSpec (readers trong PACS)
    - Edges = dependency (credential flow)
    - Attack paths = sequences có thể exploit BOLA
    """

    def __init__(self) -> None:
        self._endpoints: List[EndpointSpec] = []
        self._edges: List[DependencyEdge] = []
        self._resource_groups: Dict[str, List[EndpointSpec]] = {}

    def add_endpoint(self, endpoint: EndpointSpec) -> None:
        """Thêm endpoint vào graph."""
        if endpoint not in self._endpoints:
            self._endpoints.append(endpoint)
            resource = endpoint.resource_type or "unknown"
            if resource not in self._resource_groups:
                self._resource_groups[resource] = []
            self._resource_groups[resource].append(endpoint)
            logger.debug("Added endpoint: %s", endpoint)

    def add_dependency(self, edge: DependencyEdge) -> None:
        """Thêm dependency edge."""
        self._edges.append(edge)

    def get_endpoints_by_resource(self, resource_type: str) -> List[EndpointSpec]:
        """Lấy tất cả endpoints của một resource type."""
        return list(self._resource_groups.get(resource_type, []))

    def get_endpoints_with_object_id(self) -> List[EndpointSpec]:
        """Lấy endpoints có object ID trong path — BOLA attack surface."""
        return [e for e in self._endpoints if e.has_object_id]

    def get_bola_candidates(self) -> List[EndpointSpec]:
        """
        Lấy endpoints là ứng cử viên BOLA testing:
        - Có object ID trong path
        - Không phải public (cần auth)
        """
        return [
            e for e in self._endpoints
            if e.has_object_id and not e.is_public
        ]

    def get_create_read_pairs(self) -> List[Tuple[EndpointSpec, EndpointSpec]]:
        """
        Trả về các cặp (create_endpoint, read_endpoint) cùng resource_type.
        Dùng để generate stateful sequences: tạo object → đọc object với user khác.
        """
        pairs = []
        for resource in self._resource_groups:
            creates = [
                e for e in self._resource_groups[resource]
                if e.category == EndpointCategory.CREATE
            ]
            reads = [
                e for e in self._resource_groups[resource]
                if e.category == EndpointCategory.READ and e.has_object_id
            ]
            for c in creates:
                for r in reads:
                    pairs.append((c, r))
        return pairs

    def get_dependencies_for(self, endpoint: EndpointSpec) -> List[EndpointSpec]:
        """Lấy danh sách endpoints phải gọi trước endpoint này."""
        deps = []
        for edge in self._edges:
            if edge.target == endpoint:
                deps.append(edge.source)
        return deps

    @property
    def all_endpoints(self) -> List[EndpointSpec]:
        return list(self._endpoints)

    @property
    def resource_types(self) -> List[str]:
        return list(self._resource_groups.keys())

    def to_dict(self) -> Dict[str, Any]:
        """Serialize sang dict để lưu vào JSON."""
        return {
            "endpoints": [
                {
                    "path": e.path,
                    "method": e.method.value,
                    "category": e.category.value,
                    "required_roles": e.required_roles,
                    "has_object_id": e.has_object_id,
                    "resource_type": e.resource_type,
                    "path_params": e.path_params,
                    "description": e.description,
                }
                for e in self._endpoints
            ],
            "dependencies": [
                {
                    "source": f"{d.source.method.value} {d.source.path}",
                    "target": f"{d.target.method.value} {d.target.path}",
                    "type": d.dependency_type,
                }
                for d in self._edges
            ],
            "resource_groups": {
                r: [f"{e.method.value} {e.path}" for e in eps]
                for r, eps in self._resource_groups.items()
            },
            "bola_candidates": [
                f"{e.method.value} {e.path}" for e in self.get_bola_candidates()
            ],
        }

    def save(self, path: Path) -> None:
        """Lưu graph sang JSON."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False))
        logger.info("ObjectGraph saved to %s", path)


# ── DVR API Graph (hardcoded từ source code analysis) ────────────────────────

def build_dvr_graph() -> ObjectGraph:
    """
    Xây dựng ObjectGraph cho Damn Vulnerable RESTaurant API.
    
    Dựa trên analysis của:
    - app/db/models.py (UserRole: Chef, Employee, Customer)
    - app/apis/router.py (modules: admin, auth, debug, healthcheck, menu, orders, referrals, users)
    - app/tests/vulns/ (level 0-5 vulnerabilities)
    - app/apis/auth/utils/roles_based_auth_checker.py
    """
    from dt069.modeling.user_model import ROLE_CHEF, ROLE_CUSTOMER, ROLE_EMPLOYEE

    graph = ObjectGraph()

    # ── Auth endpoints ────────────────────────────────────────────────────────
    e_login = EndpointSpec(
        path="/auth/token", method=HttpMethod.POST,
        category=EndpointCategory.AUTH, required_roles=[],
        resource_type="auth", description="Login (get JWT token)",
    )
    e_register = EndpointSpec(
        path="/auth/register", method=HttpMethod.POST,
        category=EndpointCategory.AUTH, required_roles=[],
        resource_type="auth", description="Register new Customer account",
    )
    e_get_profile = EndpointSpec(
        path="/auth/profile", method=HttpMethod.GET,
        category=EndpointCategory.READ, required_roles=[ROLE_CUSTOMER, ROLE_EMPLOYEE, ROLE_CHEF],
        resource_type="auth", description="Get own profile",
    )
    e_update_profile = EndpointSpec(
        path="/auth/profile", method=HttpMethod.PUT,
        category=EndpointCategory.UPDATE, required_roles=[ROLE_CUSTOMER, ROLE_EMPLOYEE, ROLE_CHEF],
        resource_type="auth", description="Update own profile",
    )
    e_patch_profile = EndpointSpec(
        path="/auth/profile", method=HttpMethod.PATCH,
        category=EndpointCategory.UPDATE, required_roles=[ROLE_CUSTOMER, ROLE_EMPLOYEE, ROLE_CHEF],
        resource_type="profile", has_object_id=False,
        description="Patch own profile (BOLA level_2: unrestricted profile update IDOR)",
    )
    e_reset_password = EndpointSpec(
        path="/auth/reset-password", method=HttpMethod.POST,
        category=EndpointCategory.AUTH, required_roles=[],
        resource_type="auth", description="Request password reset",
    )
    e_reset_password_new = EndpointSpec(
        path="/auth/reset-password/new-password", method=HttpMethod.POST,
        category=EndpointCategory.AUTH, required_roles=[],
        resource_type="auth", description="Set new password with reset token",
    )

    # ── Menu endpoints ────────────────────────────────────────────────────────
    e_get_menu = EndpointSpec(
        path="/menu", method=HttpMethod.GET,
        category=EndpointCategory.READ, required_roles=[],  # Public
        resource_type="menu", description="Get all menu items (public)",
    )
    e_create_menu = EndpointSpec(
        path="/menu", method=HttpMethod.POST,
        category=EndpointCategory.CREATE, required_roles=[ROLE_CHEF],
        resource_type="menu", description="Create menu item (Chef only)",
    )
    e_get_menu_item = EndpointSpec(
        path="/menu/{item_id}", method=HttpMethod.GET,
        category=EndpointCategory.READ, required_roles=[],  # Public
        resource_type="menu", has_object_id=True, path_params=["item_id"],
        description="Get single menu item (public)",
    )
    e_update_menu = EndpointSpec(
        path="/menu/{item_id}", method=HttpMethod.PUT,
        category=EndpointCategory.UPDATE, required_roles=[ROLE_CHEF],
        resource_type="menu", has_object_id=True, path_params=["item_id"],
        description="Update menu item (Chef only) — level_1: unrestricted deletion",
    )
    e_delete_menu = EndpointSpec(
        path="/menu/{item_id}", method=HttpMethod.DELETE,
        category=EndpointCategory.DELETE, required_roles=[ROLE_CHEF],
        resource_type="menu", has_object_id=True, path_params=["item_id"],
        description="Delete menu item (Chef only) — level_1: unrestricted deletion BOLA",
    )

    # ── Orders endpoints ──────────────────────────────────────────────────────
    e_create_order = EndpointSpec(
        path="/orders", method=HttpMethod.POST,
        category=EndpointCategory.CREATE, required_roles=[ROLE_CUSTOMER],
        resource_type="orders", description="Create order (Customer only)",
    )
    e_get_orders = EndpointSpec(
        path="/orders", method=HttpMethod.GET,
        category=EndpointCategory.READ, required_roles=[ROLE_CUSTOMER, ROLE_CHEF],
        resource_type="orders", description="List own orders",
    )
    e_get_order = EndpointSpec(
        path="/orders/{order_id}", method=HttpMethod.GET,
        category=EndpointCategory.READ, required_roles=[ROLE_CUSTOMER, ROLE_EMPLOYEE, ROLE_CHEF],
        resource_type="orders", has_object_id=True, path_params=["order_id"],
        description="Get specific order — BOLA target (horizontal)",
    )
    e_get_order_status = EndpointSpec(
        path="/orders/{order_id}/status", method=HttpMethod.GET,
        category=EndpointCategory.READ, required_roles=[ROLE_CUSTOMER, ROLE_EMPLOYEE, ROLE_CHEF],
        resource_type="orders", has_object_id=True, path_params=["order_id"],
        description="Get order status — BOLA target",
    )
    e_get_delivery_orders = EndpointSpec(
        path="/orders/delivery", method=HttpMethod.GET,
        category=EndpointCategory.READ, required_roles=[ROLE_EMPLOYEE],
        resource_type="orders", description="Get orders for delivery (Employee only) — vertical BOLA",
    )

    # ── Users endpoints ───────────────────────────────────────────────────────
    e_update_user_role = EndpointSpec(
        path="/users/{user_id}/role", method=HttpMethod.PUT,
        category=EndpointCategory.UPDATE, required_roles=[ROLE_CHEF],
        resource_type="users", has_object_id=True, path_params=["user_id"],
        description="Update user role (Chef only) — level_3: privilege escalation",
    )

    # ── Referrals endpoints ───────────────────────────────────────────────────
    e_create_referral = EndpointSpec(
        path="/referrals", method=HttpMethod.POST,
        category=EndpointCategory.CREATE, required_roles=[ROLE_CUSTOMER],
        resource_type="referrals", description="Create referral code",
    )
    e_get_referral = EndpointSpec(
        path="/referrals/{code}", method=HttpMethod.GET,
        category=EndpointCategory.READ, required_roles=[ROLE_CUSTOMER],
        resource_type="referrals", has_object_id=True, path_params=["code"],
        description="Get referral by code",
    )

    # ── Admin endpoints ───────────────────────────────────────────────────────
    e_admin_stats = EndpointSpec(
        path="/admin/disk-stats", method=HttpMethod.GET,
        category=EndpointCategory.READ, required_roles=[ROLE_CHEF],
        resource_type="admin", description="Get disk stats (Chef only) — level_4/5 vuln",
    )
    e_admin_reset_chef = EndpointSpec(
        path="/admin/reset-chef-password", method=HttpMethod.POST,
        category=EndpointCategory.AUTH, required_roles=[ROLE_CHEF],
        resource_type="admin", description="Reset chef password (Chef only) — critical",
    )

    # ── Health endpoints ──────────────────────────────────────────────────────
    e_healthcheck = EndpointSpec(
        path="/healthcheck", method=HttpMethod.GET,
        category=EndpointCategory.HEALTH, required_roles=[],
        resource_type="health", description="Healthcheck (public)",
    )

    # Add all endpoints
    for ep in [
        e_login, e_register, e_get_profile, e_update_profile, e_patch_profile,
        e_reset_password, e_reset_password_new,
        e_get_menu, e_create_menu, e_get_menu_item, e_update_menu, e_delete_menu,
        e_create_order, e_get_orders, e_get_order, e_get_order_status, e_get_delivery_orders,
        e_update_user_role,
        e_create_referral, e_get_referral,
        e_admin_stats, e_admin_reset_chef,
        e_healthcheck,
    ]:
        graph.add_endpoint(ep)

    # ── Dependencies ──────────────────────────────────────────────────────────
    # login → get_order (need auth before accessing protected endpoints)
    graph.add_dependency(DependencyEdge(
        source=e_login, target=e_get_order,
        dependency_type="requires_auth",
    ))
    # create_order → get_order (need to create order first to get an ID)
    graph.add_dependency(DependencyEdge(
        source=e_create_order, target=e_get_order,
        dependency_type="creates_id_for", shared_param="order_id",
    ))
    graph.add_dependency(DependencyEdge(
        source=e_create_order, target=e_get_order_status,
        dependency_type="creates_id_for", shared_param="order_id",
    ))
    # create_menu → delete_menu
    graph.add_dependency(DependencyEdge(
        source=e_create_menu, target=e_delete_menu,
        dependency_type="creates_id_for", shared_param="item_id",
    ))
    graph.add_dependency(DependencyEdge(
        source=e_create_menu, target=e_update_menu,
        dependency_type="creates_id_for", shared_param="item_id",
    ))
    # register → login
    graph.add_dependency(DependencyEdge(
        source=e_register, target=e_login,
        dependency_type="creates_id_for", shared_param="username",
    ))

    logger.info(
        "DVR ObjectGraph built: %d endpoints, %d BOLA candidates",
        len(graph.all_endpoints),
        len(graph.get_bola_candidates()),
    )
    return graph
