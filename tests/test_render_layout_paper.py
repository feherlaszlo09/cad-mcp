"""Paper space export uses the page setup's paper, not stale LIMITS.

AutoCAD report (T-18 04, 2026-12-15): the layout's page setup is 297x550 mm turned by
90 degrees (550x297 landscape), its LIMITS were left at 0..500 x 0..297. The PDF came
out 500 mm wide and the right 50 mm of the sheet (frame, title block edge) were cut off.
AutoCAD plots the paper; LIMITS are only a drawing aid and often stale.
"""

import ezdxf
from PIL import Image


def _sheet(path, rotation=1, limits=((0, 0), (500, 297))):
    doc = ezdxf.new()
    lay = doc.layouts.new("Lap")
    d = lay.dxf_layout.dxf
    d.paper_width, d.paper_height, d.plot_rotation = 297.0, 550.0, rotation
    lay.dxf.limmin, lay.dxf.limmax = limits
    # frame 0..550 x 0..297, a red mark in its right 50 mm strip
    lay.add_lwpolyline([(0, 0), (550, 0), (550, 297), (0, 297)], close=True)
    lay.add_lwpolyline([(520, 140), (540, 140), (540, 160), (520, 160)], close=True,
                       dxfattribs={"color": 1})
    doc.saveas(path)


def test_layout_export_uses_rotated_paper_size(cad):
    _sheet(cad.tmp / "lap.dxf")
    cad("drawing", "open", path=str(cad.tmp / "lap.dxf"))
    info = cad("view", "export", path="lap.png", space="Lap", dpi=40)
    assert [round(v) for v in info["paper_mm"]] == [550, 297]
    img = Image.open(cad.tmp / "lap.png").convert("RGB")
    w, h = img.size
    assert abs(w / h - 550 / 297) < 0.01
    # the red mark at x 520..540 mm is on the page
    strip = img.crop((int(w * 515 / 550), 0, int(w * 545 / 550), h))
    assert any(r > 150 and g < 80 and b < 80 for r, g, b in strip.get_flattened_data())


def test_layout_export_unrotated_paper_and_matching_limits(cad):
    _sheet(cad.tmp / "allo.dxf", rotation=0, limits=((0, 0), (297, 550)))
    cad("drawing", "open", path=str(cad.tmp / "allo.dxf"))
    info = cad("view", "export", path="allo.png", space="Lap", dpi=40)
    assert [round(v) for v in info["paper_mm"]] == [297, 550]
