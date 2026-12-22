"""
DT069 — Lab API Client
HTTP client wrapper cho Damn Vulnerable RESTaurant API.
Quản lý authentication, token renewal, và stateful session.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import requests
from requests import Response, Session

logger = logging.getLogger(__name__)

BASE_URL = "http://127.0.0.1:8091"
DEFAULT_TIMEOUT = 10  # seconds


@dataclass
class UserCredentials:
    """Thông tin đăng nhập của một user trong lab."""
    username: str
    password: str
    role: str  # "Chef" | "Employee" | "Customer"
    label: str = ""  # e.g., "customer_a", "customer_b"

    def __post_init__(self) -> None:
        if not self.label:
            self.label = self.username


@dataclass
class AuthToken:
    """JWT Bearer token và thông tin session."""
    access_token: str
    token_type: str = "bearer"
    user_id: Optional[int] = None
    username: str = ""
    role: str = ""


@dataclass
class ApiResponse:
    """Wrapper cho HTTP response với metadata tracking."""
    status_code: int
    json_body: Optional[Any]
    headers: Dict[str, str]
    elapsed_ms: float
    url: str
    method: str
    request_body: Optional[Any] = None

    @property
    def is_success(self) -> bool:
        return 200 <= self.status_code < 300

    @property
    def is_forbidden(self) -> bool:
        return self.status_code in (401, 403)

    @property
    def is_not_found(self) -> bool:
        return self.status_code == 404


class ApiClient:
    """
    HTTP client wrapper cho DVR API.
    
    Duy trì:
    - Session với token của từng user
    - Request/response log cho stateful analysis
    - Retry logic đơn giản
    """

    def __init__(
        self,
        base_url: str = BASE_URL,
        timeout: int = DEFAULT_TIMEOUT,
        verify_ssl: bool = False,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self._session = Session()
        self._session.verify = verify_ssl
        self._tokens: Dict[str, AuthToken] = {}  # label → AuthToken
        self._request_log: List[ApiResponse] = []

    # ── Authentication ────────────────────────────────────────────────────────

    def login(self, creds: UserCredentials) -> AuthToken:
        """Đăng nhập và lưu token theo label của user."""
        url = f"{self.base_url}/auth/token"
        data = {
            "username": creds.username,
            "password": creds.password,
        }
        resp = self._session.post(
            url,
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        body = resp.json()
        token = AuthToken(
            access_token=body["access_token"],
            token_type=body.get("token_type", "bearer"),
            username=creds.username,
            role=creds.role,
        )
        self._tokens[creds.label] = token
        logger.info("Logged in as %s (%s)", creds.label, creds.role)
        return token

    def register(self, creds: UserCredentials, extra_fields: Optional[Dict] = None) -> ApiResponse:
        """Đăng ký tài khoản mới."""
        payload: Dict[str, Any] = {
            "username": creds.username,
            "password": creds.password,
        }
        if extra_fields:
            payload.update(extra_fields)
        return self.request("POST", "/auth/register", json=payload, auth_label=None)

    def get_token(self, label: str) -> Optional[AuthToken]:
        """Lấy token đã lưu theo label."""
        return self._tokens.get(label)

    # ── Core Request ──────────────────────────────────────────────────────────

    def request(
        self,
        method: str,
        path: str,
        auth_label: Optional[str] = None,
        json: Optional[Any] = None,
        params: Optional[Dict] = None,
        data: Optional[Any] = None,
        extra_headers: Optional[Dict[str, str]] = None,
        retries: int = 1,
    ) -> ApiResponse:
        """
        Gửi HTTP request với optional authentication.
        
        Args:
            method: HTTP method (GET, POST, PUT, PATCH, DELETE)
            path: URL path (không bao gồm base_url)
            auth_label: Label của user token cần dùng; None = unauthenticated
            json: Request body dạng JSON
            params: Query parameters
            data: Form data
            extra_headers: Additional headers
            retries: Số lần retry nếu kết nối lỗi
        
        Returns:
            ApiResponse với đầy đủ thông tin
        """
        url = f"{self.base_url}{path}"
        headers: Dict[str, str] = {}

        if auth_label and auth_label in self._tokens:
            token = self._tokens[auth_label]
            headers["Authorization"] = f"Bearer {token.access_token}"

        if extra_headers:
            headers.update(extra_headers)

        last_exc: Optional[Exception] = None
        for attempt in range(retries + 1):
            try:
                start = time.monotonic()
                raw_resp: Response = self._session.request(
                    method=method.upper(),
                    url=url,
                    headers=headers,
                    json=json,
                    params=params,
                    data=data,
                    timeout=self.timeout,
                )
                elapsed_ms = (time.monotonic() - start) * 1000

                try:
                    json_body = raw_resp.json()
                except Exception:
                    json_body = None

                api_resp = ApiResponse(
                    status_code=raw_resp.status_code,
                    json_body=json_body,
                    headers=dict(raw_resp.headers),
                    elapsed_ms=elapsed_ms,
                    url=url,
                    method=method.upper(),
                    request_body=json or data,
                )
                self._request_log.append(api_resp)
                logger.debug(
                    "[%s] %s %s → %d (%.1fms)",
                    auth_label or "anon",
                    method.upper(),
                    path,
                    api_resp.status_code,
                    elapsed_ms,
                )
                return api_resp

            except requests.ConnectionError as exc:
                last_exc = exc
                if attempt < retries:
                    logger.warning("Connection error, retrying (%d/%d)…", attempt + 1, retries)
                    time.sleep(0.5)

        raise RuntimeError(f"Failed to reach {url} after {retries + 1} attempts: {last_exc}")

    # ── Convenience Methods ───────────────────────────────────────────────────

    def get(self, path: str, auth_label: Optional[str] = None, **kwargs: Any) -> ApiResponse:
        return self.request("GET", path, auth_label=auth_label, **kwargs)

    def post(self, path: str, auth_label: Optional[str] = None, **kwargs: Any) -> ApiResponse:
        return self.request("POST", path, auth_label=auth_label, **kwargs)

    def put(self, path: str, auth_label: Optional[str] = None, **kwargs: Any) -> ApiResponse:
        return self.request("PUT", path, auth_label=auth_label, **kwargs)

    def patch(self, path: str, auth_label: Optional[str] = None, **kwargs: Any) -> ApiResponse:
        return self.request("PATCH", path, auth_label=auth_label, **kwargs)

    def delete(self, path: str, auth_label: Optional[str] = None, **kwargs: Any) -> ApiResponse:
        return self.request("DELETE", path, auth_label=auth_label, **kwargs)

    # ── Introspection ─────────────────────────────────────────────────────────

    def get_openapi_spec(self) -> Dict:
        """Tải OpenAPI spec từ /openapi.json."""
        resp = self.get("/openapi.json")
        if not resp.is_success or not resp.json_body:
            raise RuntimeError(f"Cannot fetch OpenAPI spec: {resp.status_code}")
        return resp.json_body  # type: ignore[return-value]

    def healthcheck(self) -> bool:
        """Kiểm tra API có đang chạy không."""
        try:
            resp = self.get("/healthcheck")
            return resp.is_success
        except Exception:
            return False

    def get_request_log(self) -> List[ApiResponse]:
        """Trả về toàn bộ request log."""
        return list(self._request_log)

    def clear_request_log(self) -> None:
        """Xóa request log."""
        self._request_log.clear()

    @property
    def authenticated_users(self) -> List[str]:
        """Danh sách labels của user đã đăng nhập."""
        return list(self._tokens.keys())

    def close(self) -> None:
        """Đóng HTTP session."""
        self._session.close()

    def __enter__(self) -> ApiClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
