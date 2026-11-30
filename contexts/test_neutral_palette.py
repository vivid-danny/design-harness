"""Contrast and grayscale checks for the neutral pack's minted palette.

The pack's values are written by hand, so the claims design.md makes about them
are checked here rather than trusted. Only `neutral` is covered: a real pack's
values come from its product and are not ours to grade.
"""

import re
import unittest
from pathlib import Path

CONTEXTS = Path(__file__).resolve().parent
COLORS = CONTEXTS / "neutral" / "tokens" / "colors.css"

# A non-text mark needs 3:1 against its background (WCAG 2.2 AA, 1.4.11).
MARK_MIN = 3.0
# Five series cannot each clear 3:1 against each other inside one theme, so the
# bar here is that neighbouring luminances stay separable in grayscale.
GRAYSCALE_MIN = 1.35


def channel(value: int) -> float:
    c = value / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")[:6]
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def values(css: str) -> dict[str, str]:
    """Every `--name: #hex` in the file, last definition winning."""
    return dict(re.findall(r"(--[a-z0-9-]+)\s*:\s*(#[0-9A-Fa-f]{6,8})\s*;", css))


class TestChartPalette(unittest.TestCase):
    def setUp(self):
        self.tokens = values(COLORS.read_text())

    def palette(self, suffix: str) -> list[str]:
        names = ["indigo", "teal", "magenta", "bronze", "slate"]
        return [self.tokens[f"--viz-{n}{suffix}"] for n in names]

    def test_light_marks_clear_three_to_one_on_white(self):
        for hex_color in self.palette(""):
            self.assertGreaterEqual(contrast(hex_color, "#FFFFFF"), MARK_MIN, hex_color)

    def test_dark_marks_clear_three_to_one_on_the_dark_background(self):
        for hex_color in self.palette("-light"):
            self.assertGreaterEqual(contrast(hex_color, "#18181B"), MARK_MIN, hex_color)

    def test_light_series_stay_separable_in_grayscale(self):
        self.assert_separable(self.palette(""))

    def test_dark_series_stay_separable_in_grayscale(self):
        self.assert_separable(self.palette("-light"))

    def assert_separable(self, palette: list[str]) -> None:
        ordered = sorted(luminance(c) for c in palette)
        for lower, upper in zip(ordered, ordered[1:]):
            self.assertGreaterEqual(
                (upper + 0.05) / (lower + 0.05), GRAYSCALE_MIN,
                f"{palette}: two series collapse to the same gray",
            )


class TestDarkText(unittest.TestCase):
    def setUp(self):
        css = COLORS.read_text()
        dark = css[css.index(':root[data-theme="dark"]'):]
        self.dark = values(dark)
        self.bg = self.dark["--background-default"]
        self.paper = self.dark["--background-paper-elevation"]

    def test_dark_body_text_clears_four_and_a_half_to_one(self):
        for name in ("--text-primary", "--text-secondary"):
            for surface in (self.bg, self.paper):
                self.assertGreaterEqual(
                    contrast(self.dark[name], surface), 4.5, f"{name} on {surface}"
                )

    def test_dark_primary_clears_four_and_a_half_to_one(self):
        self.assertGreaterEqual(contrast(self.dark["--primary-main"], self.bg), 4.5)


if __name__ == "__main__":
    unittest.main()
