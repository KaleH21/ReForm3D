# Quy ước code

Mục tiêu là người mới mở một tệp hiểu ngay nó làm gì. Vị trí đặt mã xem [kiến trúc](01-ARCHITECTURE.md), tên nghiệp vụ xem [thuật ngữ](00-REQUIREMENTS.md#thuật-ngữ).

## Nguyên tắc chung

- **Một tệp, một lý do thay đổi.** Quá khoảng 300 dòng hoặc một hàm quá khoảng 50 dòng thì xem lại; tách khi có hai trách nhiệm, không tách chỉ vì số dòng.
- **Lõi thuần, vỏ mỏng.** `geometry/`, `vision/`, `quality/` nhận dữ liệu và trả dữ liệu, không đọc đĩa, không đọc giờ, không ghi log. Phần vào ra nằm ở `worker/`, `storage/`, `api/`.
- **Trừu tượng khi có nhu cầu thật.** Chờ đến lần lặp thứ ba mới gom. Không tạo lớp cơ sở, factory hay tùy chọn cấu hình "để sau này dùng".
- **Không có tên chung chung.** Tránh `utils`, `helpers`, `common`, `manager`, `data`. Đặt theo việc: `contour_tree.py`, `formatLength.ts`.
- **Chú thích nói vì sao.** Ghi lý do, công thức, nguồn. Không diễn lại câu lệnh. Không để mã đã comment, `TODO` không có mã lát việc, hay hàm chưa ai gọi.
- **Thêm thư viện là một quyết định.** Kiểm tra chạy CPU, dùng offline, giấy phép, wheel Windows. Vài chục dòng dễ hiểu tốt hơn một phụ thuộc mới.

## Đặt tên

| Đối tượng | Quy ước | Ví dụ |
|---|---|---|
| Python | `snake_case`, lớp `PascalCase` | `extrude_contour`, `PinSet` |
| TypeScript | `camelCase`, component và tệp component `PascalCase` | `useDraft`, `MaskCanvas.tsx` |
| JSON và API | `camelCase`, đường dẫn số nhiều | `thicknessMm`, `/projects/{id}/jobs` |
| Đại lượng có đơn vị | Hậu tố đơn vị | `depth_mm`, `angle_rad`, `duration_s`, `size_bytes` |
| Ma trận | `đích_from_nguồn` | `model_from_image`, `gltf_from_model` |
| Boolean | Câu hỏi có hoặc không | `is_closed`, `hasRig` |
| Mã lỗi | `NHÓM_LÝ_DO` | `CONTOUR_SELF_INTERSECTS` |

Một con số kích thước không có hậu tố đơn vị là lỗi khi review.

## Python

- Bật `mypy --strict` cho `reform`. Không dùng `Any` ở hàm công khai; thư viện thiếu kiểu được bọc tại một nơi.
- Dữ liệu qua ranh giới tiến trình hoặc HTTP dùng model Pydantic. Dữ liệu tính toán nội bộ dùng `@dataclass(frozen=True, slots=True)` chứa mảng NumPy, có ghi shape và dtype.
- Hàm hình học không sửa mảng đầu vào. Không lặp Python trên từng pixel hoặc từng đỉnh.
- Dung sai là hằng có tên và đơn vị. Không so sánh số thực bằng `==`.
- Phép ngẫu nhiên nhận seed. Cùng đầu vào phải cho cùng kết quả.
- `sqlite3` chỉ ở `storage/`, `cv2` chỉ ở `vision/`, `subprocess` chỉ ở `engines/` và `services/jobs/`.

```python
def extrude_contour(outline: Outline, thickness_mm: float) -> Mesh:
    """Đùn theo -Z; mặt trước nằm ở z = 0. Giữ mọi lỗ trong outline."""
    if thickness_mm <= 0:
        raise ReformError("THICKNESS_NOT_POSITIVE", field="recipe.thicknessMm")
    ...
```

## TypeScript và React

- Bật `strict` và `noUncheckedIndexedAccess`. Không dùng `any`, không ép kiểu dữ liệu API; dùng kiểu sinh từ OpenAPI.
- Dữ liệu server nằm trong TanStack Query. Zustand chỉ giữ trạng thái editor: lựa chọn, công cụ, camera, undo. Không chép dữ liệu server sang Zustand.
- Một feature chỉ xuất ra ngoài qua `index.ts` của nó. Feature không import ruột của feature khác.
- Component hiển thị, hook xử lý. Dùng `useEffect` để đồng bộ với bên ngoài, không dùng để tính giá trị suy ra được.
- UI không tự đổi đơn vị hình học. Định dạng số để hiển thị và đọc số người dùng nhập đi qua `shared/lib/length.ts`.
- Màu, khoảng cách, cỡ chữ lấy từ biến CSS, giá trị theo [thiết kế UI](07-UI_UX_DESIGNE.md). Mọi trường có nhãn, mọi thao tác kéo có cách nhập số tương đương.
- Chuỗi tiếng Việt đặt ngay tại component. Lỗi hiển thị theo `code` từ một bảng duy nhất.

## Lỗi

- Lỗi người dùng sửa được ném `ReformError(code, field, details)`. Mã lỗi khai báo tại `contracts/errors.py` cùng thông báo và gợi ý.
- Lỗi lập trình để lan lên trên. Biên API hoặc worker ghi log một lần rồi trả `INTERNAL_ERROR`.
- Không `except Exception: pass`, không trả giá trị mặc định để che lỗi, không tự đổi sang phương pháp khác.

## Test

| Tầng | Vị trí | Dùng khi | Có mock không |
|---|---|---|---|
| Đơn vị | `server/tests/unit/`, `*.test.ts` cạnh mã | Phép tính, quy tắc, hook | Không cần |
| Tích hợp | `server/tests/integration/` | SQLite, tệp, tiến trình, xuất rồi đọc lại | Chỉ để gây lỗi có kiểm soát |
| Trình duyệt | `web/e2e/` | Hành trình người dùng, tắt WebGL, chặn mạng | Không |

- Tên test mô tả hành vi: `test_changing_thickness_keeps_hole_center`.
- Kiểm hình học bằng đại lượng đo được như kích thước, số lỗ, thể tích, hướng. Dùng mẫu bất đối xứng để lộ lỗi lật hoặc xoay.
- Bên đọc trong test không dùng lại mã của bên ghi.
- Sửa lỗi bắt đầu bằng một test tái hiện lỗi đó.
- Fixture sinh từ script trong `fixtures/`. Không đưa ảnh người dùng thật vào repo.

## Công thức cho việc hay gặp

**Thêm một phương pháp dựng**

1. Thêm nhánh recipe trong `contracts/recipes/`, chạy `pnpm contracts`.
2. Viết builder trong `kinds/<loại>/`, đăng ký vào bảng của loại đó.
3. Test: một ca đúng có số đo, một ca đầu vào sai, một ca xuất rồi đọc lại.
4. Thêm bảng thuộc tính trong `web/src/features/kinds/<loại>/`.

**Thêm một endpoint**

1. Khai báo request và response trong `contracts/`.
2. Viết use case trong `services/`; router chỉ gọi use case rồi trả kết quả.
3. Test tích hợp cả ca thành công lẫn mã lỗi, chạy `pnpm contracts`.

**Đổi schema đã lưu**

1. Tăng `schemaVersion`, viết bước di trú một chiều.
2. Giữ fixture của bản cũ, test đọc được và chạy di trú hai lần cho cùng kết quả.

## Trước khi báo xong

- [ ] `pnpm check` xanh, đã đọc output.
- [ ] Có test thất bại nếu bỏ phần mã vừa viết.
- [ ] Ca lỗi chính có mã lỗi và thông báo tiếng Việt.
- [ ] Không còn mã chết, log tạm, thư mục rỗng.
- [ ] Tài liệu và STATUS khớp với mã.
