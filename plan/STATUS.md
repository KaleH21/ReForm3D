# Trạng thái dự án

**Hiện tại:** M2.2 đạt trên mẫu vòng đệm hai mặt tổng hợp. [Báo cáo O1](../reports/M2.2-63d6f37.md).
**Đang làm:** Tạm dừng theo yêu cầu sau M2.2. M2.3 chưa bắt đầu.

Trạng thái công việc dùng một trong năm giá trị: chưa làm, đang làm, bị chặn, chờ kiểm tra, đạt. Kết luận của từng ca kiểm thử theo quy ước riêng trong [ma trận nghiệm thu](../docs/05-ACCEPTANCE.md).

## Lát việc của M1

Mỗi lát là một thay đổi nhỏ có test. Làm từ trên xuống. Mã viết ở bước 01 nằm ngay tại vị trí thật trong `server/`, không viết bản thử rồi bỏ.

| Lát | Kết quả | Xong khi | Trạng thái |
|---|---|---|---|
| M1.1 | Khung repo: git, `.gitignore`, uv, pnpm, lệnh chung, `import-linter` | `pnpm check` xanh; một import sai ranh giới làm nó đỏ | Đạt |
| M1.2 | Script sinh ảnh vòng 40 mm, lỗ 12 mm lệch 4 mm, có dấu màu; số đo chuẩn để riêng | Chạy hai lần cho cùng hash | Đạt |
| M1.3 | Đơn vị và hệ trục trong `geometry/` | Bốn điểm chuẩn đi rồi về đúng, kể cả có node cha | Đạt |
| M1.4 | Mask → contour có lỗ → mesh đùn | Lỗ thông, khối kín, đổi 3 sang 6 mm chỉ đổi trục dày | Đạt |
| M1.5 | Rasterizer CPU có z-buffer | Bốn góc nhìn đúng hướng dấu màu, có số đo thời gian | Đạt |
| M1.6 | Ghi GLB và đọc lại độc lập | glTF Validator không có lỗi, kích thước đúng theo mét | Đạt |
| M1.7 | Thử sớm scan, CAD, rig, video, offline | Bốn câu hỏi ở [quyết định 0001](../docs/decisions/0001-cau-truc-va-stack.md) có câu trả lời, phiên bản được khóa | Đạt |
| M1.8 | SQLite, di trú, kho tệp, API dự án | Tạo, tìm, nhân bản, xóa qua API; di trú lỗi thì chỉ đọc | Đạt |
| M1.9 | Nhập ảnh, bản nháp, phiên bản | DATA-01 | Đạt |
| M1.10 | Worker nặng, SSE, hủy, chống trùng | DATA-02 | Đạt |
| M1.11 | Phục hồi sau khi tắt đột ngột | DATA-03 | Đạt |
| M1.12 | Worker tương tác và API xem thử | DATA-04 | Đạt |
| M1.13 | Web: biến CSS theo [thiết kế UI](../docs/07-UI_UX_DESIGNE.md), thư viện dự án, chọn loại, nhập ảnh | Tạo dự án, nhập nhiều ảnh, tải lại trang vẫn còn | Đạt |
| M1.14 | Web: mask, contour, đo, undo, tự lưu | UX-01 | Đạt |
| M1.15 | Web: dựng, xem CPU, xuất, mở lại | CORE-02; luồng vòng đệm qua Playwright khi tắt WebGL và chặn mạng | Đạt |

## Lát việc của 04

| Lát | Kết quả | Xong khi | Trạng thái |
|---|---|---|---|
| M2.1 | Hướng dẫn chọn đường dựng theo nguồn | O4, ảnh tượng đơn có cảnh báo thiếu chiều sâu và giới hạn quét | Đạt |
| M2.2 | Đùn, nguồn mặt sau, màu cạnh, UV và kiểm tra seam | O1 trên GLB, giữ đúng tâm lỗ và hướng hai mặt, ghi rõ phần ước lượng | Đạt |
| M2.3 | Sửa contour nhiều vùng, đảo, lỗi cạnh và bo | O2, định vị giao cắt, giữ lỗ, hoàn tác và giới hạn sai số | Chưa làm |
| M2.4 | Xoay biên dạng, sửa trục và bán kính | Bình hở 60 mm có lòng, vành, đáy, không nứt seam | Chưa làm |
| M2.5 | Cụm khối và quai quét theo đường tâm | O3 có một quai lệch, sửa và kiểm tra từng bộ phận | Chưa làm |
| M2.6 | Đầu ra đồ vật | OBJ-01, GLB đọc lại, STL có điều kiện, ảnh CPU, công thức và báo cáo vùng khuất | Chưa làm |

## Tổng quan theo kế hoạch

| Mã | Phạm vi | Trạng thái | Bằng chứng cần có |
|---|---|---|---|
| 01 | Khả thi | Đạt | M1.1–M1.7, [báo cáo](../reports/M1.7-63d6f37.md) |
| 02 | Nền tảng | Đạt | M1.8–M1.12 |
| 03 | Studio | Đạt | M1.13–M1.15, [UX-02](../reports/M1.15-63d6f37.md) trên vòng đệm |
| 04 | Đồ vật | Đang làm | O1–O4; O5 làm cùng 08 |
| 05 | Sản phẩm | Chưa làm | P1–P4 |
| 06 | Điện tử | Chưa làm | E1–E6 |
| 07 | Nhân vật | Chưa làm | C1–C5 |
| 08 | Quét | Chưa làm | O5, MV1–MV3 |
| 09 | Gói nâng cao | Chưa làm | CAD, rig và video |
| 10 | Kiểm định và xuất | Chưa làm | Báo cáo số đo, tệp đọc lại |
| 11 | Kiểm thử hệ thống | Chưa làm | Ma trận và hiệu năng |
| 12 | Bàn giao | Chưa làm | Diễn tập máy sạch |

## Nhật ký

Ghi mới nhất lên đầu. Mỗi mục gồm ngày, lát việc, thay đổi, lệnh và kết quả, vấn đề còn mở. Không xóa lần thất bại.

**2026-12-26 • M2.2 đạt.** [O1](../reports/M2.2-63d6f37.md). Đã chạy `pnpm contracts`. Lần kiểm tra đầu có lỗi định dạng và Validator báo UNUSED_OBJECT với UV cạnh. Đã sửa định dạng, dùng texture màu cạnh 1 × 1. `pnpm test:browser` và `pnpm test:all` qua, gồm `pnpm check`, 69 unit Python, 4 web, 20 tích hợp và Playwright. Hai GLB dày 3 và 6 mm giữ tâm lỗ +4 mm. Mẫu tổng hợp chụp thẳng, cần kiểm tra dấu khi dùng ảnh thật. Dừng trước M2.3 theo yêu cầu.

**2026-12-26 • M2.1 đạt.** [O4](../reports/M2.1-63d6f37.md). `pnpm test:browser` qua. `pnpm check` lần đầu lỗi định dạng lệnh nhập ảnh tượng trong Playwright, chạy lại Biome và `pnpm check` xanh. Tiếp M2.2.

**2026-12-26 • M1.15 đạt.** [CORE-02, UX-02](../reports/M1.15-63d6f37.md). `pnpm contracts`, `pnpm test:all` qua 66 unit Python, 4 web, 20 tích hợp và Playwright. Bổ sung đo tâm lỗ, Tab, khôi phục phiên bản rồi chạy lại `pnpm test:browser` và `pnpm check` đều qua. Chưa có ảnh thật. Theo dõi tách sheet, quản lý bộ phận và đối chiếu đa góc khi mở rộng editor. Tiếp M2.1.

**2026-12-26 • M1.14 đạt.** [UX-01](../reports/M1.14-63d6f37.md). `pnpm contracts`, `pnpm test:all` qua 90 test và `pnpm test:browser` qua ca đo, sửa, tự lưu và mở lại. Đã sửa lỗi worker khi ghi thông báo tiếng Việt qua pipe Windows. Nét sửa đi vào GLB thật. Cần nối giao diện dựng, xem và xuất ở M1.15.

**2026-12-26 • M1.13 đạt.** [Ảnh và kết quả](../reports/M1.13-63d6f37.md). `pnpm contracts`, `pnpm test:all` (83 test), `pnpm probe:offline`, `pnpm check` và `pnpm test:browser` qua. Playwright ban đầu không tìm thấy thư viện, đã thay trang trạng thái và sửa lỗi kiểu trả về sau DELETE cùng nhãn vùng thả. Đưa Playwright Core vào từ M1.13 để kiểm thử luồng lưu thật. Còn chỉnh mask, nắn và đo ở M1.14.

**2026-12-26 • M1.12 đạt.** [DATA-04](../reports/M1.12-63d6f37.md). `pnpm contracts` và `pnpm test:all` qua 83 test (63 Python, 2 web, 18 tích hợp). Worker tương tác riêng vẽ PNG, bỏ số thứ tự cũ, tự mở lại sau khi bị dừng. Đã kiểm tra kho gần đầy, bổ sung thông tin khả năng gói. Chưa tích hợp các gói nâng cao vào ứng dụng.

**2026-12-26 • M1.11 đạt.** [DATA-03](../reports/M1.11-63d6f37.md). Lần đầu job vẫn running sau khi tắt API. Đã thêm khóa kho, phục hồi trạng thái và dọn tệp dở trước khi khởi chạy worker. `pnpm test:all` qua 80 test gồm tắt đột ngột với và không có yêu cầu hủy.

**2026-12-26 • M1.10 đạt.** [DATA-02](../reports/M1.10-63d6f37.md). Sau khi sửa định dạng, `pnpm test:all` xanh với 63 test Python, 2 web và 12 tích hợp. Worker dựng và đọc lại GLB thật, API công bố theo revision, SSE hỗ trợ đọc bù. Thử hủy ở hàng đợi, khi chạy và ngay trước commit.

**2026-12-26 • M1.9 đạt.** [DATA-01](../reports/M1.9-63d6f37.md). `pnpm contracts` và `pnpm test:all` xanh, 74 test. Gửi từng ảnh theo luồng để cô lập lỗi, kiểm tra bằng worker và tái dùng nguồn trùng. Lưu nhánh không đổi bản nháp. Bản sao có nguồn và ID riêng, bắt đầu từ nháp hiện tại.

**2026-12-26 • M1.8 đạt.** `pnpm contracts` và `pnpm test:all` qua 63 test đơn vị Python, 2 web và 5 tích hợp. `test_projects.py` kiểm tra phiên, Origin, tìm tiếng Việt, sao chép tệp độc lập, xóa, mở lại và di trú hỏng sau DROP TABLE có rollback, backup và chỉ đọc. Dùng URL phiên một lần từ `pnpm dev` hoặc `pnpm start` sau khi build web. Còn kiểm tra máy gần đầy đĩa và ảnh nhập ở M1.9.

**2026-12-26 • M1.7 đạt.** [Báo cáo](../reports/M1.7-63d6f37.md) và [quyết định 0001](../docs/decisions/0001-cau-truc-va-stack.md). Cài lại lõi và web từ cache offline. `pnpm check` xanh sau khi sửa thứ tự import (63 test Python, 2 web), `pnpm test:integration` qua 2 test gồm rig. Các lệnh `pnpm probe:cad`, `probe:motion`, `probe:mvs` và `probe:offline` với Chromium đều qua. Đã sửa cảnh báo PyAV và PLY, kiểm tra lại PLY bằng 2 test cùng tệp thật. Edge có kết nối ngoài, giữ ca kiểm tra cô lập mạng toàn máy ở 11–12. Chưa duyệt phân phối gói nâng cao. Tiếp theo M1.8.

**2026-12-24 • M1.6 đạt.** `exchange/glb.py` ghi GLB tự chứa bằng pygltflib; `quality/glb_readback.py` đọc lại bằng Trimesh và so với mô hình trước khi cho công bố. `Material` chuyển sang `geometry/material.py` để vẽ và xuất dùng chung.

- glTF Validator 2.0.0-dev.3.10: 0 lỗi, 0 cảnh báo, một ghi chú `IMAGE_NPOT_DIMENSIONS` (ảnh 800 × 800, hợp lệ trong glTF 2.0).
- Trimesh đọc lại: 0,040 × 0,003 × 0,040 m, đổi dày 6 mm thành 0,006 m; khối kín sau khi gộp đỉnh; dấu màu đúng chỗ khi tra UV.
- Bên đọc từ chối tệp sai kích thước, lật trục, thiếu tam giác, thiếu ảnh, hỏng hoặc trỏ ra tệp ngoài.
- `pnpm check` xanh, 63 test server và 2 test web; `pnpm test:integration` xanh, 1 test.
- Chưa làm: skin, morph, clip (M1.7 và 07). GLB không ghi pháp tuyến nên mặt cong nhìn theo từng phẳng nhỏ.

**2026-12-24 • M1.5 đạt.** `render/camera.py` và `render/raster.py`: chiếu trực giao, z-buffer, bộ đệm ID tam giác, màu mặt trước lấy từ ảnh qua UV, chế độ màu phẳng và có sáng. `Mesh` có thêm nhóm mặt trước, sau, bên.

- Bốn góc trước, sau, xiên, cạnh: đúng vị trí dấu màu và lỗ trong 0,1 mm; đã xem ảnh bằng mắt.
- Thời gian trung vị, chỉ NumPy, máy 8 luồng logic, 11,7 GB RAM. Vòng đệm: 21–73 ms ở 256 px, 45–251 ms ở 512 px, 144–909 ms ở 1024 px. Khối cầu ở 512 px: 185 ms với 20 nghìn tam giác, 598 ms với 201 nghìn. Đỉnh bộ nhớ NumPy 29 MB ở 512 px.
- Kết luận: chưa cần Numba. Vẽ 256 px khi kéo, 512 px khi dừng.
- `pnpm check` xanh, 53 test server và 2 test web.
- Chưa làm: chiếu phối cảnh, cắt mặt gần, khử răng cưa, morph và skin.
- Còn mở: thành bên có sọc sáng tối vì đường viền dò từ mask còn gợn bậc thang. Làm mượt viền ở kế hoạch 04.

**2026-12-24 • M1.4 đạt.** Ảnh → mask (Otsu) → đường viền → khối đùn: `vision/mask.py`, `vision/contour.py`, `geometry/region.py`, `geometry/extrude.py`. Thêm OpenCV, Shapely và danh mục `contracts/errors.py`.

- Vòng đệm: lỗ đo 12,00 mm, tâm (4,00; 0,00), đường kính lỗ tính theo diện tích 11,994 mm. Khối kín, đặc trưng Euler bằng 0. 2416 tam giác, khoảng 0,3 giây. `pnpm check` xanh, 40 test server và 2 test web.
- `findContours` đi qua tâm pixel nên hụt nửa pixel mỗi phía; đã bù khi dò viền.
- Lỗi tìm thấy khi làm: nét dày 1 pixel từng thành tam giác sai mà không báo. Nay so diện tích với số pixel và báo `REGION_TOO_THIN`.
- Lỗi thứ hai: earcut làm khối hở khi các lỗ thẳng hàng, như hàng chân PCB. Đã thay bằng Delaunay có ràng buộc, xem quyết định 0001.
- 300 ảnh hình ngẫu nhiên: 284 ảnh dò đúng số vùng, sai số tổng diện tích tối đa 1,5%; 16 ảnh bị từ chối.
- Chưa làm: UV và màu mặt trước (cần cho M1.5), chọn vùng cần giữ, bo cạnh.

**2026-12-24 • M1.3 đạt.** `reform/geometry/axes.py` đổi điểm, hướng và ma trận node giữa hệ mô hình (mm, Z lên) và glTF (m, Y lên). `geometry` đã được bỏ ngoặc trong `importlinter`.

- Test: bốn điểm chuẩn đi rồi về, điểm (10, 20, 3) mm thành (0,010; 0,003; −0,020) m, không lật tay, hai node cha-con có xoay, dịch, co giãn ghép ra cùng kết quả ở hai hệ.
- Rà lại M1.2 và M1.3 bằng 14 lỗi cố ý: 3 lỗi lọt test (giá trị trong JSON, ảnh lệch nửa pixel), đã bổ sung test. Hướng có độ dài 0 trước đây cho NaN, nay báo `ValueError`.
- `pnpm check` xanh, 13 test server và 2 test web.
- Phép đổi từ pixel ảnh sang mm (đảo chiều v) làm cùng M1.4.

**2026-12-24 • M1.2 đạt.** `fixtures/make_washer.py` ghi `input/` (ảnh 800 × 800, 16 px/mm, `params.json`) và `truth/measurements.json`. Thêm NumPy 2.5.5 và Pillow 13.0.0.

- Chạy script ở hai tiến trình riêng cho cùng SHA-256 cả ba tệp (`washer.png` bắt đầu bằng `24015663`).
- Test đo lại từ ảnh: đường kính ngoài 40 ± 0,2 mm, lỗ 12 ± 0,1 mm tại (4, 0), dấu màu tại (0, 13); thông số đầu vào không chứa số đo đối chứng.
- `pnpm check` xanh, 5 test server và 2 test web.
- Hash chỉ được bảo đảm trên cùng phiên bản Pillow đã khóa.

**2026-12-24 • M1.1 đạt.** Chủ dự án duyệt quyết định 0001. Dựng khung repo.

- `pnpm check`: 8 nhóm kiểm tra xanh, khoảng 22 giây; 2 test server, 2 test web.
- Năm vi phạm cố ý đều làm kiểm tra đỏ: `contracts` import `api`, `api` import `numpy`, `api` chạm `numpy` qua `geometry`, mô-đun chưa khai báo, kiểu TypeScript cũ hơn OpenAPI.
- `pnpm dev`: mở bằng Chromium thấy "Đã kết nối. Phiên bản 0.1.0."; cả hai cổng chỉ nghe trên 127.0.0.1.
- Đã gặp: tên hợp đồng tiếng Việt làm `lint-imports` hỏng trên console cp1252, nên đổi sang tiếng Anh. Cổng 5173 trùng dự án khác, nên dùng 5273 và 8273.
- Còn mở: dừng `pnpm dev` bằng cách giết tiến trình ngoài cùng để lại uvicorn mồ côi trên Windows. Chưa thử Ctrl+C. Xử lý triệt để bằng Job Object ở M1.10–M1.11.

**2026-12-24 • Tài liệu.** Thêm CLAUDE.md, yêu cầu, quy ước code và quyết định 0001. Viết lại kiến trúc và hợp đồng. Đọc metadata thư viện trên PyPI và npm; chưa cài gói nào.
