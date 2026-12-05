"""Validate committed branding assets without external requests."""
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
NS = "{http://www.w3.org/2000/svg}"


def test_static_brand_assets():
    paths = sorted((ROOT / "assets").rglob("*.svg"))
    assert len(paths) == 12
    for path in paths:
        root = ET.parse(path).getroot()
        assert root.tag == NS + "svg"
        assert root.find(NS + "title").text
        assert root.find(NS + "desc").text
        for element in root.iter():
            assert element.tag not in {NS + "script", NS + "foreignObject"}
            assert not any(k.lower().startswith("on") or k.endswith("href") for k in element.attrib)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for path in paths:
        if path.parent.name in ("banners", "diagrams"):
            assert path.relative_to(ROOT).as_posix() in readme
    assert "prefers-color-scheme: dark" in readme
    assert "prefers-color-scheme: light" in readme
    assert readme.count("(max-width: 600px)") == 4
    workflow = (ROOT / ".github/workflows/regression.yml").read_text(encoding="utf-8")
    assert "push:\n    branches:\n      - master" in workflow


def test_social_preview():
    path = ROOT / "assets/social/social-preview.png"
    with Image.open(path) as image:
        assert image.format == "PNG"
        assert image.size == (1280, 640)
        image.verify()
    with Image.open(path) as image:
        image.load()
        assert len(image.getcolors(maxcolors=256)) >= 5
    assert path.stat().st_size < 1_000_000


def test_brand_text_contrast():
    def lum(hexcolor):
        values = [int(hexcolor[i:i+2], 16)/255 for i in (0, 2, 4)]
        linear = [v/12.92 if v <= 0.04045 else ((v+0.055)/1.055)**2.4 for v in values]
        return sum(x*y for x,y in zip(linear, (0.2126,0.7152,0.0722)))
    for fg,bg in [("F8FAFC","0D1117"),("C3CDDA","0D1117"),("FF9686","0D1117"),("111827","F6F8FA"),("475569","F6F8FA"),("A93430","F6F8FA"),("F8FAFC","182234"),("C3CDDA","182234"),("FF9686","182234"),("111827","FFFFFF"),("475569","FFFFFF"),("A93430","FFFFFF")]:
        a,b = sorted((lum(fg),lum(bg)))
        assert (b+0.05)/(a+0.05) >= 4.5
