"""Read and validate the BA's UAT case file. No Office dependency required."""
import json
from datetime import date
from pathlib import Path

STATUSES = ("NOT_RUN", "PASS", "FAIL", "BLOCKED")
RESULT_FIELDS = ("status", "actual", "evidence", "tester", "date", "build", "issue")
LABELS = {
    "id": "Mã ca", "title": "Mục tiêu", "refs": "Mã nguồn", "role": "Vai trò",
    "preconditions": "Tiền điều kiện", "data": "Dữ liệu", "steps": "Các bước",
    "expected": "Kết quả mong đợi", "priority": "Ưu tiên", "status": "Trạng thái",
    "actual": "Kết quả thực tế / lý do vướng", "evidence": "Bằng chứng",
    "tester": "Người chạy", "date": "Ngày chạy", "build": "Build", "issue": "Ticket",
}
CASE_FIELDS = tuple(k for k in LABELS if k not in RESULT_FIELDS)


def require_text(row, keys, label):
    for key in keys:
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError(f"{label}: cần điền {key}")


def records(data, key):
    rows = data.get(key)
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise ValueError(f"{key}: cần danh sách đối tượng")
    return rows


def validate(data):
    if not isinstance(data, dict):
        raise ValueError("Bộ ca phải là một đối tượng JSON.")
    require_text(data, ("title", "revision"), "Bộ UAT")
    source_ids = set()
    for row in records(data, "sources"):
        require_text(row, ("id", "text", "source"), "Nguồn")
        if row["id"] in source_ids:
            raise ValueError(f"Mã nguồn trùng: {row['id']}")
        source_ids.add(row["id"])
    seen, referenced = set(), set()
    for row in records(data, "cases"):
        require_text(row, ("id", "title", "role", "preconditions", "data", "expected", "priority", "status"), "Ca UAT")
        key = row["id"]
        if key in seen:
            raise ValueError(f"Mã ca trùng: {key}")
        seen.add(key)
        for field in ("refs", "steps"):
            values = row.get(field)
            if not isinstance(values, list) or not values or not all(isinstance(v, str) and v.strip() for v in values):
                raise ValueError(f"{key}: cần danh sách {field} có nội dung")
        missing = set(row["refs"]) - source_ids
        if missing:
            raise ValueError(f"{key}: thiếu định nghĩa nguồn {', '.join(sorted(missing))}")
        referenced.update(row["refs"])
        if row["priority"] not in ("P1", "P2", "P3") or row["status"] not in STATUSES:
            raise ValueError(f"{key}: ưu tiên hoặc trạng thái không hợp lệ")
        for field in RESULT_FIELDS[1:]:
            if field in row and not isinstance(row[field], str):
                raise ValueError(f"{key}: {field} phải là chuỗi")
        if row["status"] in ("PASS", "FAIL"):
            require_text(row, ("actual", "evidence", "tester", "date", "build"), key)
        if row["status"] == "BLOCKED":
            require_text(row, ("actual",), key)
        if row["status"] == "NOT_RUN" and any(row.get(k, "").strip() for k in ("actual", "date")):
            raise ValueError(f"{key}: ca chưa chạy đang có ngày chạy hoặc kết quả thực tế")
        if row.get("date"):
            value = row["date"]
            if date.fromisoformat(value).isoformat() != value:
                raise ValueError(f"{key}: ngày chạy cần dạng YYYY-MM-DD")
    if not seen:
        raise ValueError("Bộ UAT chưa có ca.")
    for row in records(data, "questions"):
        require_text(row, ("question", "owner", "impact"), "Câu hỏi")
    return sorted(source_ids - referenced)


def read_suite(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    validate(data)
    return data


def cell_value(case, key):
    if key == "steps":
        return "\n".join(f"{i}. {step}" for i, step in enumerate(case[key], 1))
    if key == "refs":
        return "\n".join(case[key])
    return case.get(key, "")
