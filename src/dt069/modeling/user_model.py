"""
DT069 — User/Object Model
Mô hình user roles và object ownership graph.
Tương ứng với "Credential Layer" và "Reader Layer" trong paper tyag008.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set

logger = logging.getLogger(__name__)

# ── Role constants (verified from app/db/models.py) ───────────────────────────

ROLE_CHEF = "Chef"
ROLE_EMPLOYEE = "Employee"
ROLE_CUSTOMER = "Customer"

ALL_ROLES = {ROLE_CHEF, ROLE_EMPLOYEE, ROLE_CUSTOMER}

# Role hierarchy (higher index = higher privilege)
ROLE_HIERARCHY = {
    ROLE_CUSTOMER: 0,
    ROLE_EMPLOYEE: 1,
    ROLE_CHEF: 2,
}


def role_level(role: str) -> int:
    """Trả về cấp độ privilege của role."""
    return ROLE_HIERARCHY.get(role, -1)


def is_higher_role(role_a: str, role_b: str) -> bool:
    """Kiểm tra role_a có privilege cao hơn role_b không."""
    return role_level(role_a) > role_level(role_b)


# ── User Model ────────────────────────────────────────────────────────────────

@dataclass
class UserProfile:
    """
    Đại diện một user trong lab.
    
    Tương ứng với "Credential" trong paper tyag008:
    mỗi user có credential (token) và danh sách objects they own.
    """
    label: str          # "customer_a", "chef", etc.
    username: str
    role: str           # "Customer", "Employee", "Chef"
    user_id: Optional[int] = None
    token: Optional[str] = None
    # Object IDs owned by this user
    owned_object_ids: Dict[str, List[int]] = field(default_factory=dict)
    # {resource_type: [id1, id2, ...]}
    # e.g., {"orders": [1, 3, 7], "menu_items": [2, 5]}

    def add_owned_object(self, resource_type: str, obj_id: int) -> None:
        """Thêm object ID vào danh sách owned."""
        if resource_type not in self.owned_object_ids:
            self.owned_object_ids[resource_type] = []
        if obj_id not in self.owned_object_ids[resource_type]:
            self.owned_object_ids[resource_type].append(obj_id)
            logger.debug(
                "User %s owns %s#%d", self.label, resource_type, obj_id
            )

    def get_owned_ids(self, resource_type: str) -> List[int]:
        """Lấy danh sách IDs của resource_type mà user sở hữu."""
        return list(self.owned_object_ids.get(resource_type, []))

    def has_privilege_over(self, other: "UserProfile") -> bool:
        """Kiểm tra user này có role cao hơn user kia không."""
        return is_higher_role(self.role, other.role)

    @property
    def is_customer(self) -> bool:
        return self.role == ROLE_CUSTOMER

    @property
    def is_employee(self) -> bool:
        return self.role == ROLE_EMPLOYEE

    @property
    def is_chef(self) -> bool:
        return self.role == ROLE_CHEF

    def __repr__(self) -> str:
        return f"UserProfile(label={self.label!r}, role={self.role!r}, owned={self.owned_object_ids})"


# ── User Registry ─────────────────────────────────────────────────────────────

class UserRegistry:
    """
    Registry quản lý tất cả UserProfile trong lab.
    
    Cho phép:
    - Lookup user theo label
    - Group users theo role
    - Tìm "victim-attacker" pairs cho BOLA testing
    """

    def __init__(self) -> None:
        self._users: Dict[str, UserProfile] = {}  # label → UserProfile

    def register(self, user: UserProfile) -> None:
        """Đăng ký một user mới."""
        self._users[user.label] = user
        logger.debug("Registered user: %s (%s)", user.label, user.role)

    def get(self, label: str) -> Optional[UserProfile]:
        """Lấy user theo label."""
        return self._users.get(label)

    def get_by_role(self, role: str) -> List[UserProfile]:
        """Lấy tất cả users có role nhất định."""
        return [u for u in self._users.values() if u.role == role]

    def get_customers(self) -> List[UserProfile]:
        return self.get_by_role(ROLE_CUSTOMER)

    def get_employees(self) -> List[UserProfile]:
        return self.get_by_role(ROLE_EMPLOYEE)

    def get_chefs(self) -> List[UserProfile]:
        return self.get_by_role(ROLE_CHEF)

    def all_users(self) -> List[UserProfile]:
        return list(self._users.values())

    def horizontal_bola_pairs(self) -> List[tuple[UserProfile, UserProfile]]:
        """
        Trả về tất cả (attacker, victim) pairs cho Horizontal BOLA testing.
        - Attacker và victim có cùng role
        - Attacker != victim
        """
        pairs = []
        for role in ALL_ROLES:
            users_in_role = self.get_by_role(role)
            for i, attacker in enumerate(users_in_role):
                for j, victim in enumerate(users_in_role):
                    if i != j:
                        pairs.append((attacker, victim))
        return pairs

    def vertical_bola_pairs(self) -> List[tuple[UserProfile, str]]:
        """
        Trả về tất cả (attacker, target_role) pairs cho Vertical BOLA testing.
        - Attacker có role thấp hơn target_role
        - Attacker cố truy cập endpoint của target_role
        """
        pairs = []
        for attacker in self.all_users():
            for target_role in ALL_ROLES:
                if is_higher_role(target_role, attacker.role):
                    pairs.append((attacker, target_role))
        return pairs

    def summary(self) -> Dict[str, Any]:
        """Thống kê tóm tắt về users trong registry."""
        return {
            "total_users": len(self._users),
            "by_role": {
                role: len(self.get_by_role(role)) for role in ALL_ROLES
            },
            "users": [
                {
                    "label": u.label,
                    "role": u.role,
                    "owned_objects": {k: len(v) for k, v in u.owned_object_ids.items()},
                }
                for u in self._users.values()
            ],
        }

    def __repr__(self) -> str:
        return f"UserRegistry({len(self._users)} users)"


# ── Type alias ────────────────────────────────────────────────────────────────

from typing import Any  # noqa: F401 (already imported above, ensure available)
