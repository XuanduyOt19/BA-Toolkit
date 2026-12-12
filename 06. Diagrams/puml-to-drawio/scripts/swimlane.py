"""Lay out a linear activity with two-way decisions inside responsibility lanes."""
import re


def swimlane(g, lines):
    lanes, nodes, edges = [], [], []
    branch = lane = None
    tails = []
    started = False
    y, step = 150, 2*g.size+62
    action_width = max([190] + [g.width(s[1:-1]) for s in lines if s.startswith(":")])
    track = action_width+36
    split_lanes = set()
    side = 0

    def add(kind, label, height, w):
        nonlocal y, tails
        if lane is None or (not tails and kind != "start"):
            raise ValueError(f"Thiếu làn hoặc luồng đến: {label or kind}")
        if side:
            split_lanes.add(lane)
        item = len(nodes)
        nodes.append((lane, side, y, kind, label, w, height))
        edges.extend((prev, item, guard) for prev, guard in tails)
        tails = [(item, "")]
        y += step + max(0, height-48)
        return item

    for line in lines:
        if m := re.fullmatch(r"\|([^|]+)\|", line):
            lane = m[1]
            if lane not in lanes:
                lanes.append(lane)
        elif line == "start" and not started:
            add("start", "", 20, 20)
            started = True
        elif line.startswith(":") and line.endswith(";"):
            add("action", line[1:-1], max(46, g.size+20), action_width)
        elif line in ("stop", "end"):
            add(line, "", 26, 26)
            tails = []
        elif m := re.fullmatch(r"if \((.+)\) then \((.+)\)", line):
            if branch:
                raise ValueError("Cần bố trí thủ công nhánh lồng")
            node = add("decision", m[1], 78, max(140, g.width(m[1])*1.55))
            branch = (node, y, lane)
            tails, side = [(node, m[2])], -1
        elif (m := re.fullmatch(r"else \((.+)\)", line)) and branch and side == -1:
            other_tails, other_y = tails, y
            node, y, lane = branch
            tails, side = [(node, m[1])], 1
        elif line == "endif" and branch and side == 1:
            _, _, lane = branch
            y, side, branch = max(y, other_y), 0, None
            tails += other_tails
            if len(tails) > 1:
                add("merge", "", 36, 36)
        else:
            raise ValueError(f"Chưa hỗ trợ hoặc sai vị trí: {line}")
    if branch or not started or tails or len(lanes) < 2:
        raise ValueError("Cần từ hai làn, start, đủ nhánh và kết thúc")
    header = g.size+30
    styles = {
        "start": "ellipse;fillColor={accent};strokeColor={accent};",
        "stop": "ellipse;fillColor=#FFFFFF;strokeColor={accent};strokeWidth=2;",
        "end": "ellipse;fillColor=#FFFFFF;",
        "action": "rounded=1;arcSize=30;fillColor={fill};",
        "decision": "rhombus;fillColor={header};",
        "merge": "rhombus;fillColor=#FFFFFF;",
    }
    columns, x = {}, 24
    for lane in lanes:
        widest = max((n[5] for n in nodes if n[0] == lane), default=0)
        width = max(g.width(lane), widest+32, track*(2 if lane in split_lanes else 1))
        parent = g.box(lane, x, 62, width, y-105,
                       f"swimlane;startSize={header};fontStyle=1;collapsible=0;" +
                       "fillColor={header};swimlaneFillColor=#FFFFFF;".format(**g.style))
        columns[lane] = parent, width
        x += width
    ids = []
    for lane, offset, row, kind, label, w, h in nodes:
        parent, width = columns[lane]
        x = (width-w+offset*track)/2
        item = g.box("×" if kind == "end" else label, x, row-62-h/2, w, h,
                     styles[kind].format(**g.style), parent)
        ids.append(item)
        if kind == "stop":
            g.box("", 5, 5, 16, 16, styles["start"].format(**g.style), item)
    for a, b, guard in edges:
        style = "edgeStyle=orthogonalEdgeStyle;rounded=0;endArrow=open;"
        if nodes[a][3] == "decision":
            style += f"exitX={int(nodes[b][1] > 0)};exitY=0.5;"
        else:
            style += "exitX=0.5;exitY=1;"
        if nodes[b][3] == "merge":
            style += f"entryX={int(nodes[a][1] > 0)};entryY=0.5;"
        else:
            style += "entryX=0.5;entryY=0;"
        edge = g.edge(ids[a], ids[b], "", style)
        g.label(edge, guard, 0, -g.size)
