# The characters the self-hosted fonts keep (tools/web_fonts.py) and the unicode-range the pages declare for them (build_pages.py).
RANGES = [(0x20, 0x7E), (0xA0, 0xFF), (0x131, 0x131), (0x152, 0x153), (0x2013, 0x2014), (0x2018, 0x201E),
          (0x2022, 0x2022), (0x2026, 0x2026), (0x2032, 0x2033), (0x2122, 0x2122), (0x2190, 0x2193)]


def css_range():
    """RANGES as a CSS unicode-range value"""
    return ", ".join(f"U+{a:04X}" + (f"-{b:04X}" if b != a else "") for a, b in RANGES)
