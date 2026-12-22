# Bảng Ánh xạ Kết quả với Paper — DT069

## Paper: "The anatomy of an access control reader" (DOI 10.1093/cybsec/tyag008)

| # | Khái niệm / Kết quả Paper | Ánh xạ DT069 | File / Module | Trạng thái |
|---|--------------------------|--------------|---------------|-----------|
| 1 | **4-layer anatomy model** (Credential → Reader → ACU → Server) | 4-phase testing framework (Token → Endpoint → AuthMiddleware → Database) | `docs/paper_notes/paper_summary.md` | ✅ Adapted |
| 2 | **Risk-assessment framework** dựa trên attack vectors | Automated BOLA oracle phân loại TP/FP/TN | `src/dt069/oracle/bola_oracle.py` | ✅ Implemented |
| 3 | **Attacker model** (physical + digital overlap) | Multi-role attacker model (Customer, Employee, Chef) | `src/dt069/modeling/user_model.py` | ✅ Implemented |
| 4 | **Component inventory** (liệt kê hardware interfaces) | Endpoint inventory (parse OpenAPI + source code analysis) | `src/dt069/modeling/object_graph.py` | ✅ Implemented |
| 5 | **Attack vector mapping** per layer | Horizontal + Vertical BOLA sequence generation | `src/dt069/generation/sequence_generator.py` | ✅ Implemented |
| 6 | **Lifecycle vulnerability** (7-10 year hardware) | N/A — software context | — | ⬜ Not applicable |
| 7 | **Mitigation recommendations** | Fixed version với BOLA patches + regression tests | `fixed_version/` | ✅ Implemented |

## Biến thể / Đóng góp riêng (không có trong paper)

| # | Đóng góp | Mô tả | File / Module |
|---|---------|-------|---------------|
| B1 | **Stateful test sequence generation** | Sinh chuỗi request có trạng thái: tạo object → cross-user access | `src/dt069/generation/sequence_generator.py` |
| B2 | **Automated BOLA oracle** | Phân loại TP/FP/TN tự động, filter public endpoints | `src/dt069/oracle/bola_oracle.py` |
| B3 | **Delta debugging minimization** | Rút gọn failing sequence xuống dạng tối thiểu | `src/dt069/minimize/delta_debugger.py` |
| B4 | **Baseline comparison** | So sánh stateful vs Schemathesis stateless | `src/dt069/baselines/schemathesis_baseline.py` |
| B5 | **Quantitative metrics** | Path coverage, unique findings, FPR, CI, Mann-Whitney U test | `src/dt069/metrics/coverage.py` |
| B6 | **Fixed version + regression** | Vá BOLA, chạy lại để chứng minh findings biến mất | `fixed_version/` |

## Ghi chú

- Paper tập trung **hardware** (physical access control readers); DT069 **adapt framework** sang **Web API** domain
- DT069 **không claim vượt paper** vì domain khác nhau; chỉ so sánh baseline vs stateful trong cùng target
- Toàn văn paper (DOI 10.1093/cybsec/tyag008) bị paywall; nội dung dựa trên abstract + web summary [CẦN XÁC MINH page numbers cụ thể]
