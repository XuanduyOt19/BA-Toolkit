"""Generate client entry points from the numbered skill groups and agent profiles."""
import argparse
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def descriptors():
    paths = {}
    for pattern, kind in [("[0-9][0-9]. */*", "skill"), ("agents/*/*.md", "agent")]:
        for source in sorted(ROOT.glob(pattern)):
            if kind == "skill":
                if not source.is_dir():
                    continue
                source = source / "SKILL.md"
            header = re.match(r"\A---\n(.*?)\n---(?:\n|$)", source.read_text(encoding="utf-8-sig"), re.S)
            if header is None:
                raise ValueError(f"Thiếu frontmatter trong {source}")
            name = re.search(r"^name: ([a-z0-9-]+)$", header[1], re.M)
            if not name:
                raise ValueError(f"Thiếu tên hợp lệ trong {source}")
            if kind == "skill":
                if source.parent.name != name[1]:
                    raise ValueError(f"Tên skill khác tên thư mục: {source}")
                target = ROOT / ".agents" / "skills" / name[1] / "SKILL.md"
            else:
                if source.stem != name[1]:
                    raise ValueError(f"Tên agent khác tên tệp: {source}")
                target = ROOT / ".claude" / "agents" / source.name
            if target in paths:
                raise ValueError(f"Trùng tên đăng ký: {name[1]}")
            link = Path(os.path.relpath(source, target.parent)).as_posix()
            if " " in link:
                link = f"<{link}>"
            paths[target] = (header[0].rstrip() + "\n\n"
                             + f"Đọc và làm theo [hướng dẫn {name[1]}]({link}). "
                             + "Các đường dẫn tương đối trong hướng dẫn tính từ thư mục chứa bản đó.\n")
    return paths


def main():
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Chỉ kiểm tra các điểm vào của repo.")
    args = parser.parse_args()
    expected = descriptors()
    skill_count = sum(path.name == "SKILL.md" for path in expected)
    if not skill_count:
        raise ValueError("Không tìm thấy skill trong các thư mục nhóm được đánh số.")
    stale = []
    for path, content in expected.items():
        if path.is_file() and path.read_text(encoding="utf-8") == content:
            continue
        if args.check:
            stale.append(path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    registered = set(ROOT.glob(".claude/agents/*.md")) | set(ROOT.glob(".agents/skills/*/SKILL.md"))
    stale.extend(sorted(registered - expected.keys()))
    for path in stale:
        print("Cần đối chiếu: " + str(path.relative_to(ROOT)))
    print(f"{skill_count} skill, {len(expected) - skill_count} agent.")
    return int(bool(stale))


if __name__ == "__main__":
    raise SystemExit(main())
