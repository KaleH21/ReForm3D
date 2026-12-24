# Kiến trúc hệ thống

Đây là thiết kế đích, chưa có mã. Lý do chọn và các điểm chưa chốt nằm ở [quyết định 0001](decisions/0001-cau-truc-va-stack.md). Dữ liệu và API nằm ở [hợp đồng](02-CONTRACTS.md).

## Tổng quan

```mermaid
flowchart LR
  user([Người dùng]) --> web
  subgraph may["Máy cá nhân, chỉ loopback"]
    web["web<br/>React"]
    api["Tiến trình API<br/>FastAPI + điều phối job"]
    fast["Worker tương tác<br/>luôn chạy sẵn"]
    heavy["Worker nặng<br/>một tiến trình mỗi job"]
    engine["Engine ngoài<br/>CAD, MVS, motion, Blender"]
    db[("SQLite")]
    files[("Kho tệp dự án")]
    web -->|"HTTP, SSE"| api
    api --> db
    api --> files
    api <-->|"JSON qua ống dẫn"| fast
    api <-->|"JSON qua ống dẫn"| heavy
    heavy -->|"request.json, result.json"| engine
    fast --> files
    heavy --> files
  end
```

| Thành phần | Làm | Không làm |
|---|---|---|
| `web` | Hiển thị, thu thao tác, gửi ID và tham số | Tính hình học, đổi đơn vị, giữ đường dẫn tệp |
| Tiến trình API | Kiểm tra yêu cầu, ghi SQLite, xếp hàng, công bố kết quả | Giải mã ảnh, dựng mesh |
| Worker tương tác | Việc ngắn: thumbnail, tách nền, nắn ảnh, xem thử | Tạo artifact |
| Worker nặng | Dựng, bộ ảnh xoay, xuất, đóng gói | Ghi SQLite |
| Engine ngoài | Một công cụ có phụ thuộc riêng | Biết về dự án hay cơ sở dữ liệu |

**Vì sao có hai worker.** Người dùng phải xoay và sửa được mô hình trong lúc một bản quét đang chạy hàng chục phút. Nếu dùng chung một hàng đợi, khung xem CPU sẽ đứng hình. Ngân sách luồng chia đôi: worker tương tác giữ một luồng, worker nặng dùng phần còn lại. Mặc định tổng là hai.

**Vì sao chỉ API ghi SQLite.** Một nơi ghi duy nhất loại bỏ tranh chấp khóa và làm cho việc hủy trở nên rõ ràng: job chỉ được công bố khi giao dịch còn thấy trạng thái `validating`.

## Cây thư mục

```text
ReForm-3D/
├─ CLAUDE.md  AGENTS.md  README.md  PROMPT_REFORM_3D.md
├─ package.json                  lệnh chung: dev, check, contracts, test:all
├─ web/
│  ├─ src/
│  │  ├─ app/                    route, khung trang, biên lỗi
│  │  ├─ features/
│  │  │  ├─ projects/            thư viện dự án, phiên bản
│  │  │  ├─ intake/              nhập ảnh, gán mặt và vai trò
│  │  │  ├─ studio/              canvas, mask, đo, khung xem, undo
│  │  │  ├─ jobs/                tiến độ, hủy, thử lại
│  │  │  ├─ review/              đối chiếu, báo cáo, xuất
│  │  │  ├─ settings/            gói cài, cache, giới hạn
│  │  │  └─ kinds/               object, product, electronics, character
│  │  └─ shared/                 ui/, api/ (kiểu sinh tự động), lib/
│  └─ e2e/                       Playwright
├─ server/
│  ├─ pyproject.toml  uv.lock
│  ├─ src/reform/
│  │  ├─ contracts/              model Pydantic, recipe, mã lỗi
│  │  ├─ api/                    router, phiên, SSE
│  │  ├─ services/               use case; jobs/ điều phối tiến trình
│  │  ├─ storage/                SQLite, di trú, kho tệp
│  │  ├─ worker/                 điểm vào tiến trình con, các bước của job
│  │  ├─ kinds/                  object, product, electronics, character
│  │  ├─ engines/                adapter gọi gói ngoài
│  │  ├─ geometry/               trục, đơn vị, contour, mesh, UV, skin
│  │  ├─ vision/                 giải mã, nắn ảnh, mask, độ nét
│  │  ├─ render/                 rasterizer CPU
│  │  ├─ exchange/               ghi GLB, OBJ, STL, gói dự án, pins.json
│  │  ├─ quality/                đọc lại độc lập, chỉ số, báo cáo
│  │  └─ main.py                 lắp ráp ứng dụng
│  └─ tests/                     unit/, integration/
├─ engines/                      cad/, mvs/, motion/, blender/
├─ fixtures/                     script sinh mẫu và số đo chuẩn
├─ assets/                       rig, trang phục, font kèm giấy phép
├─ tools/                        script cho lập trình viên, không vào bản cài
├─ packaging/                    launcher, bản lõi, gói bổ sung
├─ reports/                      bằng chứng nghiệm thu
└─ docs/  plan/  templates/
```

Tạo thư mục khi viết mã đầu tiên cho nó. Các mô-đun trong `kinds/` và `engines/` xuất hiện dần theo kế hoạch 04–09.

## Quy tắc phụ thuộc

```mermaid
flowchart TD
  api --> services --> storage --> contracts
  worker --> kinds
  worker --> exchange
  worker --> quality
  worker --> render
  worker --> vision
  kinds --> engines
  kinds --> geometry
  kinds --> vision
  render --> geometry
  exchange --> geometry
  quality --> geometry
  engines --> contracts
  geometry --> contracts
  vision --> geometry
```

Năm quy tắc này được `import-linter` kiểm trong `pnpm check`:

1. `contracts` không import mô-đun nào khác của `reform`.
2. `api`, `services`, `storage` không import nhóm tính toán. Chúng khởi chạy `worker` như một tiến trình và trao đổi bằng model trong `contracts`.
3. Nhóm tính toán không import `api`, `services`, `storage`.
4. Các loại trong `kinds/` không import nhau.
5. `quality` không import `exchange`. Bên kiểm tra không được dùng lại mã của bên ghi.

Trong `web`, `features/*` dùng `shared/`, không ngược lại. `studio` nhận bảng thuộc tính của từng loại qua một bảng đăng ký đặt ở `app/`.

## Luồng dựng

```mermaid
sequenceDiagram
  participant W as web
  participant A as API
  participant H as Worker nặng
  participant F as Kho tệp
  W->>A: POST revisions (draftVersion)
  A-->>W: revisionId
  W->>A: POST jobs (revisionId, build)
  A-->>W: 202 jobId
  A->>H: khởi chạy với JobRequest
  H->>F: đọc nguồn, ghi vào tmp/jobId
  H-->>A: tiến độ từng bước
  A-->>W: SSE có số thứ tự
  H->>F: đọc lại và kiểm tra kết quả
  H-->>A: JobResult
  A->>F: chuyển tmp thành artifacts/artifactId
  A->>A: giao dịch: thêm artifact, đặt succeeded
  A-->>W: SSE succeeded
```

- UI chỉ thay mô hình đang xem khi revision của kết quả còn khớp.
- Nếu tắt máy giữa lúc chuyển tệp và giao dịch, thư mục artifact không có bản ghi sẽ được dọn khi khởi động lại.
- Tiến trình con thuộc một Job Object của Windows, hoặc process group trên Linux. API chết thì cả cây tiến trình chết theo.

**Xem thử** không đi qua hàng đợi. UI gửi `POST preview` kèm phiên bản nháp và camera. Worker tương tác bỏ yêu cầu cũ khi có yêu cầu mới và trả ảnh. Quá thời hạn thì trả `PREVIEW_TIMEOUT` để UI giảm chất lượng; request HTTP không bao giờ chờ vô hạn.

## Bộ dựng

Mỗi phương pháp là một `Builder` do loại của nó đăng ký:

```python
class Builder(Protocol[R]):
    method: str

    def check(self, recipe: R, sources: Sources) -> list[Issue]: ...
    def estimate(self, recipe: R, sources: Sources) -> ResourceEstimate: ...
    def build(self, recipe: R, sources: Sources, ctx: BuildContext) -> Scene: ...
```

`BuildContext` mang chất lượng `draft` hoặc `final`, thư mục tạm, số luồng, hàm báo tiến độ và điểm kiểm tra hủy. Kiểm định và xuất là các bước chung chạy trên `Scene`, nên bộ dựng không tự ghi GLB.

`Scene` là dạng chuẩn nội bộ, lưu thành `scene.json` cùng mảng `.npz` với `allow_pickle=False`. GLB luôn được sinh từ `Scene`. Không nạp GLB rồi ghi lại để chỉnh sửa vì cách đó dễ mất skin và morph.

## Engine ngoài

Mỗi gói trong `engines/` có `pyproject.toml`, khóa phiên bản và môi trường riêng. Giao tiếp chỉ gồm `request.json`, `result.json` và tệp trong thư mục job. Adapter trong `reform/engines/` phải:

1. Dò khả năng bằng một phép thử nhỏ có kết quả thật, không chỉ tìm executable.
2. Gọi bằng danh sách đối số cố định, không qua shell, có giới hạn thời gian và bộ nhớ.
3. Kiểm tra `result.json` theo schema như mọi dữ liệu không tin cậy.
4. Đổi lỗi của công cụ thành mã lỗi của ReForm.

Không cài thư viện MediaPipe: bản 1.5.0 tự gửi nhật ký về Google và không có cách tắt. `engines/motion/` chỉ dùng tệp mô hình của nó, chạy bằng OpenCV.

## Trình xem CPU

1. Áp morph rồi skin, đổi sang hệ camera, cắt mặt gần, chiếu, bỏ tam giác suy biến.
2. Tô bằng z-buffer, UV hiệu chỉnh phối cảnh. Có chế độ màu phẳng để so texture và bộ đệm ID để chọn bộ phận.
3. Khi kéo, vẽ nhỏ và chỉ giữ yêu cầu mới nhất. Khi dừng, vẽ lại ở chất lượng cao hơn.
4. Cache theo revision hoặc phiên bản nháp, camera, thời điểm, kích thước và vật liệu.

Three.js được nạp trễ khi người dùng bật và trình duyệt hỗ trợ. Hai trình xem dùng cùng camera và cùng `Scene`. Mất ngữ cảnh WebGL thì trở về CPU, giữ camera và lựa chọn.

## Dữ liệu trên đĩa

```text
%LOCALAPPDATA%/ReForm3D/
├─ reform.db                     chỉ mục, bản nháp, revision, job
├─ backups/                      bản sao trước mỗi lần di trú
├─ engines/                      gói nâng cao đã cài
├─ cache/{projectId}/            thumbnail, xem thử; xóa lúc nào cũng được
└─ projects/{projectId}/
   ├─ sources/{assetId}          tệp gốc
   ├─ masks/{sha256}.png         mask, bất biến theo nội dung
   ├─ artifacts/{artifactId}/    kết quả đã công bố
   └─ tmp/{jobId}/               vùng làm việc và checkpoint
```

- Tên hiển thị không bao giờ trở thành đường dẫn. Mọi đường dẫn do `storage` tạo từ ID.
- Cache có hạn mức, dọn theo lần dùng gần nhất. Nguồn và artifact không bị dọn tự động.
- Xóa dự án: dừng job, đánh dấu xóa, xóa tệp, rồi xóa bản ghi. Tệp đang khóa thì thử lại ở lần khởi động sau.

## Bảo vệ và phục hồi

| Tình huống | Cách xử lý |
|---|---|
| Website khác gọi vào localhost | Kiểm `Host` và `Origin`, cookie phiên `HttpOnly`, `SameSite=Strict`, không bật CORS |
| Mở phiên | Launcher mở URL chứa mã dùng một lần; server đổi mã lấy cookie rồi chuyển hướng |
| Ảnh hỏng hoặc bom giải nén | Kiểm kích thước trước, giải mã trong worker có giới hạn |
| Worker chết | Job thành `failed`, worker tương tác tự khởi động lại, API vẫn chạy |
| Mất điện khi đang dựng | Lần mở sau đặt job thành `interrupted`, chỉ dùng checkpoint có hash đầu vào khớp |
| Di trú lỗi | Mở chế độ chỉ đọc, hướng dẫn khôi phục từ `backups/` |
| Đĩa gần đầy | Ngừng nhận job mới, giữ dữ liệu đã lưu |

Danh sách đầy đủ về giới hạn tệp và quyền riêng tư nằm ở [tài liệu 04](04-OFFLINE-PRIVACY.md).
