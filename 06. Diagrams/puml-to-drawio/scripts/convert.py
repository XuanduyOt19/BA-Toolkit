"""Convert the BA Toolkit PlantUML subset to editable Draw.io diagrams."""
import argparse
import re
from collections import Counter
from pathlib import Path

from drawing import Drawing, read_style
from sequence import sequence
from swimlane import swimlane


def classes(g, lines):
    tables, relations = {}, []
    current = None
    for line in lines:
        if current is not None:
            if line == "}":
                current = None
            elif re.fullmatch(r"[\w.$ ]+", line):
                tables[current][1].append(line)
            else:
                raise ValueError(f"Chỉ hỗ trợ tên trường: {line}")
        elif m := re.fullmatch(r'class\s+(?:"([^"]+)"\s+as\s+)?(\w+)\s*\{', line):
            title, current = m.groups()
            if current in tables:
                raise ValueError(f"Trùng bảng: {current}")
            tables[current] = (title or current, [])
        elif m := re.fullmatch(r'(\w+)\s*(?:"([0-9.*]+)")?\s*--\s*(?:"([0-9.*]+)")?'
                               r'\s*(\w+)(?:\s*:\s*(.+))?', line):
            a, left, right, b, role = m.groups()
            relations.append((a, b, left, right, role or ""))
        elif line not in ("hide methods", "hide circle", "left to right direction"):
            raise ValueError(f"Chưa hỗ trợ: {line}")
    if current or not tables or not relations or any(not fields for _, fields in tables.values()):
        raise ValueError("Cần đủ bảng, trường, quan hệ và dấu đóng lớp")
    pairs = Counter(tuple(sorted((a, b))) for a, b, *_ in relations)
    gap = max(190, max(g.width(r[-1]) for r in relations) + 70)
    ids, heights, centers, x = {}, {}, {}, 32
    header, row = g.size + 26, g.size + 10
    for key, (name, fields) in tables.items():
        w = max(184, max(g.width(t) for t in [name, *fields]) + 12)
        h = header + len(fields) * row + 16
        heights[key] = h
        centers[key] = x + w/2
        ids[key] = g.box(name, x, 80, w, h,
                         f"swimlane;startSize={header};fontStyle=1;collapsible=0;" +
                         "fillColor={header};swimlaneFillColor={fill};".format(**g.style))
        for i, field in enumerate(fields):
            g.box(field, 0, header+8+row*i, w, row, "text;align=left;spacingLeft=10;", ids[key])
        x += w + gap
    positions = {key: i for i, key in enumerate(tables)}
    used = Counter()
    track = 80 + max(heights.values())
    for a, b, left, right, role in relations:
        if a not in ids or b not in ids:
            raise ValueError(f"Không có lớp cho {a} -- {b}")
        pair = tuple(sorted((a, b)))
        used[pair] += 1
        level = header + (min(heights[a], heights[b])-header) * used[pair] / (pairs[pair]+1)
        style = "startArrow=none;endArrow=none;rounded=0;"
        points = []
        if a == b or abs(positions[a]-positions[b]) > 1:
            # Route long links below the row instead of cutting through other tables.
            track += 4 * g.size
            x1, x2 = centers[a] - 42, centers[b] + 42
            style += "edgeStyle=none;exitX=0.5;exitY=1;entryX=0.5;entryY=1;"
            style += "exitDx=-42;entryDx=42;exitPerimeter=0;entryPerimeter=0;"
            points = [(x1, track), (x2, track)]
        else:
            forward = positions[a] < positions[b]
            style += (f"edgeStyle=orthogonalEdgeStyle;exitX={int(forward)};exitY={level/heights[a]};"
                      f"entryX={int(not forward)};entryY={level/heights[b]};")
        edge = g.edge(ids[a], ids[b], role, style, points)
        g.label(edge, left, -.80, -g.size)
        g.label(edge, right, .80, -g.size)


def convert(path, destination, style=None):
    lines = [line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines()
             if line.strip() and not line.lstrip().startswith("'")]
    if not lines or not re.fullmatch(r"@startuml(?:\s+.*)?", lines[0]) or lines[-1] != "@enduml":
        raise ValueError("Cần đúng một sơ đồ từ @startuml đến @enduml")
    title = next((s[6:] for s in lines if s.startswith("title ")), "")
    body = [s for s in lines[1:-1] if s != "title " + title]
    graph = Drawing(title, read_style(style))
    if any(s.startswith("class ") for s in body):
        classes(graph, body)
    elif any(s.startswith("|") for s in body):
        swimlane(graph, body)
    else:
        sequence(graph, body)
    if destination.suffix.lower() != ".drawio":
        raise ValueError("Đích phải là tệp .drawio mới")
    graph.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("puml", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--style", type=Path)
    args = parser.parse_args()
    try:
        convert(args.puml, args.output, args.style)
    except (OSError, ValueError) as err:
        parser.error(str(err))
    print(args.output)
