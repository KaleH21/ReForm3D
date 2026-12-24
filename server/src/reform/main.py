from importlib.metadata import version

from fastapi import FastAPI

from reform.api import health

# Trang tài liệu mặc định của FastAPI tải mã từ CDN nên bị tắt.
app = FastAPI(title="ReForm 3D", version=version("reform"), docs_url=None, redoc_url=None)
app.include_router(health.router, prefix="/api/v1")
