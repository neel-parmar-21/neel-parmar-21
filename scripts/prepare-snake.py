"""Apply Graphite Chrome to the verified Platane contribution snake SVGs."""

from pathlib import Path
import re
import sys
from xml.etree import ElementTree as E


NS = "http://www.w3.org/2000/svg"
E.register_namespace("", NS)
BG = "#09090A"
COLORS = ("#202024", "#52525C", "#7D7D89", "#AAAAAF", "#D0D0D7")
NAMES = ("github-contribution-grid-snake.svg", "github-contribution-grid-snake-dark.svg")


def prepare(source, target):
    original = E.parse(source).getroot()
    style = original.find(f"{{{NS}}}style")
    if original.tag != f"{{{NS}}}svg" or style is None or "@keyframes" not in (style.text or ""):
        raise ValueError(f"Expected a Platane animated SVG: {source}")
    mapping = {"--cb": "#303036", "--cs": "#F4F4F5", "--ce": COLORS[0]}
    mapping.update({f"--c{index}": color for index, color in enumerate(COLORS)})
    for variable, color in mapping.items():
        style.text, replaced = re.subn(rf"{variable}:[^;}}]+", f"{variable}:{color}", style.text)
        if replaced != 1:
            raise ValueError(f"Unexpected {variable} definition count in {source}")
    x, y, width, height = original.attrib["viewBox"].split()
    original.set("role", "img")
    original.set("aria-labelledby", "snake-title snake-description")
    title = E.Element(f"{{{NS}}}title", id="snake-title")
    title.text = "Neel Parmar's GitHub contribution snake"
    desc = original.find(f"{{{NS}}}desc")
    if desc is None:
        desc = E.Element(f"{{{NS}}}desc")
    else:
        original.remove(desc)
    desc.set("id", "snake-description")
    desc.text = "A silver snake travels through the GitHub contribution grid. Generated with Platane/snk."
    original.insert(0, title)
    original.insert(1, desc)
    backdrop = E.Element(f"{{{NS}}}rect", x=x, y=y, width=width, height=height, fill=BG)
    original.insert(2, backdrop)
    style.text += "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
    tree = E.ElementTree(original)
    tree.write(target, encoding="utf-8")
    style.text += "*{animation:none!important}"
    desc.text = "A static view of the GitHub contribution grid. Generated with Platane/snk."
    tree.write(target.with_stem(f"{target.stem}-static"), encoding="utf-8")


if __name__ == "__main__":
    source, destination = (Path(value) for value in sys.argv[1:])
    destination.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        prepare(source / name, destination / name)
