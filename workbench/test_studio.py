import unittest
from io import BytesIO
from pptx import Presentation
import studio

class StudioTests(unittest.TestCase):
    def test_advanced_templates_export_native_paths(self):
        for key in ("infinity", "isometric", "evidence-board", "matrix"):
            with self.subTest(template=key):
                shapes = studio.compose(key, "pine", {})
                slide = Presentation(BytesIO(studio.pptx_bytes(shapes))).slides[0]
                self.assertGreaterEqual(len(slide.shapes), 40)
                self.assertGreaterEqual(sum(s.shape_type == 5 for s in slide.shapes), 6)

    def test_every_template_and_palette(self):
        for item in studio.CATALOG:
            for palette in studio.PALETTES:
                with self.subTest(item=item["id"], palette=palette):
                    data = dict(item["example"], title="科研测试 & <案例>")
                    shapes = studio.compose(item["id"], palette, data)
                    for x, y, w, h, *_ in shapes:
                        self.assertTrue(x >= 0 and y >= 0 and x+w <= 1280 and y+h <= 720)
                    ppt = Presentation(BytesIO(studio.pptx_bytes(shapes)))
                    self.assertEqual(len(ppt.slides), 1)
                    self.assertTrue(any(s.has_text_frame and s.text == data["title"] for s in ppt.slides[0].shapes))
                    self.assertIn("科研测试 &amp; &lt;案例&gt;", studio.svg(shapes))

    def test_invalid_input(self):
        for args in [("missing", "pine", {}), ("question", "missing", {}), ("question", "pine", {"title": "字"*200})]:
            with self.assertRaises(ValueError):
                studio.compose(*args)

if __name__ == "__main__":
    unittest.main()
