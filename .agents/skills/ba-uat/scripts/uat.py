"""Check a UAT suite, publish it, or import an execution round from Excel."""
import argparse
import json
import os
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

from uat_data import read_suite, validate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("check", "xlsx", "docx", "pptx", "import-results"):
        sub = commands.add_parser(command)
        sub.add_argument("suite", type=Path)
        if command == "import-results":
            sub.add_argument("workbook", type=Path)
        if command != "check":
            sub.add_argument("output", type=Path)
    args = parser.parse_args()
    suite = read_suite(args.suite)
    if args.command == "check":
        gaps = validate(suite)
        print(f"{len(suite['cases'])} ca. Nguồn chưa gắn ca: {', '.join(gaps) or '0'}. Câu hỏi mở: {len(suite['questions'])}.")
        return
    suffix = ".json" if args.command == "import-results" else "." + args.command
    if args.output.suffix.lower() != suffix or args.output.resolve() == args.suite.resolve():
        raise ValueError(f"Chọn một tệp đầu ra {suffix} riêng.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=args.output.parent, delete=False, suffix=suffix) as tmp:
        work = Path(tmp.name)
    owned_lock = None
    try:
        if args.command == "import-results":
            from uat_excel import import_results, signature
            lock = args.output.with_name(args.output.name + ".import-lock")
            try:
                lock.mkdir()
            except FileExistsError:
                raise ValueError(f"Có lượt nhập đang giữ khóa {lock.name}.") from None
            owned_lock = lock
            if args.output.exists():
                saved = read_suite(args.output)
                if signature(saved) != signature(suite):
                    raise ValueError("Tệp kết quả đích thuộc một bộ ca khác.")
                suite = saved
            import_results(suite, args.workbook)
            validate(suite)
            work.write_text(json.dumps(suite, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif args.command == "xlsx":
            from uat_excel import write_workbook
            write_workbook(suite, work)
        elif args.command == "docx":
            from uat_brief import write_minutes
            write_minutes(suite, work)
        elif args.command == "pptx":
            from uat_brief import write_slides
            write_slides(suite, work)
        os.replace(work, args.output)
        print(args.output)
    finally:
        if owned_lock is not None:
            owned_lock.rmdir()
        work.unlink(missing_ok=True)


if __name__ == "__main__":
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, ImportError) as exc:
        sys.exit(str(exc))
