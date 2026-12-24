"""Danh mục lỗi người dùng sửa được. Mã đã phát hành không đổi nghĩa."""

from collections.abc import Mapping
from typing import NamedTuple


class ErrorText(NamedTuple):
    message: str
    action: str


ERROR_TEXTS: Mapping[str, ErrorText] = {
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
