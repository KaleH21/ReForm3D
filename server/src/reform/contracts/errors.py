"""Danh mục lỗi người dùng sửa được. Mã đã phát hành không đổi nghĩa."""

from collections.abc import Mapping
from typing import NamedTuple


class ErrorText(NamedTuple):
    message: str
    action: str


ERROR_TEXTS: Mapping[str, ErrorText] = {
    "BACK_SOURCE": ErrorText(
        "Không thể căn ảnh mặt sau.",
        "Chọn một ảnh bề mặt Sau riêng, nền tương phản, cùng chiều trên. "
        "Hoặc chuyển ảnh sang Tham chiếu.",
    ),
    "PLANE_INVALID": ErrorText(
        "Bốn điểm chưa tạo thành mặt phẳng hợp lệ.",
        "Chọn bốn góc theo chiều kim đồng hồ từ góc trên trái.",
    ),
    "PREVIEW_TIMEOUT": ErrorText("Xem thử quá hạn hoặc bị gián đoạn.", "Thử lại ở 256 px."),
    "PREVIEW_SUPERSEDED": ErrorText("Đã có yêu cầu xem thử mới.", "Dùng ảnh mới nhất."),
    "STORAGE_BUSY": ErrorText("Kho dự án đang mở.", "Dùng cửa sổ đang chạy hoặc đóng máy chủ cũ."),
    "SCALE_REQUIRED": ErrorText("Chưa xác định tỷ lệ.", "Nhập số mm mỗi pixel và độ dày."),
    "JOB_NOT_CANCELLABLE": ErrorText("Tác vụ không ở trạng thái phù hợp.", "Tải lại hàng đợi."),
    "BUILD_FAILED": ErrorText("Không dựng được mô hình.", "Kiểm tra ảnh và thông số rồi thử lại."),
    "CONSENT_REQUIRED": ErrorText(
        "Chưa xác nhận quyền sử dụng ảnh.", "Xác nhận quyền sử dụng trước khi nhập ảnh người."
    ),
    "DRAFT_CONFLICT": ErrorText(
        "Bản nháp đã thay đổi ở tab khác.", "Nạp lại hoặc lưu thành phiên bản riêng."
    ),
    "FORMAT_NOT_SUPPORTED": ErrorText(
        "Ảnh hỏng hoặc không hỗ trợ.", "Chọn một ảnh tĩnh PNG, JPEG hoặc WebP."
    ),
    "FILE_TOO_LARGE": ErrorText("Tệp vượt quá 32 MiB.", "Giảm kích thước tệp rồi thử lại."),
    "IMAGE_TOO_MANY_PIXELS": ErrorText(
        "Ảnh vượt quá 40 triệu điểm ảnh.", "Giảm độ phân giải rồi thử lại."
    ),
    "DECODE_FAILED": ErrorText("Tiến trình đọc ảnh bị gián đoạn.", "Thử lại với ảnh nhỏ hơn."),
    "NOT_FOUND": ErrorText("Không tìm thấy dữ liệu.", "Tải lại danh sách dự án."),
    "STORAGE_READ_ONLY": ErrorText(
        "Kho dự án chỉ đọc.", "Kiểm tra quyền ghi và khôi phục từ backups nếu di trú lỗi."
    ),
    "STORAGE_UNAVAILABLE": ErrorText(
        "Không thể truy cập kho dự án.",
        "Kiểm tra quyền truy cập, đóng tệp đang mở rồi khởi động lại.",
    ),
    "DISK_ALMOST_FULL": ErrorText("Không đủ dung lượng.", "Giải phóng dung lượng rồi thử lại."),
    "SESSION_REQUIRED": ErrorText("Phiên không hợp lệ.", "Mở lại từ trình khởi động."),
    "ORIGIN_REJECTED": ErrorText(
        "Nguồn truy cập không hợp lệ.", "Dùng địa chỉ cục bộ của ứng dụng."
    ),
    "VALIDATION_FAILED": ErrorText("Dữ liệu không hợp lệ.", "Kiểm tra lại thông tin đã nhập."),
    "CONTOUR_SELF_INTERSECTS": ErrorText(
        "Đường viền tự cắt hoặc chồng lên nhau.",
        "Kéo các điểm được đánh dấu ra xa nhau rồi dựng lại.",
    ),
    "EXPORT_CHECK_FAILED": ErrorText(
        "Tệp vừa xuất không khớp với mô hình nên chưa được lưu.",
        "Dựng lại mô hình rồi xuất lần nữa.",
    ),
    "NO_REGION_FOUND": ErrorText(
        "Không tìm thấy vật trong mặt nạ.",
        "Tô vùng cần giữ hoặc chọn ảnh có nền tương phản hơn.",
    ),
    "REGION_TOO_THIN": ErrorText(
        "Có vùng quá mảnh để tạo khối.",
        "Xóa đốm nhỏ hoặc tô dày nét mảnh trong mặt nạ.",
    ),
    "THICKNESS_NOT_POSITIVE": ErrorText(
        "Độ dày phải lớn hơn 0.",
        "Nhập độ dày theo mm, ví dụ 3.",
    ),
}


class ReformError(Exception):
    def __init__(
        self, code: str, field: str | None = None, details: Mapping[str, object] | None = None
    ) -> None:
        super().__init__(code)
        self.code = code
        self.text = ERROR_TEXTS[code]
        self.field = field
        self.details = dict(details or {})
