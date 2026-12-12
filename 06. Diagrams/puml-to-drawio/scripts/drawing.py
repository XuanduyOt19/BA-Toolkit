"""Native, uncompressed Draw.io cells. No embedded bitmap or external renderer."""
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET


DEFAULTS = dict(font="Arial", size=14, ink="#142F46", line="#375970",
                header="#DDF3F0", fill="#F4F8FC", accent="#096E69", stroke=1.5)


def read_style(path):
    if not path:
        return DEFAULTS.copy()
    text = Path(path).read_text(encoding="utf-8-sig")
    blocks = re.findall(r"```json\s*(.*?)```", text, re.S)
    if len(blocks) != 1:
        raise ValueError("Cần đúng một khối JSON trong style-guide.md")
    options = json.loads(blocks[0])
    if not isinstance(options, dict) or options.keys() - DEFAULTS.keys():
        raise ValueError("Sai khóa trong quy chuẩn trình bày")
    style = {**DEFAULTS, **options}
    for key in ("ink", "line", "header", "fill", "accent"):
        if not isinstance(style[key], str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", style[key]):
            raise ValueError(f"Mã màu không hợp lệ: {key}")
    if not isinstance(style["font"], str) or not re.fullmatch(r"[\w .-]{1,60}", style["font"]):
        raise ValueError("Tên phông không hợp lệ")
    if type(style["size"]) is not int or not 10 <= style["size"] <= 24:
        raise ValueError("Cỡ chữ cần là số nguyên từ 10 đến 24")
    if type(style["stroke"]) not in (int, float) or not 0.5 <= style["stroke"] <= 4:
        raise ValueError("Độ dày nét cần từ 0.5 đến 4")
    return style


class Drawing:
    def __init__(self, title, style):
        self.style = style
        self.size = style["size"]
        self.doc = ET.Element("mxfile", host="app.diagrams.net")
        page = ET.SubElement(self.doc, "diagram", id="ba-diagram", name=title or "Diagram")
        model = ET.SubElement(page, "mxGraphModel", grid="1", page="0", background="#FFFFFF")
        self.root = ET.SubElement(model, "root")
        ET.SubElement(self.root, "mxCell", id="0")
        ET.SubElement(self.root, "mxCell", id="1", parent="0")
        self.common = ("html=0;fontFamily={font};fontSize={size};fontColor={ink};"
                       "strokeColor={line};strokeWidth={stroke};").format(**style)
        if title:
            self.box(title, 24, 14, self.width(title)*1.4, 40,
                     "text;align=left;fontStyle=1;fontSize=%d;" % (self.size + 5))

    def width(self, label):
        return max(1, len(label)) * self.size * .56 + 26

    def cell(self, label, style, parent, **attrs):
        return ET.SubElement(self.root, "mxCell", id=str(len(self.root)), value=label,
                             parent=parent, style=self.common + style, **attrs)

    def box(self, label, x, y, w, h, style="", parent="1"):
        cell = self.cell(label, style, parent, vertex="1")
        ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h),
                      **{"as": "geometry"})
        return cell.get("id")

    def edge(self, source, target, label="", style="", points=()):
        cell = self.cell(label, "labelBackgroundColor=#FFFFFF;" + style,
                         "1", edge="1", source=source, target=target)
        geo = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
        if points:
            array = ET.SubElement(geo, "Array", **{"as": "points"})
            for x, y in points:
                ET.SubElement(array, "mxPoint", x=str(x), y=str(y))
        return cell.get("id")

    def label(self, edge, text, pos, dy):
        if text:
            cell = self.cell(text, f"edgeLabel;fontSize={self.size};resizable=0;align=center;verticalAlign=middle;"
                             "labelBackgroundColor=#FFFFFF;", edge, vertex="1", connectable="0")
            geo = ET.SubElement(cell, "mxGeometry", x=str(pos), relative="1", **{"as": "geometry"})
            ET.SubElement(geo, "mxPoint", x="0", y=str(dy), **{"as": "offset"})

    def save(self, path):
        ET.indent(self.doc)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as out:
            ET.ElementTree(self.doc).write(out, encoding="utf-8", xml_declaration=True)
