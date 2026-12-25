"""Install BA Toolkit into an existing project for Claude Code, Codex and Antigravity."""
import argparse
import shutil
import sys
from pathlib import Path

from sync_registry import ROOT, TOOLS, entries

KIT = ".ba-toolkit"
STAMP = "INSTALLED_BY_BA_TOOLKIT"
SHARED = ("agents", "licenses", "LICENSE", "THIRD_PARTY.md", "requirements.txt",
          "requirements-media.txt", "package.json", "package-lock.json")
MCP_FILES = {"claude": ".mcp.json", "codex": ".codex/config.toml", "antigravity": ".agents/mcp_config.json"}
NOTE = (f"Bộ công cụ nằm trong `{KIT}/` của dự án. Chạy các lệnh trong hướng dẫn từ thư mục đó "
        "và dùng đường dẫn tuyệt đối cho tệp của dự án.")


def install(project, tools, update=False):
    project = project.resolve()
    if not project.is_dir():
        raise ValueError(f"Không tìm thấy thư mục dự án: {project}")
    if project == ROOT or ROOT in project.parents:
        raise ValueError("Chọn một dự án nằm ngoài repo BA Toolkit. Trong repo này, các skill đã dùng được ngay.")
    kit = project / KIT
    if kit.exists():
        if not (kit / STAMP).is_file():
            raise ValueError(f"{kit} đã tồn tại và không do bộ cài này tạo ra.")
        if not update:
            raise ValueError(f"Dự án đã có {KIT}/. Thêm --update để thay bằng bản mới.")

    # Resolve every entry point first, so a name clash stops the run before anything is written.
    planned = {path: text for path, text in entries(ROOT, project, tools, kit=kit, note=NOTE).items()}
    clashes = [path for path in planned if path.exists() and f"{KIT}/" not in path.read_text(encoding="utf-8")]
    if clashes:
        names = "\n".join("  " + path.relative_to(project).as_posix() for path in clashes)
        raise ValueError("Dự án đã có tệp trùng tên, chưa cài gì:\n" + names)

    if kit.exists():
        shutil.rmtree(kit)
    kit.mkdir()
    (kit / STAMP).write_text("Thư mục do tools/install.py tạo. --update sẽ thay toàn bộ nội dung.\n", encoding="utf-8")
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "node_modules")
    for source in [*sorted(ROOT.glob("[0-9][0-9]. */")), *(ROOT / name for name in SHARED)]:
        if source.is_dir():
            shutil.copytree(source, kit / source.name, ignore=ignore)
        else:
            shutil.copy2(source, kit / source.name)
    for path, text in planned.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    kept = []
    for tool in tools:
        target = project / MCP_FILES[tool]
        if target.exists():
            if "mcp.figma.com" not in target.read_text(encoding="utf-8"):
                kept.append(MCP_FILES[tool])
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / MCP_FILES[tool], target)
    return len(planned), kept


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Thư mục dự án cần cài.")
    parser.add_argument("--tool", nargs="+", choices=TOOLS, default=list(TOOLS), help="Mặc định cài cho cả ba công cụ.")
    parser.add_argument("--update", action="store_true", help=f"Thay {KIT}/ hiện có bằng bản mới.")
    args = parser.parse_args()
    tools = list(dict.fromkeys(args.tool))
    try:
        count, kept = install(args.project, tools, args.update)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Cài đặt: {error}\n")
    print(f"Đã cài cho {', '.join(tools)}: {count} tệp đăng ký, bản gốc trong {KIT}/.")
    for name in kept:
        print(f"Giữ nguyên {name} đang có. Nếu cần đối chiếu Figma, tự thêm máy chủ https://mcp.figma.com/mcp.")
    print("Mở lại công cụ AI trong dự án để nạp skill.")


if __name__ == "__main__":
    main()
