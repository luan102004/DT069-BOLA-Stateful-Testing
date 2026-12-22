#!/usr/bin/env python3
"""
Script 01 — Chuẩn bị dữ liệu: parse OpenAPI spec HOẶC tạo từ source code analysis,
thống kê endpoints, xây dựng endpoint graph, ghi data quality report.

Chạy: python scripts/01_prepare_data.py
Hoạt động cả khi KHÔNG có API server (offline mode).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from dt069.modeling.object_graph import build_dvr_graph


def generate_openapi_from_source(dvr_path: Path) -> dict:
    """
    Tạo OpenAPI-like spec từ phân tích source code DVR repo.
    Dùng khi API server không chạy được.
    """
    endpoints = [
        # Auth
        {"path": "/auth/signup", "method": "POST", "tags": ["auth"], "summary": "Register new user"},
        {"path": "/auth/token", "method": "POST", "tags": ["auth"], "summary": "Login / get token"},
        {"path": "/auth/profile", "method": "GET", "tags": ["auth"], "summary": "Get current user profile"},
        {"path": "/auth/profile", "method": "PATCH", "tags": ["auth"], "summary": "Update profile"},
        {"path": "/auth/profile", "method": "DELETE", "tags": ["auth"], "summary": "Delete account"},
        # Menu
        {"path": "/menu", "method": "GET", "tags": ["menu"], "summary": "List all menu items"},
        {"path": "/menu", "method": "POST", "tags": ["menu"], "summary": "Create menu item"},
        {"path": "/menu/{item_id}", "method": "GET", "tags": ["menu"], "summary": "Get menu item"},
        {"path": "/menu/{item_id}", "method": "PUT", "tags": ["menu"], "summary": "Update menu item"},
        {"path": "/menu/{item_id}", "method": "DELETE", "tags": ["menu"], "summary": "Delete menu item"},
        # Orders
        {"path": "/orders", "method": "GET", "tags": ["orders"], "summary": "List orders"},
        {"path": "/orders", "method": "POST", "tags": ["orders"], "summary": "Create order"},
        {"path": "/orders/{order_id}", "method": "GET", "tags": ["orders"], "summary": "Get order by ID"},
        {"path": "/orders/{order_id}", "method": "PUT", "tags": ["orders"], "summary": "Update order"},
        {"path": "/orders/{order_id}", "method": "DELETE", "tags": ["orders"], "summary": "Delete/cancel order"},
        {"path": "/orders/delivery", "method": "GET", "tags": ["orders"], "summary": "Get delivery orders"},
        {"path": "/orders/{order_id}/status", "method": "GET", "tags": ["orders"], "summary": "Get order status"},
        # Users
        {"path": "/users/{user_id}/role", "method": "PUT", "tags": ["users"], "summary": "Update user role"},
        # Admin
        {"path": "/admin/disk-stats", "method": "GET", "tags": ["admin"], "summary": "Get disk stats"},
        {"path": "/admin/db-backup", "method": "POST", "tags": ["admin"], "summary": "Create DB backup"},
        # Referral
        {"path": "/referral/code", "method": "GET", "tags": ["referral"], "summary": "Get referral code"},
        {"path": "/referral/claim/{code}", "method": "POST", "tags": ["referral"], "summary": "Claim referral"},
        # Health
        {"path": "/healthcheck", "method": "GET", "tags": ["health"], "summary": "Health check"},
    ]

    # Build OpenAPI-like structure
    paths = {}
    for ep in endpoints:
        if ep["path"] not in paths:
            paths[ep["path"]] = {}
        paths[ep["path"]][ep["method"].lower()] = {
            "summary": ep["summary"],
            "tags": ep["tags"],
            "parameters": [
                {"name": p.strip("{}"), "in": "path", "required": True}
                for p in ep["path"].split("/") if p.startswith("{")
            ],
        }

    return {
        "openapi": "3.0.2",
        "info": {
            "title": "Damn Vulnerable RESTaurant API",
            "version": "1.0.0",
            "description": "Generated from source code analysis (offline)",
        },
        "paths": paths,
        "_source": "source_code_analysis",
        "_dvr_path": str(dvr_path),
    }


def parse_openapi_spec(spec_path: Path) -> dict:
    """Parse OpenAPI spec và trích xuất thông tin endpoint."""
    raw = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    endpoints = []
    for path, methods in raw.get("paths", {}).items():
        for method, details in methods.items():
            if method.upper() in ("GET", "POST", "PUT", "PATCH", "DELETE"):
                endpoints.append({
                    "path": path,
                    "method": method.upper(),
                    "summary": details.get("summary", ""),
                    "tags": details.get("tags", []),
                    "has_object_id": "{" in path,
                    "parameters": [
                        p.get("name") for p in details.get("parameters", [])
                    ],
                })
    return {
        "openapi_version": raw.get("openapi", "unknown"),
        "title": raw.get("info", {}).get("title", "unknown"),
        "total_endpoints": len(endpoints),
        "endpoints": endpoints,
        "source": raw.get("_source", "api_server"),
    }


def compute_data_quality(endpoints_data: dict) -> dict:
    """Tính thống kê chất lượng dữ liệu."""
    eps = endpoints_data["endpoints"]
    methods = {}
    tags = set()
    has_id_count = 0
    for ep in eps:
        m = ep["method"]
        methods[m] = methods.get(m, 0) + 1
        tags.update(ep.get("tags", []))
        if ep.get("has_object_id", "{" in ep.get("path", "")):
            has_id_count += 1
    return {
        "total_endpoints": len(eps),
        "by_method": methods,
        "unique_tags": sorted(tags),
        "endpoints_with_object_id": has_id_count,
        "endpoints_without_object_id": len(eps) - has_id_count,
        "source": endpoints_data.get("source", "unknown"),
    }


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    raw_dir = project_root / "data" / "raw"
    processed_dir = project_root / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    spec_path = raw_dir / "openapi.json"
    dvr_path = raw_dir / "Damn-Vulnerable-RESTaurant-API-Game"

    # Try API spec first, fallback to source code analysis
    if spec_path.exists():
        print("[1/3] Parsing OpenAPI spec (from API server)...")
    elif dvr_path.exists():
        print("[1/3] API server not running — generating spec from source code...")
        spec_data = generate_openapi_from_source(dvr_path)
        spec_path.parent.mkdir(parents=True, exist_ok=True)
        spec_path.write_text(json.dumps(spec_data, indent=2, ensure_ascii=False))
        print(f"      Generated: {spec_path}")
    else:
        print(f"[ERROR] Neither OpenAPI spec nor DVR repo found.")
        print(f"        Run 'python scripts/setup_lab.py' first.")
        sys.exit(1)

    endpoints_data = parse_openapi_spec(spec_path)
    out = processed_dir / "endpoints.json"
    out.write_text(json.dumps(endpoints_data, indent=2, ensure_ascii=False))
    print(f"      → {out} ({endpoints_data['total_endpoints']} endpoints)")

    print("[2/3] Computing data quality stats...")
    quality = compute_data_quality(endpoints_data)
    out_q = processed_dir / "data_quality.json"
    out_q.write_text(json.dumps(quality, indent=2, ensure_ascii=False))
    print(f"      → {out_q}")
    print(f"      Methods: {quality['by_method']}")
    print(f"      With object ID: {quality['endpoints_with_object_id']}")
    print(f"      Source: {quality['source']}")

    print("[3/3] Building endpoint dependency graph...")
    graph = build_dvr_graph()
    graph_path = processed_dir / "endpoint_graph.json"
    graph.save(graph_path)
    bola_candidates = graph.get_bola_candidates()
    print(f"      → {graph_path} ({len(graph.all_endpoints)} nodes, "
          f"{len(bola_candidates)} BOLA candidates)")

    print("\n✓ Data preparation complete.")
    print(f"  Processed files in: {processed_dir}")


if __name__ == "__main__":
    main()
