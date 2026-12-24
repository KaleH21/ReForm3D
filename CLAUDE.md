# ReForm 3D

Website chạy trên máy cá nhân, biến ảnh 2D thành mô hình 3D chỉnh sửa được và xuất GLB. Có bốn loại: đồ vật, sản phẩm, linh kiện điện tử, nhân vật. Mọi thứ chạy bằng CPU và dùng được khi ngắt mạng.

**Hiện trạng:** xem [plan/STATUS.md](plan/STATUS.md). Tài liệu mô tả đích đến; một tính năng chỉ tồn tại khi có mã và test trong repo.

## Đọc gì trước khi làm

Luôn đọc STATUS để biết lát việc kế tiếp. Sau đó chỉ mở tài liệu của phần đang sửa:

| Đang làm | Đọc |
|---|---|
| Bất kỳ mã nào, lần đầu trong phiên | [Quy ước code](docs/08-CODING.md) |
| Thêm mô-đun, tiến trình, luồng dữ liệu | [Kiến trúc](docs/01-ARCHITECTURE.md) |
| Schema, API, SQLite, đơn vị, hệ trục, mã lỗi | [Hợp đồng](docs/02-CONTRACTS.md) |
| Giao diện | [Luồng màn hình](docs/03-UX.md) và [thiết kế UI](docs/07-UI_UX_DESIGNE.md) cho màu, chữ, bố cục, trạng thái |
| Nhập tệp, chạy công cụ ngoài, xóa dữ liệu, giấy phép | [Offline và riêng tư](docs/04-OFFLINE-PRIVACY.md) |
| Một hạng mục 01–12 | Đúng tệp đó trong [plan/](plan/00-ROADMAP.md) |
| Phạm vi, thuật ngữ, quy tắc nghiệp vụ | [Yêu cầu](docs/00-REQUIREMENTS.md) |
| Kết luận đạt hay chưa | [Ma trận nghiệm thu](docs/05-ACCEPTANCE.md) |

[PROMPT_REFORM_3D.md](PROMPT_REFORM_3D.md) là đề bài gốc. Chỉ mở khi tài liệu trên không trả lời được.

Khi tài liệu mâu thuẫn, thứ tự ưu tiên là: yêu cầu mới nhất của chủ dự án, điều kiện bắt buộc trong PROMPT, hợp đồng, kế hoạch. Sửa luôn chỗ sai trong cùng thay đổi.

## Điều không được vi phạm

1. Luồng từ nhập ảnh đến tải GLB chạy được khi không có GPU và WebGL. Three.js chỉ nạp khi người dùng bật.
2. Không API key, tài khoản, CDN, telemetry hay tải ngầm. Server chỉ nghe trên loopback.
3. Ảnh gốc và revision là bất biến. Thay đổi tạo bản mới.
4. Bên trong dùng mm, tay phải, Z lên. Chỉ `exchange/` đổi sang mét, Y lên của glTF, và chỉ đổi một lần.
5. Không giả kết quả: không tiến độ bịa, không GLB có sẵn, không điểm chính xác cố định. Phần khuất phải mang nhãn ước lượng.
6. Không đoán chức năng điện của chân. Không nhận dạng danh tính qua khuôn mặt.
7. Tệp nhập là dữ liệu không tin cậy. Công cụ ngoài chạy ở tiến trình riêng, nhận danh sách đối số cố định.
8. Log không chứa ảnh, mốc khuôn mặt, tên tệp hay đường dẫn của người dùng.

## Cấu trúc

```text
web/        React + TypeScript        giao diện, không tính hình học
server/     Python, gói `reform`      api → services → storage; worker → phần tính toán
engines/    cad, mvs, motion, blender gói nâng cao, mỗi gói một môi trường riêng
fixtures/   dữ liệu thử tự sinh       assets/  mẫu rig, font có giấy phép
packaging/  bản cài                   docs/, plan/, templates/, reports/
```

- Tiến trình API không import mã tính toán (`cv2`, `trimesh`, `kinds/`). Việc tính toán chạy ở tiến trình worker.
- Chỉ tiến trình API ghi SQLite. Worker báo kết quả qua ống dẫn.
- Kiểu dữ liệu khai báo một lần bằng Pydantic trong `reform/contracts/`. Kiểu TypeScript được sinh ra, không viết tay.
- Bốn loại trong `kinds/` không import lẫn nhau. Phần dùng chung nằm ở `geometry/` hoặc `vision/`.
- Chỉ tạo thư mục khi có mã chạy được để đặt vào. Mô-đun Python mới phải được bỏ ngoặc trong hợp đồng `importlinter` ở `server/pyproject.toml`.

## Lệnh

Chạy ở thư mục gốc. Cần Node 24, pnpm 10, Python 3.12 và uv (`python -m pip install --user uv==0.14.0`).

| Lệnh | Tác dụng |
|---|---|
| `pnpm run setup` | Cài phụ thuộc cho web và server. Viết đủ `run` vì `pnpm setup` là lệnh khác của pnpm |
| `pnpm dev` | Chạy API và web ở chế độ phát triển |
| `pnpm check` | Lint, kiểm kiểu, ranh giới mô-đun, test nhanh. Phải xanh trước khi báo xong |
| `pnpm contracts` | Sinh lại kiểu TypeScript từ OpenAPI |
| `pnpm format` | Tự sửa định dạng |
| `pnpm test:all` | `pnpm check` và test tích hợp, gồm glTF Validator. Playwright thêm ở M1.15 |

## Cách làm một lát việc

1. Lấy lát đầu tiên chưa đạt trong STATUS, ghi "đang làm". Mỗi lần chỉ làm một lát.
2. Viết test cho điều kiện "Xong khi", rồi viết lượng mã nhỏ nhất làm nó đạt.
3. Chạy `pnpm check`. Nếu đổi hình học, đo lại từ tệp đã xuất. Nếu đổi giao diện, mở xem thật ở 1366 × 768.
4. Cập nhật STATUS: lệnh đã chạy, kết quả, việc kế tiếp. Lát hoàn tất một mã nghiệm thu thì thêm báo cáo theo [mẫu](templates/EVIDENCE.md) vào `reports/`.

Quyết định ảnh hưởng nhiều mô-đun được ghi vào `docs/decisions/` theo [mẫu](templates/DECISION.md). Kẹt công cụ ngoài thì ghi phiên bản, bước lỗi, cách khắc phục rồi chuyển sang lát độc lập khác. Ca bỏ qua không tính là đạt.

Không tự push, publish, gửi tệp ra ngoài, xóa dữ liệu người dùng hoặc thu hẹp phạm vi. Không refactor ngoài lát đang làm; ghi lại vào STATUS.
