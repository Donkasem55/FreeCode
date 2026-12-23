import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


def getxml(filename):
    return ET.parse(filename).getroot()


def preprocess(xml):
    ret = []
    for element in xml:
        if element.tag == "include":
            # Includes use paths relative to the project, as in html/nav.xml.
            included = getxml(PROJECT_DIR / element.attrib["src"])
            ret.extend(preprocess(included))
        else:
            ret.append(element)
    return ret


def render_contents(element):
    # Preserve text, child elements and each child's tail in document order.
    parts = [escape(element.text or "", quote=False)]
    for child in element:
        parts.append(render_element(child))
        parts.append(escape(child.tail or "", quote=False))
    return "".join(parts)


def render_element(element):
    if element.tag == "css":
        src = escape(element.attrib["src"], quote=True)
        return f'<link rel="stylesheet" href="{src}">'
    if element.tag == "js":
        src = escape(element.attrib["src"], quote=True)
        return f'<script src="{src}"></script>'

    attrs = "".join(
        f' {key}="{escape(value, quote=True)}"'
        for key, value in element.attrib.items()
    )
    opening = f"<{element.tag}{attrs}>"
    if element.tag in VOID_TAGS:
        return opening

    # Do not remove line breaks or indentation: code examples need both.
    return opening + render_contents(element) + f"</{element.tag}>"


def compile(xml):
    # Keep the existing interface: return separate head and body lists.
    head = []
    body = []
    for element in xml:
        if element.tag == "head":
            head.append(render_contents(element))
        elif element.tag == "body":
            body.append(render_contents(element))
        elif element.tag == "css":
            head.append(render_element(element))
        else:
            body.append(render_element(element))
    return head, body


def parsefle(file):
    head, body = compile(preprocess(getxml(file)))
    return (
        "<!DOCTYPE html>\n<html>\n<head>\n"
        + "\n".join(head)
        + "\n</head>\n<body>\n"
        + "\n".join(body)
        + "\n</body>\n</html>"
    )
