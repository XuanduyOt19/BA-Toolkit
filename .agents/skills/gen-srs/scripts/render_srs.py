"""Render a source-linked software requirements specification to Word or Markdown."""
import argparse
import json
import sys
from pathlib import Path


def outline(spec):
    def text(item, key):
        value = item[key]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Thiếu nội dung cho {key}")
        return value.strip()

    requirements = spec["requirements"]
    references = spec.get("references", [])
    if not isinstance(requirements, list) or not requirements:
        raise ValueError("Cần ít nhất một yêu cầu trong requirements")
    ids = set()
    for item in [*requirements, *references]:
        code = text(item, "id")
        if code in ids:
            raise ValueError(f"Mã bị trùng: {code}")
        ids.add(code)
    content = [
        ("title", text(spec, "title")),
        ("p", "Phiên bản " + text(spec, "revision")),
        ("h1", "Phạm vi"),
        ("p", text(spec, "scope")),
    ]
    if spec.get("out_of_scope"):
        content.append(("p", "Ngoài phạm vi: " + text(spec, "out_of_scope")))
    content.append(("h1", "Tác nhân"))
    for actor in spec["actors"]:
        content.append(("item", text(actor, "name") + " — " + text(actor, "role")))
    if references:
        content.append(("h1", "Tài liệu và liên kết nghiệp vụ"))
        for item in references:
            content.append(("item", text(item, "id") + " — " + text(item, "text") + " (" + text(item, "source") + ")"))
    content.append(("h1", "Yêu cầu và tiêu chí chấp nhận"))
    def is_ac(row):
        return (row["id"].upper().startswith("AC-")
                or row.get("kind", "").strip().casefold() in {"ac", "tiêu chí chấp nhận", "acceptance criterion", "acceptance criteria"})

    ac_ids = {item["id"] for item in [*requirements, *references] if is_ac(item)}
    covered = set()
    for item in requirements:
        links = item.get("links", [])
        if not isinstance(links, list) or any(code not in ids for code in links):
            raise ValueError(f"Liên kết truy vết không hợp lệ trong {item['id']}: {links}")
        if item["id"] in links:
            raise ValueError(f"{item['id']}: yêu cầu tự tham chiếu")
        if is_ac(item):
            covered.update(links)
        elif ac_ids.intersection(links):
            covered.add(item["id"])
        content.extend([
            ("h2", text(item, "id") + " · " + text(item, "kind")),
            ("p", text(item, "text")),
            ("p", "Nguồn: " + text(item, "source")),
        ])
        if links:
            content.append(("p", "Truy vết: " + ", ".join(links)))
    missing_ac = [row["id"] for row in requirements if not is_ac(row) and row["id"] not in covered]
    if missing_ac or spec.get("open_questions"):
        content.append(("h1", "Chờ xác nhận"))
        if missing_ac:
            warning = "Cần đối chiếu tiêu chí chấp nhận cho: " + ", ".join(missing_ac)
            print(warning, file=sys.stderr)
            content.append(("item", warning))
        for item in spec.get("open_questions", []):
            content.append(("item", text(item, "question") + " — " + text(item, "owner")))
    return content


def render(source, output):
    content = outline(json.loads(source.read_text(encoding="utf-8-sig")))
    suffix = output.suffix.lower()
    if suffix not in {".md", ".docx"}:
        raise ValueError("Đuôi đầu ra phải là .md hoặc .docx")
    output.parent.mkdir(parents=True, exist_ok=True)
    if suffix == ".md":
        prefix = {"title": "# ", "h1": "## ", "h2": "### ", "item": "- ", "p": ""}
        output.write_text("\n\n".join(prefix[kind] + value for kind, value in content) + "\n", encoding="utf-8")
        return
    from docx import Document
    doc = Document()
    for kind, value in content:
        if kind in {"title", "h1", "h2"}:
            doc.add_heading(value, level={"title": 0, "h1": 1, "h2": 2}[kind])
        else:
            doc.add_paragraph(value, style="List Bullet" if kind == "item" else "Normal")
    doc.core_properties.title = content[0][1]
    doc.save(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        render(args.source, args.output)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"SRS: {error}\n")
