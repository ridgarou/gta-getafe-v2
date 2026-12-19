import io
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from PIL import Image

from WorldBuilder.core import Invalid
from WorldBuilder.generate import code_fingerprint
from WorldBuilder.materials import SHOP_ROWS, commercial_catalogue, label, surface


class Signage(unittest.TestCase):
    def test_accent_not_a_missing_glyph(self):
        drawing = Mock()
        label(drawing, (256, 50), "GARCÍA Y CAFÉ", 32, "#ffffff")
        self.assertEqual(drawing.text.call_args.args[1], "GARCIA Y CAFE")
        self.assertEqual(drawing.line.call_count, 2)

    def test_eight_distinct_panels_in_one_atlas(self):
        names = [record["name"] for record in commercial_catalogue()]
        self.assertEqual(len(set(names)), SHOP_ROWS)
        with Image.open(io.BytesIO(surface("shops"))) as im:
            self.assertEqual(im.size, (512, 256 * SHOP_ROWS))
            colors = {im.getpixel((11, 256 * i + 30)) for i in range(SHOP_ROWS)}
            self.assertEqual(len(colors), SHOP_ROWS)

    def test_usage_must_be_fictional(self):
        with (
            patch(
                "WorldBuilder.materials.read", return_value={"schema": 1, "usage": "real", "facades": []}
            ),
            self.assertRaises(Invalid),
        ):
            commercial_catalogue()

    def test_sign_edits_invalidate_export_but_keep_vertex_cache(self):
        before = code_fingerprint()
        tiles = code_fingerprint(geometry_only=True)
        with patch("WorldBuilder.generate.SHOP_FILE", Path(__file__)):
            self.assertNotEqual(before, code_fingerprint())
            self.assertEqual(tiles, code_fingerprint(geometry_only=True))
