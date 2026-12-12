"""Sequence layout. Relative connection points keep messages attached to lifelines."""
from collections import defaultdict
import re


def sequence(g, lines):
    people, calls, frames, bars = {}, [], [], []
    active = defaultdict(list)
    stack = []
    y, step = 170, 2*g.size + 22
    width = 196
    for line in lines:
        if line == "hide footbox":
            continue
        if m := re.fullmatch(r'(actor|participant)\s+(?:"([^"]+)"\s+as\s+)?(\w+)', line):
            kind, label, key = m.groups()
            if key in people or calls:
                raise ValueError(f"Khai báo bên tham gia trước thông điệp, mỗi bên một lần: {line}")
            people[key] = (kind, label or key)
            width = max(width, g.width(label or key) + 52)
        elif m := re.fullmatch(r"(\w+)\s*(--?>>?)\s*(\w+)\s*:\s*(.+)", line):
            sender, arrow, receiver, label = m.groups()
            if sender not in people or receiver not in people:
                raise ValueError(f"Thiếu khai báo bên gửi hoặc nhận: {line}")
            width = max(width, g.width(label))
            calls.append((sender, receiver, arrow, label, y))
            y += step + (26 if sender == receiver else 0)
        elif m := re.fullmatch(r"(activate|deactivate)\s+(\w+)", line):
            op, who = m.groups()
            if who not in people or not calls:
                raise ValueError(f"Không có thông điệp cho {line}")
            if op == "activate":
                active[who].append(calls[-1][-1])
            elif active[who]:
                start = active[who].pop()
                bars.append((who, start, calls[-1][-1], len(active[who])))
            else:
                raise ValueError(f"Thiếu activate: {line}")
        elif m := re.fullmatch(r"(alt|loop|par|opt|break)(?:\s+(.+))?", line):
            stack.append((m[1], y-14, [(y-14, m[2])], len(stack)))
            y += step
        elif line == "end" and stack:
            kind, top, labels, depth = stack.pop()
            frames.append((kind, top, y-16, labels, depth))
            y += 26
        elif (line == "else" or line.startswith("else ")) and stack and stack[-1][0] in ("alt", "par"):
            stack[-1][2].append((y-14, line[4:].strip()))
            y += step
        else:
            raise ValueError(f"Chưa hỗ trợ hoặc sai vị trí: {line}")
    if stack or any(active.values()) or not calls:
        raise ValueError("Thiếu thông điệp hoặc chưa đóng khung/thanh thực thi")

    top, height = 119, y-119
    centers = {key: width*(i+.5) + 26 for i, key in enumerate(people)}
    extent = width*len(people)
    if any(a == b == next(reversed(people)) for a, b, *_ in calls):
        extent += width/2
    header = "fillColor={header};fontStyle=1;".format(**g.style)
    guards = []
    for kind, start, end, labels, depth in reversed(frames):
        x, w = 24+depth*12, extent-24*depth
        g.box("", x, start, w, end-start, "fillColor=none;")
        g.box(kind, x, start, 74, step-16, header)
        for i, (row, label) in enumerate(labels):
            if i:
                g.box("", x, row, w, 2, "shape=line;dashed=1;")
            if label:
                value = label if label.startswith("[") else f"[{label}]"
                guards.append((value, x+82, row))
    groups = {}
    for key, (kind, name) in people.items():
        x = centers[key]
        group = g.box("", x-width/2, 58, width, y-58, "group;")
        groups[key] = group
        if kind == "actor":
            g.box("", width/2-13, 0, 26, 34, "shape=umlActor;fillColor=#FFFFFF;", group)
            g.box(name, 0, 36, width, 24, "text;align=center;fontStyle=1;", group)
        else:
            w = max(140, g.width(name))
            g.box(name, (width-w)/2, 11, w, 48, header, group)
        g.box("", width/2-1, top-58, 2, height,
              "shape=line;direction=south;dashed=1;strokeWidth=1;", group)
        for who, start, finish, depth in bars:
            if who == key:
                g.box("", width/2-6+6*depth, start-58, 12, max(18, finish-start),
                      "fillColor={header};strokeColor={accent};".format(**g.style), group)
    for value, x, row in guards:
        g.box(value, x, row+2, g.width(value), step-18,
              "text;align=left;fontStyle=1;labelBackgroundColor=#FFFFFF;")

    def port(key, row, side):
        on_bar = any(k == key and start <= row <= finish for k, start, finish, _ in bars)
        x = width/2 + (side * 6 if on_bar else 0)
        return g.box("", x-1, row-59, 2, 2, "opacity=0;", groups[key])

    for a, b, arrow, text, row in calls:
        same = a == b
        end = row + (25 if same else 0)
        direction = 1 if centers[b] >= centers[a] else -1
        source = port(a, row, direction)
        target = port(b, end, 1 if same else -direction)
        style = ("rounded=0;edgeStyle=none;"
                 f"endArrow={'open' if arrow.endswith('>>') else 'block'};"
                 f"dashed={int(arrow.startswith('--'))};")
        if same:
            x = centers[a]
            g.edge(source, target, "", style, [(x+54, row), (x+54, end)])
            g.box(text, width/2+9, row-g.size-68, g.width(text), g.size+8,
                  "text;align=left;", groups[a])
        else:
            edge = g.edge(source, target, "", style)
            g.label(edge, text, 0, -g.size)
