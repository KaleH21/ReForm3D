# ReForm 3D

Website chạy trên máy cá nhân, biến ảnh 2D thành mô hình 3D chỉnh sửa được và xuất GLB. Chạy bằng CPU, không cần API key, dùng được khi ngắt mạng, giao diện tiếng Việt.

> **Hiện trạng:** mới có khung mã nguồn, chưa dựng được mô hình. Tiến độ nằm ở [plan/STATUS.md](plan/STATUS.md).

| Loại | Dựng được gì | Kế hoạch |
|---|---|---|
| Đồ vật | Vật phẳng có lỗ, bình tròn, vật quét từ nhiều ảnh | [04](plan/04-OBJECTS.md) |
| Sản phẩm | Hộp, chai, thiết bị; nhãn, SKU, bộ ảnh xoay | [05](plan/05-PRODUCTS.md) |
| Điện tử | PCB và linh kiện rời có điểm nối dây cho IoTLab 3D | [06](plan/06-ELECTRONICS.md) |
| Nhân vật | Avatar có xương, trang phục, biểu cảm, chuyển động | [07](plan/07-CHARACTERS.md) |

**Giới hạn:** một ảnh không cho biết hình dạng phần bị khuất. Phần đó luôn được đánh dấu là ước lượng. Độ chính xác chỉ được công bố cho kích thước có số đo độc lập.

## Giao việc cho AI Agent

Mở thư mục này trong công cụ có AI Agent rồi gửi:

> Đọc CLAUDE.md và plan/STATUS.md. Làm lát việc đầu tiên chưa đạt, theo đúng cách làm trong CLAUDE.md. Khi lát đó đạt và đã cập nhật STATUS, tiếp tục lát kế tiếp. Chỉ dừng khi bị chặn hoặc cần tôi quyết định.

Claude Code tự nạp `CLAUDE.md`. Công cụ khác được dẫn tới đó qua `AGENTS.md`. Nếu chỉ gửi được một tệp, dùng [prompt độc lập](PROMPT_REFORM_3D.md).

## Chạy từ mã nguồn

Cần Node 24, pnpm 10, Python 3.12.

```powershell
python -m pip install --user uv==0.14.0
pnpm run setup
pnpm check
pnpm dev        # mở http://127.0.0.1:5273
```

## Tài liệu

| Câu hỏi | Tệp |
|---|---|
| Làm cho ai, phạm vi, thuật ngữ | [Yêu cầu](docs/00-REQUIREMENTS.md) |
| Hệ thống gồm gì, mã đặt ở đâu | [Kiến trúc](docs/01-ARCHITECTURE.md) |
| Dữ liệu, API, đơn vị, mã lỗi | [Hợp đồng](docs/02-CONTRACTS.md) |
| Có những màn hình nào, luồng ra sao | [UX](docs/03-UX.md) |
| Màu, chữ, bố cục, trạng thái giao diện | [Thiết kế UI](docs/07-UI_UX_DESIGNE.md) |
| Giới hạn tệp, bảo mật, giấy phép | [Offline và riêng tư](docs/04-OFFLINE-PRIVACY.md) |
| Khi nào được coi là đạt | [Nghiệm thu](docs/05-ACCEPTANCE.md) |
| Tài liệu của thư viện | [Nguồn kỹ thuật](docs/06-REFERENCES.md) |
| Viết mã thế nào | [Quy ước code](docs/08-CODING.md) |
| Vì sao chọn như vậy | [Quyết định](docs/decisions/0001-cau-truc-va-stack.md) |
| Thứ tự làm | [Lộ trình](plan/00-ROADMAP.md) |
