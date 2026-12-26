# 0001 • Cấu trúc repository và stack

**Ngày:** 2026-12-24 · **Trạng thái:** Chủ dự án đã duyệt ngày 2026-12-24. Phiên bản thư viện tính toán chỉ khóa sau [01](../../plan/01-FEASIBILITY.md) · **Ảnh hưởng:** toàn bộ mô-đun

## Vấn đề

Bản thiết kế đầu chia mã thành `apps/web`, `apps/server`, `apps/worker` và bảy gói trong `packages/`. Dự án do một người dùng AI Agent phát triển, nên mỗi gói riêng thêm cấu hình, phiên bản và đường import mà chưa đem lại lợi ích. Thiết kế đó cũng chưa nói kiểu dữ liệu được khai báo ở đâu, ai ghi SQLite, và khung xem CPU chạy thế nào khi một job nặng đang chiếm hàng đợi.

## Cấu trúc

| Lựa chọn | Phương án bỏ | Lý do |
|---|---|---|
| Một gói Python `reform`, ranh giới do `import-linter` kiểm | Nhiều gói Python | Vẫn giữ ranh giới, chỉ còn một môi trường và một tệp khóa cho lõi |
| Pydantic là nguồn schema, sinh TypeScript | Viết schema hai lần, hoặc một gói `contracts` riêng | Không thể lệch nhau mà không bị phát hiện |
| Chỉ tiến trình API ghi SQLite | Worker tự nhận job từ SQLite | Hủy và công bố kết quả nằm trong một giao dịch, không tranh khóa |
| Worker tương tác tách khỏi worker nặng | Một hàng đợi chung | Vẫn xoay và sửa được mô hình khi đang dựng |
| Tự lưu ghi bản nháp, dựng mới tạo phiên bản | Mỗi lần lưu tạo một phiên bản | Tránh hàng trăm phiên bản vô nghĩa mà vẫn giữ kết quả gắn với dữ liệu bất biến |
| Mỗi engine ngoài một môi trường | Cài chung vào lõi | Có xung đột thật, xem bên dưới |

## Stack

Đề xuất ban đầu ngày 2026-12-24. Kết quả M1.7 ngày 2026-12-26 ở cuối trang. Chỉ khóa các gói đã dùng trong `server/uv.lock`, `engines/*/uv.lock` và `pnpm-lock.yaml`. Các thư viện UI chưa có trong lockfile vẫn là đề xuất.

| Phần | Đề xuất | Giấy phép |
|---|---|---|
| Python | 3.12, quản lý bằng uv 0.14.0 | PSF; MIT hoặc Apache-2.0 |
| API | FastAPI 0.168.4, Uvicorn 0.58.0, Pydantic 2.14.4 | MIT, BSD-3, MIT |
| Ảnh | opencv-python-headless 5.1.0.95, Pillow 13.0.0 | Apache-2.0, MIT-CMU |
| Hình học | NumPy 2.5.5, Shapely 2.2.0 | BSD-3 và phụ, BSD-3 |
| Ghi GLB | pygltflib 1.16.5 | MIT |
| Đọc lại lưới tĩnh | Trimesh 5.2.6 | MIT |
| Rasterizer | NumPy trước; Numba 0.68.1 nếu đo thấy chậm | BSD |
| Web | React 19.3.1, Vite 8.4.6, TypeScript 7.1.2 | MIT, MIT, Apache-2.0 |
| Trạng thái web | Zustand 5.1.1, TanStack Query 5.108.9 | MIT |
| Canvas | Konva 10.14.0 qua react-konva 19.3.2 | MIT |
| Xem tăng tốc | three 0.188.0, nạp trễ | MIT |
| Công cụ dev | Ruff, mypy, import-linter, pytest, Biome, Vitest, Playwright, openapi-typescript | MIT, Apache-2.0 hoặc BSD-2 |
| CAD | CadQuery 2.8.0, cadquery-ocp 7.9.3.1.1, ezdxf 1.4.5 | Rà soát cả OCP trước khi đóng gói |
| Quét | pycolmap 4.2.1, OpenMVS 2.4.0 | OpenMVS AGPL-3.0, để ngoài bản cài |
| Motion | OpenCV DNN 5.1.0.95, Pose Landmarker Lite, PyAV 19.1.0 | Xét riêng trọng số và FFmpeg đi kèm |

## Điều đã biết cần xử lý

- Đã bỏ `mapbox-earcut` ở M1.4: nó làm khối hở khi các lỗ thẳng hàng (4 trong 16 lưới lỗ thử). Thay bằng `constrained_delaunay_triangles` của Shapely, không hỏng ca nào trong 316 ca, chậm hơn khoảng 10 lần ở 28 nghìn đỉnh.
- `openapi-typescript` 7.13.0 cần TypeScript 5, còn `web` dùng TypeScript 7. Công cụ sinh kiểu nằm ở `package.json` gốc với TypeScript 5; `web` có bản riêng. Hai bên chung một pnpm workspace.
- `mediapipe` phụ thuộc `opencv-contrib-python`, trùng mô-đun `cv2` với `opencv-python-headless`. Phải tách môi trường.
- `cadquery` 2.8.0 yêu cầu `cadquery-ocp` dưới 8.0 trong khi bản mới nhất là 8.0.1. Không ép phiên bản OCP; kiểm tra bản 7.9 có wheel cho Python 3.12.
- Trimesh phù hợp với lưới tĩnh. Skin, morph và clip cần bộ ghi riêng và một trình đọc khác để kiểm.
- `gltf-validator` trên npm cần Node, còn bản cài cho người dùng không có Node. Dùng nó khi phát triển; ở bản cài dùng bộ đọc độc lập trong `quality/`.

## Kết quả M1.7

1. Lõi cài lại được trong môi trường Python trống từ cache offline, qua 65 test gồm vòng đệm. Web cài lại riêng và build thành công. Chưa thử trên hệ điều hành sạch, giữ ca REL-01 ở 12.
2. Giữ NumPy. M1.5 đo 45–251 ms cho vòng đệm ở 512 px, chưa cần Numba.
3. Giữ pygltflib 1.16.5 để ghi skin, morph và clip. Trình đọc độc lập trong test tính đúng tư thế cổ tay sau khi gập khuỷu. Chưa tích hợp vào bộ xuất lưới tĩnh.
4. [OpenMVS 2.4.0](https://github.com/cdcseacave/openMVS/blob/v2.4.0/LICENSE) có giấy phép AGPL v3. Phân phối có điều kiện, gồm nghĩa vụ về giấy phép và mã nguồn tương ứng theo [điều 6](https://www.gnu.org/licenses/agpl-3.0.html#section6). Chưa duyệt bản nhị phân và thư viện kèm theo. Giữ gói thử riêng, xét lại ở 08 và 12.

Xem [báo cáo thử nghiệm](../../reports/M1.7-63d6f37.md) để tái lập và kiểm tra tài nguyên ngoài lockfile.

## Đổi quyết định khi

Một thư viện không chạy CPU, không dùng được offline hoặc có giấy phép không phù hợp thì thay thư viện đó, giữ nguyên ranh giới mô-đun. Chỉ tách `reform` thành nhiều gói khi có phần cần phát hành riêng.
