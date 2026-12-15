"""MTEXT font choice in PDF/PNG export.

AutoCAD bug report (T-18 title block, 2026-12-15): `{\\fArial|b1|...}` printed with
Arial Black instead of Arial Bold, so the lines became wider and wrapped out of
the title block; `|i1` (italic) was ignored. ezdxf matches a family by prefix
("Arial" also hits "Arial Black", "Arial Unicode MS") and drops Bold/Italic faces
by filtering on style "Regular".
"""

from ezdxf.fonts.fonts import FontFace

from cad_mcp.render import pick_font_face

# The Arial faces of a stock macOS install (Supplemental + /Library/Fonts)
MAC_ARIAL = [
    FontFace(filename="Arial Unicode.ttf", family="Arial Unicode MS", style="Regular", weight=400, width=5),
    FontFace(filename="Arial Narrow Italic.ttf", family="Arial Narrow", style="Italic", weight=400, width=3),
    FontFace(filename="Arial Bold.ttf", family="Arial", style="Bold", weight=700, width=5),
    FontFace(filename="Arial Narrow.ttf", family="Arial Narrow", style="Regular", weight=400, width=3),
    FontFace(filename="Arial.ttf", family="Arial", style="Regular", weight=400, width=5),
    FontFace(filename="Arial Black.ttf", family="Arial Black", style="Regular", weight=900, width=5),
    FontFace(filename="Arial Bold Italic.ttf", family="Arial", style="Bold Italic", weight=700, width=5),
    FontFace(filename="Arial Rounded Bold.ttf", family="Arial Rounded MT Bold", style="Regular", weight=400, width=5),
    FontFace(filename="Arial Italic.ttf", family="Arial", style="Italic", weight=400, width=5),
    FontFace(filename="Arial Narrow Bold.ttf", family="Arial Narrow", style="Bold", weight=700, width=3),
]


def _pick(family, weight, italic):
    return pick_font_face(family, weight, italic, MAC_ARIAL).filename


def test_arial_variants_use_the_arial_family_not_black_or_unicode():
    assert _pick("Arial", 400, False) == "Arial.ttf"
    assert _pick("Arial", 700, False) == "Arial Bold.ttf"
    assert _pick("Arial", 700, True) == "Arial Bold Italic.ttf"
    assert _pick("Arial", 400, True) == "Arial Italic.ttf"


def test_other_families_still_match_exactly():
    assert _pick("Arial Black", 400, False) == "Arial Black.ttf"
    assert _pick("arial narrow", 700, False) == "Arial Narrow Bold.ttf"


def test_unknown_family_is_left_to_ezdxf():
    assert pick_font_face("Futura Hungarian", 400, False, MAC_ARIAL) is None
