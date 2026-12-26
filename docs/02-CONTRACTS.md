# Hợp đồng dữ liệu và API

Nguồn duy nhất khi viết mã là model Pydantic trong `server/src/reform/contracts/`. FastAPI sinh OpenAPI từ đó, `openapi-typescript` sinh kiểu cho web. Tài liệu này giữ ý nghĩa và các quy tắc mà kiểu dữ liệu không diễn tả hết.

Quy ước chung: ID là UUID dạng chuỗi, thời gian là UTC ISO 8601, JSON dùng `camelCase`, kích thước có hậu tố đơn vị.

## Mô hình dữ liệu

```mermaid
erDiagram
  PROJECT ||--o{ ASSET : "có nguồn"
  PROJECT ||--o{ REVISION : "có phiên bản"
  REVISION |o--o{ REVISION : "parent"
  REVISION ||--o{ JOB : "được chạy bởi"
  JOB ||--o{ JOB_EVENT : "ghi"
  JOB ||--o{ ARTIFACT : "sinh ra"
```

| Bảng | Cột chính | Ràng buộc |
|---|---|---|
| `projects` | `id, name, kind, current_revision_id, draft_json, draft_version, consent_at, created_at, updated_at, deleted_at` | `kind` không đổi. `draft_version` tăng sau mỗi lần lưu nháp |
| `assets` | `id, project_id, sha256, format, size_bytes, width_px, height_px, orientation, created_at` | Duy nhất `(project_id, sha256)`. Không cập nhật nội dung |
| `revisions` | `id, project_id, parent_id, seq, label, spec_json, schema_version, created_at` | Chỉ thêm, không sửa. Duy nhất `(project_id, seq)` |
| `jobs` | `id, project_id, revision_id, type, params_json, request_key, status, stage, done, total, attempt, retry_of, error_json, created_at, started_at, finished_at` | Mỗi `request_key` chỉ có một job đang hoạt động. `project_id` và `revision_id` để trống với job không thuộc dự án |
| `job_events` | `job_id, seq, type, data_json, created_at` | Khóa chính `(job_id, seq)`, `seq` tăng dần |
| `artifacts` | `id, project_id, revision_id, job_id, type, size_bytes, sha256, tools_json, summary_json, created_at` | Chỉ có bản ghi sau khi tệp đã được đọc lại |

Báo cáo kiểm định là artifact loại `report`. SKU là phần tử trong `ProductRecipe.variants`, không có bảng riêng. Không lưu ảnh hoặc mesh trong SQLite. Không xóa được nguồn mà một revision còn tham chiếu, trừ khi xóa cả dự án.

## Bản nháp và phiên bản

Cả hai chứa cùng một kiểu `ProjectSpec`:

```jsonc
{
  "schemaVersion": 1,
  "scale": { "mode": "metric" },              // "metric" hoặc "relative"
  "views": [{
    "id": "…", "assetId": "…", "side": "front", "role": "build",
    "crop": null, "homography": null, "maskSha256": "…", "landmarks": []
  }],
  "measurements": [{
    "id": "…", "target": "outerDiameter", "valueMm": 40.0, "uncertaintyMm": 0.05,
    "source": "measured", "role": "fit"       // "fit" để dựng, "check" để đối chứng
  }],
  "recipe": { "kind": "object", "method": "extrude", "thicknessMm": 3.0 }
}
```

- **Tự lưu** ghi đè bản nháp và phải gửi `draftVersion` đang giữ. Lệch thì trả 409 `DRAFT_CONFLICT`; UI cho lưu thành phiên bản riêng hoặc nạp lại.
- **Phiên bản** được tạo khi người dùng bấm lưu hoặc bắt đầu dựng. Nội dung trùng phiên bản hiện tại thì trả lại phiên bản đó.
- Undo chỉ sống trong trình duyệt và không tạo phiên bản.

`source` nhận `measured`, `document`, `inferred`, `userSet`, `template`, `unknown`. Mỗi thông số trong recipe và mỗi vùng bề mặt của `Scene` đều truy được về một giá trị này.

## Recipe theo loại

`recipe` là union phân biệt theo `kind` rồi `method`.

| Loại | `method` | Dữ liệu riêng |
|---|---|---|
| `object` | `extrude`, `revolve`, `assemble`, `scan` | Vòng ngoài, lỗ và đảo; trục xoay; độ dày, thành, đáy, nắp |
| `product` | `box`, `bottle`, `device`, `scan` | Kích thước, vùng nhãn, góc nối, `variants[]`, khóa hình học gốc |
| `electronics` | `board`, `component`, `cadImport` | Revision linh kiện, lỗ, cụm chi tiết, `PinSet` |
| `character` | `template`, `scanFit` | Mẫu và phiên bản, mốc, tỷ lệ xương, morph, trang phục, socket, clip |

## Scene

| Thành phần | Nội dung |
|---|---|
| `Scene` | Phiên bản, node gốc, vật liệu, danh sách vùng chưa quan sát |
| `Node` | ID ổn định, parent, transform cục bộ, mesh, vật liệu, nguồn, skin hoặc socket nếu có |
| `Mesh` | `positions_mm (n,3) f64`, `triangles (m,3) u32`, normal, UV, morph target |
| `Skin` | Joint, trọng số tối đa bốn ảnh hưởng mỗi đỉnh, inverse bind |
| `Clip` | Tên, thời gian theo giây, track dịch chuyển, xoay, tỷ lệ, morph |

## Hệ trục và đơn vị

| Hệ | Gốc và trục | Đơn vị |
|---|---|---|
| Ảnh | Gốc trên trái, u sang phải, v xuống, pixel tính theo tâm | px |
| Mô hình | Tay phải, Z lên, mặt trước nhìn từ phía Y âm | mm |
| PCB | Nằm trong XY, mặt trên hướng Z dương, độ dày đi theo Z âm | mm |
| glTF | Tay phải, Y lên | m |

Đổi mô hình sang glTF: `(x, y, z) mm → (x, z, −y) / 1000 m`. Ví dụ `(10, 20, 3)` thành `(0,010, 0,003, −0,020)`.

- Hướng và pháp tuyến chỉ xoay rồi chuẩn hóa. Joint, inverse bind, track và socket đổi basis đầy đủ.
- Phép đổi nằm ở một hàm trong `geometry/` và chỉ `exchange/` gọi khi ghi. Công cụ ngoài đã đổi đơn vị thì adapter đưa về mm ngay khi nhận.
- Ảnh PCB nhìn thẳng phải đảo chiều v. Homography chỉ đúng trên mặt phẳng đã hiệu chỉnh.
- Lưu cả phép thuận lẫn phép nghịch, chỉ làm tròn khi vẽ.
- Tâm pixel đầu tiên là (0,0). Bản nguồn đã xử lý EXIF được xoay tiếp theo `rotationDeg` chiều kim đồng hồ rồi cắt theo `crop = [x,y,width,height]`. Bốn điểm `plane.points` nằm trên khung sau cắt, từ góc trên trái theo chiều kim đồng hồ. `aspect` là rộng chia cao. Worker tính lại phép nắn từ bốn điểm. `homography` và `inverseHomography` lưu theo hàng từ ảnh đã xử lý EXIF đến ảnh làm việc và ngược lại.
- Nét `edits` và đoạn chuẩn `scale.segment` dùng tọa độ ảnh làm việc sau nắn. Một nét cọ là một lệnh. Dựng lại mask từ nguồn và lệnh đã chốt. `scale.lengthMm` chia cho khoảng cách hai điểm cho `mmPerPx`. Đổi nguồn, khung hoặc mặt phẳng cần căn lại.
- Khối đùn dùng tối đa một ảnh `role=texture`, `side=back` khác nguồn dựng. Ảnh sau chụp trực diện, giữ cùng chiều trên với ảnh trước. UV căn theo hộp bao mặt nạ, đảo X khi nhìn từ −Z. Kiểm tra dấu định hướng trên ảnh CPU. Nếu trùng nguồn, có nhiều ảnh sau hoặc không tìm được vùng đủ rộng thì báo `BACK_SOURCE`. Thiếu ảnh sau thì dùng màu xám ước lượng.
- `recipe.sideColor` là sRGB dạng `#RRGGBB`, mặc định `#6e6e6e`. Cạnh ngoài và từng thành lỗ có U theo độ dài cung chia chu vi riêng, V từ 0 ở trước tới 1 ở sau. GLB lưu màu cạnh bằng ảnh đơn sắc 1 × 1. `material.extras.colorSource` là `photo` hoặc `estimated`. Kiểm tra khối kín trên bản sao ghép các vị trí trùng nhau sau khi đọc lại, giữ nguyên UV trong tệp.
- Test bắt buộc: ba điểm bất đối xứng không thẳng hàng và một điểm ngoài mặt phẳng, đi rồi về; lặp lại khi node cha có dịch, xoay, tỷ lệ.
- Ở chế độ `relative`, người dùng xác nhận kích thước quy ước trước khi xuất GLB. STEP bị chặn.

## pins.json và IoTLab 3D

```jsonc
{
  "schemaVersion": 1, "revisionId": "…", "modelSha256": "…",
  "basis": "gltf", "unit": "m",
  "pins": [{
    "uid": "J1-03", "label": "GND", "nodeId": "…",
    "position": [0.010, 0.003, -0.020], "direction": [0, 1, 0],
    "signal": null, "source": "document", "verified": false
  }]
}
```

- `uid` ổn định và không phải chỉ số mảng. `label` được phép trùng. Giá trị chưa biết là `null`.
- `position` là đầu tiếp xúc trong hệ gốc của model, đã gồm transform của node. Không nhân transform lần nữa.
- IoTLab 3D hiện lưu `anchors.json` với `"unit": "mm"`, dạng `"pins": {"GND": [x, y, z]}`, trục thứ hai là chiều cao. Dữ liệu của ReForm phải **nhân 1000** và chuyển sang khóa theo `uid`. Đã đối chiếu đơn vị và trục đứng; chiều trục Z và gốc model phải xác nhận bằng dây thử ở ca E4.

## Trạng thái job

```mermaid
stateDiagram-v2
  [*] --> queued
  queued --> running
  queued --> cancelled
  running --> validating
  validating --> succeeded
  running --> failed
  validating --> failed
  running --> cancelling
  validating --> cancelling
  cancelling --> cancelled
  running --> interrupted
  validating --> interrupted
```

- Loại job: `build`, `renderSet`, `detectLandmarks`, `assess`, `export`, `bundle`, `importBundle`, `engineCheck`. Hai loại cuối không thuộc dự án nào. `detectLandmarks` gợi ý mốc từ ảnh hoặc video qua engine motion.
- Công bố kết quả chỉ thành công khi trạng thái còn là `validating`. Nếu lệnh hủy đến trước, kết quả bị bỏ. Nếu công bố xong trước, lệnh hủy trả về `succeeded`.
- `interrupted` được đặt lúc khởi động lại cho job đang chạy dở. Job đang `cancelling` thành `cancelled`.
- `request_key` là hash của revision, loại và tham số. Gửi trùng khi job còn hoạt động thì nhận lại job đó.
- Thử lại tạo job mới có `retryOf`. `total` là `null` khi chưa biết mẫu số; UI hiện bước đang chạy, không hiện phần trăm.

## API

Tiền tố `/api/v1`. Mọi thao tác ghi cần cookie phiên và `Origin` hợp lệ.

| Phương thức | Đường dẫn | Kết quả |
|---|---|---|
| GET | `/health`, `/capabilities` | Phiên bản, giới hạn, tình trạng từng gói và lý do bị tắt |
| GET, POST | `/projects` | Danh sách phân trang, tạo dự án |
| GET, PATCH, DELETE | `/projects/{id}` | Chi tiết kèm bản nháp, đổi tên, xóa có xác nhận |
| POST | `/projects/{id}/duplicate` | Bản sao có vòng đời xóa riêng |
| POST | `/projects/{id}/assets` | Một tệp dạng octet-stream mỗi yêu cầu, trả Asset. Lô nhiều tệp gửi tuần tự để cô lập lỗi. Ảnh người cần `?consent=true` |
| GET | `/assets/{id}/content?variant=original\|thumb\|oriented` | Ảnh gốc, ảnh nhỏ hoặc ảnh đã xoay (mặc định) |
| PUT | `/projects/{id}/draft` | Lưu nháp theo `draftVersion` |
| GET, POST | `/projects/{id}/revisions` | Lịch sử, chốt nháp thành phiên bản |
| POST | `/projects/{id}/preview` | Ảnh xem thử theo camera, trả ngay |
| POST | `/projects/{id}/tools/{tool}` | Việc ngắn: `mask`, `rectify`, `contour`, `quality` |
| POST | `/projects/{id}/jobs` | 202 với job mới, 200 với job trùng đang chạy |
| GET | `/jobs`, `/jobs/{id}` | Hàng chờ, chi tiết |
| GET | `/jobs/{id}/events` | SSE, đọc bù bằng `Last-Event-ID` |
| POST | `/jobs/{id}/cancel`, `/jobs/{id}/retry` | Hủy, tạo lần thử mới |
| GET | `/artifacts/{id}`, `/artifacts/{id}/content` | Metadata, nội dung |
| POST | `/imports` | Job kiểm tra gói rồi nhập thành dự án mới |
| POST | `/engines/{name}/check` | Job thử gói nâng cao |

## Lỗi

```json
{
  "code": "CONTOUR_SELF_INTERSECTS",
  "message": "Đường viền tự cắt tại 2 vị trí.",
  "action": "Kéo các điểm tô đỏ ra xa nhau rồi dựng lại.",
  "field": "recipe.outline",
  "retryable": false,
  "details": { "points": [[12.5, 8.0], [14.1, 9.2]] }
}
```

| HTTP | Mã | Khi |
|---|---|---|
| 403 | `SESSION_REQUIRED`, `ORIGIN_REJECTED` | Thiếu phiên, gọi từ trang khác |
| 404 | `NOT_FOUND` | Không có hoặc đã xóa |
| 409 | `DRAFT_CONFLICT`, `JOB_NOT_CANCELLABLE` | Lệch phiên bản nháp, job đã kết thúc không thành công |
| 413 | `FILE_TOO_LARGE`, `IMAGE_TOO_MANY_PIXELS` | Vượt giới hạn |
| 415 | `FORMAT_NOT_SUPPORTED` | Nội dung không khớp định dạng cho phép |
| 422 | `VALIDATION_FAILED`, `SCALE_REQUIRED`, `CONSENT_REQUIRED` | Dữ liệu sai hoặc thiếu |
| 503 | `ENGINE_UNAVAILABLE`, `DISK_ALMOST_FULL`, `PREVIEW_TIMEOUT` | Thiếu gói, hết chỗ, quá hạn |

Lỗi xảy ra sau khi job được nhận nằm trong `job.error` với cùng cấu trúc. Không trả stack trace hay đường dẫn nội bộ. Mã đã phát hành không đổi nghĩa.
