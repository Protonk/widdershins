"""Embed the Latin Modern print faces, including the math signs used on the dial."""

from io import BytesIO
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont as OpenType
from reportlab.graphics.renderbase import STATE_DEFAULTS
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from svglib.svglib import register_font


FONTS = Path(__file__).with_name("fonts")
ROMAN, ITALIC, BOLD, TITLE = "BWRoman", "BWItalic", "BWBold", "BWTitle"
SANS, SANS_BOLD = "BWSans", "BWSansBold"


def print_face(source, math, name):
    # ReportLab embeds TrueType outlines. Preserve the original advances and use
    # the companion math face for characters absent from the text cut.
    size = source["head"].unitsPerEm
    assert math["head"].unitsPerEm == size
    builder = FontBuilder(size, isTTF=True)
    chars = set(range(32, 127)) | set(range(160, 256)) | set(map(ord, "–—‘’“”…→−≡∈≤≥"))
    tables = [(f.getBestCmap(), f.getGlyphSet(), f["hmtx"]) for f in (source, math)]
    glyphs, widths, cmap = {}, {}, {}
    for code in [None, *sorted(chars)]:
        for mappings, outlines, metrics in tables:
            original = ".notdef" if code is None else mappings.get(code)
            if original is None:
                continue
            glyph = ".notdef" if code is None else f"uni{code:04X}"
            pen = TTGlyphPen(None)
            outlines[original].draw(Cu2QuPen(pen, max_err=0.5, reverse_direction=True))
            glyphs[glyph] = pen.glyph()
            widths[glyph] = metrics[original]
            if code is not None:
                cmap[code] = glyph
            break
    builder.setupGlyphOrder(list(glyphs))
    builder.setupCharacterMap(cmap)
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics(widths)
    builder.setupHorizontalHeader(ascent=source["hhea"].ascent, descent=source["hhea"].descent)
    builder.setupNameTable(
        dict(
            familyName=name,
            styleName="Regular",
            psName=name,
            fullName=name,
            copyright=source["name"].getDebugName(0),
        )
    )
    os2 = source["OS/2"]
    builder.setupOS2(
        sTypoAscender=os2.sTypoAscender,
        sTypoDescender=os2.sTypoDescender,
        usWinAscent=os2.usWinAscent,
        usWinDescent=os2.usWinDescent,
        sCapHeight=os2.sCapHeight,
        usWeightClass=os2.usWeightClass,
    )
    builder.setupPost(italicAngle=source["post"].italicAngle)
    builder.font["head"].created = builder.font["head"].modified = source["head"].created
    builder.font.recalcTimestamp = False
    data = BytesIO()
    builder.save(data)
    data.seek(0)
    return data


def register_print_fonts():
    with OpenType(FONTS / "latinmodern-math.otf") as math:
        for name, source in (
            (ROMAN, "lmroman10-regular"),
            (ITALIC, "lmroman10-italic"),
            (BOLD, "lmroman10-bold"),
            (TITLE, "lmroman17-regular"),
            (SANS, "lmsans10-regular"),
            (SANS_BOLD, "lmsans10-bold"),
        ):
            with OpenType(FONTS / f"{source}.otf") as face:
                data = print_face(face, math, name)
            if name in (SANS, SANS_BOLD):
                register_font(
                    "Latin Modern Sans",
                    data,
                    weight="bold" if name == SANS_BOLD else "normal",
                    rlgFontName=name,
                )
            else:
                pdfmetrics.registerFont(TTFont(name, data))
    pdfmetrics.registerFontFamily(ROMAN, normal=ROMAN, bold=BOLD, italic=ITALIC)
    STATE_DEFAULTS["fontName"] = SANS
