"""Assemble, read or fill PDF handover files. Page numbers start at one."""
import argparse
import json
import os
import sys
from contextlib import ExitStack
from pathlib import Path
from tempfile import NamedTemporaryFile

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PyPdfError


def page_numbers(spec, total):
    for part in spec.split(","):
        bounds = part.strip().split("-")
        if len(bounds) > 2 or any(not s.isdecimal() for s in bounds):
            raise ValueError(f"Khoảng trang không hợp lệ: {part}")
        first, last = int(bounds[0]), int(bounds[-1])
        if not 1 <= first <= last <= total:
            raise ValueError(f"Trang ngoài phạm vi 1–{total}: {part}")
        yield from range(first - 1, last)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="action", required=True)
    for name in ("merge", "pages", "text", "fields", "fill"):
        sub = cmd.add_parser(name)
        sub.add_argument("files", nargs="+" if name == "merge" else 1, type=Path)
        if name == "pages":
            sub.add_argument("--pages", required=True, help="Ví dụ: 1,3-5")
        if name == "fill":
            sub.add_argument("--values", required=True, type=Path, help="Tệp JSON ánh xạ tên trường với giá trị.")
        if name != "fields":
            sub.add_argument("--output", "-o", required=True, type=Path)
    args = parser.parse_args()
    with ExitStack() as stack:
        readers = [PdfReader(stack.enter_context(p.open("rb"))) for p in args.files]
        if any(reader.is_encrypted and not reader.decrypt("") for reader in readers):
            raise ValueError("Tài liệu cần bản đã mở khóa mà người dùng có quyền đọc.")
        first = readers[0]
        if args.action == "fields":
            print(json.dumps(list((first.get_fields() or {}).keys()), ensure_ascii=False, indent=2))
            return
        inputs = list(args.files)
        if args.action == "fill":
            inputs.append(args.values)
        suffix = ".txt" if args.action == "text" else ".pdf"
        if args.output.suffix.lower() != suffix or args.output.resolve() in {p.resolve() for p in inputs}:
            raise ValueError(f"Chọn một tệp đầu ra {suffix} riêng.")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=args.output.parent, suffix=suffix, delete=False) as tmp:
            work = Path(tmp.name)
        try:
            if args.action == "text":
                with work.open("w", encoding="utf-8") as out:
                    for n, page in enumerate(first.pages, 1):
                        text = page.extract_text(extraction_mode="layout") or ""
                        out.write(f"Trang {n}\n{text.strip() or '[Chưa trích được chữ từ trang này]'}\n\n")
            else:
                writer = PdfWriter()
                if args.action == "merge":
                    if len(readers) > 1 and any(r.get_fields() for r in readers):
                        for n, r in enumerate(readers, 1):
                            if r.get_fields():
                                r.add_form_topname(f"file{n}")
                    for r in readers:
                        writer.append(r)
                elif args.action == "pages":
                    writer.append(first, pages=list(page_numbers(args.pages, len(first.pages))))
                else:
                    values = json.loads(args.values.read_text(encoding="utf-8-sig"))
                    if not isinstance(values, dict) or not values or not all(isinstance(v, str) for v in values.values()):
                        raise ValueError("Cần đối tượng JSON có tên trường và giá trị dạng chuỗi.")
                    unknown = set(values) - (first.get_fields() or {}).keys()
                    if unknown:
                        raise ValueError("Trường chưa có trong form: " + ", ".join(sorted(unknown)))
                    writer.append(first)
                    writer.update_page_form_field_values(None, values, auto_regenerate=False)
                with work.open("wb") as out:
                    writer.write(out)
            os.replace(work, args.output)
        finally:
            work.unlink(missing_ok=True)


if __name__ == "__main__":
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, PyPdfError) as exc:
        sys.exit(str(exc))
