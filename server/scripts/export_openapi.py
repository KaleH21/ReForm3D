"""Ghi OpenAPI ra tệp để sinh kiểu TypeScript."""

import json
import sys
from pathlib import Path

from reform.main import app

target = Path(sys.argv[1])
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(json.dumps(app.openapi(), ensure_ascii=False, indent=2), encoding="utf-8")
