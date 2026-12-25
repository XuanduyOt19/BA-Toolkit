"""Generate Claude Code, Codex and Antigravity entry points from the skill groups and agent profiles."""
import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ("claude", "codex", "antigravity")
# Codex and Antigravity both read skills from .agents/skills.
SKILL_DIRS = {"claude": ".claude/skills", "codex": ".agents/skills", "antigravity": ".agents/skills"}
AGENT_DIRS = {"claude": ".claude/agents", "codex": ".codex/agents", "antigravity": ".agents/agents"}
NOTE = "Chạy các lệnh trong hướng dẫn từ thư mục gốc của repo."


def sources(root):
    """Yield (kind, name, description, frontmatter, path) for every original skill and agent."""
    seen = set()
    for pattern, kind in [("[0-9][0-9]. */*", "skill"), ("agents/*/*.md", "agent")]:
        for source in sorted(root.glob(pattern)):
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
            description = re.search(r"^description: *(?:>-?\n)?(.+(?:\n +.+)*)", header[1], re.M)
            if not description:
                raise ValueError(f"Thiếu mô tả trong {source}")
            if name[1] != (source.parent.name if kind == "skill" else source.stem):
                raise ValueError(f"Tên {kind} khác tên {'thư mục' if kind == 'skill' else 'tệp'}: {source}")
            if name[1] in seen:
                raise ValueError(f"Trùng tên đăng ký: {name[1]}")
            seen.add(name[1])
            yield kind, name[1], " ".join(description[1].split()), header[0].rstrip(), source


def entries(root, project, tools=TOOLS, kit=None, note=NOTE):
    """Map each entry-point path in project to its content. kit is where the originals live once installed."""
    kit = kit or root
    result = {}
    for kind, name, description, header, source in sources(root):
        original = kit / source.relative_to(root)
        for tool in tools:
            if kind == "skill":
                target = project / SKILL_DIRS[tool] / name / "SKILL.md"
            else:
                target = project / AGENT_DIRS[tool] / (name + (".toml" if tool == "codex" else ".md"))
            if kind == "agent" and tool == "codex":
                path = original.relative_to(project).as_posix()
                body = (f"Đọc và làm theo `{path}`, đường dẫn tính từ thư mục gốc của dự án. "
                        f"Các đường dẫn tương đối trong hướng dẫn tính từ thư mục chứa tệp đó. {note}")
                # JSON string escapes are valid in TOML basic strings.
                fields = {"name": name, "description": description, "developer_instructions": body}
                result[target] = "".join(f"{key} = {json.dumps(value, ensure_ascii=False)}\n" for key, value in fields.items())
                continue
            if kind == "agent" and tool == "antigravity":
                # Tool names differ between clients, so Antigravity agents keep the client's default tools.
                front = f"---\nname: {name}\ndescription: {json.dumps(description, ensure_ascii=False)}\n---"
            else:
                front = header
            link = Path(os.path.relpath(original, target.parent)).as_posix()
            if " " in link:
                link = f"<{link}>"
            result[target] = (f"{front}\n\nĐọc và làm theo [hướng dẫn {name}]({link}). "
                              f"Các đường dẫn tương đối trong hướng dẫn tính từ thư mục chứa bản đó. {note}\n")
    return result


def registered(project):
    found = set()
    for folder in set(SKILL_DIRS.values()):
        found.update(project.glob(folder + "/*/SKILL.md"))
    for folder in set(AGENT_DIRS.values()):
        found.update(path for path in project.glob(folder + "/*") if path.suffix in {".md", ".toml"})
    return found


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Chỉ kiểm tra các điểm vào của repo.")
    args = parser.parse_args()
    expected = entries(ROOT, ROOT)
    kinds = [kind for kind, *_ in sources(ROOT)]
    if "skill" not in kinds:
        raise ValueError("Không tìm thấy skill trong các thư mục nhóm được đánh số.")
    stale = []
    for path, content in expected.items():
        if path.is_file() and path.read_text(encoding="utf-8") == content:
            continue
        if args.check:
            stale.append(path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
    stale.extend(sorted(registered(ROOT) - expected.keys()))
    for path in stale:
        print("Cần đối chiếu: " + str(path.relative_to(ROOT)))
    print(f"{kinds.count('skill')} skill, {kinds.count('agent')} agent cho {', '.join(TOOLS)}.")
    return int(bool(stale))


if __name__ == "__main__":
    raise SystemExit(main())
