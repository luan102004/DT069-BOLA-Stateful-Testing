# Sơ đồ draw.io của đề tài DT069

Thư mục này chứa mã nguồn XML chuẩn **draw.io** (`<mxfile host="Electron">`) cho toàn bộ **7 sơ đồ tự vẽ** của đề tài, khớp tọa độ, bố cục, mũi tên và bảng màu trắng đen với các ảnh PNG tương ứng trong [`docs/figures/`](../figures/).

| Tệp `.drawio` | Hình tương ứng | Ảnh PNG đối chiếu |
|---|---|---|
| `01_diagram_pacs_layers.drawio` | Hình 3.7: Ánh xạ 4 tầng PACS → RESTful Web API | `../figures/diagram_pacs_layers.png` |
| `02_diagram_trust_boundaries.drawio` | Hình 3.8: Ranh giới tin cậy (TB1–TB3) trong Lab Docker | `../figures/diagram_trust_boundaries.png` |
| `03_diagram_access_flow.drawio` | Hình 3.9: Biểu đồ tuần tự phát hiện BOLA ngang (`GET /orders/{order_id}`) | `../figures/diagram_access_flow.png` |
| `04_diagram_bola_taxonomy.drawio` | Hình 3.10: Biểu đồ Use Case phân loại bề mặt tấn công BOLA (A1–A9) | `../figures/diagram_bola_taxonomy.png` |
| `05_system_architecture.drawio` | Hình 3.11: Kiến trúc phân tầng tổng thể hệ thống DT069 | `../figures/system_architecture.png` |
| `06_diagram_methodology_flow.drawio` | Hình 3.12: Lưu đồ quy trình 6 bước kiểm thử BOLA có trạng thái | `../figures/diagram_methodology_flow.png` |
| `07_diagram_object_graph.drawio` | Hình 3.13: Đồ thị phụ thuộc Endpoint (`endpoint_graph.json`) | `../figures/diagram_object_graph.png` |
| `DT069_all_diagrams.drawio` | Tệp tổng hợp gồm đầy đủ 7 tab sơ đồ ở trên | — |

## Cách mở hoặc chỉnh sửa trên draw.io

1. Mở [app.diagrams.net](https://app.diagrams.net/) hoặc ứng dụng **draw.io Desktop**.
2. Chọn **File → Open from → Device...** và mở bất kỳ tệp `.drawio` nào (hoặc mở `DT069_all_diagrams.drawio` để xem đủ 7 tab).
3. Hoặc copy toàn bộ nội dung XML (`<mxfile ...>...</mxfile>`) của một tệp rồi dán qua **Extras → Edit Diagram...**.
